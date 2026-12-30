# Phase 5 competition package

| Material | Use |
|---|---|
| [Teacher pilot](pilot/README.md) | Run a paired comparison against a general AI workflow. Use the two task cards, CSV templates and analysis script. |
| [VeriLesson pitch](VeriLesson-Pitch.pptx) | Editable English proposal with 14 slides, presenter notes and evidence references. |
| [English demo video](VeriLesson-Competition-Demo.mp4) | Studio walkthrough of lesson generation, error repair, individual teacher-review decisions and the READY PowerPoint download. |
| [English script](demo-script.md) and [captions](VeriLesson-Competition-Demo.en.srt) | Narration, timecodes and replay details. |
| [Resource disclosures](resources.md) | Sources, AI-assisted artwork, live dependencies and boundaries of the available evidence. |
| [24-brief benchmark report](../../docs/review_benchmark_24.md) | Results from the original benchmark and the extension, including failed cloud runs. |

## Before submission

- Use the private proposal copy for submission. It contains the registered team, roles and participant reference. Keep the private copy out of the public repository.
- Use the video in the submission and check that the intended audience can open the shared copy. The recorded approvals are synthetic and the pilot remains pending.
- Check the submission instructions and any registration email. The [organiser’s public notice](https://www.cyberport.hk/file/news/hong-kong-ai-agent-challenge-agents-in-actions/) lists an English or Chinese PowerPoint proposal and a demo video with a shareable link.
- Keep teacher records private. If a pilot takes place before submission, add only approved, anonymised aggregate results and the number of teachers in each analysis.

## Rebuild the pitch

With Node.js and the OpenAI presentations runtime installed, set `VL_PITCH_NODE_MODULES` to its Node packages directory, `VL_PITCH_SKILL` to the presentations skill folder and `VL_PITCH_PYTHON` to the Python executable used by the skill’s validators. Run `node competition/phase5/build_pitch.mjs` from the repository root. The build renders all slides and validates package integrity, layout and re-import before publishing the PowerPoint. The validation receipt and renders are local in `eval/results/phase5-build`.

For the private proposal, also set `VL_PITCH_TEAM_FILE` to an ignored JSON file with `team`, `lead`, `member`, `reference` and `track`. The build saves the submission copy under `eval/results/impact-submission`.

The demo and pilot analyser run in the repository’s `verilesson` Conda environment. Only the live pilot and an optional Live AI recording require an OpenRouter key.
