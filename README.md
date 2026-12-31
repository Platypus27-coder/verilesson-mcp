# VeriLesson MCP

Hong Kong AI Agents Challenge · Scenario 13 · HK Senior Secondary Mathematics

The default offline workflow builds a 45-minute lesson on quadratic equations through four MCP stdio servers. The sample contains three objectives, one worked example, three levels of practice, three diagnostics and an editable deck. It remains **DRAFT_WITH_WARNINGS** pending teacher review.

## Run the English teacher workspace on Windows

Open a PowerShell window where Conda is initialized and run these commands from the repository root. If the Conda environment already exists, start with the activation step. From Miniconda Prompt or Anaconda Prompt, use `set PYTHONNOUSERSITE=1` for the environment variable line.

```powershell
conda create -y -n verilesson python=3.11
conda activate verilesson
$env:PYTHONNOUSERSITE = "1"
python -m pip install -r requirements.lock
python -m streamlit run app.py
```

Keep `PYTHONNOUSERSITE=1` in the terminal when installing, running or testing the app so Python uses the locked packages from the Conda environment.

Open [VeriLesson](http://127.0.0.1:8501) in a browser on the same computer. The initial lesson is a 45-minute offline sample. Choose **Open question** to try the pre-test, or use **Graph explorer** to change the coefficients and inspect the roots. **Curriculum map** links each objective and question to its EDB source. Open **Teacher review** to see the slides and their presenter notes.

Under **New lesson**, select **Sample lesson**, choose Foundation, Mixed or Extended and set 40–60 minutes. Optionally tick the repair demonstration to see the verifier catch an incorrect answer. **Replay** needs a matching local recording. **Live AI** sends the class profile, duration, objectives and differentiation strategy to OpenRouter and saves a recording. Seven mathematics topics offer Live AI. For the six newer topics, AI proposes fresh numerical inputs for the local assessment templates. The answers and curriculum links are produced locally. Only use synthetic profiles for Live AI. See the cloud setup below.

**Recent lessons** covers the current session. Files generated in the studio are stored locally in `artifacts/studio`. The app binds to localhost. Stop it with Ctrl+C in the terminal that started it.

### Offline judge demo

After installing `requirements.lock` in Conda, run this command from the repository root in a separate terminal.

```powershell
.\competition\phase5\run_judge_demo.bat
```

The Windows launcher opens a dedicated local Studio after its health check. It finds the active `verilesson` environment, queries Conda when available and checks common installations. For a custom location set `$env:VERILESSON_PYTHON` to the full path of the environment's `python.exe`. Use `-NoBrowser` to print the URL. The default port falls back from 8501 to a free port through 8520. An explicit `-Port 8515` fails if busy.

The launcher enforces `MOCK` on the server, hides Live AI and Replay and limits all approvals to demo copies, even without the query string. In ordinary Studio, [Judge demo](http://127.0.0.1:8501/?judge=1) and the sidebar open the same guided examples. Ordinary Studio keeps its other generation modes available.

**Challenge the AI** runs a deliberately injected sign error through the real offline verifier. Choose **Run challenge** to inspect the rejected −7, the solver's 25 and the repaired key. The test remains blocked from export. Select **Start clean lesson** to begin a fresh Mathematics review.

**Visual Agent Workflow** shows progress during each guided run. Open **Workflow** after generation for the inputs, outcomes, elapsed times and individual calls grouped by stage. The six stages use four MCP servers. Teacher approval is a separate step.

The public [release receipt](docs/release_receipt.json) records the tested commit, environment, checksums, test results and known limitations. Run `python -m docs.release_receipt` in a Git clone containing the tested commit to compare the five public files with Git and the receipt. The [browser test](competition/phase5/README.md#automated-judge-check) covers all three guided runs.

1. Choose **Mathematics** or **Physics**.
2. Open the mid-test question, submit one wrong answer and then the verified answer.
3. Open the question source and continue to **Teacher review**.
4. Approve every content item, open **Slides**, and approve all 12 slides.
5. Download the `DEMO COPY` PowerPoint with the `READY` label.
6. Use **Request changes** on the final slide and confirm that the next download is locked. Re-approve the slide to unlock it again.

The Mathematics path demonstrates discriminant verification. The Physics path demonstrates net force and Newton’s second law. Each sample starts with fresh demo approvals. The examples, grading, source excerpts and export work offline without an API key. Opening an original EDB PDF requires internet access.

### Competition video links

[Watch the English demo (3:23)](https://cdn.jsdelivr.net/gh/Platypus27-coder/verilesson-mcp@914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4)

Start at **0:09** for Challenge the AI and **0:15** for the Visual Agent Workflow. See why the corrected test stays locked at **0:56**. Follow the clean lesson through quiz grading at **1:25**, curriculum evidence at **1:37**, simulated review at **1:44** and the READY demo download at **2:31**. Physics starts at **2:53** and the separate 24-brief benchmark at **3:01**.

The [GitHub video page](https://github.com/Platypus27-coder/verilesson-mcp/blob/914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4) is the logged-out landing page and the [pinned raw MP4](https://raw.githubusercontent.com/Platypus27-coder/verilesson-mcp/914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4) is the exact download fallback. The [English captions](https://github.com/Platypus27-coder/verilesson-mcp/blob/914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.en.srt) are available separately.

## Knowledge library

Open **Knowledge library** to search 60 topics and filter six subjects. **Lesson available** marks 29 topics that can create a lesson with a quiz, teaching visual, editable PowerPoint and a curriculum map. Other entries provide a short explanation and a self-check. Use **Availability → Has Live AI** to see the topics with a tested live provider and Replay. All 29 lesson topics have an offline sample.

**New lesson** groups topics by curriculum. Choose **Quadratic functions · PEP Grade 9** for the sample aligned to the Ministry of Education's 2022 curriculum standard and linked to the PEP publisher's graph activity. Choose **Differentiation and applications** for the Hong Kong Extended Part Module 2 sample. Both use original English exercises with exact answer checks and links to their respective sources.

Physics, Chemistry and Biology lessons use official EDB section references, three graded multiple-choice diagnostics and three tiered numeric exercises. See the [Phase 3D science review](docs/review_phase3d.md), the [Phase 3C review and verified coverage](docs/review_phase3c.md) and the [guide to adding a topic](docs/review_phase3b.md).

## Run offline checks and regenerate the CLI sample

```powershell
python -m pytest -q
python -m docs.review_g0
python -m docs.review_phase3a
python -m docs.review_phase3b
python -m orchestrator.workflow --mode MOCK
```

The [Phase 3A review](docs/review_phase3a.md) covers the teacher workflow, four live trials, limitations and competition criteria. The offline review creates 12 new local lessons and checks each quiz choice. The lock targets Windows. Tests, MOCK and the diagnostic require no API key. The workflow replaces the sample files under [artifacts](artifacts/). Use `--output path/to/new-folder` to keep a previous run.

The [clean Conda report](docs/review_clean_conda_topics.md) lists the offline generation and READY checks for all 29 lessons and the seven browser-tested lessons.

- [Lesson JSON](artifacts/example_lesson.json) contains current proofs, review hashes and teacher feedback.
- [Mapping CSV](artifacts/example_mapping.csv) includes source URLs, printed pages and PDF page numbers.
- [Slides](artifacts/example_slides.pptx) include editable text, a replaceable graph, teacher notes and source links. Presenter notes contain the quiz keys. Share a projection or stripped copy with students.
- [Trace](artifacts/run.json) includes tool names, elapsed times, model usage, layout checks, warnings and per-question recovery steps.

## Reproduce the Phase 4 benchmark

The [Phase 4 report](docs/review_phase4.md) compares a one-shot AI, AI with curriculum retrieval hints, and VeriLesson's local verification and assembly using fixed assessment tasks. It reports exact numerical answers, curriculum references and measured draft times.

Run `python -m eval.stress` offline. Use `python -m eval.benchmark --live --id phase4-repeat` to opt in to the configured free model. Raw results stay in the ignored `eval/results/` directory.

The [24-brief report](docs/review_benchmark_24.md) includes the separate extension cohort. Reproduce the second cohort with `python -m eval.benchmark --live --suite extension --id extension-repeat`.

The published cohorts used `nvidia/nemotron-3-ultra-550b-a55b:free`. To use that model for a historical reproduction, start from commit `5d246db` in a separate checkout. New runs use the currently pinned model and need their own results.

## Phase 5 teacher pilot and competition materials

Use the [teacher pilot kit](competition/phase5/pilot/README.md) to measure time and errors when preparing a lesson with VeriLesson and with a general AI tool. The [competition package](competition/phase5/README.md) contains the English pitch, recorded Studio demo, captions and resource disclosures. Use the [submission checklist](competition/phase5/SUBMISSION_CHECKLIST.md) for the final email and attachment handoff.

## Reproduce a repair

```powershell
python -m orchestrator.workflow --mode MOCK --inject-test-error --run-id demo-repair --output artifacts/repair_demo
```

This offline demo deliberately changes the mid-test key to `-7`. The solver computes `25`, replaces the key and feedback, then verifies the resulting question. The slide and trace identify the injection. The release gate blocks approval of this demo.

The [recovery loop](orchestrator/recovery.py) runs locally in all three modes. The YAML limit is 0–2 attempts per item. Zero disables substitution too. Each candidate is rechecked by the assessment server. Equivalent options can be removed, and unusable multiple-choice sets can become short answers. If a computation still fails, the workflow can try one unused [template](curriculum/quadratic_templates.json) matching the task type and evidence IDs. A replacement is a different question and gets its own proof and review digest. Unsupported questions, solver timeouts and unresolved errors require review. Invalid generation schemas stop the batch before repair.

In `run.json`, inspect `recovery[].steps` for keys, options, failure reasons and content hashes. A template is logged separately from the attempt counter. For generated lessons, the workflow links the pre-test, mid-check, tiered practice and exit ticket to the checked items, then audits the revised plan. The original activity descriptions are in `activity_bindings`. Review any additional examples in the remaining teacher notes separately.

When all three generated diagnostic keys occupy the same position, the workflow rotates options deterministically before verification if the keys match literally and the position checks permit it. Compare the original and new lists in `option_rotations`. The final proof, grading and slides all use the new order. Check any references to positions in free text during teacher review.

## Independent MCP calls

Start each server with `python -m mcp_servers.<name>.server` from this directory. Use an MCP client for initialization, tools/list and tools/call. All tools return JSON text. See [the workflow](orchestrator/workflow.py) and [diagnostic](docs/review_g0.py) for examples.

| Name | Tools and inputs |
|---|---|
| curriculum | `search_curriculum_nodes(query, limit)`, `validate_curriculum_references(reference_ids)`, `build_curriculum_mapping(items_json)`. Pass the combined list of objectives, examples, exercises and diagnostics. |
| planner | `generate_lesson_blueprint(teacher_brief_json, mode, run_id, record)`, `audit_pedagogical_coverage(blueprint_json, required_evidence_ids, teacher_brief_json)` |
| assessment | `generate_assessment_items(mode, run_id, teacher_brief_json, blueprint_json, record)` returns one batch. `generate_tiered_exercises` and `generate_three_stage_diagnostics` accept that batch as `batch_json`. `verify_stem_item(item_json)` returns the current digest. `grade_interactive_response(student_response=..., item_id=..., item_digest=...)` uses the verified version in the same session. A standalone `item_json` is rechecked before grading. |
| pptx | `generate_subject_visuals(a,b,c,output_path)`, `compile_editable_pptx(bundle_json,parabola_png_path,output_path)`, `audit_pptx_layout_tool(pptx_path)` |

## Release and review

In **Teacher review**, enter your name or reviewer ID. Approve the overview, each activity, the illustration, and each objective, example, exercise and diagnostic. Check sources, reasoning and feedback in the item view. Under **Slides**, inspect and approve each slide and its presenter notes. Use **Request changes** with a note to block release of a questionable item or slide.

**Download teaching PowerPoint** becomes available when every review is approved and technical checks pass. Each request checks the current lesson, source records, answer verification, review decisions and the exact generated slide parts. A content, image or slide change requires a fresh review. The exported copy preserves the approved slide content and marks it `READY`. The in-browser preview uses the PowerPoint's text, positions and image, while PowerPoint applies its own font rendering.

Decisions persist on the local machine in `logs/studio-reviews.sqlite3` under the reviewer's self-entered name or ID. Studio is a localhost workspace without separate school user accounts. The previous manual approval file and inbound model or file status cannot issue a teaching copy. CLI and MCP lesson generation produce marked draft courseware for review. If you edit the downloaded file in an external editor, review that changed copy before teaching.

## Cloud and replay

Only use synthetic or public briefs. There is no automatic personal-data filter. Verify the account, billing, model and quota before opting into LIVE_FREE. Copy `.env.example` only if `.env` does not exist. Keep the key local. Studio opens in MOCK mode by default.

Live AI starts with `nvidia/nemotron-3.5-super-vl:free`. For each generation step, Studio checks the current OpenRouter catalogue and only calls exact model IDs with confirmed zero pricing. A temporary model error or invalid lesson input can trigger the next qualified model for that topic.

| Topic | Qualified free backups, in order |
| --- | --- |
| Straight lines and sequences | GLM 5.3, Nemotron 3.5 Lightning |
| Probability | Nemotron 3 Nano Omni, Nemotron 3.5 Lightning |
| Functions, polynomials and variation | Nemotron 3.5 Lightning |
| Quadratic equations | Use Sample lesson or Replay if Super VL is unavailable |

Every attempt uses a zero price cap for input, output and request and shares the lesson limit of six attempts and one local request at a time. Unexpected model identity, unknown cost on a successful response, nonzero cost, and billing or access errors halt generation. OpenRouter availability and account quota are shared dependencies. The **AI verification** page lists the models attempted and shows reported costs alongside any attempts that lack a cost receipt. Alternate responses still go through schema checks, curriculum and computation verification, and the same teacher approval gate for READY export.

```powershell
# Optional, uses cloud quota and records responses locally
python -m orchestrator.workflow --mode LIVE_FREE --record --run-id demo01 --output artifacts/live
# Offline, requires a completed matching recording
python -m orchestrator.workflow --mode REPLAY --run-id demo01 --output artifacts/replay
```

The CLI checks the public model catalogue before LIVE generation and requests zero price caps. Use a new ID for each new lesson. REPLAY uses the prompts, schema, model and run ID of the original capture. The configuration recognises the previous Ultra model for replaying its local captures. Quadratics uses two recorded responses from one model. The typed Math topics use one. New captures carry a checksum for accidental edits. Older captures require matching receipts in `logs/quota.sqlite`. Keep `logs/replays` local. The repository ships only a smoke record. Missing records stop the workflow. Use `--brief` with a TeacherBrief JSON document for custom runs. MOCK adapts the sample timing and scaffolding without a model. LIVE uses the free-text goals to guide lesson generation or choose problem inputs within the supported topic. A recording retains its original prompt version. Replaying it applies the current verification and teaching rules.

On the machine with the 17 December pilot recording, reproduce the checked deck offline using

```powershell
python -m orchestrator.workflow --mode REPLAY --run-id phase1-01 --output artifacts/replay/phase1-01
```

See [V3.2](plan_v3_zero_budget.md) for the competition blueprint, pilot results, benchmark summary and planned teacher-pilot status.
