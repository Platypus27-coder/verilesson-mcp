"""Common contract for tasks that can be rendered and solved locally."""
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

import sympy as sp


@dataclass(frozen=True)
class Task:
    arity: int
    question: str
    compute: Callable[..., int | Fraction | sp.Expr | sp.Set]
    method: str
    condition: bool = False
    valid: Callable[..., bool] | None = None
    display: Callable[..., tuple] | None = None
