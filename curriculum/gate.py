"""Build canonical evidence rows and decide lesson release locally."""
from collections import Counter
from contextlib import closing
import json
from pathlib import Path

from curriculum.store import CurriculumEvidenceStore
from schemas.assessment import ItemSpec
from schemas.evidence import CurriculumMappingRow, VerificationGateStatus as Status
from schemas.lesson import LessonBlueprint, LessonBundle, LessonObjective, TeacherBrief
from verifier.answer_checks import digest
from verifier.worker import solver
from topics.registry import DEFAULT_ID, topic_for_brief

REVIEW_PATH = Path(__file__).with_name("reviews.json")
DRAFT = Status.DRAFT_WITH_WARNINGS


def _reviews() -> set[str]:
    if not REVIEW_PATH.exists():
        return set()
    entries = json.loads(REVIEW_PATH.read_text("utf-8"))
    return {entry["digest"] for entry in entries if entry.get("reviewer", "").strip()
            and entry.get("decision") == "approved"}


def audit_blueprint(bp: LessonBlueprint, required_ids: list[str], brief: TeacherBrief | None = None):
    total = sum(a.duration_mins for a in bp.activities)
    ids = [o.objective_id for o in bp.objectives]
    activity_ids = {i for a in bp.activities for i in a.objective_ids}
    refs = {i for o in bp.objectives for i in o.evidence_ids}
    required = set(required_ids)
    target = brief.duration_mins if brief else bp.duration_mins
    issues = []
    phases = [a.phase for a in bp.activities]
    required_phases = ["Hook / Pre-test", "Direct Instruction", "Guided Practice",
                       "Tiered Practice", "Post-test & Wrap-up"]
    # Older plans combine guided practice and the mid-check.
    if "Mid-check" in phases:
        required_phases.insert(3, "Mid-check")
    elif not any(a.phase == "Guided Practice" and "mid" in (a.title + a.teacher_actions).lower()
                 for a in bp.activities):
        issues.append("Missing mid-check activity.")
    if phases != required_phases:
        issues.append("Lesson phases are missing, duplicated or out of order.")
    with closing(CurriculumEvidenceStore()) as store:
        if brief:
            try:
                topic = topic_for_brief(brief)
            except ValueError as exc:
                issues.append(str(exc))
            else:
                required.update(topic.evidence(label) for label in brief.target_labels)
                if not refs <= topic.allowed_evidence:
                    issues.append("An objective refers to a source outside the selected topic.")
        if not store.validate_ids(sorted(refs))["all_valid"]:
            issues.append("Unverified objective reference.")
    if not total == target == bp.duration_mins:
        issues.append("Brief, blueprint and activities must agree on duration.")
    if len(ids) != len(set(ids)) or set(ids) != activity_ids:
        issues.append("Duplicate or unmatched objective IDs.")
    if required - refs:
        issues.append("Missing target evidence.")
    return dict(passed=not issues, issues=issues, total_activity_mins=total, target_duration_mins=target,
                missing_evidence_ids=sorted(required - refs), uncovered_objective_ids=sorted(set(ids) - activity_ids),
                unknown_objective_ids=sorted(activity_ids - set(ids)))


def build_rows(objects: list[LessonObjective | ItemSpec], store: CurriculumEvidenceStore):
    reviews = _reviews()
    rows = []
    for obj in objects:
        refs = obj.evidence_ids
        records = [store.records[i] for i in refs if i in store.records]
        valid = store.validate_ids(refs)["all_valid"] and len(set(refs)) == len(refs)
        if isinstance(obj, LessonObjective):
            key, kind, text = obj.objective_id, "objective", obj.statement
            status = Status.NOT_APPLICABLE
        else:
            key, kind, text = obj.item_id, obj.item_kind, obj.question_text
            obj.verification = solver.run(obj)
            status = obj.verification.status
        fingerprint = digest([obj.model_dump(mode="json", exclude={"verification"}),
                              [r.model_dump(mode="json") for r in records]])
        reviewed = valid and fingerprint in reviews and all(r.semantic_alignment != "REJECTED" for r in records)
        rows.append(CurriculumMappingRow(
            item_id=key, item_kind=kind, item_label=text, evidence_ids=refs,
            official_labels=[r.official_label for r in records],
            source_urls=[r.source_url for r in records], printed_pages=[r.printed_page for r in records],
            pdf_pages=[r.pdf_page for r in records], review_digest=fingerprint,
            provenance_status=Status.PROVENANCE_VALID if valid else Status.REVIEW_REQUIRED,
            computation_status=status, release_status=DRAFT,
            alignment_status=Status.ALIGNMENT_REVIEWED if reviewed else Status.ALIGNMENT_PENDING,
        ))
    return rows


def evaluate_bundle(source: LessonBundle, visual_digest: str = "") -> LessonBundle:
    """Discard client proofs and reconstruct all mandatory rows from the source objects."""
    bundle = LessonBundle.model_validate(source.model_dump(mode="json"))
    bp = bundle.blueprint
    groups = [("worked_example", bundle.worked_examples), ("tiered_exercise", bundle.tiered_exercises),
              ("diagnostic", bundle.diagnostics)]
    items = [item for _, group in groups for item in group]
    # Re-evaluate derived warnings from scratch after edits or a new local review.
    issues = []
    issues.extend(audit_blueprint(bp, [], bundle.brief)["issues"])
    try:
        topic = topic_for_brief(bundle.brief)
    except ValueError:
        topic = None
    skills = {skill: topic.evidence(label) for skill, label, _ in topic.skills} if topic else {}
    if not 40 <= bundle.brief.duration_mins <= 60:
        issues.append("P0 lessons must last 40 to 60 minutes.")
    if {i.tier for i in bundle.tiered_exercises} != {"Basic", "Intermediate", "Advanced"}:
        issues.append("Incomplete exercise tiers.")
    if {i.diagnostic_stage for i in bundle.diagnostics} != {"Pre-test", "Mid-test", "Post-test"}:
        issues.append("Incomplete diagnostic stages.")
    objectives = {o.objective_id for o in bp.objectives}
    objective_refs = {o.objective_id: set(o.evidence_ids) for o in bp.objectives}
    assessed_refs = {ref for i in items for ref in i.evidence_ids}
    seen_tasks = {}
    if {oid for i in bundle.diagnostics for oid in i.objective_ids} != objectives:
        issues.append("Diagnostics must cover every objective.")
    for kind, group in groups:
        if not group or any(i.item_kind != kind for i in group):
            issues.append(f"Missing or misplaced {kind}.")
        for item in group:
            if topic and not set(item.evidence_ids) <= topic.allowed_evidence:
                issues.append(f"{item.item_id}: evidence outside the selected topic.")
            if topic and topic.id != DEFAULT_ID and (item.item_type != "topic_numeric" or
                    [skills.get(item.parameters.get("skill"))] != item.evidence_ids):
                issues.append(f"{item.item_id}: assessment skill or curriculum reference differs from the topic.")
            if topic and topic.id == DEFAULT_ID and item.item_type == "topic_numeric":
                issues.append(f"{item.item_id}: assessment skill differs from the topic.")
            if not item.objective_ids or not set(item.objective_ids) <= objectives:
                issues.append(f"{item.item_id}: missing or unknown objective.")
            elif any(not objective_refs[oid].intersection(item.evidence_ids) for oid in item.objective_ids):
                issues.append(f"{item.item_id}: evidence does not match the linked objective.")
            if (kind == "tiered_exercise") != (item.tier is not None) or (
                    (kind == "diagnostic") != (item.diagnostic_stage is not None)):
                issues.append(f"{item.item_id}: missing or misplaced tier or diagnostic stage.")
            if item.item_type == "quadratic_solve_roots":
                task = tuple(str(item.parameters.get(k)) for k in "abc")
                if task in seen_tasks:
                    issues.append(f"{item.item_id}: repeats the equation in {seen_tasks[task]}.")
                seen_tasks[task] = item.item_id
            if not item.question_text or not item.step_by_step_solution:
                issues.append(f"{item.item_id}: question or solution missing.")
            if kind == "diagnostic" and not all([item.diagnostic_purpose, item.misconception_targeted,
                                                 item.feedback_correct, item.feedback_incorrect]):
                issues.append(f"{item.item_id}: incomplete diagnostic feedback.")
    with closing(CurriculumEvidenceStore()) as store:
        rows = build_rows([*bp.objectives, *items], store)
        refs = {eid for r in rows for eid in r.evidence_ids}
        bundle.evidence_records = [r for k, r in store.records.items() if k in refs]
        for record in bundle.evidence_records:
            if (record.official_label in bundle.brief.target_labels and record.evidence_id not in assessed_refs
                    and record.official_label != "1.3"):
                issues.append(f"LO {record.official_label}: no worked example or question covers this target.")
    counts = Counter(r.item_id for r in rows)
    if bundle.recovery:
        if Counter(e.item_id for e in bundle.recovery) != Counter(i.item_id for i in items):
            issues.append("Recovery history does not match the lesson items.")
        events = {e.item_id: e for e in bundle.recovery}
        for item in items:
            event = events.get(item.item_id)
            if not event:
                continue
            if event.injected or event.steps[0].action == "INJECTED_TEST_CASE":
                issues.append("Injected test case. Demo only.")
            attempts = sum(s.action in {"SOLVER_KEY", "SHORT_ANSWER", "DEDUPLICATE_OPTIONS"}
                           for s in event.steps)
            chosen = event.steps[0] if event.outcome == "REVIEW_REQUIRED" else event.steps[-1]
            if (event.final_digest != item.verification.item_digest or chosen.digest != event.final_digest
                    or chosen.status != item.verification.status or attempts != event.attempts
                    or event.outcome == "REVIEW_REQUIRED"):
                issues.append(f"{item.item_id}: unresolved or outdated recovery history.")
                continue
            # Restore only the counter. The proof above always comes from a fresh solve.
            item.verification.repair_attempts = attempts
    if any(n != 1 for n in counts.values()):
        issues.append("Duplicate item or objective ID.")
    if bundle.mapping_table and Counter(r.item_id for r in bundle.mapping_table) != counts:
        issues.append("Input mapping incomplete or inconsistent. Rebuilt from source.")
    bundle.mapping_table = rows
    for row in rows:
        if row.provenance_status != Status.PROVENANCE_VALID:
            issues.append(f"{row.item_id}: invalid source.")
        if row.computation_status not in {Status.COMPUTATION_PASS, Status.NOT_APPLICABLE}:
            issues.append(f"{row.item_id}: {row.computation_status.value}.")
    if any(r.alignment_status != Status.ALIGNMENT_REVIEWED for r in rows):
        issues.append("Teacher review pending for item content and curriculum links.")
    bundle.review_digest = digest([bundle.brief.model_dump(), bp.model_dump(), bundle.mode_label,
                                   [r.review_digest for r in rows], visual_digest,
                                   [event.model_dump(mode="json") for event in bundle.recovery]])
    if not visual_digest or bundle.review_digest not in _reviews():
        issues.append("Review of the complete lesson and graph is pending.")
    bundle.warnings = list(dict.fromkeys(issues))
    if not issues:
        bundle.release_status = Status.READY
        for row in rows:
            row.release_status = Status.READY
    return bundle
