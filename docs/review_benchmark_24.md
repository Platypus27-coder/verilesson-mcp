# Benchmark across 24 synthetic briefs

The original [Phase 4 benchmark](review_phase4.md) used 12 briefs. A second cohort used 12 new briefs across Hong Kong functions, movement, circuits, waves and Module 2 differentiation, plus a PEP Grade 9 quadratic functions sample. Both cohorts used the same pinned OpenRouter free model and scoring method. The extension ran on 19 December 2026 in separate concurrent shards.

## Results across all assigned briefs

Each brief has seven answer keys and ten curriculum links. Every assigned brief contributes to these denominators. In the source-hint and VeriLesson arms, each lesson pair shares the source-hint model response. A failed source-hint response therefore leaves the paired VeriLesson result unavailable.

| Outcome | AI with a single prompt | AI with source hints | VeriLesson |
|---|---:|---:|---:|
| Matching numerical answers | 128/168 | 137/168 | 154/168 |
| Matching curriculum links | 207/240 | 220/240 | 220/240 |
| Complete drafts | 21/24 | 22/24 | 22/24 |

Across the **20 briefs where all three methods produced complete drafts**, the three arms matched 121/140, 126/140 and 140/140 answer keys, respectively. VeriLesson matched 200/200 curriculum links in that subset. These outcomes apply to the fixed assessment keys and mappings. The study did not measure full explanations, learning outcomes or teacher preparation time.

## Extension results and failures

| Outcome on the 12 new briefs | AI with a single prompt | AI with source hints | VeriLesson |
|---|---:|---:|---:|
| Matching answers on measured drafts | 56/84 | 59/84 | 70/70 |
| Matching links on measured drafts | 100/120 | 100/120 | 100/100 |
| Complete drafts | 10/12 | 10/12 | 10/12 |

The two cloud arms attempted 24 requests between them. Twenty produced readable results with a reported cost of USD 0. E02 returned malformed JSON in both cloud arms. E09 timed out in the source-hint arm. E11 had a connection error in the single-prompt arm. VeriLesson exported ten draft PowerPoint files. The median draft-time difference between VeriLesson and the single-prompt arm was +2.17 seconds across the nine usable pairs in the extension. The timing covers the benchmark drafts and should be read in the context of the concurrent runs. Review and editing are measured separately in the planned teacher pilot.

## Reproduce

From the `verilesson` environment, run the offline tests before opting into the free API.

```powershell
python -m eval.benchmark --live --suite extension --id extension-repeat
python -m eval.report eval/results/extension-repeat/results.json
```

For split runs, use disjoint ranges with `--start` and `--limit` and pass the results paths together to `eval.report`. The report checks that the ranges do not overlap and that each run used the same model, prompt and manifest.

[Original brief and key files](../eval/briefs.json) · [Original results](../eval/phase4_summary.json) · [Extension briefs](../eval/extension_briefs.json) · [Extension keys](../eval/extension_gold.json) · [Extension results](../eval/extension_summary.json)
