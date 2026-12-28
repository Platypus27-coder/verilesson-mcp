# English demo script and recording notes

**Runtime** 3:34. [Watch the demo](VeriLesson-Competition-Demo.mp4) or open the [English captions](VeriLesson-Competition-Demo.en.srt).

Both runs were captured in the local English Studio with synthetic class information. The offline injected-error run remains blocked after repair. A separate, clean offline run uses a synthetic reviewer in an isolated review database to demonstrate the gate. The approval sequences were edited for length. The English narration uses Microsoft Zira Desktop.

| Time | On screen | English narration |
|---|---|---|
| 0:00–0:08 | Cover with team project title and Scenario 13. | VeriLesson helps Hong Kong teachers prepare lessons they can verify before class. |
| 0:08–0:19 | Open the English Studio and show the 45-minute secondary mathematics sample. | This is the teacher’s workspace. The sample combines a timed lesson, curriculum links, practice questions and editable teaching slides. |
| 0:19–0:36 | Create an offline quadratics lesson with deliberate error injection enabled. | I choose quadratic equations for a mixed-ability class and a forty-five-minute lesson. I turn on the offline error injection to show how VeriLesson verifies an answer and controls release. |
| 0:36–0:53 | Show the midpoint diagnostic repair history and both values. | The midpoint question asks for the discriminant of two x squared minus three x minus two equals zero. The inserted key is minus seven. The solver computes twenty-five, repairs the key and verifies it again. |
| 0:53–1:03 | Open the midpoint item's EDB objective and source link. | The curriculum map links the question to Hong Kong’s Education Bureau objective one point five. The link opens the official guide. |
| 1:03–1:13 | Select the verified answer in the quiz and show feedback. | In the quiz, I choose twenty-five. VeriLesson marks the answer correct and shows how the discriminant was calculated. |
| 1:13–1:25 | Show the classroom release warning and the locked teaching export. | The repaired answer does not clear the injected-error warning. Teacher review flags the sample, and Studio keeps the classroom PowerPoint locked. |
| 1:25–1:38 | Create a separate clean sample with error injection off. | For the release demonstration, I create a separate offline lesson with injection switched off. This clean version still needs review before I can download a teaching copy. |
| 1:38–1:53 | Enter the synthetic reviewer name and inspect an assessment item. | In Teacher review I enter a demonstration reviewer name. I inspect the wording, answer, reasoning, feedback and source for each assessment, as well as the lesson activities and illustration. |
| 1:53–2:05 | Show individual approvals across the 17 content items. | Studio records individual decisions across seventeen content items. These are synthetic approvals for the demonstration. Classroom export is still locked. |
| 2:05–2:22 | Inspect the first two slides and their notes, then approve each slide. | Next I open Slides to inspect the layout and presenter notes. I review the opening slide and learning objectives separately. Every slide has its own review decision. |
| 2:22–2:39 | Review the worked example and subsequent slides. Show progress at 11 of 12. | For the worked example, I compare the question with the reasoning shown on the slide. I continue through the deck and its notes. At eleven of twelve slide approvals, classroom export is still locked. |
| 2:39–2:54 | Approve the final slide and download the teaching PowerPoint. | I approve the final slide and open Export materials. I click Download teaching PowerPoint. Studio rechecks the current version and approvals before issuing the file. |
| 2:54–3:08 | Inspect the actual downloaded file and show its READY status. | This is the downloaded editable PowerPoint. It contains twelve slides, the presenter notes and a Ready label. These synthetic approvals demonstrate the release workflow. |
| 3:08–3:19 | Request changes to the final slide and show the export lock again. | When I request a change to the final slide, Studio locks the next classroom download. Any changed version needs a fresh review. |
| 3:19–3:34 | Close with benchmark results and the next teacher pilot milestone. | On twelve fixed briefs, VeriLesson matched eighty-four of eighty-four answer keys and one hundred and twenty of one hundred and twenty curriculum links. The next step is to measure preparation time and errors with teachers. |

## Rehearse the workflow

1. Activate the `verilesson` Conda environment. Run `python -m streamlit run app.py` from the repository root and open the [local Studio](http://127.0.0.1:8501).
2. Generate the sample with **Insert a wrong answer to demonstrate automatic repair** selected. Inspect the midpoint repair, answer the quiz and confirm the classroom export lock.
3. Create a clean sample with injection switched off. In **Teacher review**, inspect the lesson content and the slides. Use actual teacher approval for classroom materials. Use a separate test database and a labelled synthetic reviewer for rehearsal.
4. When every decision is approved, use **Download teaching PowerPoint**. Inspect the downloaded file and its presenter notes. Confirm that **Request changes** locks the next classroom export.

## Scope of the evidence

The video demonstrates the offline release workflow with synthetic approvals. The video shows our first 12 briefs ([Phase 4](../../docs/review_phase4.md), 84/84 answer keys and 120/120 curriculum links). Across all 24 briefs ([extended benchmark](../../docs/review_benchmark_24.md)), VeriLesson matched 154 of 168 answer keys and 220 of 240 curriculum links, with 22 complete drafts. Teacher preparation time remains to be measured in the planned pilot. The capture's teaching file and review database are stored locally.
