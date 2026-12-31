# English competition demo

[Watch the 3:23 recording](VeriLesson-Competition-Demo.mp4) or [open the English captions](VeriLesson-Competition-Demo.en.srt).

The recording uses Edge and the English Judge Demo from a clean checkout of [69f272f](https://github.com/Platypus27-coder/verilesson-mcp/commit/69f272f4d3f63aadc7511675e1e034b412132e97). The edit combines live workflow footage with selected Studio frames and slides rendered by PowerPoint. It accelerates tool progress, holds selected frames for explanation and shortens repetitive approvals. Microsoft Zira Desktop narrates the demo. All lessons and review decisions are synthetic.

| Time | On screen | English narration |
|---|---|---|
| 0:00–0:04 | VeriLesson | What happens when a lesson looks ready, but its answer key is wrong? |
| 0:04–0:09 | Judge Demo | With VeriLesson, a teacher can check a draft before it reaches the classroom. |
| 0:09–0:15 | Challenge the AI | Let's run Challenge the AI. We've deliberately inserted a wrong answer, minus seven. |
| 0:15–0:25 | Visual Agent Workflow | Watch the Visual Agent Workflow. Four local MCP servers look up the curriculum, plan the lesson, build questions and prepare the slides. |
| 0:25–0:31 | Challenge the AI | To check delta, square the middle coefficient and subtract four times the product of the other two. |
| 0:31–0:37 | Challenge the AI | The square of minus three is nine. Subtracting negative sixteen gives twenty-five. |
| 0:37–0:43 | Challenge the AI | The solver rejects minus seven, replaces the key, and checks the revised answer. |
| 0:43–0:50 | Visual Agent Workflow | Open the trace to see the tools and their timings. This offline run made eighteen tool calls and zero AI calls. |
| 0:50–0:56 | Visual Agent Workflow | Seven items needed eight checks. The verifier checked the midpoint question twice. |
| 0:56–1:03 | Export blocked | Would I use this test lesson in class? No. The injected error stays on its record. |
| 1:03–1:07 | Export blocked | Even after repair, the PowerPoint download stays locked. |
| 1:07–1:12 | Clean lesson | I'll start a clean lesson. It has its own review history. |
| 1:12–1:19 | Lesson plan | Here’s a forty-five minute plan for a mixed ability class, with objectives and a timed sequence of activities. |
| 1:19–1:25 | Graph explorer | In a separate example, students can explore how a parabola crosses the horizontal axis. |
| 1:25–1:32 | Interactive quiz | Back at the midpoint quiz, I try minus seven. The feedback points me to the signs in the calculation. |
| 1:32–1:37 | Interactive quiz | I try twenty-five instead. The grader accepts it and shows the working. |
| 1:37–1:44 | Curriculum evidence | Where does this question fit? The source excerpt links it to Hong Kong Education Bureau learning objective one point five. |
| 1:44–1:50 | Teacher review | Now I check the lesson as a teacher would. These approvals are simulated for the demo. |
| 1:50–1:59 | Content review | Each activity, objective and question gets a separate decision. We've shortened the review sequence here. |
| 1:59–2:05 | Content review | For the midpoint question, I can inspect the answer, the reasoning, and the misconception the teacher should watch for. |
| 2:05–2:11 | Content review | All seventeen content items now have approval. The slides still need review. |
| 2:11–2:21 | Slide review | Each slide has its own preview and presenter notes. I check the graph, the worked example and the practice questions. |
| 2:21–2:26 | Slide review | Eleven out of twelve. One missing decision still blocks export. |
| 2:26–2:31 | Slide review | I check the last curriculum mapping and approve the final slide. |
| 2:31–2:37 | PowerPoint export | Now the download is available. Studio checks the approvals again before handing over the file. |
| 2:37–2:44 | Downloaded PowerPoint | Here's the actual download. The editable slides carry both the Ready label and a Demo Copy watermark. |
| 2:44–2:49 | Request changes | What if I change my mind? I request a change on the last slide. |
| 2:49–2:53 | Request changes | The next download locks again until that slide gets fresh approval. |
| 2:53–3:01 | Physics | The same workflow supports physics. Four kilograms times three metres per second squared gives a net force of twelve newtons. |
| 3:01–3:10 | Benchmark | In a separate benchmark of twenty-four synthetic briefs, a single AI prompt matched one hundred and twenty-eight out of one hundred and sixty-eight answer keys. |
| 3:10–3:16 | Benchmark | VeriLesson matched one hundred and fifty-four. Two missing drafts count against that result. |
| 3:16–3:23 | VeriLesson | The software checks the calculation. The teacher decides what belongs in class. |

## Rehearsal

1. Run the [Windows launcher](run_judge_demo.bat) in the prepared environment. Choose **Run challenge**. Inspect the six stages and expand **STEM verifier** to see the individual checks. The injected test remains blocked.
2. Select **Start clean lesson**. Open the lesson plan, graph and midpoint quiz. Submit −7 and 25 in turn. Inspect the source excerpt for EDB objective 1.5.
3. Approve the 17 content items and 12 slides separately. Download the editable PowerPoint marked **DEMO COPY / READY**. Request changes on slide 12 and verify that Studio blocks the next download.
4. Change the demo lesson to Physics. Inspect the net force question and its workflow.

## Evidence

The recorded runs use local MOCK inputs without cloud generation. The final comparison comes from the separate [24-brief benchmark](../../docs/review_benchmark_24.md). It includes two unavailable VeriLesson drafts. The benchmark measures fixed answer keys and curriculum links. It does not measure classroom outcomes or teacher preparation time.
