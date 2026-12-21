"""Zero-dependency pytest compatibility shim for standalone Python 3.11 execution."""

from __future__ import annotations

from contextlib import contextmanager
import math
from typing import Any, Iterator, Tuple, Type


class _ApproxValue:
    def __init__(self, expected: float, rel: float = 1e-6, abs: float = 1e-12):
        self.expected = float(expected)
        self.rel = float(rel)
        self.abs_tol = float(abs)

    def __eq__(self, actual: Any) -> bool:
        try:
            a = float(actual)
        except (TypeError, ValueError):
            return False
        if math.isnan(a) and math.isnan(self.expected):
            return True
        tol = max(self.abs_tol, self.rel * max(abs(self.expected), abs(a)))
        return abs(a - self.expected) <= tol

    def __repr__(self) -> str:
        return f"approx({self.expected})"


def approx(expected: float, rel: float = 1e-6, abs: float = 1e-12) -> _ApproxValue:
    return _ApproxValue(expected, rel=rel, abs=abs)


@contextmanager
def raises(exc_type: Type[BaseException] | Tuple[Type[BaseException], ...]) -> Iterator[None]:
    try:
        yield
    except exc_type:
        return
    except Exception as other:
        raise AssertionError(f"Expected {exc_type}, got {type(other).__name__}: {other}") from other
    raise AssertionError(f"Expected {exc_type} to be raised, nothing raised")
