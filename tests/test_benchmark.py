"""Benchmark scorer and holdout smoke checks. These tests make no API calls."""
from contextlib import closing

import pytest

from curriculum.store import CurriculumEvidenceStore
from eval.benchmark import load_manifest, prepare, verified_draft
from eval.report import public_report
from eval.scoring import exact_number, score, summarize


@pytest.mark.parametrize("suite", ["phase4", "extension"])
def test_gold_and_runtime_agree_for_all_held_out_cases(suite):
    briefs, gold = load_manifest(suite)
    assert len(briefs) == len({brief["id"] for brief in briefs}) == len(gold) == 12
    assert len({brief["topic"] for brief in briefs}) == 6
    with closing(CurriculumEvidenceStore()) as store:
        for case in briefs:
            topic, brief, payload, refs = prepare(case, store)
            assert set(payload) == {"topic", "level", "duration_minutes", "objectives", "phases", "stems", "evidence"}
            assert len(set(payload["stems"].values())) == 7
            assert len(refs) == 3
            result, _ = verified_draft(topic, brief)
            measured = score(result, gold[case["id"]], case["duration"], set(payload["evidence"]))
            assert measured["correct"] == 7 and measured["matching"] == 10, (case["id"], measured)
            assert measured["complete"]


def test_scoring_separates_numeric_and_curriculum_correctness():
    briefs, gold = load_manifest()
    case = briefs[0]
    with closing(CurriculumEvidenceStore()) as store:
        topic, brief, payload, _ = prepare(case, store)
        draft, _ = verified_draft(topic, brief)
    refs = set(payload["evidence"])
    other_ref = next(ref for ref in sorted(refs) if ref != draft["items"]["pre"]["evidence_id"])
    draft["items"]["pre"].update(answer="0.500", evidence_id=other_ref)
    draft["items"]["mid"]["answer"] = "13.0000000000000001"
    got = score(draft, gold[case["id"]], case["duration"], refs)
    assert got["correct"] == 6 and got["matching"] == 9 and got["resolvable"] == 10
    assert got["complete"]
    draft["items"].pop("post")
    incomplete = score(draft, gold[case["id"]], case["duration"], refs)
    assert incomplete["correct"] == 5 and not incomplete["complete"]


def test_missing_trial_counts_all_expected_items():
    briefs, gold = load_manifest()
    case = briefs[0]
    measured = score(None, gold[case["id"]], case["duration"], set())
    data = summarize([dict(arm="A", error="Timeout", draft_seconds=45, score=measured)])
    assert data["A"]["attempts"] == 1 and data["A"]["completed"] == 0
    assert data["A"]["questions"] == 7 and data["A"]["links"] == 10
    assert data["A"]["api_errors"] == 1 and data["A"]["p50_seconds"] is None
    assert data["C"]["attempts"] == 0


def test_fraction_grammar_only():
    assert exact_number("−1 / 2") == exact_number(-0.5)
    for response in ("1/0", True, "1 # comment", "1e2", "sqrt(4)", "x=2", "0.2.3"):
        assert exact_number(response) is None


def test_public_report_excludes_provider_receipts_and_raw_prompts():
    header = dict(model="pinned:free", started_utc="2026-12-20", planned_briefs=1, temperature=0,
                  max_tokens=3072, briefs_sha256="a", gold_sha256="b", quota_stop=False,
                  system_prompt="exact prompt kept locally")
    shared = dict(case="H01", error=None, score=dict(correct=7, matching=10, resolvable=10,
                                                       timed=True, complete=True))
    api = dict(elapsed_ms=300, estimated_cost_usd=0, total_tokens=200, request_id="private-run-id")
    rows = [dict(shared, arm="A", draft_seconds=.31, metrics=api),
            dict(shared, arm="B", draft_seconds=.33, metrics=api),
            dict(shared, arm="C", draft_seconds=.39, local_seconds=.06, slide_export_seconds=.9)]
    report = public_report(dict(header, trials=rows, metrics=summarize(rows)))
    assert report["complete_api_triples"] == 1
    assert report["common_complete_drafts"] == 1
    assert report["on_common_complete_drafts"]["A"]["questions"] == 7
    assert report["reported_tokens"] == 400
    assert report["paired_c_minus_a_p50_seconds"] == .08
    assert report["slides_generated"] == 1
    assert "system_prompt" not in report and "private-run-id" not in str(report)
