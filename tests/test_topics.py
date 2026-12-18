"""Regression coverage for scope boundaries and the new lesson adapters."""
from contextlib import closing

import pytest

from curriculum.gate import audit_blueprint, evaluate_bundle
from curriculum.store import CurriculumEvidenceStore
from schemas.assessment import ItemSpec
from schemas.lesson import LessonBundle, TeacherBrief
from studio.service import StudioError, generate, open_lesson, ARTIFACTS
from topics.lessons import lesson_items, lesson_plan
from topics.numeric import evaluate_task
from topics.registry import DEFAULT_ID, TOPICS, catalog, topic_for_brief
from topics.visuals import COMPARISONS, VISUALS
from verifier.answer_checks import grade_response, verify_stem_item


@pytest.mark.parametrize(("key","expected"), [
    ("lines", ["2", "-2", "5", "2", "1/2", "3", "7/2"]),
    ("sequences", ["13", "16", "32", "192", "-1", "124", "84"]),
    ("logarithms", ["4", "3", "3", "3", "5", "2", "7"]),
    ("circle-equations", ["5", "4", "25", "25", "6", "4", "2*sqrt(5)"]),
    ("trigonometry", ["1/2", "1/2", "1/2", "-1/2", "-1/2", "10", "15*sqrt(3)"]),
    ("counting", ["24", "24", "30", "60", "48", "35", "28"]),
    ("probability", ["1/5", "3/10", "7/10", "4/5", "3/50", "2/5", "3/8"]),
    ("dispersion", ["6", "7", "7", "9", "6", "2", "sqrt(5)"]),
    ("motion", ["24", "48", "6", "15/2", "42", "3", "-2"]),
    ("functions", ["11", "-4", "3", "-2", "-11", "-5", "8"]),
    ("polynomials", ["5", "4", "-6", "-2", "7", "14", "13"]),
    ("systems", ["2", "1", "3", "3", "0", "4", "7"]),
    ("variation", ["21", "20", "3", "5", "24", "120", "24"]),
    ("inequalities", ["x >= 1 and x < 4", "x > -5 and x <= -2", "x >= -3 and x <= 2",
                      "x >= -2 and x <= 5", "x >= -1 and x < 3", "x < -1 or x > 4", "x < -4 or x > 3"]),
    ("transformations", ["7", "-3", "-1", "1", "2", "-10", "-12"]),
    ("circle-geometry", ["40", "60", "70", "106", "75", "8", "24"]),
    ("loci", ["4", "2", "4", "1", "10", "25", "16"]),
])
def test_topics_use_exact_answers_and_local_source_records(key, expected):
    topic = TOPICS[key]
    brief = TeacherBrief(curriculum_id=topic.curriculum, curriculum_version=topic.version,
                         learning_unit=topic.unit, target_labels=topic.labels, duration_mins=40)
    plan = lesson_plan(topic, brief)
    groups = lesson_items(topic)
    by_id = {x["item_id"]: x for group in groups.values() for x in group}
    ids = ["EXAMPLE", "PRE", "MID", "INTER", "BASIC", "ADV", "POST"]
    assert [by_id[k]["proposed_answer"] for k in ids] == expected
    assert audit_blueprint(plan, [], brief)["passed"]
    assert topic.visual in VISUALS and topic.visual in COMPARISONS
    with closing(CurriculumEvidenceStore()) as store:
        assert store.validate_ids(list(topic.allowed_evidence))["all_valid"]
        for ref in topic.allowed_evidence:
            assert store.records[ref].source_version == topic.version
    for item in map(ItemSpec.model_validate, by_id.values()):
        assert grade_response(item, item.proposed_answer)["is_correct"]
        assert not grade_response(item, item.proposed_answer+"+1")["is_correct"]
        item.question_text += " Change the problem."
        assert verify_stem_item(item).status == "COMPUTATION_FAIL"


def test_catalog_and_legacy_lesson():
    entries = catalog()
    assert len(entries) == len({e["id"] for e in entries}) == 57
    assert len({e["subject"] for e in entries}) == 6
    assert sum(bool(e["modes"]) for e in entries) == 18
    assert open_lesson(ARTIFACTS)["topic"]["id"] == DEFAULT_ID
    for topic in ["photosynthesis", "missing", "../quadratics"]:
        with pytest.raises(StudioError):
            generate(dict(mode="MOCK", topic=topic))
    with pytest.raises(StudioError):
        generate(dict(mode="LIVE_FREE", topic="motion"))


def test_mismatched_curriculum_or_evidence_blocks_release():
    topic = TOPICS["motion"]
    brief = TeacherBrief(curriculum_id=topic.curriculum, curriculum_version=topic.version,
                         learning_unit=topic.unit, target_labels=topic.labels)
    bp = lesson_plan(topic, brief)
    with pytest.raises(ValueError):
        topic_for_brief(brief.model_copy(update={"target_labels": ["1.5"]}))
    data = lesson_items(topic)
    item = data["diagnostics"][0]
    item["evidence_ids"] = [TOPICS["quadratics"].evidence("1.5")]
    bundle = LessonBundle(brief=brief, blueprint=bp, **data)
    warnings = evaluate_bundle(bundle, "visual").warnings
    assert any("outside the selected topic" in w for w in warnings)
    assert any("assessment skill or curriculum reference" in w for w in warnings)


@pytest.mark.parametrize("parameters", [
    dict(skill="speed", n1=10, n2=0),
    dict(skill="prob_union", n1=8, n2=9, n3=1),
    dict(skill="permutation", n1=4, n2=6),
    dict(skill="arithmetic_term", n1=3, n2=1, n3=50),
    dict(skill="sine", n1="90"),
    dict(skill="axis", n1=0, n2=2, n3=1),
    dict(skill="compound_interval", n1=3, n2=2, n3=1),
    dict(skill="quadratic_inside", n1=3, n2=3),
    dict(skill="chord_length", n1=4, n2=4),
])
def test_illegal_inputs(parameters):
    with pytest.raises((ValueError, ArithmeticError)):
        evaluate_task(parameters)
