"""Independent expected results, model boundaries and curriculum sources for Phase 3D."""
from contextlib import closing

import pytest

from curriculum.gate import audit_blueprint, evaluate_bundle
from curriculum.store import CurriculumEvidenceStore
from schemas.assessment import ItemSpec
from schemas.lesson import LessonBundle, TeacherBrief
from topics.lessons import lesson_items, lesson_plan
from topics.numeric import evaluate_task
from topics.registry import TOPICS, catalog
from topics.visuals import COMPARISONS, VISUALS
from verifier.answer_checks import grade_response, verify_stem_item

ORDER = ("EXAMPLE", "PRE", "MID", "INTER", "BASIC", "ADV", "POST")
CASEBOOK = {
    "forces": ["8", "-3", "12", "15", "0", "3", "-2"],
    "waves": ["6", "12", "1/8", "1/5", "12", "3", "7/2"],
    "circuits": ["3", "3", "10", "15", "3/4", "3", "18/5"],
    "periodic": ["12", "18", "18", "10", "14", "71/2", "54/5"],
    "moles": ["2", "1/2", "54", "88", "1/4", "3/2", "7/2"],
    "concentration": ["1/5", "1/5", "40", "90", "2/5", "1/2", "1/4"],
    "inheritance": ["1/2", "1", "3/4", "1", "1/2", "1/2", "1/4"],
    "photosynthesis": ["3", "2", "3", "0", "5/2", "5/2", "1"],
    "ecosystems": ["80", "90", "10", "15", "80", "30", "20"],
}
SOURCES = {
    "motion": ("Physics", "Phy_C_and_A_Guide_updated_e_20151126.pdf", [35]),
    "forces": ("Physics", "Phy_C_and_A_Guide_updated_e_20151126.pdf", [36]),
    "waves": ("Physics", "Phy_C_and_A_Guide_updated_e_20151126.pdf", [44]),
    "circuits": ("Physics", "Phy_C_and_A_Guide_updated_e_20151126.pdf", [51, 52]),
    "periodic": ("Chemistry", "Chem_C_and_A_Guide_updated_Eng_22082018.pdf", [29]),
    "moles": ("Chemistry", "Chem_C_and_A_Guide_updated_Eng_22082018.pdf", [36]),
    "concentration": ("Chemistry", "Chem_C_and_A_Guide_updated_Eng_22082018.pdf", [41]),
    "inheritance": ("Biology", "Bio_C_and_A_Guide_updated_e_20151126.pdf", [35]),
    "photosynthesis": ("Biology", "Bio_C_and_A_Guide_updated_e_20151126.pdf", [30]),
    "ecosystems": ("Biology", "Bio_C_and_A_Guide_updated_e_20151126.pdf", [44]),
}


def brief_for(topic, level="Mixed", duration=45):
    return TeacherBrief(curriculum_id=topic.curriculum, curriculum_version=topic.version,
                        learning_unit=topic.unit, target_labels=topic.labels,
                        class_level=level, duration_mins=duration)


@pytest.mark.parametrize("key", CASEBOOK)
def test_science_formulas_and_diagnostic_distractors(key):
    topic = TOPICS[key]
    groups = lesson_items(topic)
    items = {i["item_id"]: ItemSpec.model_validate(i) for group in groups.values() for i in group}
    assert [items[i].proposed_answer for i in ORDER] == CASEBOOK[key]
    for item in items.values():
        assert verify_stem_item(item).status == "COMPUTATION_PASS"
        assert grade_response(item, item.proposed_answer)["is_correct"] is True
        if item.item_kind == "diagnostic":
            marks = [grade_response(item, chr(65+i)) for i in range(3)]
            assert all(res["graded"] for res in marks)
            assert sum(res["is_correct"] for res in marks) == 1
        item.question_text += " different task"
        assert verify_stem_item(item).status == "COMPUTATION_FAIL"


@pytest.mark.parametrize("key", SOURCES)
def test_science_scope_and_document_pages(key):
    topic = TOPICS[key]
    subject, suffix, pages = SOURCES[key]
    assert topic.subject == subject
    assert topic.modes == ["MOCK"]
    assert topic.visual in VISUALS.keys() & COMPARISONS.keys()
    with closing(CurriculumEvidenceStore()) as store:
        records = [store.records[ref] for ref in topic.allowed_evidence]
        assert all(r.source_verified and r.source_url.endswith(suffix) for r in records)
        assert sorted({r.pdf_page for r in records}) == pages
    for level, minutes in [("Foundation", 40), ("Mixed", 50), ("Extended", 60)]:
        brief = brief_for(topic, level, minutes)
        assert audit_blueprint(lesson_plan(topic, brief), [], brief)["passed"]


@pytest.mark.parametrize("skill,values", [
    ("acceleration_from_forces", [3, 7, 0]), ("wave_period", [0]), ("parallel_resistance", [6, 0]),
    ("neutrons", [10, 12]), ("isotope_mean_mass", [10, 11, 125]), ("ion_electrons", [1, 3]),
    ("molar_concentration", [5, 0]), ("diluted_concentration", [1, 50, 30]),
    ("pea_heterozygous", [3, 1]), ("oxygen_rate_ratio", [0, 3]), ("transfer_efficiency", [2, 4]),
])
def test_science_rejects_out_of_domain_values(skill, values):
    with pytest.raises(ValueError, match="domain"):
        evaluate_task({"skill": skill, **{f"n{i}": v for i,v in enumerate(values, 1)}})


def test_science_rejects_cross_subject_reference():
    topic = TOPICS["photosynthesis"]
    brief = brief_for(topic)
    payload = lesson_items(topic)
    payload["diagnostics"][0]["evidence_ids"] = [next(iter(TOPICS["moles"].allowed_evidence))]
    bundle = LessonBundle(brief=brief, blueprint=lesson_plan(topic, brief), **payload)
    checked = evaluate_bundle(bundle, "test-chart")
    assert checked.release_status == "DRAFT_WITH_WARNINGS"
    assert any("outside the selected topic" in line for line in checked.warnings)


def test_library_promotes_topics_without_duplicates():
    entries = catalog()
    assert len(entries) == len({entry["id"] for entry in entries}) == 58
    assert {entry["id"] for entry in entries if entry["subject"] in {"Physics","Chemistry","Biology"}
            and entry["modes"]} == set(SOURCES)
