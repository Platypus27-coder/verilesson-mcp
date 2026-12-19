"""Exercise the production verifier on separately labelled wrong keys and valid controls."""
import argparse
from contextlib import closing
import json
from fractions import Fraction

from curriculum.store import CurriculumEvidenceStore
from eval.benchmark import load_manifest, prepare
from eval.scoring import SLOTS, exact_number
from schemas.assessment import ItemSpec
from topics.lessons import lesson_items
from verifier.worker import solver

IDS = ("EXAMPLE", "PRE", "MID", "INTER", "BASIC", "ADV", "POST")


def run(suite="phase4"):
    control_passed = controls = wrong_accepted = wrong_cases = 0
    briefs, gold = load_manifest(suite)
    with closing(CurriculumEvidenceStore()) as store:
        for brief in briefs:
            topic, _, _, _ = prepare(brief, store)
            groups = lesson_items(topic)
            items = {raw["item_id"]: ItemSpec.model_validate(raw) for group in groups.values() for raw in group}
            for index, (slot, item_id, key) in enumerate(zip(SLOTS, IDS, gold[brief["id"]]["answers"], strict=True)):
                item = items[item_id]
                assert exact_number(item.proposed_answer) == Fraction(key), (brief["id"], slot)
                controls += 1
                control_passed += solver.run(item).status == "COMPUTATION_PASS"
                if index < 5:
                    wrong = item.model_copy(update={"proposed_answer": str(Fraction(key) + 1)})
                    wrong_cases += 1
                    wrong_accepted += solver.run(wrong).status == "COMPUTATION_PASS"
    return dict(control_passed=control_passed, controls=controls,
                wrong_accepted=wrong_accepted, wrong_cases=wrong_cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("phase4", "extension"), default="phase4")
    print(json.dumps(run(parser.parse_args().suite), indent=2))
