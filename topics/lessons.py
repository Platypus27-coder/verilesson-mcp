"""Assemble offline lessons from reviewed source references and typed examples."""
from schemas.assessment import GeneratedItem
from schemas.lesson import LessonBlueprint
from topics.numeric import evaluate_task, format_answer


# Each skill gets a diagnostic and a practice opportunity.
ROLES = (
    ("worked_example", None, 0), ("diagnostic", "Pre-test", 0),
    ("diagnostic", "Mid-test", 1), ("tiered_exercise", "Intermediate", 1),
    ("tiered_exercise", "Basic", 0), ("tiered_exercise", "Advanced", 2),
    ("diagnostic", "Post-test", 2),
)

PROFILES = {
    "Foundation": "Give the formula and identify each input together before learners calculate.",
    "Mixed": "Have pairs compare methods and explain any different answers before checking.",
    "Extended": "Ask learners to vary an input, predict the effect and justify the prediction.",
}


def cases(topic, examples):
    for (role, stage, index), values in zip(ROLES, examples, strict=True):
        skill, label, _ = topic.skills[index]
        parameters = {"skill": skill, **{f"n{i}": value for i, value in enumerate(values, 1)}}
        question, result, method = evaluate_task(parameters)
        yield role, stage, index, topic.evidence(label), parameters, question, format_answer(result), method


def lesson_items(topic, examples=None):
    items = dict(worked_examples=[], tiered_exercises=[], diagnostics=[])
    group = {"worked_example": "worked_examples", "tiered_exercise": "tiered_exercises",
             "diagnostic": "diagnostics"}
    ids = {"Pre-test":"PRE", "Mid-test":"MID", "Post-test":"POST", "Basic":"BASIC",
           "Intermediate":"INTER", "Advanced":"ADV"}
    for role, stage, index, evidence, params, question, result, method in cases(
            topic, topic.examples if examples is None else examples):
        diagnostic = role == "diagnostic"
        item_id = ids.get(stage, "EXAMPLE")
        focus = (topic.diagnostic_focus or {}).get(item_id)
        item = GeneratedItem(
            item_id=item_id, item_kind=role, item_type="topic_numeric",
            tier=stage if role == "tiered_exercise" else None,
            diagnostic_stage=stage if diagnostic else None,
            diagnostic_purpose=topic.skills[index][2] if diagnostic else None,
            misconception_targeted=(focus or "Using the inputs in the wrong order or omitting a required step.")
            if diagnostic else None,
            evidence_ids=[evidence], objective_ids=[f"OBJ-{index+1}"], question_text=question,
            parameters=params, proposed_answer=result, step_by_step_solution=f"{method} The result is {result}.",
            feedback_correct=f"Correct. {method}", feedback_incorrect=method,
            options=(topic.diagnostic_options or {}).get(item_id) if examples is None else None,
        )
        items[group[role]].append(item)
    return {key: [item.model_dump() for item in group] for key, group in items.items()}


def lesson_plan(topic, brief):
    if not 40 <= brief.duration_mins <= 60:
        raise ValueError("Sample lessons last 40 to 60 minutes.")
    scaffold = PROFILES[brief.class_level]
    stages = [
        ("Hook / Pre-test", "Check prior knowledge", 5, "Use the pre-test to identify a starting method.",
         "Show your first step, then enter an answer.", [1]),
        ("Direct Instruction", "Introduce the model", 10, topic.concept + " Model the worked example.",
         "Identify inputs and justify which rule applies.", [1, 2]),
        ("Guided Practice", "Predict and compare", 8, topic.explore + " Compare cases in the subject explorer.",
         "Predict the outcome first and write why it changes.", [1, 2]),
        ("Mid-check", "Check the second method", 5, "Use the mid-test and discuss the most common error.",
         "Solve independently and check the result.", [2]),
        ("Tiered Practice", "Practise by level", brief.duration_mins - 33, scaffold,
         "Solve the assigned problem, then explain each operation.", [1, 2, 3]),
        ("Post-test & Wrap-up", "Apply the idea independently", 5, "Use the post-test as an exit ticket.",
         "Submit an exact answer and show how you obtained it.", [3]),
    ]
    return LessonBlueprint(
        lesson_title=topic.title, duration_mins=brief.duration_mins,
        objectives=[dict(objective_id=f"OBJ-{i}", statement=objective, bloom_level="Apply",
                         evidence_ids=[topic.evidence(label)])
                    for i, (_, label, objective) in enumerate(topic.skills, 1)],
        activities=[dict(phase=phase, title=title, duration_mins=duration, teacher_actions=teacher,
                         student_actions=students, objective_ids=[f"OBJ-{i}" for i in objectives])
                    for phase, title, duration, teacher, students, objectives in stages],
        key_concepts=[topic.concept], challenging_areas=[topic.explore],
        common_misconceptions=(list(topic.diagnostic_focus.values()) if topic.diagnostic_focus else
                               ["Applying a rule before checking the meaning of its inputs."]),
        differentiation_strategy=scaffold + (" " + topic.note if topic.note else ""),
    )
