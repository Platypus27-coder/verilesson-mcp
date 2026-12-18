# English demo script

**Target runtime** 3 minutes 30 seconds. Record the English Studio with browser zoom at 100%. Keep the mouse near the item being discussed. Read only the narration. Use the marked offline sample throughout the repair sequence.

## Before recording

- Activate the `verilesson` Conda environment and run `python -m streamlit run app.py` from the repository root. Open [the local Studio](http://127.0.0.1:8501).
- Confirm that the quadratic sample opens. Preload this [pitch deck](VeriLesson-Pitch.pptx) and the [sample export](../../artifacts/repair_demo/example_slides.pptx). Keep the [trace](../../artifacts/repair_demo/run.json) nearby.
- Close notifications, private tabs and terminals that contain credentials. Record with a synthetic class profile. Hide any browser autofill suggestions.
- Start with a fresh application session. Practice the full sequence once to check export permissions, cursor visibility and microphone level.

| Time | On screen | Narration |
|---|---|---|
| 0:00–0:24 | Show the pitch cover. Cut to the Studio’s lesson plan. | “A teacher can get a lesson draft from an AI in seconds. The hard part is deciding whether to trust the answers and use it in class. VeriLesson brings curriculum evidence, answer checks and editable teaching materials into one review workflow.” |
| 0:24–0:53 | Open **New lesson**. Choose **Sample lesson**, quadratic equations, **Mixed ability**, and 45 minutes. Tick **Insert a wrong answer to demonstrate automatic repair**. Select **Create sample lesson**. | “I’m preparing a mixed-ability secondary maths lesson on quadratic equations. I’ll use the offline sample and deliberately inject a wrong answer. The sample builds a timed lesson, three practice levels and checks at the start, middle and end.” |
| 0:53–1:23 | Open **AI verification** and expand the repair history for the midpoint question about the discriminant. Point at the injected answer and verified computation. | “Here the sample claims the discriminant is minus seven. For two x squared minus three x minus two, b squared minus four a c is twenty-five. VeriLesson records the mismatch, corrects the answer and verifies it again. The screen preserves both values.” |
| 1:23–1:56 | Open **Curriculum map**. Locate `DIAG-MID-01` or the midpoint question’s text and show **LO1.5** and the source link. Then open **Practice & quiz**, select **Mid-test**, choose **25** and select **Check answer**. | “This question links to Hong Kong’s curriculum objective on using the discriminant to describe the roots. I can inspect the source. Now I’ll answer the same question as a student. The quiz marks twenty-five correct and explains the computation.” |
| 1:56–2:23 | Open **Graph explorer**. Select **Two roots** and **Repeated root**, or move coefficients to show both cases. Leave the axis and intercepts visible. | “The graph shows how the number of x-intercepts changes with the discriminant. I can use the presets to compare two real roots with a repeated root. The teacher can connect the calculation to a visual.” |
| 2:23–2:48 | Open **Teacher review → Slides**. Show a slide preview and the presenter notes. Open **Export materials** and point to the classroom export lock. If showing editable text boxes, use the saved draft sample with its warning visible. | “A teacher reviews the lesson content, each slide and the presenter notes in Studio. A normal lesson needs every approval before the teaching PowerPoint is available. This deliberately injected sample stays blocked.” |
| 2:48–3:30 | Cut to the benchmark slide, then the pilot slide. End on the project link. | “On twelve fixed briefs, VeriLesson matched eighty-four of eighty-four answer keys and one hundred and twenty of one hundred and twenty curriculum links. The single-prompt baseline matched seventy-two answers and one hundred and seven links, including one unreadable response in its scoring. The benchmark measured draft time. The next step is a paired teacher pilot to measure time to an accepted lesson, and errors before and after editing. We’re looking for secondary maths teachers to try it.” |

## Recorded fallback

If the local browser or a download fails during capture, reopen a verified local run or cut to the saved files and show an on-screen caption **Saved offline sample with injected error**. Keep the saved trace, curriculum CSV and editable deck together. To regenerate them without a provider key, run:

```powershell
conda activate verilesson
python -m orchestrator.workflow --mode MOCK --inject-test-error --run-id phase5-demo --output eval/results/phase5-demo
```

If adding a separate Live AI clip, capture an actual output and label its mode. Keep the offline sequence available if the provider is unavailable.

## Playback checks

- Confirm the inserted error and the correct option are visible and the quiz shows the correct feedback.
- Check the injected-error label, presenter notes and classroom export lock. Make sure no student identifiers or provider secrets appear anywhere.
- Verify the video link plays for the intended audience and set link access before submission.
