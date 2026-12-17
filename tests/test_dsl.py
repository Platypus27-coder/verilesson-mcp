"""Tests for strict AST-whitelisted Typed DSL parser (V3 security gate)."""

from __future__ import annotations

import pytest
import sympy as sp

from verifier.dsl import (
    DSLValidationError,
    parse_real_condition_to_set,
    parse_root_list,
    parse_safe_expr,
)


def test_parse_safe_expr_valid() -> None:
    expr = parse_safe_expr("k^2 - 4(k + 3)", {"k"})
    k = sp.Symbol("k", real=True)
    assert sp.simplify(expr - (k**2 - 4 * k - 12)) == 0


@pytest.mark.parametrize(
    "malicious",
    [
        "__import__('os').system('echo pwn')",
        "open('secret.txt').read()",
        "exec('x=1')",
        "eval('1+1')",
        "x**999999",
        "unknown_var + 1",
        "abs(-1)",
    ],
)
def test_parse_safe_expr_rejects_arbitrary_code_and_bounds(malicious: str) -> None:
    with pytest.raises(DSLValidationError):
        parse_safe_expr(malicious, {"x", "k"})


def test_parse_real_condition_compound_or() -> None:
    s1 = parse_real_condition_to_set("k < -2 or k > 6", "k")
    s2 = parse_real_condition_to_set("k > 6 or k < -2", "k")
    assert s1 == s2


def test_parse_root_list() -> None:
    roots = parse_root_list("x = 2, -3")
    assert roots == {sp.Integer(2), sp.Integer(-3)}
    assert parse_root_list("no real roots") == set()
