"""Bounded offline repairs. Each candidate must pass a fresh, independent MCP check."""
import json
from pathlib import Path
from typing import Awaitable, Callable

from schemas.assessment import ItemSpec, VerificationProof
from schemas.evidence import VerificationGateStatus as Status
from verifier.answer_checks import item_digest

TEMPLATES = Path(__file__).resolve().parents[1] / "curriculum" / "quadratic_templates.json"
Verify = Callable[[ItemSpec], Awaitable[VerificationProof]]


def _correction(item: ItemSpec, proof: VerificationProof) -> dict | None:
    """Use only solver-derived keys. Replace potentially stale teaching text as well."""
    computed = proof.computed_answer
    if not computed or not item.item_type.startswith("quadratic_"):
        return None
    p = item.parameters
    if item.item_type == "quadratic_form_equation_from_roots":
        key = computed
        explanation = f"Expand {p.get('leading_coeff', 1)}(x - ({p['r1']}))(x - ({p['r2']})) to obtain {key}."
    else:
        delta = f"Δ = ({p['b']})² − 4({p['a']})({p['c']})"
        if item.item_type == "quadratic_parameter_root_count":
            key = proof.suggested_answer
            if key is None:
                return None
            sign = {2: "> 0", 1: "= 0", 0: "< 0"}.get(p.get("required_distinct_real_roots"))
            sign = sign or {"two_distinct_real_roots": "> 0", "one_repeated_real_root": "= 0",
                            "no_real_roots": "< 0", "has_real_roots": "≥ 0"}[p["condition"]]
            explanation = f"Solve {delta} {sign}, excluding a = 0. This gives {key}."
        elif item.item_type == "quadratic_nature_of_roots":
            key, _, value = computed.partition(" (Delta=")
            explanation = f"{delta} = {value.rstrip(')')}. Hence {key.lower()}."
        elif item.item_type == "quadratic_solve_roots":
            key = computed
            explanation = f"Use {delta} in x = (−b ± √Δ)/(2a). Real solutions — {key}."
        else:
            key = computed
            explanation = f"{delta} = {key}."
    return dict(proposed_answer=key, step_by_step_solution=explanation,
                feedback_correct="Correct. " + explanation, feedback_incorrect="Review the method. " + explanation)


def _template(item: ItemSpec, used: set[str]) -> tuple[str, ItemSpec] | None:
    for entry in json.loads(TEMPLATES.read_text(encoding="utf-8")):
        template_id = entry.pop("template_id")
        if (template_id in used or entry["item_type"] != item.item_type
                or set(entry["evidence_ids"]) != set(item.evidence_ids)):
            continue
        if item.item_type == "quadratic_parameter_root_count":
            p = item.parameters
            if (p.get("condition") not in (None, "one_repeated_real_root")
                    or p.get("required_distinct_real_roots") not in (None, 1)
                    or p.get("param", "k") != "k"
                    or not (p.get("condition") or p.get("required_distinct_real_roots"))):
                continue
        entry["feedback_correct"] = "Correct. " + entry["step_by_step_solution"]
        if item.item_kind == "diagnostic":
            entry["diagnostic_purpose"] = "Check understanding of the method in this question."
            entry["misconception_targeted"] = entry["feedback_incorrect"]
        if not item.options:
            entry["options"] = None
        return template_id, ItemSpec.model_validate({**item.model_dump(exclude={"verification"}), **entry})
    return None


async def recover(item: ItemSpec, verify: Verify, limit: int, used: set[str], *, injected=False):
    """Keep originals on failure. Substitution is separate from the two repair attempts."""
    if type(limit) is not int or not 0 <= limit <= 2:
        raise ValueError("Repairs must be bounded to 0..2.")
    original = item.model_copy(update={"verification": None})
    steps = []

    async def check(candidate, action):
        proof = await verify(candidate)
        if (proof.status in (Status.COMPUTATION_PASS, Status.COMPUTATION_FAIL)
                and (proof.item_digest != item_digest(candidate) or proof.dsl_type != candidate.item_type)):
            raise ValueError("Proof does not match the recovery candidate.")
        steps.append(dict(action=action, status=proof.status.value, answer=candidate.proposed_answer,
                          options=candidate.options, computed=proof.computed_answer,
                          digest=item_digest(candidate), reasons=proof.failure_reasons))
        return proof

    initial = await check(original, "INJECTED_TEST_CASE" if injected else "ORIGINAL")
    result, final = original, initial
    outcome = "UNCHANGED" if initial.status == Status.COMPUTATION_PASS else "REVIEW_REQUIRED"
    attempts = 0
    template_id = None
    if limit and initial.status == Status.COMPUTATION_FAIL:
        candidate, proof = original, initial
        for _ in range(limit):
            if proof.duplicate_option_indices and candidate.options:
                unique = [v for i, v in enumerate(candidate.options) if i not in proof.duplicate_option_indices]
                action = "DEDUPLICATE_OPTIONS" if len(unique) >= 2 else "SHORT_ANSWER"
                update = {"options": unique if len(unique) >= 2 else None}
            elif "ready_for_option_checks" in proof.checks_passed:
                # A valid solver key may still have missing or invalid options.
                action, update = "SHORT_ANSWER", {"options": None}
            elif not proof.checks_passed and not attempts:
                action, update = "SOLVER_KEY", _correction(candidate, proof)
                if not update:
                    break
            else:
                break
            candidate = candidate.model_copy(update=update)
            attempts += 1
            proof = await check(candidate, action)
            if proof.status == Status.COMPUTATION_PASS:
                result, final, outcome = candidate, proof, "REPAIRED"
                break
            if proof.status != Status.COMPUTATION_FAIL:
                break
        if outcome == "REVIEW_REQUIRED" and proof.status == Status.COMPUTATION_FAIL:
            replacement = _template(original, used)
            if replacement:
                name, candidate = replacement
                proof = await check(candidate, "TEMPLATE")
                if proof.status == Status.COMPUTATION_PASS:
                    used.add(name)
                    result, final, outcome = candidate, proof, "TEMPLATE_FALLBACK"
                    template_id = name
    final.repair_attempts = attempts
    result.verification = final
    event = dict(item_id=original.item_id, outcome=outcome, attempts=attempts, injected=injected,
                 template_id=template_id, steps=steps, final_digest=item_digest(result))
    return result, event
