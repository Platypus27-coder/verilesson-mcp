"""Shared answer semantics for verification and interactive grading."""
from __future__ import annotations

import hashlib
import json
import re

import sympy as sp

from schemas.assessment import ItemSpec, VerificationProof
from schemas.evidence import VerificationGateStatus as Status
from verifier.dsl import DSLValidationError, parse_real_condition_to_set, parse_root_list, parse_safe_expr
from verifier.quadratic import _canonical_nature_label, parse_equation, verify_quadratic_item
from topics.numeric import TASKS, evaluate_task, format_answer


def digest(data: object) -> str:
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def item_digest(item: ItemSpec) -> str:
    return digest(item.model_dump(mode="json", exclude={"verification"}))


def _normalize(item: ItemSpec, answer: str):
    param = str(item.parameters.get("param", "k"))
    match item.item_type:
        case "topic_numeric":
            if TASKS[item.parameters["skill"]].condition:
                return parse_real_condition_to_set(answer, "x")
            return parse_safe_expr(answer)
        case "quadratic_solve_roots":
            return sp.FiniteSet(*parse_root_list(answer))
        case "quadratic_discriminant_value":
            return sp.expand(parse_safe_expr(answer, {param}))
        case "quadratic_nature_of_roots":
            label = _canonical_nature_label(answer)
            if label is None:
                raise DSLValidationError("Unrecognised classification of roots.")
            return label
        case "quadratic_parameter_root_count":
            return parse_real_condition_to_set(answer, param)
        case "quadratic_form_equation_from_roots":
            poly = parse_equation(answer)
            if "leading_coeff" not in item.parameters and not re.search(r"\bmonic\b", item.question_text, re.I):
                poly = poly.monic()
            return tuple(sp.simplify(v) for v in poly.all_coeffs())
    raise DSLValidationError("Unsupported response type.")


def _same(left, right) -> bool:
    if isinstance(left, sp.Expr) and isinstance(right, sp.Expr):
        return sp.simplify(left - right) == 0
    return left == right


def _check_question(item: ItemSpec) -> None:
    """Compare an explicit equation in the P0 English template with its coefficients."""
    text = item.question_text.replace("²", "^2").replace("−", "-").replace("**", "^")
    if not text.strip():
        raise DSLValidationError("Missing question text.")
    if re.match(r"^solve\b(?!\s+for\s+[a-wyz]\b)", text, re.I) and item.item_type != "quadratic_solve_roots":
        raise DSLValidationError("The question asks for roots but the answer type differs.")
    if re.search(r"\b(?:compute|calculate|find|determine|what is) (?:the )?(?:value of (?:the )?)?discriminant\b",
                 text, re.I) and item.item_type != "quadratic_discriminant_value":
        raise DSLValidationError("The question asks for a discriminant but the answer type differs.")
    if item.item_type == "quadratic_form_equation_from_roots":
        given = re.search(r"\broots\s+(?:are\s+)?([-+\d./]+)\s*(?:,|and)\s*([-+\d/]+(?:\.\d+)?)", text, re.I)
        if given:
            roots = {parse_safe_expr(item.parameters[k]) for k in ("r1", "r2")}
            if {parse_safe_expr(given[1]), parse_safe_expr(given[2])} != roots:
                raise DSLValidationError("Displayed roots differ from the parameters.")
        if re.search(r"\bmonic\b", text, re.I) and parse_equation(item.proposed_answer).LC() != 1:
            raise DSLValidationError("The displayed task requires a monic equation.")
        return
    if not re.search(r"x\s*\^\s*2", text):
        if "=" in text:
            raise DSLValidationError("Expected a quadratic equation in the displayed question.")
        return  # The proof covers parameters only. A human reviews prose before release.
    p = item.parameters
    param = str(p.get("param", "k"))
    allowed = {"x", param}
    lhs, _, rhs = text.partition("=")
    if text.count("=") != 1 or not re.match(
        r"^\s*0(?:\s*(?:[.?!,;]|$)|\s+(?:has|without|for|to|in|over|when|by factoring|by factori[sz]ation|using|by the quadratic formula)\b)",
        rhs, re.I
    ):
        raise DSLValidationError("Use a single explicit quadratic equation ending in = 0.")
    if re.match(r"^\s*0\s*[.,]\s*\d", rhs):
        raise DSLValidationError("The right hand side must be zero.")
    expr = re.search(rf"(?<!\w)([0-9x{param}().+*/^\s-]*x\s*\^\s*2[0-9x{param}().+*/^\s-]*)$", lhs)
    if not expr:
        raise DSLValidationError("Cannot read the displayed quadratic.")
    x = sp.Symbol("x", real=True)
    shown = parse_safe_expr(expr[1].replace(param + "x", param + "*x"), allowed)
    a, b, c = (parse_safe_expr(p[key], {param}) for key in "abc")
    if sp.expand(shown - (a*x**2 + b*x + c)) != 0:
        raise DSLValidationError("Displayed equation differs from the parameters.")
    if item.item_type == "quadratic_parameter_root_count":
        stated = re.search(r"\b(two distinct (?:real )?roots|one (?:(?:repeated|distinct|double) )?real root|"
                           r"a (?:repeated|double) (?:real )?root|no real roots|two equal (?:real )?roots)\b", text, re.I)
        if stated:
            requested = p.get("required_distinct_real_roots")
            if requested is None:
                requested = {"two_distinct_real_roots": 2, "one_repeated_real_root": 1,
                             "no_real_roots": 0}.get(p.get("condition"))
            phrase = stated[1].lower()
            expected = 2 if phrase.startswith("two distinct") else 0 if phrase.startswith("no") else 1
            if requested != expected:
                raise DSLValidationError("Displayed root count differs from the parameters.")


def _verify_topic_item(item: ItemSpec) -> VerificationProof:
    proof = VerificationProof(status=Status.COMPUTATION_FAIL, dsl_type=item.item_type,
                              solver_engine="exact_numeric")
    try:
        stem, expected, _ = evaluate_task(item.parameters)
        if item.question_text != stem:
            raise DSLValidationError("Displayed task differs from its registered inputs.")
        proof.checks_passed.append("registered_stem")
        proof.computed_answer = format_answer(expected)
        if not _same(_normalize(item, item.proposed_answer), expected):
            raise DSLValidationError("Proposed answer differs from the exact result.")
        proof.status = Status.COMPUTATION_PASS
    except (ValueError, TypeError, ArithmeticError, NotImplementedError) as exc:
        proof.failure_reasons.append(str(exc))
    return proof


def verify_stem_item(item: ItemSpec) -> VerificationProof:
    """Recompute from the current content, including all options. Ignore supplied proof."""
    proof = _verify_topic_item(item) if item.item_type == "topic_numeric" else verify_quadratic_item(item)
    proof.item_digest = item_digest(item)
    if proof.status != Status.COMPUTATION_PASS:
        return proof
    try:
        if item.item_type != "topic_numeric":
            _check_question(item)
        if item.options is not None:
            proof.checks_passed.append("ready_for_option_checks")
            if not 2 <= len(item.options) <= 8:
                raise DSLValidationError("Expected 2 to 8 options.")
            answer = _normalize(item, item.proposed_answer)
            options = [_normalize(item, opt) for opt in item.options]
            proof.duplicate_option_indices = [
                i for i, opt in enumerate(options) if any(_same(opt, prev) for prev in options[:i])
            ]
            if proof.duplicate_option_indices:
                raise DSLValidationError("Duplicate or equivalent options.")
            if sum(_same(answer, opt) for opt in options) != 1:
                raise DSLValidationError("Exactly one option must match the verified answer.")
            proof.checks_passed.append("mcq_unique_valid_distractors")
    except (ValueError, TypeError, ArithmeticError, NotImplementedError) as exc:
        proof.status = Status.COMPUTATION_FAIL
        proof.failure_reasons.append(str(exc))
    return proof


def grade_response(item: ItemSpec, response: str) -> dict:
    proof = verify_stem_item(item)
    result = {"item_id": item.item_id, "item_digest": proof.item_digest,
              "is_correct": None, "graded": False}
    if proof.status != Status.COMPUTATION_PASS:
        return {**result, "status": proof.status.value, "feedback": "Item requires review."}
    answer = response.strip()
    try:
        if item.options and re.fullmatch(r"[A-H]", answer.upper()):
            index = ord(answer.upper()) - ord("A")
            if index >= len(item.options):
                raise DSLValidationError("Unknown option.")
            answer = item.options[index]
        correct = _same(_normalize(item, answer), _normalize(item, item.proposed_answer))
    except (ValueError, TypeError, ArithmeticError, NotImplementedError):
        return {**result, "status": "INVALID_RESPONSE", "feedback": "Check your answer format."}
    feedback = item.feedback_correct if correct else item.feedback_incorrect
    return {**result, "graded": True, "is_correct": correct, "status": proof.status.value,
            "expected_answer": item.proposed_answer, "feedback": feedback or proof.computed_answer}
