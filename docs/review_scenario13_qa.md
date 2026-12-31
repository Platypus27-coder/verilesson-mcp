# Scenario 13 pre-submission verification

## English competition recording · 31 December 2026

[Watch the 3:23 demo](https://cdn.jsdelivr.net/gh/Platypus27-coder/verilesson-mcp@914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4) · [Script and timestamps](../competition/phase5/demo-script.md) · [Release receipt](release_receipt.json)

- Captured the offline Judge Demo from a clean checkout of `69f272f`. The challenge rejected −7, recomputed 25 and stayed blocked. The workflow trace showed 18 MCP calls and zero model calls. A separate clean run used simulated approvals. Slide 11 of 12 still left the download locked. We opened the downloaded 12-slide DEMO COPY in PowerPoint and verified that requesting a change locked the next download.
- Checked full decoding of the 203.1 s fast-start MP4 (7,040,602 bytes, 1600×900, 24 fps, H.264/AAC) and timing of all 38 English captions. The edit shortens repetitive steps. The 24-brief comparison is a separate experiment.
- Media commit `914cfde`. The pinned CDN returned HTTP 200 and `video/mp4`. The CDN and GitHub raw downloads matched the local MP4 byte for byte. GitHub raw captions also matched. Fresh signed-out Edge contexts played at 0, 19, 33, 103, 157, 191 and 200 seconds at both 1440×900 and 390×844. A physical phone still needs checking.
- Both 14-slide decks passed package, layout and re-import checks. PowerPoint opened each read-only at 16:9 and reported the pinned video URL on slide 14. Text and notes on slides 1–13 matched the previous decks.

## Phase 6A and 6B · 31 December 2026

The [tested source](https://github.com/Platypus27-coder/verilesson-mcp/commit/3ddf1ead2d517b49bd618625f1ae625c30767a74) ran in the existing `verilesson` Conda environment on Windows. The [browser test](check_judge_browser.py) started the batch launcher from a fresh Git clone without `.env`, previous reviews or private materials. It used headless Edge and blocked non-local browser requests. No external browser requests were observed during the test.

| Guided run | MCP calls | Content + slide approvals | Result |
|---|---:|---|---|
| Challenge the AI | 18 | Blocked | Injected −7 rejected, solver returned 25, revised key verified. The injected draft remained ineligible for approval and export. |
| Mathematics | 17 | 17 + 12 | Verified mid-test key 25. All 12 downloaded slides carried `DEMO COPY / READY`. |
| Physics | 15 | 18 + 12 | Verified mid-test key 12. All 12 downloaded slides carried `DEMO COPY / READY`. |

All three traces reported MOCK, zero AI calls and zero API cost. The test observed live MCP progress in each run and checked the challenge layout at a 390 × 844 browser viewport. In both clean runs it submitted an incorrect answer then the correct answer, opened the source excerpt and approved one item at a time. The download stayed unavailable until the last slide. Requesting a change removed the download and re-approval restored it. The test read the downloaded files with python-pptx. These checks do not measure real teacher usage or native PowerPoint rendering.

- `python -m pytest -q` passed 239 tests with zero skips. `python -m docs.review_g0` invoked all 13 tools across four MCP servers. `python -m docs.review_phase3b` passed all 29 offline lesson topics through the Studio backend.
- `python -m eval.stress` and `python -m eval.stress --suite extension` each accepted 84/84 controls and 0/60 deliberately incorrect keys. This measures the fixed cases only.
- With port 8501 occupied, the launcher selected 8502 and passed the health check. Explicitly requesting an occupied port returned an error. Ordinary Studio retained its teacher identity field and three lesson modes. No Live AI request was submitted.
- The [receipt](release_receipt.json) uses Git bytes for public files. The previous receipt used the Windows checkout's CRLF caption bytes. Both the launcher scripts and English captions now use LF on checkout.

## Earlier baseline · 28 December 2026

The repository was revalidated from commit `c8b2b50deff058df647cfa25de1f03b959e8b3d2` in the `verilesson` Conda environment with Python 3.11.18. The clean snapshot kept the public repository files only. The earlier independent Windows run from `f3390ca` remains useful as a separate installation record.

## Automated test and topic matrix summary

| Check | Command | Result |
|---|---|---|
| Full test suite | `python -m pytest -q` | **227/227 passed** (71.43 s on the c8b2b50 revalidation) |
| Independent MCP stdio contract | `python -m pytest -v tests/test_mcp_contract.py` | **Passed** (4 servers, `tools/list` + `tools/call`) |
| G0 tool & solver diagnostic | `python -m docs.review_g0` | **Passed** (13/13 MCP tools: planner 2/2, assessment 5/5, curriculum 3/3, pptx 3/3) |
| Offline adversarial stress check | `python -m eval.stress` | **84/84** control keys accepted, **0/60** wrong keys accepted |
| Full offline topic matrix | `python -m docs.review_phase3b` | **29/29 topics passed** end-to-end across 4 MCP servers (0 cloud calls) |

## Six Scenario 13 requirements verified offline

All checks used synthetic class profiles and an isolated local review SQLite database (`Member-2-QA` / `Demo reviewer`).

| Scenario 13 requirement | Verification scope | Outcome |
|---|---|---|
| 1. Courseware structure, interactive quiz & subject tool | Generated `Mixed 45 min`, `Foundation 40 min`, and `Extended 60 min` quadratic lessons; verified activity durations sum to target duration (`45`, `40`, `60`), interactive grading, and parabola visuals for `Δ = 25 > 0`, `Δ = 0`, and `Δ = -16 < 0`. | **Pass** |
| 2. Curriculum clause tagging & mapping table | Verified 10 mapping rows (3 objectives + 7 assessment items) per lesson with `PROVENANCE_VALID`; confirmed `DIAG-MID-01` links to Hong Kong EDB Learning Objective `1.5` (`EDB_202611_CP_U1_LO1_5`), PDF page `6`, official EDB URL. | **Pass** |
| 3. Three-tier exercises | Verified cognitive progression across `Basic` (factorisation), `Intermediate` (nature of roots using Δ and EDB LO 1.5 Note), and `Advanced` (parameterised repeated root in `Foundation` vs. two-distinct-roots inequality with LO 8.3 in `Mixed`/`Extended`). | **Pass** |
| 4. Pre / Mid / Post diagnostics | Graded every multiple-choice option (both by letter and by mathematical value) across all three stages in all three class profiles; confirmed exactly 1 correct answer per item and non-empty correct/incorrect feedback. | **Pass** |
| 5. Editable PowerPoint text & image placeholder | Approved a clean 45-minute lesson (`17/17` content items + `12/12` slides) to export a `READY` deck (12 slides, 153 editable text boxes, 1 picture placeholder, 0 layout issues, all 7 answer keys in presenter notes). Reopened the file, edited Slide 1 text, replaced the Slide 4 picture placeholder image with a fresh parabola PNG (`2x² - 3x - 2`, `Δ = 25`), saved, reopened, and re-passed `audit_pptx_layout` with 0 issues. | **Pass** |
| 6. Four independently invocable MCP servers | Connected an external MCP stdio client directly to `curriculum`, `planner`, `assessment`, and `pptx` servers; verified 13 discovered tools and live tool calls (including catching injected `-7` vs. computed `25` on `verify_stem_item`). | **Pass** |

## Three competition demo flows verified

1. **Injected-error repair (`Mixed 45 min`, error injection enabled):** `DIAG-MID-01` (`2x² − 3x − 2 = 0`) logged the injected key `-7`, repaired it to `25` (`COMPUTATION_PASS`), graded `-7` incorrect and `25` correct, preserved both values in the trace, and **blocked both approval and classroom PowerPoint download** (`Injected test case. Demo only.`).
2. **Clean release gate (`Mixed 45 min`, injection off):** Download remained **locked at 11/12 slides** (with 17/17 content items approved), unlocked at **12/12 slides** with `READY` on all 12 slides, **re-locked immediately** after `Request changes` on Slide 12, and unlocked again after re-approval.
3. **Offline Judge demo (`/?judge=1` backend, 0 API calls):** Verified both **Mathematics** (`quadratics`, 17 content items + 12 slides) and **Physics** (`forces`, 18 content items + 12 slides) — wrong/right mid-test grading, offline curriculum metadata, `DEMO COPY` + `READY` labels on all 12 slides, 0 layout issues, and re-locking after `Request changes`.

## Pitch deck and documentation sync

- Updated [`VeriLesson-Pitch.pptx`](../competition/phase5/VeriLesson-Pitch.pptx) and [`build_pitch.mjs`](../competition/phase5/build_pitch.mjs) so Slide 4 reflects **29 prepared lessons** (60-topic library across HK EDB and PEP), Slide 9 reports the full **24-brief benchmark** (`154/168` answer keys, `220/240` curriculum links, `22/24` complete drafts; `154/154` on completed drafts), and Slide 10 states both cohort timing medians (`+8.67 s` initial 12 briefs; `+2.17 s` extension).
- Added the 12-brief video vs. 24-brief benchmark reconciliation note to Slide 9 speaker notes and [`demo-script.md`](../competition/phase5/demo-script.md).
- Confirmed all 14 slides pass geometry/bounds checks (0 overflow issues) and verified the previous English demo video (`VeriLesson-Competition-Demo.mp4`, 3:34) visually across all key timestamps.

## Benchmark improvement record

- The 22 completed VeriLesson drafts matched **154/154** numerical answer keys and **220/220** curriculum links. In the subset of 20 briefs completed by all three methods, VeriLesson matched **140/140** keys and **200/200** links. Across all 24 assigned briefs the results are **154/168** and **220/240**, including two unavailable paired drafts. See the [benchmark report](review_benchmark_24.md).
- The two unavailable VeriLesson drafts came from failed source-hint calls in the shared benchmark pair. They were not silently replaced with replay or mock output.
- No new cloud call was made during this revalidation. A recovery run must use a separate run ID and preserve the frozen 24-brief manifest, model, prompt, denominator and cost receipt before it can change the published benchmark.

## Remaining pre-submission actions (private, outside repository)

- The private proposal copy and local submission ZIP were rebuilt with the registered team details. They remain ignored by Git.
- The GitHub video landing page was opened while logged out and exposed the expected Sign in/Sign up controls. The pinned raw MP4 returned HTTP 200 and matched the previous 3:34 recording.
- A jsDelivr URL pinned to the validated commit returned HTTP 200 with `video/mp4`, providing a stable streaming link without exposing private files. It opened in a logged-out desktop browser and a 390×844 mobile-sized viewport. A physical mobile-device check remains a manual final step.
- Send the private proposal manually and save the organiser’s receipt. Do not claim teacher-pilot timing until the pilot is actually run.
