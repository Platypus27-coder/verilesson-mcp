const paths = {
  book:"M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14",
  plus:"M5 12h14M12 5v14", down:"m6 9 6 6 6-6", right:"m9 6 6 6-6 6",
  arrow:"M4 12h16m-6-6 6 6-6 6", menu:"M3 6h18M3 12h18M3 18h18", close:"m6 6 12 12M6 18 18 6",
  clock:"M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M12 7v5l3 2",
  people:"M15 21v-2a6 5 0 0 0-12 0v2M12.5 7a3.5 3.5 0 1 1-7 0 3.5 3.5 0 1 1 7 0M16 4a3.4 3.4 0 0 1 0 6.5M17 14a6 5 0 0 1 4 5v2",
  plan:"M7 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V5a2 2 0 0 0-2-2H7v18m4-13h6m-6 5h4",
  quiz:"M8 4H6a2 2 0 0 0-2 2v14q0 2 2 2h12q2 0 2-2V6q0-2-2-2h-2M9 2h6q1 0 1 1v3H8V3q0-1 1-1m-1 12 3 3 5-6",
  graph:"M3 3v18h18M6 6q6 23 15-2", source:"M4 4v16m5-16v16m5-15 6 14M3 8h2m3 8h2",
  shield:"m12 2 9 4v5q0 7-9 11-9-4-9-11V6zM8 12l3 3 5-6",
  download:"M12 3v12m-5-5 5 5 5-5M4 15v4q0 2 2 2h12q2 0 2-2v-4",
  target:"M21 10a9 9 0 1 1-7-7m3 9a5 5 0 1 1-5-5m0 5 6-6m-1 1V4l4-3v3h3l-4 3z",
  check:"m5 12 4 4L19 6", circle:"M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0m-13 0 3 3 5-6",
  list:"M9 5h12M9 12h12M9 19h12M3 5h1M3 12h1M3 19h1",
  cap:"M2 9l10-5 10 5-10 5zM6 11v6q6 5 12 0v-6m4-2v7",
  help:"M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0M9.5 9a2.6 2.6 0 1 1 4 2q-1.5 1-1.5 2.5M12 17v-.2",
  reset:"M3 5v6h6m-6 0a9 9 0 1 1 2 7", send:"M5 19 19 5M7 5h12v12",
  play:"M6 4v16l14-8z", slides:"M3 4h18M5 4v12h14V4M12 16v3m-4 3 4-3 4 3",
  folder:"M2 6q0-2 2-2h6l2 3h8q2 0 2 2v9q0 2-2 2H4q-2 0-2-2z",
  bulb:"M9 18c0-4-4-4-4-9a7 7 0 1 1 14 0c0 5-4 5-4 9zM10 22h4",
  laptop:"M4 17V5h16v12M2 17h20l-2 3H4z",
}
const icon = (key, size=19) => `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="${paths[key]}"/></svg>`
const esc = value => String(value ?? "").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#39;")
const math = value => esc(value).replace(/\^2(?!\d)/g,"²").replace(/\bDelta\b/g,"Δ")
const modeName = name => name.startsWith("REPLAY") ? "Replay" : name==="MOCK" ? "Sample lesson" : "Live AI"
const levelName = {Mixed:"Mixed ability",Foundation:"Foundation",Extended:"Extended"}
const pages = {
  plan:"Lesson plan", quiz:"Practice & quiz", graph:"Graph explorer", library:"Knowledge library",
  source:"Curriculum map", shield:"AI verification", teacher:"Teacher review", download:"Export materials",
  plus:"New lesson", judge:"Judge demo", folder:"Recent lessons", help:"Quick guide", workflow:"Visual Agent Workflow",
}
const logo = `<svg viewBox="0 0 40 38" width="37" height="35" aria-hidden="true">
  <path fill="#5244cd" d="M2 6Q11 4 19 10V36Q12 30 2 31Z"/><path fill="#887afe" d="M38 6Q29 4 21 10V36Q28 30 38 31Z"/>
  <path fill="none" stroke="white" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" d="m10 16 8 8L32 8"/></svg>`
const illustration = `<svg class="art" viewBox="0 0 460 238" fill="none" aria-hidden="true">
  <defs><pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" stroke="#877adc" opacity=".30"/></pattern>
  <linearGradient id="shade" x2="0" y2="1"><stop stop-color="#9484fe" stop-opacity=".45"/><stop offset="1" stop-color="#afa3fe" stop-opacity=".04"/></linearGradient></defs>
  <rect width="460" height="238" fill="url(#grid)"/>
  <circle cx="296" cy="117" r="107" fill="#d9d2fd" fill-opacity=".6"/>
  <g stroke="#6b65a9" stroke-width="1.35"><path d="M56 113H432l-7-4m7 4-7 4M226 224V13l-4 7m4-7 4 7"/>
  <path d="M278 113v78h-52" stroke-dasharray="4 4"/></g>
  <path d="M174 113Q278 269 382 113Z" fill="url(#shade)"/>
  <path d="M114 -3Q278 385 442 -3" stroke="#5544d4" stroke-width="4" stroke-linecap="round"/>
  <g fill="#5945d8" stroke="white" stroke-width="2.5"><circle cx="174" cy="113" r="6.5"/><circle cx="382" cy="113" r="6.5"/><circle cx="278" cy="191" r="6.5" fill="#f19b48"/></g>
  <g font-family="Georgia,serif" font-style="italic" fill="#484481" font-size="17"><text x="437" y="119">x</text><text x="235" y="21">y</text><text x="151" y="136">−1</text><text x="385" y="136">3</text><text x="209" y="132">O</text></g>
  <g transform="translate(52 163) rotate(-7)"><rect x="-8" y="-25" width="144" height="39" rx="7" fill="white" opacity=".88"/><text fill="#4d3eb8" font-size="19" font-family="Georgia,serif" font-style="italic">y = x² − 2x − 3</text></g>
  <path fill="#f9ae43" d="M79 32q1 15 15 16-14 1-15 16-1-15-15-16 14-1 15-16"/><path fill="#8170e6" d="M371 174q1 12 12 13-11 1-12 13-1-12-12-13 11-1 12-13"/>
</svg>`

const actionLabel = {SOLVER_KEY:"Correct answer key",ORIGINAL:"Original",SHORT_ANSWER:"Switch to short answer",TEMPLATE:"Replace with template",INJECTED_TEST_CASE:"Injected test case",DEDUPLICATE_OPTIONS:"Remove duplicate choices"}
const choices = ["A","B","C","D","E","F","G","H"]
const passed = item => item.verification?.status === "COMPUTATION_PASS"
const button = (label, action, glyph, style="") => `<button type="button" data-do="${action}" class="${style}">${glyph?icon(glyph,18):""}${label}</button>`
const tag = (label, color="") => `<span class="tag ${color}">${esc(label)}</span>`
const panelTitle = (text,key) => `<h2>${icon(key,22)}${text}</h2>`

const stages = [
  ["source","Curriculum","Find learning objectives","search_curriculum_nodes"],
  ["plan","Lesson plan","Build and audit activities","generate_lesson_blueprint","audit_pedagogical_coverage"],
  ["quiz","Questions","Prepare exercises and diagnostics","generate_assessment_items"],
  ["shield","STEM verifier","Check answers independently","verify_stem_item"],
  ["book","Evidence","Map items to sources","build_curriculum_mapping"],
  ["slides","PowerPoint","Build visuals and audit the draft","generate_subject_visuals","compile_editable_pptx","audit_pptx_layout_tool"]
]

function liveWorkflow(events){
  const calls=events.filter(e=>e.ms!=null)
  const last=events.at(-1)
  const active=last?.ms==null?last?.tool:null
  return `<div class="live-run"><section class="panel" role="status">
    <small>Offline · MOCK</small><h2>Visual Agent Workflow</h2>
    ${stages.map(([glyph,label,hint,...tools])=>{
      const busy=tools.includes(active)
      const done=calls.filter(c=>tools.includes(c.tool))
      return `<div class="live-step ${busy?"running":done.length?"finished":""}">
        ${icon(glyph,22)}<span><b>${label}</b><em>${hint}</em></span>
        ${busy?'<i class="spinner"></i>':done.length?`${done.length} ${done.length===1?"call":"calls"}`:"Waiting"}</div>`
    }).join("")}
    <p>${calls.length} completed MCP calls · ${active?esc(active):"Waiting for the next update"}</p>
  </section></div>`
}

export default function studio({parentElement,data,setTriggerValue}) {
  const host = parentElement.querySelector("#workspace")
  if(data.progress){
    host.innerHTML=liveWorkflow(data.progress)
    host.onclick=host.onsubmit=null
    return
  }
  const {lesson,report,response,version,topic,catalog,comparison,teacherReview} = data
  const judgeDemo = data.judgeDemo
  const quadratic = topic.id === "quadratics"
  const pageLabel = key => key === "graph" && !quadratic ? "Subject explorer" : pages[key]
  const bp = lesson.blueprint
  const injected = lesson.recovery.some(e=>e.injected)
  const challenge = judgeDemo && injected
  const stageOrder = ["Pre-test","Mid-test","Post-test"]
  const tierOrder = ["Basic","Intermediate","Advanced"]
  const orderedBy = (key,order) => (left,right)=>order.indexOf(left[key])-order.indexOf(right[key])
  const quiz = [...lesson.diagnostics].sort(orderedBy("diagnostic_stage",stageOrder))
    .concat([...lesson.tiered_exercises].sort(orderedBy("tier",tierOrder)))
  const items = [...quiz,...lesson.worked_examples]
  const count = items.filter(passed).length
  const title = bp.lesson_title
  const state = host.ui ??= {}
  let focusReview = false
  const reset = () => Object.assign(state,{version,page:(!state.version&&data.openJudge)?"judge":challenge?"workflow":judgeDemo?"quiz":"plan",
    idx:judgeDemo?Math.max(0,quiz.findIndex(item=>item.diagnostic_stage==="Mid-test")):0,
    answers:{},coeff:[1,-2,-3],open:0,menu:false,form:null,caseIndex:0,
    reviewType:"content",reviewTarget:"lesson",reviewNote:"",nextReviewTarget:null})
  if (state.idx === undefined || state.version!==version) reset()
  if (response.nonce && response.nonce!==state.last) {
    state.last=response.nonce
    state.busy=false
    state.error=response.error
    if(response.grade) state.answers[state.idx]={...response.grade,value:state.value}
    if(response.download && state.job==="export") saveTeachingCopy(response.download)
    if(state.job==="review") {
      if(!state.error) {
        state.reviewNote=""
        if(state.nextReviewTarget) {
          state.reviewTarget=state.nextReviewTarget
          focusReview=true
        }
      }
      state.nextReviewTarget=null
    }
    if(injected && state.job==="generate" && !state.error) state.page="shield"
  }
  const ask = (type, args) => {
    state.busy=true
    state.error=""
    state.job=type
    setTriggerValue("action",{type,...args,nonce:crypto.randomUUID(),version})
    render()
  }
  const question = item => math(item.question_text)
  const header = (heading,description) => `<div class="page-heading"><h1>${heading}</h1><p>${description}</p></div>`
  const nav = key => button(pageLabel(key),"go-"+key,{library:"book",teacher:"check",judge:"play"}[key]||key,state.page===key?"selected":"")
  const mode = judgeDemo?"Judge demo":injected?"Repair demo":modeName(report.mode)
  const ready = teacherReview.ready
  const classroomButton = () => challenge ? button("Start clean lesson","judge-quadratics","reset","primary") : ready
    ? button(judgeDemo?"Download demo PowerPoint":"Download teaching PowerPoint","export","download","primary")
    : button(judgeDemo?"Review demo lesson":"Review for classroom use","go-teacher","check","primary")
  const jobs={grade:"Checking your answer…",switch:"Opening lesson…",generate:"Creating your lesson…",judge:"Starting Visual Agent Workflow…",
    review:"Saving review…",export:"Checking approvals and preparing PowerPoint…"}
  function saveTeachingCopy(encoded){
    const type="application/vnd.openxmlformats-officedocument.presentationml.presentation"
    const bytes=Uint8Array.from(atob(encoded),ch=>ch.charCodeAt(0))
    const url=URL.createObjectURL(new Blob([bytes],{type}))
    const link=document.createElement("a")
    link.href=url
    link.download=judgeDemo?`VeriLesson-demo-${topic.id}-READY.pptx`:"VeriLesson-teaching-READY.pptx"
    document.body.appendChild(link)
    link.click()
    link.remove()
    setTimeout(()=>URL.revokeObjectURL(url),10000)
  }
  function frame(content) {
    return `<div class="shell ${state.menu?"expanded":""}">
      <button data-do="menu" class="veil" aria-label="Close menu"></button>
      <aside>
        <div class="brand">${logo}VeriLesson</div>
        ${button("New lesson","go-plus","plus","primary create")}
        ${nav("judge")}
        <nav><small>Teaching</small>
          ${["plan","quiz","graph","library"].map(nav).join("")}
          <div class="rule"></div><small>Review & export</small>
          ${["source","shield","teacher","download"].map(nav).join("")}
        </nav>
        <div class="foot">${nav("folder")}${nav("help")}
          <div class="rule"></div>
          <button type="button" class="mode" data-do="go-folder"><span class="device">${icon("laptop",20)}</span><span>${mode}<em>${report.mode==="LIVE_FREE"?"OpenRouter":"Offline"}</em></span>${icon("down",16)}</button>
        </div>
      </aside>
      <main>
        <header><button class="mobile" data-do="menu" aria-label="Menu">${icon("menu")}</button>
        <div class="bread">${icon("book")}<span>${esc(topic.subject)}</span>${icon("right",15)}<strong>${pageLabel(state.page)}</strong></div>
        <div class="tools">${state.page==="judge"?"":classroomButton()}</div></header>
        <div class="body">${state.error?`<div role="alert" class="error">${esc(state.error)}</div>`:""}${judgeDemo&&state.page!=="judge"?judgeSteps():""}${content}</div>
      </main>
      ${state.busy?`<div class="loading" role="status"><div class="panel"><div class="spinner"></div><h3>${jobs[state.job]}</h3>${state.job==="generate"?`<p>Four MCP servers are preparing and verifying your materials. ${state.form?.mode==="LIVE_FREE"?"Live generation may take a few minutes.":""}</p>`:""}</div></div>`:""}
    </div>`
  }

  function judgeSteps(){
    const steps=[["workflow",challenge?"Challenge the AI":"Workflow","shield"],["quiz","Quiz","quiz"],["source","Sources","source"],["teacher","Review","check"],["download","PowerPoint","slides"]]
    return `<section class="judge-progress" aria-label="Offline demo">
      <div class="between"><strong>${challenge?"Injected test · Export blocked":esc(title)}</strong>${button("Change demo lesson","go-judge","reset","link")}</div>
      <nav aria-label="Judge demo steps">${steps.map(([page,label,glyph])=>
        button(label,"go-"+page,glyph,state.page===page?"selected":"outline")).join("")}</nav>
    </section>`
  }

  function judge(){
    const descriptions={quadratics:"Use the discriminant to check how many real roots an equation has.",
      forces:"Use Newton’s second law to relate net force, mass and acceleration."}
    return header("Judge demo","Choose an offline lesson. You can grade a quiz answer, inspect the curriculum source, and review the slides before exporting a demo PowerPoint.")+
      `<section class="panel challenge-intro">
        <div><small>Guided experiment · Mathematics</small><h2>Challenge the AI</h2>
        <p>Can you spot the sign error? Run a deliberately wrong answer through the verifier and watch the four MCP servers at work. This offline test stays locked.</p>
        ${button("Run challenge","judge-challenge","play","primary")}</div>
        <div class="test-key"><small>Injected answer</small><strong>Δ = −7</strong><span>2x² − 3x − 2 = 0</span></div>
      </section>
      <div class="judge-lessons">${data.judgeTopics.map(entry=>`<article class="panel judge-lesson ${entry.id==="forces"?"judge-physics":""}">
        <span class="judge-emblem">${icon(entry.id==="forces"?"target":"graph",26)}</span>
        <small>${esc(entry.subject)}</small><h2>${esc(entry.title)}</h2>
        <p>${esc(descriptions[entry.id])}</p>
        ${button("Try "+esc(entry.subject),"judge-"+entry.id,"arrow","primary")}
      </article>`).join("")}</div>
      <p class="judge-note">No API key or reviewer name is needed. Your practice approvals apply only to the demo copy.</p>`
  }

  function repairEvidence(){
    const event=lesson.recovery.find(e=>e.injected)
    const item=items.find(i=>i.item_id===event.item_id)
    if(!item || !event.steps.length) return '<p class="error">Repair evidence unavailable. Export blocked.</p>'
    const first=event.steps[0]
    const final=event.steps.at(-1)
    const repaired=event.outcome==="REPAIRED" && final.status==="COMPUTATION_PASS" && passed(item)
    return `<section class="panel repair-proof">
      <small>Challenge the AI · Deliberately injected error · ${esc(event.item_id)}</small>
      <h2>${question(item)}</h2>
      <div class="proof-grid">
        <div><small>Injected key</small><strong>${math(first.answer)}</strong>${tag(first.status==="COMPUTATION_FAIL"?"Rejected":"Check result","amber")}</div>
        <div><small>Solver result</small><strong>${math(first.computed ?? "—")}</strong>${tag("Independent check")}</div>
        <div><small>Final key</small><strong>${math(final.answer)}</strong>${tag(repaired?"Repaired & verified":"Needs review",repaired?"green":"amber")}</div>
      </div>
      <p>${math(item.step_by_step_solution)}</p>
      <details><summary>Inspect the verification steps</summary>${event.steps.map(s=>`<blockquote>${esc(actionLabel[s.action])} · ${esc(s.status)}<br>${math(s.reasons.join(" "))}</blockquote>`).join("")}</details>
      <p><b>Export blocked.</b> An injected test can never be approved. Start a clean lesson to review and export a demo copy.</p>
      ${button("Try the corrected quiz","go-quiz","quiz","outline")}
    </section>`
  }

  function workflow(){
    const trace=report.trace
    const results=[
      [lesson.brief.target_labels.join(", "),topic.framework],
      [lesson.brief.duration_mins+" min · "+lesson.brief.class_level,bp.activities.length+" activities"],
      [bp.objectives.length+" objectives",items.length+" items"],
      [items.length+" items",count+" passed · "+lesson.recovery.filter(e=>e.outcome==="REPAIRED").length+" repaired"],
      ["Objectives and items",lesson.mapping_table.length+" mappings"],
      ["Lesson and visual",teacherReview.slides.length+" slides · Layout "+(report.layout.passed?"passed":"failed")]
    ]
    const approved=Object.values(teacherReview.decisions).filter(r=>r.decision==="approved").length
    return (challenge?repairEvidence():"")+header("Visual Agent Workflow",
      `${new Set(trace.map(c=>c.server)).size} MCP servers · ${trace.length} calls · ${esc(report.usage.calls)} AI calls · Times include server startup`)+
      `<section class="panel flow">${stages.map(([glyph,label,hint,...tools],i)=>{
        const calls=trace.filter(c=>tools.includes(c.tool))
        const elapsed=calls.reduce((sum,c)=>sum+c.ms,0)
        return `<details><summary>${icon(glyph,22)}<span><b>${label}</b><em>${esc(results[i][0])} → ${esc(results[i][1])}</em></span>
          ${tag(calls.length?elapsed+" ms":"No trace")}</summary>
          <p>${hint}</p>${calls.map(c=>`<div class="between"><code>${esc(c.server)} / ${esc(c.tool)}</code>${esc(c.ms)} ms</div>`).join("")}</details>`
      }).join("")}
      <div class="between"><b>${icon("check")} Teacher approval · ${approved} approved</b>${tag(ready?"READY":teacherReview.blockers.length?"Blocked":"Pending",ready?"green":"amber")}</div>
      <div class="actions">${button("View quiz","go-quiz","quiz","outline")}${classroomButton()}</div>
      <small>Run · ${esc(report.run_id)}</small></section>`
  }

  function plan(){
    const notes=[
      ["Key concepts",bp.key_concepts.join(" • ")],["Challenging areas",bp.challenging_areas.join(" • ")],
      ["Common misconceptions",bp.common_misconceptions.join(" • ")],["Differentiation",bp.differentiation_strategy]]
    let start = 0
    const schedule=bp.activities.map((activity,i)=>{
      const {title:heading,teacher_actions:teacher,student_actions:student}=activity
      const end=start+activity.duration_mins
      const time=`${start}–${end} min`
      start=end
      const expanded=state.open===i
      const destination=(activity.phase==="Direct Instruction" || (!quadratic && activity.phase==="Guided Practice")?"graph":"quiz")
      return `<article class="phase tone${i%5} ${expanded?"open":""}">
        <button data-do="phase-${i}" aria-expanded="${expanded}"><span class="number">${String(i+1).padStart(2,"0")}</span>
        <b>${esc(heading)}</b><span class="time">${icon("clock",15)}${activity.duration_mins} min</span>${icon("down",16)}</button>
        ${expanded?`<div class="details">
          <div><strong>Teacher</strong><p>${math(teacher)}</p></div>
          <div><strong>Students</strong><p>${math(student)}</p></div>
          <div class="between">${button(`${destination==="graph"?"Open explorer":activity.phase==="Tiered Practice"?"View exercises":"Open question"} ${icon("arrow",16)}`,"activity-"+i,null,"link")}${activity.phase==="Direct Instruction"?button("Worked example","worked",null,"link"):""}<span>${time}</span></div>
        </div>`:""}</article>`
    }).join("")
    return `<section class="hero">
      ${quadratic?illustration:`<img class="topic-hero" src="${esc(data.visualUrl)}" alt="">`}<div class="hero-text">
      <div class="eyebrow">${icon("cap",18)} ${esc(topic.stage.toUpperCase())} ${esc(topic.subject.toUpperCase())} <i></i> ${esc(topic.region.toUpperCase())}</div>
      <h1>${esc(title)}</h1>
      <div class="meta"><span>${icon("clock",17)}${bp.duration_mins} min</span><span>${icon("people",18)}${levelName[lesson.brief.class_level]}</span>
      <span>${icon("list",17)}${bp.activities.length} activities</span></div>
      </div></section>
      ${lesson.warnings.filter(w=>!w.includes("pending")&&!w.includes("Injected test")).map(w=>`<p class="error">${esc(w)}</p>`).join("")}
      ${injected?'<p class="error">This demo includes a deliberately incorrect answer to illustrate automatic repair.</p>':""}
      <div class="columns">
        <section><div class="panel timeline">${panelTitle("Lesson timeline","list")}${schedule}</div>
        <div class="panel notes">${panelTitle("Teaching notes","bulb")}
          ${notes.map(([h,text])=>`<details><summary>${h}</summary><p>${math(text)}</p></details>`).join("")}
        </div></section>
        <section><div class="panel goals">${panelTitle("Learning objectives","target")}
        ${bp.objectives.map(o=>`<div class="goal">${icon("circle",18)}<span>${math(o.statement)}</span></div>`).join("")}
        ${button(`View curriculum map ${icon("arrow",16)}`,"go-source",null,"link")}</div>
        <div class="panel status">${panelTitle("AI verification","shield")}
        <div class="between"><span>Answers verified</span><b>${count}/${items.length}</b></div>
        <progress value="${count}" max="${items.length}"></progress>
        <div class="between">Content review ${tag(ready?"Approved":"Pending review",ready?"green":"amber")}</div>
        ${button(`View details ${icon("arrow",16)}`,"go-shield",null,"link")}</div>
        </section>
      </div>`
  }

  function practice(){
    const idx=state.idx
    const item=quiz[idx]
    const res=state.answers[idx]
    const answered=Object.values(state.answers).filter(r=>r.graded)
    const label=i=>quiz[i].diagnostic_stage || quiz[i].tier || "Needs review"
    const options=item.options?.map((opt,i)=>`<label class="option">
      <input type="radio" name="answer" value="${choices[i]}" required ${res?.value===choices[i]?"checked":""}>
      <b>${choices[i]}</b>${math(opt)}</label>`).join("")
    const questionBox=`<form id="answer">
      <small>${label(idx)} · ${esc(item.item_id)}</small><h3>${question(item)}</h3>
      ${options || `<label>Enter your answer<input required name="answer" maxlength="300" value="${esc(res?.value)}" placeholder="${item.item_type==="quadratic_solve_roots"?"e.g. 1, 2":item.item_type==="quadratic_parameter_root_count"?"e.g. k = 1 or k = 2":item.parameters?.skill?.includes("interval")||["quadratic_inside","quadratic_outside"].includes(item.parameters?.skill)?"e.g. x > 1 and x <= 4":"Your answer"}"></label>`}
      <div class="actions"><button type="submit" class="primary">${icon("check")}Check answer</button>
      ${button("Try again","retry","reset","outline")}</div>
      ${res?`<div role="status" class="feedback ${res.is_correct?"correct":""}"><b>${res.graded?(res.is_correct?"Correct!":"Try again"):"Check the answer format"}</b><p>${math(res.feedback)}</p></div>`:""}
      <details><summary>Answer and explanation</summary><strong>${math(item.proposed_answer)}</strong><p>${math(item.step_by_step_solution)}</p></details>
    </form>`
    return header("Practice & quiz",`Completed ${answered.length}/${quiz.length} · Correct ${answered.filter(r=>r.is_correct).length}`)+
      `<div class="columns"><div class="panel">
        ${passed(item)?questionBox:"This question is awaiting teacher review."}
        ${judgeDemo?`<p>${button("See this question’s source","go-source","source","link")}</p>`:""}
        <div class="between">${button("Previous","prev",null,"outline")}${button(`Next question ${icon("arrow",16)}`,"next",null,"link")}</div>
      </div><div class="panel pick">${quiz.map((q,i)=>`${i===0?"<small>Diagnostics</small>":i===lesson.diagnostics.length?"<small>Practice</small>":""}
        ${button(label(i),"pick-"+i,state.answers[i]?.is_correct?"circle":"quiz",idx===i?"selected":"")}`).join("")}</div></div>
      <section class="panel" id="worked-example" tabindex="-1">${panelTitle("Worked example","book")}
      ${lesson.worked_examples.map(ex=>passed(ex)?`<strong>${question(ex)}</strong><p>${math(ex.step_by_step_solution)}</p>`:"Awaiting review").join("")}</section>`
  }

  function evidence(){
    const records = new Map(lesson.evidence_records.map(r=>[r.evidence_id,r]))
    const reference = label => esc(topic.objective_prefix+label)
    const alignmentReviewed = row => teacherReview.decisions["item:"+row.item_id]?.decision==="approved"
    const focus = judgeDemo?quiz[state.idx].item_id:null
    const rows = focus?[...lesson.mapping_table].sort((a,b)=>Number(b.item_id===focus)-Number(a.item_id===focus)):lesson.mapping_table
    return header("Curriculum map",`${esc(topic.framework)} · ${esc(topic.subject)} · ${esc(lesson.brief.curriculum_version)}`)+
      (judgeDemo?`<div class="actions judge-source"><p>Source excerpts are available offline. The original PDFs open online.</p>${button("Continue to review","go-teacher","check","outline")}</div>`:"")+
      `${topic.textbook?`<section class="panel"><a href="${esc(topic.textbook_url)}" target="_blank" rel="noopener noreferrer">${esc(topic.textbook)} ${icon("send",15)}</a></section>`:""}
      <section class="panel">${rows.map(row=>`<details ${row.item_id===focus?"open":""}>
        <summary><small>${esc(row.item_id)} · ${row.official_labels.map(reference).join(", ")}</small>${math(row.item_label)}</summary>
        ${tag(row.provenance_status==="PROVENANCE_VALID"?"Source verified":"Check source")}
        ${tag(alignmentReviewed(row)?"Alignment reviewed":"Alignment pending",alignmentReviewed(row)?"green":"amber")}
        ${row.evidence_ids.map(id=>{
          const r=records.get(id)
          if(!r || !/^https:\/\/www\.(edb\.gov\.hk|moe\.gov\.cn|pep\.com\.cn)\//.test(r.source_url))return "<p>A curriculum source is missing.</p>"
          return `<blockquote>${esc(r.quote_excerpt || r.official_objective_summary)}<br><a target="_blank" rel="noopener noreferrer" href="${esc(r.source_url)}#page=${r.pdf_page}">${esc(topic.authority)} · ${reference(r.official_label)} · p. ${esc(r.printed_page)} (PDF ${r.pdf_page}) ${icon("send",15)}</a></blockquote>`
        }).join("")}</details>`).join("")}</section>`
  }

  function review(){
    const usage=report.usage || {}
    const requests=usage.requests || []
    const ordered=[...lesson.recovery].sort((a,b)=>Number(a.outcome==="UNCHANGED")-Number(b.outcome==="UNCHANGED"))
    return header("AI verification",`${mode} · ${count}/${items.length} answers verified · ${ready?"Approved":"Awaiting teacher review"}`)+
      `<section class="panel">${panelTitle("Question checks and repairs","shield")}
      ${injected?'<p class="error">An incorrect answer was deliberately inserted for this demo.</p>':""}
      ${ordered.map(e=>{
        const item=items.find(q=>q.item_id===e.item_id)
        const names={UNCHANGED:"Passed",REPAIRED:"Repaired",TEMPLATE_FALLBACK:"Template replacement",REVIEW_REQUIRED:"Review required"}
        return `<details ${e.outcome!=="UNCHANGED"?"open":""}><summary>${tag(passed(item)?names[e.outcome]:"Review required",passed(item)?"green":"amber")} ${esc(e.item_id)} · ${question(item)}</summary>
        ${e.steps.map(s=>`<blockquote><b>${actionLabel[s.action]} · ${s.status==="COMPUTATION_PASS"?"Passed":"Failed"}</b>
          <p>Proposed answer <strong>${math(s.answer)}</strong> · Solver result <strong>${math(s.computed || "—")}</strong></p>
          ${s.options?`<p>${s.options.map((o,i)=>choices[i]+". "+math(o)).join(" &nbsp; · &nbsp; ")}</p>`:""}
          ${s.reasons.map(r=>`<p>${esc(r)}</p>`).join("")}</blockquote>`).join("")}
          <p>Repair attempts ${e.attempts} ${e.template_id?" · "+esc(e.template_id):""}</p></details>`
      }).join("")}</section>
      <section class="panel">${panelTitle("Agent activity","list")}
      <p>${esc(report.mode)} · ${esc(report.run_id)} · ${usage.calls??"—"} AI calls · ${usage.total_tokens??"—"} tokens · ${usage.cost_usd??"—"} USD</p>
      ${usage.unreported_cost_calls?`<p>Reported cost ${esc(usage.reported_cost_usd)} USD · No cost receipt for ${esc(usage.unreported_cost_calls)} of ${esc(usage.calls)} attempts</p>`:""}
      ${requests.length?`<details><summary>Model attempts</summary>${requests.map(row=>`<div class="between trace">
        <span>${esc(row.model_id)} · ${row.error?"Failed":"Accepted"}</span>
        <span>${row.status_code?`HTTP ${esc(row.status_code)}`:"No HTTP response"}</span></div>`).join("")}</details>`:""}
      ${lesson.warnings.map(w=>`<p>${esc(w)}</p>`).join("")}
      ${(report.metadata_corrections || []).map(c=>`<p>${esc(c.item_id)} · Removed inapplicable labels (${esc(Object.values(c.removed).join(", "))}) before verification.</p>`).join("")}
      <details><summary>${report.trace.length} MCP tool calls</summary>
      ${report.trace.map(t=>`<div class="between trace"><span>${esc(t.server)} / ${esc(t.tool)}</span>${t.ms} ms</div>`).join("")}</details></section>`
  }

  function plot(){
    const [a,b,c]=state.coeff
    const d=b*b-4*a*c, h=-b/(2*a), k=-d/(4*a)
    const roots=d<0?[]:[...new Set([(-b-Math.sqrt(d))/(2*a),(-b+Math.sqrt(d))/(2*a)])].sort((x,y)=>x-y)
    const fmt=n=>Number(n.toFixed(3)).toString()
    const term=(n,v,first=false)=>n===0?"":(n<0?" − ":first?"":" + ")+(v && Math.abs(n)===1?"":Math.abs(n))+v
    const radius=Math.max(3,Math.abs(h)*1.25,Math.sqrt(Math.abs(k/a))*1.35)
    const low=Math.min(0,k)-Math.max(2,Math.abs(k)*.2,a<0?Math.abs(a)*radius**2:0)
    const high=Math.max(0,k)+Math.max(2,Math.abs(k)*.2,a>0?a*radius**2:0)
    const X=x=>320+(x-h)*284/radius, Y=y=>340-(y-low)*312/(high-low)
    const line=(x,y,X,Y,stroke="#e6e6f0")=>`<path d="M${x} ${y} L${X} ${Y}" stroke="${stroke}"/>`
    const point=(x,y,color)=>`<circle cx="${X(x)}" cy="${Y(y)}" r="6" fill="${color}" stroke="white" stroke-width="2"/>`
    let grid=""
    for(let i=Math.ceil(h-radius);i<=h+radius;i++)
      grid+=line(X(i),16,X(i),355)+`<text x="${X(i)}" y="375">${i}</text>`
    const step=Math.ceil((high-low)/8)
    for(let i=Math.ceil(low/step)*step;i<=high;i+=step)
      grid+=line(33,Y(i),616,Y(i))+`<text x="16" y="${Y(i)+5}">${i}</text>`
    const y0=Y(k+a*radius**2),ym=Y(k-a*radius**2)
    return `<h3>y = ${term(a,"x²",true)}${term(b,"x")}${term(c,"")}</h3>
      <svg viewBox="0 0 640 390" aria-label="Parabola" role="img" class="plot" fill="#59647b" text-anchor="middle" font-size="14">
      ${grid}${line(X(0),12,X(0),355,"#707590")}${line(31,Y(0),623,Y(0),"#707590")}
      <text x="${X(0)+12}" y="16">y</text><text x="629" y="${Y(0)-8}">x</text>
      <path d="M36 ${y0} Q320 ${ym} 604 ${y0}" fill="none" stroke="#5f4ddd" stroke-width="4"/>
      ${roots.map(r=>point(r,0,"#128777")).join("")}${point(h,k,"#ec8a36")}</svg>
      <div class="facts"><span>Discriminant <b>Δ = ${d}</b></span><span>Vertex <b>(${fmt(h)}, ${fmt(k)})</b></span>
      <span>${["No real roots","Repeated root","Two real roots"][roots.length]} <b>${roots.map(fmt).join(" and ")}</b></span></div>`
  }

  function graph(){
    if (!quadratic) return header("Subject explorer",esc(topic.explore))+
      `<div class="columns"><section class="panel"><img class="subject-visual" src="${esc(data.visualUrl)}" alt="${esc(topic.title)} comparison chart"></section>
      <section class="panel"><h2>Compare cases</h2><div class="actions">${comparison.map(([label],i)=>button(esc(label),"case-"+i,null,i===state.caseIndex?"selected":"outline")).join("")}</div>
      <p role="status">${esc(comparison[state.caseIndex]?.[1])}</p></section></div>`
    return header("Graph explorer","Move the sliders to see where the parabola crosses the x-axis. Values are rounded to three decimal places.")+
    `<div class="columns"><section id="plot" class="panel">${plot()}</section><section class="panel sliders">
    ${panelTitle("Coefficients","graph")}
    ${state.coeff.map((n,i)=>`<label>${"abc"[i]} = <output>${n}</output>
    <input type="range" data-index="${i}" min="${i?-8:-5}" max="${i?8:5}" step="1" value="${n}"></label>`).join("")}
    <p>The slider skips zero for a to keep the function quadratic.</p>
    ${button("Reset","reset","reset","outline")}
    <div class="rule"></div><small>Examples</small>
    ${["Two roots","Repeated root","No real roots"].map((t,i)=>button(t,"set-"+i,"graph","link")).join("")}</section></div>`
  }

  const downloads=[
    ["example_mapping.csv","Curriculum mapping table",lesson.mapping_table.length+" rows · CSV","source"],
    ["example_lesson.json","Lesson and answer keys","Complete lesson data · JSON","book"],
    ["example_parabola.png","Slide illustration",topic.title+" · PNG","graph"],
    ["run.json","Verification report","Tool calls and repairs · JSON","shield"]
  ]
  function files(){
    const status = judgeDemo?(ready?"Demo export unlocked":"Demo export locked"):(ready?"Approved for classroom use":"Classroom export locked")
    const description = ready?(judgeDemo?"Editable READY deck marked DEMO COPY. For evaluation only.":
      "Editable slides with answer keys in the presenter notes."):teacherReview.blockers.length?"Verification blockers prevent export.":"Approve every content item and slide to unlock."
    return header("Export materials",esc(title)+" · "+status)+
    `<section class="panel"><div class="file">
      ${icon("slides",25)}<span><b>${judgeDemo?"Demo PowerPoint":"Teaching PowerPoint"}</b><em>${description}</em></span>${classroomButton()}</div></section>
    <section class="panel"><h2>Review materials</h2>${downloads.map(([name,h,info,key])=>`<div class="file">
    ${icon(key,25)}<span><b>${h}</b><em>${info}</em></span>${downloadLink(name,"Download","outline")}</div>`).join("")}</section>`
  }

  function reviewLesson(){
    const content=[{id:"lesson",label:"Lesson overview"},
      ...bp.activities.map((entry,i)=>({id:"activity:"+i,label:entry.title,activity:entry})),
      {id:"visual",label:"Lesson illustration"},
      ...lesson.mapping_table.map(row=>({id:"item:"+row.item_id,label:row.item_id+" · "+row.item_label,row}))]
    const entries=state.reviewType==="slides"
      ? teacherReview.slides.map((slide,i)=>({id:slide.id,label:`Slide ${i+1} · ${slide.heading}`}))
      : content
    const selected=entries.find(entry=>entry.id===state.reviewTarget) || entries[0]
    const record=teacherReview.decisions[selected.id]
    const status=entry=>({approved:"Approved",changes:"Changes requested"}[teacherReview.decisions[entry.id]?.decision]||"Pending")
    const completed=entries.filter(entry=>status(entry)==="Approved").length
    const position=entries.indexOf(selected)
    const slide=teacherReview.slides.find(entry=>entry.id===selected.id)
    const field=(label,value)=>value?`<div><dt>${esc(label)}</dt><dd>${math(value)}</dd></div>`:""
    const references=row=>row.source_urls.map((url,i)=>`<li><a href="${esc(url)}#page=${esc(row.pdf_pages[i])}"
      target="_blank" rel="noopener noreferrer">${esc(row.official_labels[i])} · page ${esc(row.printed_pages[i])}</a></li>`).join("")
    const plan=()=>`<h2>Lesson overview</h2><dl class="review-fields">
      ${field("Title",title)}${field("Class profile",`${levelName[lesson.brief.class_level]} · ${bp.duration_mins} minutes`)}
      ${field("Key concepts",bp.key_concepts.join("\n"))}${field("Challenging areas",bp.challenging_areas.join("\n"))}
      ${field("Common misconceptions",bp.common_misconceptions.join("\n"))}${field("Differentiation",bp.differentiation_strategy)}</dl>`
    const reviewActivity=activity=>`<h2>${esc(activity.title)}</h2><dl class="review-fields">
      ${field("Timing",`${activity.phase} · ${activity.duration_mins} minutes`)}
      ${field("Learning objectives",activity.objective_ids.join(", "))}
      ${field("Teacher",activity.teacher_actions)}${field("Students",activity.student_actions)}</dl>`
    const reviewVisual=()=>`<h2>Lesson illustration</h2>
      <img class="subject-visual" src="${esc(data.visualUrl)}" alt="Lesson illustration">`
    const reviewItem=row=>{
      const objective=bp.objectives.find(obj=>obj.objective_id===row.item_id)
      const item=items.find(entry=>entry.item_id===row.item_id)
      return `<h2>${esc(row.item_id)} · ${esc(row.item_kind.replaceAll("_"," "))}</h2>
        <dl class="review-fields">${objective
          ? field("Learning objective",objective.statement)+field("Cognitive level",objective.bloom_level)
          : field("Question",item.question_text)+field("Choices",item.options?.join("\n"))+
            field("Answer",item.proposed_answer)+field("Worked reasoning",item.step_by_step_solution)+
            field("Diagnostic purpose",item.diagnostic_purpose)+field("Misconception",item.misconception_targeted)+
            field("Feedback for a correct response",item.feedback_correct)+field("Feedback for an incorrect response",item.feedback_incorrect)}
        </dl><h3>Curriculum evidence</h3><ul>${references(row)}</ul>`
    }
    const preview=()=>`<h2>Slide ${position+1} · ${esc(slide.heading)}</h2>
      <div class="slide-preview" style="background-color:#${esc(slide.background)}" aria-label="Slide ${position+1} preview">
        ${slide.shapes.map(shape=>{
          const box=`left:${shape.left}%;top:${shape.top}%;width:${shape.width}%;height:${shape.height}%`
          return shape.image?`<img style="${box}" src="${esc(data.visualUrl)}" alt="Lesson illustration">`
            : `<div style="${box};font-size:${shape.size}cqw;color:#${esc(shape.color)};font-weight:${shape.bold?700:400}">${esc(shape.text)}</div>`
        }).join("")}</div>
      <h3>Presenter notes</h3><div class="review-notes">${esc(slide.notes || "No presenter notes.")}</div>`
    return header("Teacher review",judgeDemo?"Inspect and approve each content item, then review the slides and presenter notes. Approvals apply to this demo copy only.":
      "Check the accuracy, curriculum fit and teaching suitability of each item. Inspect each slide and its presenter notes.")+
      `${teacherReview.blockers.length?`<div class="error" role="alert"><strong>Classroom release is blocked</strong>
        <ul>${teacherReview.blockers.map(reason=>`<li>${esc(reason)}</li>`).join("")}</ul></div>`:""}
      <section class="panel review-toolbar">
        ${judgeDemo?"":`<label>Reviewer name or ID<input id="reviewer" maxlength="80" value="${esc(state.reviewer || "")}" autocomplete="off"></label>`}
        <div class="actions" aria-label="Review sections">
          ${button("Lesson content","reviewtab-content","plan",state.reviewType==="content"?"selected":"outline")}
          ${button("Slides","reviewtab-slides","slides",state.reviewType==="slides"?"selected":"outline")}
        </div>
      </section>
      <section class="panel">
        <div class="review-nav"><label>${state.reviewType==="slides"?"Slide":"Content item"}
          <select id="review-target">${entries.map(entry=>`<option value="${esc(entry.id)}" ${entry.id===selected.id?"selected":""}>${esc(entry.label)} · ${status(entry)}</option>`).join("")}</select></label>
          <div class="actions">${position>0?button("Previous","reviewstep-prev",null,"outline"):""}
          ${position+1<entries.length?button("Next","reviewstep-next","right","outline"):""}</div>
        </div>
        <p role="status">${completed}/${entries.length} approved in this section · ${tag(status(selected),record?.decision==="approved"?"green":"amber")}
          ${record?`<span>by ${esc(record.reviewer)}</span>`:""}</p>
        ${slide?preview():selected.activity?reviewActivity(selected.activity):selected.row?reviewItem(selected.row):
          selected.id==="visual"?reviewVisual():plan()}
        ${record?.note?`<p class="review-notes">${esc(record.note)}</p>`:""}
        ${judgeDemo?"":`<label>Review note<input id="review-note" maxlength="600" value="${esc(state.reviewNote || "")}" placeholder="Required when requesting changes"></label>`}
        <div class="actions">
          ${teacherReview.blockers.length?"":button("Approve this "+(slide?"slide":"content item"),"decision-approved","check","primary")}
          ${button("Request changes","decision-changes",null,"outline")}
          ${judgeDemo&&completed===entries.length?(slide?button("Open export","go-download","arrow","outline"):
            button("Continue to slides","reviewtab-slides","slides","outline")):""}
        </div>
      </section>`
  }

  function fillTeachingDefaults(topicId){
    const selected = catalog.find(entry=>entry.id===topicId)
    if (!selected) return
    state.form.goals=topicId==="quadratics"?data.defaultBrief.learning_goals:selected.concept
    state.form.focus=data.defaultBrief.differentiation_focus
  }

  function create(){
    const form=state.form??={mode:"MOCK",topic:topic.id,level:"Mixed",duration:45,goals:quadratic?data.defaultBrief.learning_goals:topic.concept,focus:data.defaultBrief.differentiation_focus}
    const live=form.mode==="LIVE_FREE", replay=form.mode==="REPLAY"
    const available = catalog.filter(entry=>entry.modes.includes(form.mode))
    const selected = available.find(entry=>entry.id===form.topic) || topic
    const groupFor = entry => `${entry.framework} · ${entry.subject} · ${entry.strand}`
    const groups = [...new Set(available.map(groupFor))]
    return header("New lesson","Choose a topic, source and class profile.")+
    `<form class="panel creator" id="creator">
    <h2>Choose a lesson source</h2><div class="modes">${[
      ["MOCK","Sample lesson","Try the offline lesson","book"],
      ["REPLAY","Replay","Use a local recording","reset"],
      ["LIVE_FREE","Live AI","Generate from your brief","bulb"]
    ].filter(([id])=>!data.judgeOnly || id==="MOCK").map(([id,h,p,g])=>button(`<span>${h}<em>${p}</em></span>`,"mode-"+id,g,form.mode===id?"selected":"outline")).join("")}</div>
    ${data.judgeOnly?"<p>Offline judge session · All lessons use sample data and demo-only approvals.</p>":""}
    ${replay?"":`<label>Topic<select name="topic">${groups.map(group=>`<optgroup label="${esc(group)}">${available.filter(entry=>groupFor(entry)===group).map(entry=>`<option value="${esc(entry.id)}" ${entry.id===selected.id?"selected":""}>${esc(entry.title)}</option>`).join("")}</optgroup>`).join("")}</select></label>
    <div class="inline"><label>Class profile<select name="level">${Object.entries(levelName).map(([key,label])=>`<option value="${key}" ${form.level===key?"selected":""}>${label}</option>`).join("")}</select></label>
      <label>Duration (minutes)<input type="number" name="duration" min="40" max="60" required value="${esc(form.duration)}"></label></div>`}
    ${live?`<p>Use an anonymous class profile. Studio may try another qualified free OpenRouter model if the first attempt fails. Responses are saved locally for replay.</p>
      ${selected.id==="quadratics"?"":`<p>The AI proposes new problem inputs. The curriculum, lesson structure, questions and worked answers use verified local rules.</p>`}
      <label>${selected.id==="quadratics"?"Learning objectives":"Teaching emphasis"}<textarea name="goals" maxlength="600" required>${esc(form.goals)}</textarea></label>
      <label>Differentiation strategy<textarea name="focus" maxlength="400" required>${esc(form.focus)}</textarea></label>`:
      replay?(data.recordings.length?`<label>Local recording<select name="recording">${data.recordings.map(r=>`<option value="${esc(r.id)}" ${r.id===form.recording?"selected":""}>${esc(r.label)}</option>`).join("")}</select></label>
      <p>Run the original brief through all four MCP servers using recorded AI output.</p>`:"<p>No recordings yet. Try the sample or generate a live lesson.</p>"):
      `<p>${esc(selected.concept)} ${esc(selected.note)}</p>
      ${selected.id==="quadratics"?`<label class="option"><input type="checkbox" name="inject" ${form.inject?"checked":""}>Insert a wrong answer to demonstrate automatic repair</label>`:""}`}
      <div class="actions"><button class="primary" type="submit" ${replay&&!data.recordings.length?"disabled":""}>${icon("play",16)}${live?"Generate live lesson":replay?"Replay lesson":"Create sample lesson"}</button>
      ${button("Back to lesson","go-plan",null,"outline")}</div>
    </form>`
  }


  function library(){
    const subject = state.librarySubject || ""
    const availability = state.libraryAvailability || ""
    const subjects = [...new Set(catalog.map(entry=>entry.subject))]
    return header("Knowledge library",catalog.length+" topics across "+subjects.length+" subjects.")+
      `<section class="panel library-filters">
        <label>Search topics<input id="library-search" type="search" value="${esc(state.librarySearch)}" placeholder="e.g. probability, motion, cells"></label>
        <label>Subject<select id="library-subject"><option value="">All subjects</option>
        ${subjects.map(name=>`<option ${name===subject?"selected":""}>${esc(name)}</option>`).join("")}</select></label>
        <label>Availability<select id="library-availability">${[["","All topics"],["MOCK","Has lesson"],["LIVE_FREE","Has Live AI"]].filter(([key])=>!data.judgeOnly || key!=="LIVE_FREE").map(([key,label])=>`<option value="${key}" ${availability===key?"selected":""}>${label}</option>`).join("")}</select></label>
        <p id="library-count" role="status"></p>
      </section>
      <div class="library-grid">${catalog.map((entry,i)=>`<article class="panel" data-library-index="${i}">
        <small>${esc(entry.subject)} · ${esc(entry.strand)}${entry.framework?` · ${esc(entry.framework)}`:""}</small>
        <h2>${esc(entry.title)}</h2><p>${esc(entry.concept)}</p>
        ${entry.modes.length
          ? `${tag("Lesson available","teal")} ${!data.judgeOnly&&entry.modes.includes("LIVE_FREE")?tag("Live AI","teal"):""} ${button("Set up lesson","topic-"+i,"right","outline")}`
          : `<details><summary>Quick check · Reference topic</summary><p>${esc(entry.explore)}</p><p><strong>Answer</strong> ${esc(entry.answer)}</p></details>`}
      </article>`).join("")}</div>`
  }

  function filterLibrary(){
    const query=(state.librarySearch || "").trim().toLowerCase()
    const subject=state.librarySubject || ""
    let count=0
    for (const card of host.querySelectorAll("[data-library-index]")){
      const entry=catalog[Number(card.dataset.libraryIndex)]
      const matches=(!subject || entry.subject===subject) &&
        (!state.libraryAvailability || entry.modes.includes(state.libraryAvailability)) &&
        [entry.subject,entry.title,entry.strand,entry.concept,entry.framework || ""].some(text=>text.toLowerCase().includes(query))
      card.hidden=!matches
      if(matches) count++
    }
    const output=host.querySelector("#library-count")
    if(output) output.textContent=count ? count+" matching topics" : "No topics match your search."
  }

  function history(){
    return header("Recent lessons","Switch between lessons in this session. Generated files are saved in artifacts/studio.")+
    `<section class="panel">${data.history.map((item,i)=>`<div class="file">${icon("book",24)}<span><b>${esc(item.title)}</b>
    <em>${item.judge_demo?"Judge demo":modeName(item.mode)} · ${esc(item.profile)} ${item.injected?"· Injected test case":""}</em></span>
    ${button(data.active===i?"Current":"Open lesson","switch-"+i,"right",data.active===i?"selected":"outline")}</div>`).join("")}</section>`
  }

  function help(){
    return header("Quick guide","Plan, check and export a lesson.")+
    `<section class="panel help"><h3>Open the sample</h3><p>Expand an activity to see what the teacher and students do. Follow the link to a question or explore the graph.</p>
    <h3>Check an answer</h3><p>Open Practice & quiz, choose a response and select Check answer. SymPy verifies the question and grades your response. Use Graph explorer to investigate how the coefficients affect the roots.</p>
    <h3>Watch a repair</h3><p>Select New lesson, choose the sample and tick the option to insert an error. AI verification shows the answer before and after repair.</p>
    <h3>Review before teaching</h3><p>Check explanations, classroom activities and curriculum links before using the lesson. Present in slide show mode to keep the answer keys in presenter notes private.</p>
    ${button("New lesson","go-plus","plus","primary")}</section>`
  }

  const views={plan,judge,workflow,library,quiz:practice,source:evidence,shield:review,teacher:reviewLesson,download:files,graph,plus:create,folder:history,help}
  function render(){
    host.innerHTML=frame(views[state.page]())
    if(state.page==="library") filterLibrary()
  }
  function navigate(page){
    state.page=page
    state.menu=false
    state.error=""
    render()
    host.scrollIntoView({block:"start"})
  }
  function downloadLink(name,label,style){
    const href=esc(data.files[name])
    const filename=name==="example_parabola.png"?"VeriLesson-subject-visual.png":"VeriLesson-"+name.replace("example_","")
    return `<a class="attachment ${style}" href="${href}" download="${filename}">${icon("download",18)}${label}</a>`
  }
  host.onclick=e=>{
    const action=e.target.closest("[data-do]")?.dataset.do
    if(!action || state.busy)return
    const [cmd,key]=action.split("-")
    const n=Number(key)
    if(cmd==="go")return navigate(key)
    if(cmd==="judge")return ask("judge",{topic:key})
    if(cmd==="export")return ask("export",{scope:teacherReview.scope})
    if(cmd==="decision"){
      const select=host.querySelector("#review-target")
      if(judgeDemo&&key==="approved") {
        state.nextReviewTarget=Array.from(select.options).slice(select.selectedIndex+1)
          .find(option=>teacherReview.decisions[option.value]?.decision!=="approved")?.value
      }
      return ask("review",{scope:teacherReview.scope,target:select.value,reviewer:state.reviewer || "",
        note:state.reviewNote || "",decision:key})
    }
    if(cmd==="reviewtab"){
      state.reviewType=key
      state.reviewTarget=key==="slides"?teacherReview.slides[0].id:"lesson"
      state.reviewNote=""
    }
    if(cmd==="reviewstep"){
      const select=host.querySelector("#review-target")
      state.reviewTarget=select.options[select.selectedIndex+(key==="next"?1:-1)].value
      state.reviewNote=""
    }
    if(cmd==="menu") {state.menu=!state.menu;return render()}
    if(cmd==="switch")return n===data.active?navigate("plan"):ask("switch",{index:n})
    if(cmd==="phase") state.open=state.open===n?-1:n
    if(cmd==="mode") {
      state.form.mode=key
      if(key==="LIVE_FREE" && !catalog.some(entry=>entry.id===state.form.topic && entry.modes.includes(key))) {
        state.form.topic="quadratics"
        fillTeachingDefaults("quadratics")
      }
      state.error=""
    }
    if(cmd==="worked") {
      navigate("quiz")
      const example=host.querySelector("#worked-example")
      example.focus()
      example.scrollIntoView({block:"start"})
      return
    }
    if(cmd==="case") state.caseIndex=n
    if(cmd==="topic") {
      state.form={mode:"MOCK",topic:catalog[n].id,level:"Mixed",duration:45,
        goals:catalog[n].id==="quadratics"?data.defaultBrief.learning_goals:catalog[n].concept,
        focus:data.defaultBrief.differentiation_focus}
      return navigate("plus")
    }
    if(cmd==="activity"){
      const phase=bp.activities[n].phase
      if(phase==="Direct Instruction" || (!quadratic && phase==="Guided Practice"))return navigate("graph")
      const stage={"Post-test & Wrap-up":"Post-test","Hook / Pre-test":"Pre-test"}[phase]||"Mid-test"
      state.idx=phase==="Tiered Practice"?quiz.findIndex(q=>q.tier==="Basic"):Math.max(0,quiz.findIndex(q=>q.diagnostic_stage===stage))
      return navigate("quiz")
    }
    if(cmd==="reset") state.coeff=[1,-2,-3]
    if(cmd==="set") state.coeff=[[1,-2,-3],[1,-2,1],[1,0,2]][n]
    if(cmd==="retry")delete state.answers[state.idx]
    if(["pick","prev","next"].includes(cmd)){
      state.idx=cmd==="pick"?n:(state.idx+quiz.length+(cmd==="next"?1:-1))%quiz.length
      return navigate("quiz")
    }
    render()
  }
  host.oninput=e=>{
    const el=e.target
    if(el.id==="reviewer")state.reviewer=el.value
    if(el.id==="review-note")state.reviewNote=el.value
    if(el.id==="library-search") {
      state.librarySearch=el.value
      filterLibrary()
    }
    if(el.form?.id==="creator")state.form[el.name]=el.type==="checkbox"?el.checked:el.value
    if(el.type==="range"){
      const index=Number(el.dataset.index)
      let value=Number(el.value)
      if(!index && !value)value=state.coeff[0]<0?1:-1
      state.coeff[index]=value
      el.value=value
      el.previousElementSibling.value=value
      host.querySelector("#plot").innerHTML=plot()
    }
    if(el.form?.id==="answer"){
      host.querySelector(".feedback")?.remove()
      if(state.answers[state.idx]){
        delete state.answers[state.idx]
        const graded=Object.values(state.answers).filter(r=>r.graded)
        host.querySelector(".page-heading p").textContent=`Completed ${graded.length}/${quiz.length} · Correct ${graded.filter(r=>r.is_correct).length}`
        const marker=host.querySelector(".pick .selected svg")
        if(marker)marker.outerHTML=icon("quiz",18)
      }
    }
  }
  host.onchange=e=>{
    const el=e.target
    if(el.id==="review-target"){
      state.reviewTarget=el.value
      state.reviewNote=""
      render()
      host.querySelector("#review-target")?.focus()
    }
    if(el.name==="topic" && el.form?.id==="creator") {
      state.form.topic=el.value
      fillTeachingDefaults(el.value)
      state.form.inject=false
      render()
      host.querySelector("select[name=topic]")?.focus()
    }
    if(el.id==="library-availability") {
      state.libraryAvailability=el.value
      filterLibrary()
    }
    if(el.id==="library-subject") {
      state.librarySubject=el.value
      filterLibrary()
    }
  }
  host.onsubmit=e=>{
    e.preventDefault()
    if(state.busy)return
    const values=Object.fromEntries(new FormData(e.target))
    if(e.target.id==="answer"){
      const item=quiz[state.idx]
      state.value=values.answer
      return ask("grade",{id:item.item_id,digest:item.verification.item_digest,answer:state.value})
    }
    if(e.target.id==="creator")ask("generate",{...state.form,...values,inject:Boolean(values.inject)})
  }
  render()
  if(focusReview) host.querySelector("#review-target")?.focus()
}
