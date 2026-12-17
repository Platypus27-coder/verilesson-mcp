"""Independent SymPy domain solver for HKDSE Compulsory Part Unit 1 (Quadratic Equations)."""

from __future__ import annotations

import sympy as sp

from pydantic import ValidationError

from schemas.assessment import PARAMETERS, ItemSpec, VerificationProof
from schemas.evidence import VerificationGateStatus
from verifier.dsl import (
    DSLValidationError,
    parse_real_condition_to_set,
    parse_root_list,
    parse_safe_expr,
)


def _canonical_nature_label(raw: str) -> str | None:
    text = " ".join(raw.casefold().replace("non-real", "nonreal").split()).rstrip(".")
    if text in {"two distinct real roots", "two unequal real roots", "2 distinct real roots"}:
        return "two_distinct_real_roots"
    if text in {"one repeated real root", "one real double root", "two equal real roots",
                "one double real root", "one repeated root", "one real root"}:
        return "one_repeated_real_root"
    if text in {"no real roots", "two nonreal roots", "two distinct nonreal roots"}:
        return "no_real_roots"
    if text == "infinitely many real roots":
        return "infinitely_many"
    return None


def parse_equation(answer: str) -> sp.Poly:
    x = sp.Symbol("x", real=True)
    lhs, sep, rhs = answer.partition("=")
    expr = parse_safe_expr(lhs, {"x"}) - (parse_safe_expr(rhs, {"x"}) if sep else 0)
    poly = sp.Poly(expr, x)
    if poly.degree() != 2:
        raise DSLValidationError("Expected a quadratic equation.")
    return poly


def verify_quadratic_item(item: ItemSpec) -> VerificationProof:
    """Deterministically verify an ItemSpec within the quadratic typed-DSL domain."""
    if item.item_type == "freeform_open_ended":
        return VerificationProof(
            status=VerificationGateStatus.UNSUPPORTED,
            dsl_type=item.item_type,
            failure_reasons=["Freeform open-ended items cannot be formally proven by SymPy DSL."],
        )

    try:
        PARAMETERS[item.item_type].model_validate(item.parameters)
        if item.item_type == "quadratic_solve_roots":
            return _verify_solve_roots(item)
        if item.item_type == "quadratic_discriminant_value":
            return _verify_discriminant_value(item)
        if item.item_type == "quadratic_nature_of_roots":
            return _verify_nature_of_roots(item)
        if item.item_type == "quadratic_parameter_root_count":
            return _verify_parameter_root_count(item)
        if item.item_type == "quadratic_form_equation_from_roots":
            return _verify_form_equation(item)
    except (DSLValidationError, ValidationError) as exc:
        return VerificationProof(
            status=VerificationGateStatus.COMPUTATION_FAIL,
            dsl_type=item.item_type,
            failure_reasons=[f"DSL validation error: {exc}"],
        )
    except Exception as exc:
        return VerificationProof(
            status=VerificationGateStatus.UNSUPPORTED,
            dsl_type=item.item_type,
            failure_reasons=[f"Solver could not process item safely: {exc}"],
        )

    return VerificationProof(
        status=VerificationGateStatus.UNSUPPORTED,
        dsl_type=item.item_type,
        failure_reasons=[f"Unsupported item_type: {item.item_type}"],
    )


def _verify_solve_roots(item: ItemSpec) -> VerificationProof:
    p = item.parameters
    a = parse_safe_expr(p["a"])
    b = parse_safe_expr(p["b"])
    c = parse_safe_expr(p["c"])
    if sp.simplify(a) == 0:
        return VerificationProof(
            status=VerificationGateStatus.COMPUTATION_FAIL,
            dsl_type=item.item_type,
            failure_reasons=["Coefficient a must be non-zero for a quadratic equation."],
        )

    x = sp.Symbol("x", real=True)
    domain = str(p.get("domain", "real")).lower()
    if domain != "real":
        return VerificationProof(
            status=VerificationGateStatus.UNSUPPORTED,
            dsl_type=item.item_type,
            failure_reasons=[f"Domain '{domain}' is outside P0 real-root solver scope."],
        )

    disc = sp.simplify(b**2 - 4 * a * c)
    if disc < 0:
        true_roots: set[sp.Expr] = set()
        computed_str = "no real roots"
    else:
        sols = sp.solve(a * x**2 + b * x + c, x)
        true_roots = {sp.simplify(s) for s in sols}
        computed_str = ", ".join(sorted((str(r) for r in true_roots)))

    proposed_roots = parse_root_list(item.proposed_answer)
    if proposed_roots is None:
        return VerificationProof(
            status=VerificationGateStatus.COMPUTATION_FAIL,
            dsl_type=item.item_type,
            computed_answer=computed_str,
            failure_reasons=[f"Could not parse proposed_answer '{item.proposed_answer}' as roots."],
        )

    if len(proposed_roots) != len(true_roots) or not all(
        any(sp.simplify(pr - tr) == 0 for tr in true_roots) for pr in proposed_roots
    ):
        return VerificationProof(
            status=VerificationGateStatus.COMPUTATION_FAIL,
            dsl_type=item.item_type,
            computed_answer=computed_str,
            failure_reasons=[
                f"Root mismatch: proposed='{item.proposed_answer}', computed='{computed_str}'."
            ],
        )

    return VerificationProof(
        status=VerificationGateStatus.COMPUTATION_PASS,
        dsl_type=item.item_type,
        computed_answer=computed_str,
        checks_passed=["a_nonzero", "real_domain_roots_exact_match"],
    )


def _verify_discriminant_value(item: ItemSpec) -> VerificationProof:
    p = item.parameters
    allowed = {str(p.get("param", "k"))}
    a = parse_safe_expr(p["a"], allowed)
    b = parse_safe_expr(p["b"], allowed)
    c = parse_safe_expr(p["c"], allowed)
    if a.is_zero is not False:
        raise DSLValidationError("Leading coefficient must be known to be nonzero.")
    disc = sp.expand(b**2 - 4 * a * c)
    proposed = parse_safe_expr(item.proposed_answer, allowed)
    if sp.simplify(disc - proposed) != 0:
        return VerificationProof(
            status=VerificationGateStatus.COMPUTATION_FAIL,
            dsl_type=item.item_type,
            computed_answer=str(disc),
            failure_reasons=[f"Discriminant mismatch: proposed='{proposed}', computed='{disc}'."],
        )
    return VerificationProof(
        status=VerificationGateStatus.COMPUTATION_PASS,
        dsl_type=item.item_type,
        computed_answer=str(disc),
        checks_passed=["discriminant_algebraic_equivalence"],
    )


def _verify_nature_of_roots(item: ItemSpec) -> VerificationProof:
    p = item.parameters
    a = parse_safe_expr(p["a"])
    b = parse_safe_expr(p["b"])
    c = parse_safe_expr(p["c"])
    if sp.simplify(a) == 0:
        return VerificationProof(
            status=VerificationGateStatus.COMPUTATION_FAIL,
            dsl_type=item.item_type,
            failure_reasons=["Coefficient a must be non-zero."],
        )
    disc = sp.simplify(b**2 - 4 * a * c)
    if disc > 0:
        expected = "two_distinct_real_roots"
        label = "Two distinct real roots"
    elif disc == 0:
        expected = "one_repeated_real_root"
        label = "One repeated real root"
    else:
        expected = "no_real_roots"
        label = "No real roots"

    got = _canonical_nature_label(item.proposed_answer)
    if got != expected:
        return VerificationProof(
            status=VerificationGateStatus.COMPUTATION_FAIL,
            dsl_type=item.item_type,
            computed_answer=f"{label} (Delta={disc})",
            failure_reasons=[
                f"Nature of roots mismatch: proposed='{item.proposed_answer}', expected='{label}'."
            ],
        )
    return VerificationProof(
        status=VerificationGateStatus.COMPUTATION_PASS,
        dsl_type=item.item_type,
        computed_answer=f"{label} (Delta={disc})",
        checks_passed=["a_nonzero", "discriminant_sign_classification"],
    )


def _format_set(values: sp.Set, param: str) -> str | None:
    """Represent solver output in our condition grammar without parsing SymPy strings."""
    if values == sp.S.Reals:
        return "all real numbers"
    if values == sp.EmptySet:
        return "no real values"
    if isinstance(values, sp.FiniteSet):
        return " or ".join(f"{param} = {v}" for v in values)
    if isinstance(values, sp.Interval):
        left = "<" if values.left_open else "<="
        right = "<" if values.right_open else "<="
        if values.start == -sp.oo:
            return f"{param} {right} {values.end}"
        if values.end == sp.oo:
            return f"{param} {'>' if values.left_open else '>='} {values.start}"
        return f"{values.start} {left} {param} {right} {values.end}"
    if isinstance(values, sp.Union):
        parts = [_format_set(part, param) for part in values.args]
        return " or ".join(parts) if all(parts) else None
    return None


def _verify_parameter_root_count(item: ItemSpec) -> VerificationProof:
    p = item.parameters
    param_name = str(p.get("param", "k"))
    param_sym = sp.Symbol(param_name, real=True)
    a = parse_safe_expr(p["a"], {param_name})
    b = parse_safe_expr(p["b"], {param_name})
    c = parse_safe_expr(p["c"], {param_name})

    disc = sp.expand(b**2 - 4 * a * c)
    req_roots = p.get("required_distinct_real_roots")
    condition_kind = p.get("condition")
    counts = {"two_distinct_real_roots": 2, "one_repeated_real_root": 1, "no_real_roots": 0}
    if a.is_zero is True:
        raise DSLValidationError("Leading coefficient cannot be identically zero.")
    if sp.Poly(disc, param_sym).degree() > 2:
        raise DSLValidationError("Only linear and quadratic discriminant conditions are supported.")
    if req_roots is not None and condition_kind is not None and counts.get(condition_kind) != req_roots:
        raise DSLValidationError("Conflicting root conditions.")
    if req_roots == 2 or condition_kind == "two_distinct_real_roots":
        rel = sp.Gt(disc, 0)
    elif req_roots == 1 or condition_kind == "one_repeated_real_root":
        rel = sp.Eq(disc, 0)
    elif req_roots == 0 or condition_kind == "no_real_roots":
        rel = sp.Lt(disc, 0)
    elif condition_kind == "has_real_roots":
        rel = sp.Ge(disc, 0)
    else:
        return VerificationProof(
            status=VerificationGateStatus.UNSUPPORTED,
            dsl_type=item.item_type,
            failure_reasons=["Missing or unsupported root count condition."],
        )

    expected_set = sp.solveset(rel, param_sym, domain=sp.S.Reals)
    # Enforce quadratic leading coefficient a != 0 when a depends on param (or is 0).
    a_zero_set = sp.solveset(sp.Eq(a, 0), param_sym, domain=sp.S.Reals)
    expected_set = expected_set - a_zero_set

    proposed_set = parse_real_condition_to_set(item.proposed_answer, param_name)
    if expected_set != proposed_set:
        return VerificationProof(
            status=VerificationGateStatus.COMPUTATION_FAIL,
            dsl_type=item.item_type,
            computed_answer=str(expected_set),
            suggested_answer=_format_set(expected_set, param_name),
            failure_reasons=[
                f"Parameter solution set mismatch: proposed={proposed_set}, expected={expected_set}."
            ],
        )

    return VerificationProof(
        status=VerificationGateStatus.COMPUTATION_PASS,
        dsl_type=item.item_type,
        computed_answer=str(expected_set),
        suggested_answer=_format_set(expected_set, param_name),
        checks_passed=["leading_coeff_nonzero_excluded", "exact_real_solution_set_match"],
    )


def _verify_form_equation(item: ItemSpec) -> VerificationProof:
    p = item.parameters
    r1 = parse_safe_expr(p["r1"])
    r2 = parse_safe_expr(p["r2"])
    leading = parse_safe_expr(p.get("leading_coeff", 1))
    if sp.simplify(leading) == 0:
        return VerificationProof(
            status=VerificationGateStatus.COMPUTATION_FAIL,
            dsl_type=item.item_type,
            failure_reasons=["leading_coeff cannot be 0."],
        )
    x = sp.Symbol("x", real=True)
    expected_poly = sp.expand(leading * (x - r1) * (x - r2))

    proposed_poly = parse_equation(item.proposed_answer)
    expected = sp.Poly(expected_poly, x)
    same_roots = all(sp.simplify(u - v) == 0 for u, v in zip(
        proposed_poly.monic().all_coeffs(), expected.monic().all_coeffs()
    ))
    same_leading = "leading_coeff" not in p or sp.simplify(proposed_poly.LC() - leading) == 0
    if not same_roots or not same_leading:
        return VerificationProof(
            status=VerificationGateStatus.COMPUTATION_FAIL,
            dsl_type=item.item_type,
            computed_answer=f"{expected_poly} = 0",
            failure_reasons=[
                f"Equation violates the required leading coefficient or roots ({r1}, {r2}): got '{item.proposed_answer}'."
            ],
        )

    return VerificationProof(
        status=VerificationGateStatus.COMPUTATION_PASS,
        dsl_type=item.item_type,
        computed_answer=f"{expected_poly} = 0",
        checks_passed=["roots_polynomial_equivalence"],
    )
