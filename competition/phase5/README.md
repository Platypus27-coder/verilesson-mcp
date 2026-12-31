# Phase 5 competition package

| Material | Use |
|---|---|
| [Teacher pilot](pilot/README.md) | Run a paired comparison against a general AI workflow. Use the two task cards, CSV templates and analysis script. |
| [VeriLesson pitch](VeriLesson-Pitch.pptx) | Editable English proposal with 14 slides, presenter notes and evidence references. |
| [English demo video](VeriLesson-Competition-Demo.mp4) | 3:23 offline walkthrough of Challenge the AI, Visual Agent Workflow, quiz grading, source evidence and simulated approvals for a separate READY demo copy. |
| [English script](demo-script.md) and [captions](VeriLesson-Competition-Demo.en.srt) | Narration, timecodes and replay details. |
| [Resource disclosures](resources.md) | Sources, AI-assisted artwork, live dependencies and boundaries of the available evidence. |
| [24-brief benchmark report](../../docs/review_benchmark_24.md) | Results from the original benchmark and the extension, including failed cloud runs. |
| [Release receipt](../../docs/release_receipt.json) | Tested commit, environment, artifact checksums, launcher result and limitations. |

## Two-minute judge path

1. From the repository root, run `.\competition\phase5\run_judge_demo.bat`. Use the printed localhost URL. The launcher enforces offline MOCK lessons and demo copies across this instance.
2. Select **Mathematics** or **Physics** from **Judge demo**.
3. Grade the mid-test question once incorrectly and once correctly, then open its source excerpt.
4. Approve every content item and every slide in **Teacher review**.
5. Download the editable `DEMO COPY` PowerPoint after the `READY` gate opens.
6. Request a change on the final slide. The next download must lock until that slide is approved again.

This path uses MOCK data, local curriculum excerpts and a separate demo review record. It does not need an API key or a teacher account. The Mathematics sample covers discriminant reasoning. The Physics sample covers net force and Newton’s second law.

For a quick verification challenge, select **Run challenge**. Inspect the injected −7 and the recomputed 25 in **Challenge the AI**. The injected draft stays blocked. **Start clean lesson** opens a separate run for approval. **Visual Agent Workflow** displays live MCP activity and lets you expand the completed stages to see the actual calls and timings.

## Automated judge check

With the locked Conda environment active, a local Edge installation and the optional Playwright test dependency, run the following from the repository root. Keep the test packages outside the app environment.

```powershell
python -m pip install --target eval/results/judge-browser-tools playwright==1.56.0
$env:PYTHONPATH = (Resolve-Path eval/results/judge-browser-tools).Path
python -m docs.check_judge_browser
```

The test starts its own launcher on loopback, blocks external browser requests, checks the challenge at a 390 × 844 viewport and exercises both clean lessons through download, change request and re-approval. It opens the downloaded files with python-pptx. To keep local screenshots, set `$env:VERILESSON_QA_SCREENSHOTS = "1"` before running. Generated material under `eval/results` and `artifacts/studio` stays local.

## Stable video links

- [jsDelivr streaming MP4](https://cdn.jsdelivr.net/gh/Platypus27-coder/verilesson-mcp@914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4) pinned to the validated commit. The endpoint returns `video/mp4`.
- [GitHub landing page](https://github.com/Platypus27-coder/verilesson-mcp/blob/914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4) for logged-out access and the raw-download control.
- [Pinned raw MP4](https://raw.githubusercontent.com/Platypus27-coder/verilesson-mcp/914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4) for submission systems that accept a direct file.
- [English captions](https://github.com/Platypus27-coder/verilesson-mcp/blob/914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.en.srt).

GitHub may download a large MP4 instead of playing it inline. The jsDelivr URL is the recommended submission link. Keep the GitHub page and pinned raw file as reproducible fallbacks.

## Before submission

- Follow the [submission checklist](SUBMISSION_CHECKLIST.md) and keep its unchecked items for the final manual handoff.
- Use the private proposal copy for submission. It contains the registered team, roles and participant reference. Keep the private copy out of the public repository.
- Use one stable video link in the submission and test it while logged out on both desktop and mobile. The recorded approvals are synthetic and the pilot remains pending.
- Check the submission instructions and any registration email. The [organiser’s public notice](https://www.cyberport.hk/file/news/hong-kong-ai-agent-challenge-agents-in-actions/) lists an English or Chinese PowerPoint proposal and a demo video with a shareable link.
- Keep teacher records private. If a pilot takes place before submission, add only approved, anonymised aggregate results and the number of teachers in each analysis.

## Rebuild the pitch

With Node.js and the OpenAI presentations runtime installed, set `VL_PITCH_NODE_MODULES` to its Node packages directory, `VL_PITCH_SKILL` to the presentations skill folder and `VL_PITCH_PYTHON` to the Python executable used by the skill’s validators. Run `node competition/phase5/build_pitch.mjs` from the repository root. The build renders all slides and validates package integrity, layout and re-import before publishing the PowerPoint. The validation receipt and renders are local in `eval/results/phase5-build`.

For the private proposal, also set `VL_PITCH_TEAM_FILE` to an ignored JSON file with `team`, `lead`, `member`, `reference` and `track`. The build saves the submission copy under `eval/results/impact-submission`.

The demo and pilot analyser run in the repository’s `verilesson` Conda environment. Only the live pilot and an optional Live AI recording require an OpenRouter key.
