"""Strict AST-whitelisted expression and answer-set parser (no exec/eval/sympify)."""

from __future__ import annotations

import ast
import math
import re
from typing import Iterable

import sympy as sp


class DSLValidationError(ValueError):
    """Raised when an expression violates typed-DSL syntax, symbol, or size bounds."""


_MAX_EXPR_LEN = 120
_MAX_AST_NODES = 64
_MAX_EXPONENT = 4
_ALLOWED_FUNCS = {"sqrt": sp.sqrt}


def _count_ast_nodes(node: ast.AST) -> int:
    return 1 + sum(_count_ast_nodes(child) for child in ast.iter_child_nodes(node))


def _insert_implicit_multiplication(expr_str: str) -> str:
    """Normalize common math notation like '2x', '4(k+3)', '(x-1)(x+2)', '^' -> '**'."""
    s = expr_str.strip().replace("−", "-").replace("²", "^2").replace("×", "*").replace("^", "**")
    if not re.fullmatch(r"[A-Za-z0-9.()+*/ \t-]+", s):
        raise DSLValidationError("Use only arithmetic expressions.")
    s = re.sub(r"(\d)([a-zA-Z(])", r"\1*\2", s)
    s = re.sub(r"(?<!sqrt)(?<=[a-zA-Z)])\(", "*(", s)
    s = re.sub(r"(\))([a-zA-Z\d])", r"\1*\2", s)
    return s


def _decimal(value: float) -> sp.Rational:
    if not math.isfinite(value) or abs(value) > 10**12:
        raise DSLValidationError("Expected a finite decimal.")
    return sp.Rational(str(value))


def _degree_bound(node: ast.AST) -> int:
    """Reject excessive powers before constructing or expanding a SymPy expression."""
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and abs(node.value) > 10**12:
            raise DSLValidationError("Numeric literal too large.")
        return 0
    if isinstance(node, ast.Name):
        return 1
    if isinstance(node, ast.BinOp):
        left, right = _degree_bound(node.left), _degree_bound(node.right)
        if isinstance(node.op, ast.Pow):
            power = node.right
            if isinstance(power, ast.UnaryOp) and isinstance(power.op, (ast.USub, ast.UAdd)):
                power = power.operand
            if not isinstance(power, ast.Constant) or type(power.value) is not int or power.value > 4:
                raise DSLValidationError("Use a small integer exponent.")
            if any(isinstance(child, ast.Pow) for child in ast.walk(node.left)):
                raise DSLValidationError("Nested powers are outside the DSL.")
            degree = left * power.value
        elif isinstance(node.op, ast.Mult):
            degree = left + right
        else:
            degree = max(left, right)
        if degree > 4:
            raise DSLValidationError("Polynomial degree exceeds 4.")
        return degree
    return max((_degree_bound(child) for child in ast.iter_child_nodes(node)), default=0)


def _eval_ast_to_sympy(node: ast.AST, allowed_symbols: set[str]) -> sp.Expr:
    if isinstance(node, ast.Expression):
        return _eval_ast_to_sympy(node.body, allowed_symbols)

    if isinstance(node, ast.Constant):
        if hasattr(node, "exact_decimal"):
            return node.exact_decimal
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            if isinstance(node.value, int):
                return sp.Integer(node.value)
            return _decimal(node.value)
        raise DSLValidationError(f"Disallowed constant type: {type(node.value).__name__}")

    if isinstance(node, ast.Name):
        if node.id not in allowed_symbols:
            raise DSLValidationError(f"Disallowed symbol '{node.id}'. Allowed: {sorted(allowed_symbols)}")
        return sp.Symbol(node.id, real=True)

    if isinstance(node, ast.UnaryOp):
        operand = _eval_ast_to_sympy(node.operand, allowed_symbols)
        if isinstance(node.op, ast.UAdd):
            return operand
        if isinstance(node.op, ast.USub):
            return -operand
        raise DSLValidationError(f"Disallowed unary operator: {type(node.op).__name__}")

    if isinstance(node, ast.BinOp):
        left = _eval_ast_to_sympy(node.left, allowed_symbols)
        right = _eval_ast_to_sympy(node.right, allowed_symbols)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            if right.free_symbols or right.is_zero is not False:
                raise DSLValidationError("Denominator must be a nonzero constant.")
            return left / right
        if isinstance(node.op, ast.Pow):
            if not right.is_Integer or abs(int(right)) > _MAX_EXPONENT:
                raise DSLValidationError(f"Exponent must be an integer with |exp| <= {_MAX_EXPONENT}.")
            if right < 0 and (left.free_symbols or left.is_zero is not False):
                raise DSLValidationError("Negative powers require a nonzero constant.")
            return left**right
        raise DSLValidationError(f"Disallowed binary operator: {type(node.op).__name__}")

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _ALLOWED_FUNCS:
            raise DSLValidationError("Only sqrt(...) function call is permitted.")
        if node.keywords or len(node.args) != 1:
            raise DSLValidationError("sqrt(...) takes exactly one positional argument.")
        arg = _eval_ast_to_sympy(node.args[0], allowed_symbols)
        if arg.free_symbols or arg.is_nonnegative is not True:
            raise DSLValidationError("sqrt requires a nonnegative real constant.")
        return _ALLOWED_FUNCS[node.func.id](arg)

    raise DSLValidationError(f"Disallowed AST construct: {type(node).__name__}")


def parse_safe_expr(raw: int | float | str, allowed_symbols: Iterable[str] = ()) -> sp.Expr:
    """Parse an arithmetic/polynomial expression via strict AST whitelist."""
    if isinstance(raw, bool):
        raise DSLValidationError("Boolean values are not valid numeric/algebraic expressions.")
    if isinstance(raw, int):
        if abs(raw) > 10**12:
            raise DSLValidationError("Numeric literal too large.")
        return sp.Integer(raw)
    if isinstance(raw, float):
        return _decimal(raw)

    text = str(raw).strip()
    if not text or len(text) > _MAX_EXPR_LEN:
        raise DSLValidationError(f"Expression length must be 1..{_MAX_EXPR_LEN} chars.")
    normalized = _insert_implicit_multiplication(text)
    try:
        tree = ast.parse(normalized, mode="eval")
    except SyntaxError as exc:
        raise DSLValidationError(f"Invalid expression syntax: {text}") from exc

    if _count_ast_nodes(tree) > _MAX_AST_NODES:
        raise DSLValidationError(f"Expression exceeds AST complexity cap ({_MAX_AST_NODES} nodes).")

    # Preserve the digits typed by the student instead of rounding via Python floats.
    for literal in ast.walk(tree):
        if isinstance(literal, ast.Constant) and type(literal.value) is float:
            digits = ast.get_source_segment(normalized, literal)
            if not re.fullmatch(r"(?:\d+\.\d*|\.\d+)", digits):
                raise DSLValidationError("Expected a plain decimal.")
            literal.exact_decimal = sp.Rational(digits)
            if literal.exact_decimal > 10**12:
                raise DSLValidationError("Numeric literal too large.")
    _degree_bound(tree)
    return _eval_ast_to_sympy(tree, set(allowed_symbols))


def _signed_pair(text: str) -> set[sp.Expr]:
    if not re.fullmatch(r"\s*(?:\d+(?:\.\d+)?|sqrt\(\d+\))(?:/\d+)?\s*", text):
        raise DSLValidationError("Write both values separately for a compound expression.")
    value = parse_safe_expr(text)
    return {-value, value}


def parse_root_list(raw: str, allowed_symbols: Iterable[str] = ()) -> set[sp.Expr] | None:
    """Parse root answers like 'x = 2, -3', '{2, -3}', or 'no real roots'."""
    text = raw.strip().lower()
    if text in {"no real roots", "none", "no real solution", "no real solutions", "empty"}:
        return set()
    if len(text) > 260:
        raise DSLValidationError("Root answer too long.")
    cleaned = re.sub(r"^x\s*=\s*", "", text)
    if cleaned.startswith("±"):
        return _signed_pair(cleaned[1:])
    for opening, closing in (("{", "}"), ("[", "]"), ("(", ")")):
        if cleaned.startswith(opening) and cleaned.endswith(closing):
            depth = 0
            for i, char in enumerate(cleaned):
                depth += (char == opening) - (char == closing)
                if depth == 0:
                    if i == len(cleaned) - 1:
                        cleaned = cleaned[1:-1]
                    break
    parts = re.split(r"\s*(?:,|;|\bor\b)\s*", cleaned)
    if len(parts) > 2 or any(not p.strip() for p in parts):
        raise DSLValidationError("Expected one or two roots.")
    roots = set()
    for part in parts:
        root = parse_safe_expr(re.sub(r"^x\s*=\s*", "", part.strip()), allowed_symbols)
        if root.is_real is not True or root.is_finite is not True:
            raise DSLValidationError("Only finite real roots are supported.")
        roots.add(sp.simplify(root))
    return roots


def _parse_single_comparison(clause: str, symbol: sp.Symbol) -> sp.Set:
    """Parse a single comparison or chained inequality like '-2 < k < 6' into a SymPy Set."""
    normalized = clause.strip().replace("≤", "<=").replace("≥", ">=").replace("≠", "!=")
    tokens = re.split(r"\s*(<=|>=|!=|<|>|=)\s*", normalized)
    if len(tokens) == 3:
        left_s, op, right_s = tokens
        left = parse_safe_expr(left_s, {symbol.name})
        right = parse_safe_expr(right_s, {symbol.name})
        return _relational_to_set(left, op, right, symbol)
    if len(tokens) == 5:
        a_s, op1, b_s, op2, c_s = tokens
        a = parse_safe_expr(a_s, {symbol.name})
        b = parse_safe_expr(b_s, {symbol.name})
        c = parse_safe_expr(c_s, {symbol.name})
        return _relational_to_set(a, op1, b, symbol).intersect(
            _relational_to_set(b, op2, c, symbol)
        )
    raise DSLValidationError(f"Unsupported inequality clause: {clause}")


def _relational_to_set(left: sp.Expr, op: str, right: sp.Expr, symbol: sp.Symbol) -> sp.Set:
    if op == "<":
        rel = sp.Lt(left, right)
    elif op == "<=":
        rel = sp.Le(left, right)
    elif op == ">":
        rel = sp.Gt(left, right)
    elif op == ">=":
        rel = sp.Ge(left, right)
    elif op == "=":
        rel = sp.Eq(left, right)
    elif op == "!=":
        return sp.S.Reals - sp.solveset(sp.Eq(left, right), symbol, domain=sp.S.Reals)
    else:
        raise DSLValidationError(f"Unsupported operator: {op}")
    return sp.solveset(rel, symbol, domain=sp.S.Reals)


def parse_real_condition_to_set(raw: str, param_name: str) -> sp.Set:
    """Parse union/intersection conditions like 'k < -2 or k > 6' into a SymPy Set."""
    symbol = sp.Symbol(param_name, real=True)
    text = raw.strip()
    symmetric = re.fullmatch(rf"(?:{re.escape(param_name)}\s*=\s*)?±(.+)", text)
    if symmetric:
        return sp.FiniteSet(*_signed_pair(symmetric[1]))
    if text.lower() in {"all real numbers", "r", "real"}:
        return sp.S.Reals
    if text.lower() in {"no real values", "empty", "none"}:
        return sp.EmptySet

    if len(text) > 300 or len(re.findall(r"\b(?:or|and)\b", text, re.I)) > 5:
        raise DSLValidationError("Condition too complex.")
    or_parts = re.split(r"\s+\bor\b\s+", text, flags=re.IGNORECASE)
    union_set: sp.Set = sp.EmptySet
    for or_part in or_parts:
        and_parts = re.split(r"\s+\band\b\s+", or_part.strip(), flags=re.IGNORECASE)
        inter_set: sp.Set = sp.S.Reals
        for clause in and_parts:
            inter_set = inter_set.intersect(_parse_single_comparison(clause, symbol))
        union_set = union_set.union(inter_set)
    return union_set
