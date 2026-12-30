# Teacher preparation pilot

The pilot measures elapsed time until a teacher accepts a lesson and independently reviewed errors in the first and final drafts. The unit of comparison is the teacher. Review the two conditions below on identical hardware and source access. This kit contains no participant results.

Use the [teacher invitation and proposed schedule](invitation.md) to recruit participants.

## Participants and setup

- Recruit secondary mathematics teachers on a voluntary basis. Aim for eight sessions if feasible. Four sessions can cover the four assignments once. Report the resulting sample and treat it as exploratory.
- Use synthetic briefs only. Give each teacher a code such as T001. Keep any contact list separately with the organiser. Use the team’s school approval and consent process. Teachers may stop or withdraw their records. Keep the logs outside the public repository and retain them for the period agreed with participants.
- Give equal warm-up time with both tools on a third topic. Use one browser and device. Freeze the VeriLesson commit and the baseline model/version and record the latter in the CSV. Prefer the same underlying model. Record any difference and describe the result as a comparison of workflows. Run both with the common [lesson briefs](briefs.md) and the same official source link.
- Require an editable PPTX, a timed plan and an answer key in both conditions. The plan and key can be in the slide deck or companion files. Give both conditions the same destination and editing tools. Use a separate live generation per arm. If LIVE fails during the study, record the failure. A separately labelled offline or replay session belongs outside the primary timing comparison.

| Condition | Teacher may use |
|---|---|
| BASELINE | One initial AI draft request using the common brief and source. Teacher may edit manually and use additional requests. Record the number of calls. |
| VERILESSON | New lesson, Live AI, the same brief and source, verification tools, Teacher review and teaching PowerPoint export. Record generation attempts and include all review time. If a draft has an issue, request changes and regenerate as needed. |

## Assignment

Use each row once per block of four participants. Shuffle the four rows within each block before recruitment.

| Sequence | First task | Second task |
|---|---|---|
| S1 | BASELINE / Q1 | VERILESSON / Q2 |
| S2 | VERILESSON / Q1 | BASELINE / Q2 |
| S3 | BASELINE / Q2 | VERILESSON / Q1 |
| S4 | VERILESSON / Q2 | BASELINE / Q1 |

## Facilitator script

> We’re testing two ways to prepare a 45-minute maths lesson. We’re measuring the tools and the work they involve. You’ll try each tool once, with a different brief. Work as you normally would and tell me when you would use the saved lesson with the stated class. Each task can take up to 25 minutes. A reviewer will check copies of the materials. Please use only the synthetic class brief. Participation is voluntary and you can pause or stop at any time.

Confirm consent before the warm-up. Use the same instructions and offers of help in both tasks. After each task, ask what the teacher had to fix and what delayed them most. Keep those observations in the private session notes.

## Run each task

1. Set up both tools and an empty destination folder before the session. The clock starts when the teacher opens the assigned brief with its source link. Use the matching setup instructions in the task cards.
2. Save the first inspectable output before editing, with answer keys and links. Record the elapsed seconds in `first_draft_s`. An app error alone does not count as an inspectable draft.
3. The teacher edits, verifies or regenerates. Include model waits, retries, edits and exports in elapsed time. Pause only for unrelated interruptions and note them privately. The teacher stops the clock when they would teach with the saved materials and have checked the acceptance checklist, or after 25 minutes. Ask the same acceptance question in both arms: “Would you use this lesson with the stated class tomorrow?” Capture the final snapshot even if the task reaches the limit.
4. Record `ACCEPTED`, `TIME_LIMIT`, `TECHNICAL_FAILURE` or `WITHDRAWN` and the elapsed seconds. If withdrawn, follow the agreed data-removal process and report only an aggregate withdrawal count where permitted.
5. Copy the [session CSV](sessions_template.csv) and [issue CSV](issues_template.csv) to a private folder before recording. Use a fresh row per task. Use elapsed stopwatch seconds and the definitions below. In the session notes record any paused time, software issue and help provided.

## Acceptance checklist

- Lesson activities total 45 minutes and address factorisation, the quadratic formula and interpretation of the discriminant.
- There is one worked example, three practice levels and pre-, mid- and post-lesson checks with feedback.
- The values in the stem, answer and worked solution agree. A multiple-choice question has exactly one correct option.
- Target objectives and questions link to relevant EDB objectives. A teacher can locate the page.
- The lesson addresses the assigned misconception and includes a graph of the relationship between the discriminant and x-intercepts.
- A complete editable slide deck and answer key are in the destination folder.

## Independent review of errors

Export comparable review copies and remove names, product branding and tool traces where practical. Randomise snapshot order, and record any case where the review cannot be blinded. Review first and final drafts separately using the same checklist. The coordinator retains the mapping to the condition. Assign one row per distinct defect and stage. A defect repeated in both stages is one row in each stage. Duplicate mentions of the same defect in the same stage count once. If two reviewers disagree, resolve the rating before recording the final issue.

| code | Definition |
|---|---|
| MATH | Incorrect arithmetic, equation, domain or mathematical conclusion |
| KEY | Wrong answer key, multiple correct options or feedback inconsistent with the solution |
| SOURCE | Missing, misleading or incompatible curriculum citation |
| DESIGN | Missing target, misleading explanation, or mismatch with the requested level or duration |
| FILE | Missing or unusable required slide or answer file |

Use `CRITICAL` when a learner would receive an incorrect answer or explanation, or a required artifact or objective would be unusable. Use `MINOR` for a correctable issue that does not block teaching. Count a wrong answer key as `KEY` or as `MATH` according to its root cause, once. Mark review flags as 1 only after checking the matching snapshot, including snapshots with zero issues.

## Analyse

```powershell
conda activate verilesson
python -m eval.teacher_pilot path/to/sessions.csv path/to/issues.csv
```

Report accepted tasks and failures by condition. The primary time estimate is the median paired difference in seconds, VeriLesson minus baseline, among teachers who accept both tasks. A negative value favours VeriLesson. The secondary timing estimate uses pairs with two first drafts. Report the pair count and each arm’s completion count so excluded cases remain visible. Compare first and final errors separately on paired reviewed snapshots, and report remaining critical errors. Initial error counts are reviewer-confirmed defects, separate from model benchmark accuracy. The pilot has no measured findings until sessions are completed.
