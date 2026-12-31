import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const folder = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(folder, "../..");
const runtime = process.env.VL_PITCH_NODE_MODULES;
const skill = process.env.VL_PITCH_SKILL;
const python = process.env.VL_PITCH_PYTHON;
if (!runtime || !skill || !python) {
  throw new Error("Set VL_PITCH_NODE_MODULES, VL_PITCH_SKILL and VL_PITCH_PYTHON.");
}
process.env.RUNTIME_NODE_MODULES ??= runtime; // Used by the validator subprocess.
const { Presentation, PresentationFile } = await import(pathToFileURL(
  path.join(runtime, "@oai/artifact-tool/dist/artifact_tool.mjs")
));
const { finalizePresentation, makeSpeakerNotesParagraphs } = await import(pathToFileURL(
  path.join(skill, "container_tools/artifact_tool_utils.mjs")
));
const submission = process.env.VL_PITCH_TEAM_FILE
  ? JSON.parse((await fs.readFile(process.env.VL_PITCH_TEAM_FILE, "utf8")).replace(/^\uFEFF/, ""))
  : null;
if (submission && ["team", "lead", "member", "reference", "track"].some(
  (key) => typeof submission[key] !== "string" || !submission[key].trim(),
)) {
  throw new Error("The private team file needs a team, lead, member, reference and track.");
}
const output = path.join(root, "eval/results", submission ? "impact-pitch-build" : "phase5-build");
const destination = submission ? path.join(root, "eval/results/impact-submission") : folder;
await fs.mkdir(output, { recursive: true });
await fs.mkdir(destination, { recursive: true });

const deck = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const c = {
  light: "#F7F6FB", ink: "#211835", muted: "#574D67", purple: "#6545C5",
  dark: "#23183F", tint: "#EBE4FA", line: "#DCD4EC", white: "#FFFFFF",
  soft: "#E0D5FA", teal: "#155F58", tealLight: "#DBEFEA", red: "#A23455",
};
const repo = "https://github.com/Platypus27-coder/verilesson-mcp";
const demo = "https://cdn.jsdelivr.net/gh/Platypus27-coder/verilesson-mcp@914cfdea7f957afe3e9749e1a375afcac090df27/competition/phase5/VeriLesson-Competition-Demo.mp4";
const official = "https://www.cyberport.hk/file/news/hong-kong-ai-agent-challenge-agents-in-actions/";
const edb = "https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_CP_e_202611.pdf#page=6";
const bench = repo + "/blob/main/docs/review_phase4.md";
const bench24 = repo + "/blob/main/docs/review_benchmark_24.md";
const topicsReport = repo + "/blob/main/docs/review_clean_conda_topics.md";
const pepGrade9 = "https://www.pep.com.cn/xw/zt/xkzt/csazy/csax9s/";
const module2 = "https://www.edb.gov.hk/attachment/en/curriculum-development/kla/ma/curr/EN_M2_e_202611.pdf#page=23";
const scored = await Promise.all(["phase4_summary.json", "extension_summary.json"].map(async (name) => (
  JSON.parse(await fs.readFile(path.join(root, "eval", name), "utf8"))
)));
const totals = Object.fromEntries(["A", "B", "C"].map((arm) => {
  const sum = (field) => scored.reduce((n, result) => n + result.metrics[arm][field], 0);
  const assigned = scored.reduce((n, result) => n + result.planned_briefs, 0);
  return [arm, {
    correct: sum("correct"), matching: sum("matching"), completed: sum("completed"), assigned,
  }];
}));
const repair = repo + "/tree/main/artifacts/repair_demo";
const pilot = repo + "/tree/main/competition/phase5/pilot";

function rect(slide, name, left, top, width, height, fill) {
  return slide.shapes.add({ name, geometry: "rect", position: { left, top, width, height },
    fill, line: { fill: "none" } });
}
function text(slide, value, left, top, width, height, { size = 24, color = c.ink, bold = false, align = "left" } = {}) {
  const shape = rect(slide, value.split("\n")[0], left, top, width, height, "none");
  shape.text = value;
  const fontSize = Math.round(size * 1.5) / 1.5; // Snap the exported point size to 0.5 pt.
  shape.text.style = { typeface: "Arial", fontSize, bold, color,
    alignment: align, verticalAlignment: "middle", autoFit: "none", wrap: "square", insets: 0 };
  return shape;
}
function slide(title, label, cues, sources, dark = false) {
  const s = deck.slides.add();
  s.background.fill = dark ? c.dark : c.light;
  const fg = dark ? c.white : c.ink;
  const small = dark ? c.soft : c.purple;
  text(s, label.toUpperCase(), 70, 49, 1140, 23, { size: 17, color: small, bold: true });
  text(s, title, 70, 92, 1140, 66, { size: 43, color: fg, bold: true });
  rect(s, "Footer rule", 70, 657, 1140, 1, dark ? "#66558B" : c.line);
  text(s, "VeriLesson  /  Hong Kong AI Agents Challenge", 70, 666, 1000, 23, { size: 15, color: small });
  text(s, String(deck.slides.items.length).padStart(2, "0"), 1150, 666, 60, 23, { size: 15, color: small, align: "right" });
  s.speakerNotes.text = makeSpeakerNotesParagraphs({ cues, sources });
  return s;
}
function card(s, x, y, w, h, heading, body, fill = c.white, bodySize = 22) {
  rect(s, heading + " card", x, y, w, h, fill);
  text(s, heading, x + 22, y + 20, w - 44, 34, { size: 24, bold: true });
  text(s, body, x + 22, y + 65, w - 44, h - 82, { size: bodySize, color: c.muted });
}
function img(s, bytes, alt, left, top, width, height) {
  s.images.add({ blob: bytes, contentType: "image/png", alt, fit: "contain",
    position: { left, top, width, height } });
}
const cover = await fs.readFile(path.join(folder, "cover-illustration.png"));
const parabola = await fs.readFile(path.join(root, "artifacts/repair_demo/example_parabola.png"));

{
  const s = deck.slides.add();
  s.background.fill = c.dark;
  img(s, cover, "Illustration of a quadratic graph drawn in a notebook", 704, 0, 576, 720);
  text(s, "HONG KONG AI AGENTS CHALLENGE", 70, 62, 600, 27, { size: 18, color: c.soft, bold: true });
  text(s, "VeriLesson", 70, 213, 610, 102, { size: 80, color: c.white, bold: true });
  text(s, "STEM lessons teachers\ncan verify", 74, 324, 583, 127, { size: 41, color: c.white });
  text(s, "Scenario 13  /  Secondary education", 74, 626, 590, 34, { size: 23, color: c.soft });
  s.speakerNotes.text = makeSpeakerNotesParagraphs({
    cues: ["VeriLesson is a prototype for preparing and reviewing secondary STEM lessons.",
      "This proposal and the accompanying demo narration are in English."],
    sources: ["Competition overview " + official, "Cover illustration generated with OpenAI ImageGen.",
      "Application reference to be filled in when confirmed."],
  });
}
{
  const s = slide("One wrong answer changes the feedback", "The problem",
    ["In case H04 on arithmetic sequences, the single-prompt method showed −27 in its calculation and saved 36 in the answer field.",
      "This is a selected example from the benchmark. The injected error later in the demo is a separate example."],
    [bench]);
  card(s, 70, 228, 550, 218, "Answer field", "36", "#F5E4EB", 62);
  card(s, 660, 228, 550, 218, "Shown calculation", "−27", c.tealLight, 62);
  text(s, "Benchmark case H04  /  Arithmetic sequences", 70, 506, 1140, 62,
    { size: 27, bold: true });
}
{
  const s = slide("A teacher starts with a class brief", "Teacher workflow",
    ["Show the English Studio. Select the topic, class profile and lesson duration.",
      "The quadratic-equations example uses a 45-minute mixed-ability lesson."], [repo]);
  card(s, 70, 230, 353, 234, "Choose a topic", "Quadratic equations in one unknown", c.white);
  card(s, 463, 230, 353, 234, "Describe the class", "Mixed ability, 45 minutes, with a focus on sign errors", c.tint);
  card(s, 857, 230, 353, 234, "Review materials", "Inspect curriculum evidence, answers and the editable export", c.white);
  text(s, "An offline sample is available for a walkthrough.", 70, 522, 1135, 40, { size: 25, color: c.muted });
}
{
  const s = slide("One lesson gives teachers a package to review", "What teachers get",
    ["The library has 60 topic entries. 29 can create lessons across four subjects.",
      "The additions include a PEP Grade 9 quadratic functions sample and a Hong Kong Module 2 differentiation lesson."],
    [repo, topicsReport, pepGrade9, module2]);
  card(s, 70, 214, 550, 166, "A timed plan", "Worked examples and three levels of practice");
  card(s, 660, 214, 550, 166, "Checks for understanding", "Pre-, mid- and post-lesson questions with feedback");
  card(s, 70, 407, 550, 166, "Editable PowerPoint", "Classroom slides and a teacher answer key");
  card(s, 660, 407, 550, 166, "29 lesson topics", "Mathematics, physics, chemistry and biology", c.tint);
}
{
  const s = slide("Four MCP servers carry the work", "Architecture",
    ["The orchestrator calls four Model Context Protocol servers and tracks the state.",
      "Live AI proposes lesson content or inputs, depending on topic. Local code checks supported answers before exporting."], [repo], true);
  text(s, "Brief → Orchestrator → Reviewable package", 70, 204, 1140, 58,
    { size: 36, color: c.white, bold: true });
  for (const [i, [heading, body]] of [
    ["Curriculum", "Look up objectives and source evidence"],
    ["Lesson planner", "Build the sequence and class activities"],
    ["Assessment", "Check supported answers and save the trace"],
    ["Courseware", "Export slides and mapping data"],
  ].entries()) {
    card(s, 70 + 289 * i, 302, 273, 213, heading, body, i === 2 ? c.tealLight : c.white);
  }
}
{
  const s = slide("A classroom check links to its source", "Curriculum evidence",
    ["The Curriculum map view links the midpoint diagnostic to EDB objective 1.5.",
      "The benchmark counted exact matches to ten expected links per brief. It did not score the whole curriculum."], [edb, repair, bench]);
  card(s, 70, 239, 550, 223, "Midpoint diagnostic", "Compute the discriminant and decide how many real roots to expect.");
  card(s, 660, 239, 550, 223, "Hong Kong EDB · Objective 1.5", "Use the discriminant to determine the nature of the roots.", c.tint);
  text(s, "Curriculum and Assessment Guide  /  Mathematics  /  PDF page 6", 70, 521, 1140, 54,
    { size: 25, color: c.muted });
}
{
  const s = slide("The verifier catches an injected error", "Offline demo",
    ["Enable the explicit wrong-answer flag in the quadratic sample. The original answer was deliberately injected offline.",
      "Point to the verifier trace. For 2x² − 3x − 2 = 0, the discriminant is (−3)² − 4(2)(−2) = 25.",
      "The injected sample remains a draft. Its release is blocked even after the verifier fixes the key."], [repair]);
  text(s, "2x² − 3x − 2 = 0", 70, 189, 1140, 69, { size: 48, bold: true });
  card(s, 70, 297, 550, 204, "Injected answer", "−7", "#F5E4EB", 62);
  card(s, 660, 297, 550, 204, "Verified answer", "25", c.tealLight, 62);
  text(s, "The review trace retains the original and revised answers.", 70, 540, 1140, 51,
    { size: 25, color: c.muted });
}
{
  const s = slide("Students can connect roots to a graph", "Classroom experience",
    ["The image is a real graph exported from the sample workflow. It illustrates a different equation from the injected diagnostic.",
      "The app gives quiz feedback and lets students vary coefficients. The editable deck is available for classroom use."], [repair, repo]);
  rect(s, "Plot background", 70, 183, 636, 425, c.white);
  img(s, parabola, "VeriLesson exported quadratic graph showing two real roots", 86, 192, 604, 405);
  card(s, 743, 200, 467, 175, "Graph explorer", "Adjust coefficients and inspect the x-intercepts.");
  card(s, 743, 403, 467, 175, "Practice and feedback", "Check a response and read the explanation.", c.tint);
}
{
  const s = slide(`VeriLesson matched ${totals.C.correct} of ${7 * totals.C.assigned} answer keys`, "Fixed benchmark",
    ["Two cohorts of 12 synthetic briefs used the same pinned model. Each brief had seven keys and ten links.",
      "The source-hint and VeriLesson arms share one cloud result. The two briefs with unusable source-hint responses had no live paired VeriLesson result.",
      "Across 20 briefs with all three drafts, the single prompt matched 121 of 140 keys, source hints matched 126 and VeriLesson matched all 140."],
    [bench, bench24]);
  const labels = [
    ["Method", "Answer keys", "Curriculum links", "Complete drafts"],
    ...["A", "B", "C"].map((arm, index) => {
      const { correct, matching, completed, assigned } = totals[arm];
      return [["Single AI prompt", "AI with source hints", "VeriLesson"][index],
        `${correct}/${7 * assigned}`, `${matching}/${10 * assigned}`, `${completed}/${assigned}`];
    }),
  ];
  const xs = [88, 455, 682, 963];
  const ws = [356, 220, 272, 240];
  for (const [row, values] of labels.entries()) {
    const y = 206 + 75 * row;
    rect(s, "Metrics row " + (row + 1), 70, y, 1140, 68, [c.dark, c.white, c.white, c.tealLight][row]);
    for (const [col, value] of values.entries()) {
      text(s, value, xs[col], y + 6, ws[col], 56,
        { size: row === 0 ? 22 : 25, bold: row === 0 || row === 3, color: row === 0 ? c.white : c.ink });
    }
  }
  const completeKeys = totals.C.correct;
  const completedKeyTotal = totals.C.completed * 7;
  text(s, `24 briefs across two rounds. ${completeKeys}/${completedKeyTotal} on completed VeriLesson drafts; failed paired runs stay in the denominator.`,
    70, 541, 1140, 58, { size: 22, color: c.muted });
}
{
  const s = slide("The benchmark measured time to draft", "Timing",
    ["In the original 12-brief cohort, the paired median difference between VeriLesson and the single prompt was +8.665 seconds on the cases that produced readable output from both.",
      "The extension had a paired median difference of +2.17 seconds. Its cloud requests ran in separate concurrent shards.",
      "This interval covers generation and local handling. PowerPoint export was timed separately.",
      "Classroom-ready preparation includes review and edits. The pilot will measure that interval."], [bench, bench24], true);
  text(s, "+8.67 s", 70, 209, 750, 145, { size: 112, color: c.white, bold: true });
  text(s, "Paired median draft time vs. a single AI prompt, original cohort", 75, 377, 1135, 58,
    { size: 32, color: c.white });
  text(s, "Teacher review and editing time will be measured in the pilot.", 75, 489, 1135, 66,
    { size: 27, color: c.soft });
}
{
  const s = slide("A teacher decides when a lesson is ready", "Review and privacy",
    ["Show the DRAFT label after repair. Approval requires verified answers, linked objectives and teacher review.",
      "Live AI sends the anonymised brief to the selected provider. Samples and replay use labelled local data."], [repo]);
  card(s, 70, 216, 550, 181, "Verification", "Check supported answers and log any repair.", c.tealLight);
  card(s, 660, 216, 550, 181, "Teacher review", "Inspect lesson fit and approve only after review.");
  text(s, "Use synthetic briefs. Keep identifiable student information out of AI inputs.", 70, 467, 1140, 83,
    { size: 27, color: c.muted });
}
{
  const s = slide("The pilot measures time to a usable lesson", "Proposed teacher pilot",
    ["Invite four to eight secondary maths teachers, aiming for eight if feasible. Each teacher tries both conditions with a different quadratic brief.",
      "Rotate task and tool order across teachers. Pause after 25 minutes and record technical failures and any missing review.",
      "Capture first and final drafts for an independent review. There are no pilot observations yet."], [pilot]);
  card(s, 70, 223, 550, 222, "Time to acceptance", "Start at the brief and include edits, review and opening the exported materials.", c.tint);
  card(s, 660, 223, 550, 222, "Errors before and after editing", "Count answer, curriculum, lesson design and file issues. Flag critical issues separately.");
  text(s, "Teachers try both tools. Task and tool order rotate across participants.", 70, 512, 1140, 65,
    { size: 25, color: c.muted });
}
{
  const s = slide("Pilot evidence will guide school adoption", "Next decision",
    ["Our working audience is a secondary maths department. We will explore the required facilitation and provider costs during the pilot.",
      "The release decision should use acceptance time, critical errors, reliability and teacher comments. Scope expansion depends on the evidence."], [pilot, bench]);
  card(s, 70, 233, 353, 235, "Recruit", "Invite secondary maths teachers to try the same brief format.");
  card(s, 463, 233, 353, 235, "Observe", "Measure how long a usable lesson takes and what needs fixing.", c.tint);
  card(s, 857, 233, 353, 235, "Prioritise", "Address critical errors and friction before expanding coverage.");
  text(s, "School deployment and adoption are proposal hypotheses.", 70, 524, 1140, 58, { size: 24, color: c.muted });
}
{
  const s = slide(submission ? `Team ${submission.team}` : "Help us test VeriLesson with teachers", "Team and contact",
    [submission ? "The team lead owns product direction, presentation and participant recruitment. The technical lead owns engineering and evaluation."
      : "Confirm contributor names, roles and application details before submission.",
    "Select Watch the English demo to see Challenge the AI and the Visual Agent Workflow. The offline test case stays blocked. The clean lesson uses simulated approvals."], [demo, repo, official], true);
  text(s, "Product and teacher research", 70, 203, 550, 42, { size: 27, color: c.white, bold: true });
  text(s, submission ? `${submission.lead}, team lead` : "[Confirm contributor]", 70, 252, 550, 45, { size: 25, color: c.soft });
  text(s, "Engineering and evaluation", 660, 203, 550, 42, { size: 27, color: c.white, bold: true });
  text(s, submission ? `${submission.member}, technical lead` : "[Confirm contributor]", 660, 252, 550, 45, { size: 25, color: c.soft });
  rect(s, "Divider", 70, 348, 1140, 1, "#66558B");
  text(s, "github.com/Platypus27-coder/verilesson-mcp", 70, 397, 706, 52,
    { size: 28, color: c.white, bold: true }).hyperlink = { uri: repo, isExternal: true };
  text(s, "Watch the English demo (3:23)", 792, 397, 418, 52,
    { size: 27, color: c.soft, bold: true, align: "right" }).hyperlink = { uri: demo, isExternal: true };
  text(s, submission ? `Participant reference number ${submission.reference}` : "Application reference  /  [Confirm with registered team]",
    70, 484, 1140, 44, { size: 24, color: c.soft });
  if (submission) {
    text(s, submission.track, 70, 540, 1140, 44, { size: 24, color: c.soft });
  }
}

for (const [index, s] of deck.slides.items.entries()) {
  const png = await deck.export({ slide: s, format: "png", scale: 0.7 });
  await fs.writeFile(path.join(output, String(index + 1).padStart(2, "0") + ".png"), new Uint8Array(await png.arrayBuffer()));
}
const candidate = path.join(output, "candidate.pptx");
await (await PresentationFile.exportPptx(deck)).save(candidate);
const release = await fs.mkdtemp(path.join(output, "validated-"));
const filename = submission ? "Impact-VeriLesson-Project-Proposal.pptx" : "VeriLesson-Pitch.pptx";
const validated = path.join(release, filename);
await finalizePresentation({
  explicitTotalSlideCount: 14, workspaceDir: root,
  candidatePath: candidate, finalPath: validated,
  pythonExecutable: python,
  integrityValidatorPath: path.join(skill, "container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(skill, "container_tools/inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-bullet-geometry"],
  fontPolicy: { basis: "design", families: ["Arial"] },
  receiptPath: release + ".json",
});
await fs.rename(validated, path.join(destination, filename));
