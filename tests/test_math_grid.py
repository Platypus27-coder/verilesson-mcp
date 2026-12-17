"""Small deterministic grids with independent integer oracles, never used as held-out data."""
from itertools import product
import json
from pathlib import Path

from schemas.assessment import ItemSpec
from verifier.answer_checks import grade_response, verify_stem_item


def _make(kind, params, question, answer):
    return ItemSpec(item_id="grid", item_type="quadratic_" + kind, item_kind="worked_example",
                    parameters=params, evidence_ids=["EDB_202611_CP_U1_LO1_5"],
                    question_text=question, proposed_answer=answer, step_by_step_solution="")


def _check_pair(item, incorrect):
    assert verify_stem_item(item).status == "COMPUTATION_PASS", item
    wrong = item.model_copy(update={"proposed_answer": incorrect})
    assert verify_stem_item(wrong).status == "COMPUTATION_FAIL", wrong


def test_nature_grid():
    labels = ["No real roots", "One repeated real root", "Two distinct real roots"]
    for a, b, c in product((-2, -1, 1, 2), range(-4, 5), range(-3, 4)):
        delta = b*b - 4*a*c
        index = 1 + (delta > 0) - (delta < 0)
        question = f"Determine the nature of roots of {a}x^2 {b:+d}x {c:+d} = 0."
        item = _make("nature_of_roots", dict(a=a, b=b, c=c), question, labels[index])
        _check_pair(item, labels[(index+1) % 3])


def test_integer_root_grid():
    for i, j in product(range(-4, 5), repeat=2):
        question = f"Solve x^2 {-i-j:+d}x {i*j:+d} = 0."
        item = _make("solve_roots", dict(a=1, b=-i-j, c=i*j), question, f"{i},{j}")
        _check_pair(item, f"{i},{j+1}")


def test_each_quiz_option():
    data = json.loads((Path(__file__).parent / "fixtures/mock_lesson_fixture.json").read_text("utf-8"))
    for raw in data["tiered_exercises"] + data["diagnostics"]:
        item = ItemSpec.model_validate(raw)
        for i, option in enumerate(item.options):
            graded = grade_response(item, chr(65+i))
            assert graded["is_correct"] is (option == item.proposed_answer)
