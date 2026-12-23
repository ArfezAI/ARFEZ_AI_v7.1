"""ARFEZ AI v7.1 — P1-3 Fold-Scoped Fit/Predict Strategy Protocol."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Sequence


class LookaheadError(RuntimeError):
    """Raised if a strategy attempts to access OOS/future observations during fit()."""


class FoldStrategy(ABC):
    """Contract enforcing fresh per-fold fit() on purged IS data and causal predict() on OOS data."""

    @abstractmethod
    def fit(self, train_rows: Sequence[Dict[str, Any]], *, is_cutoff_date: str) -> None:
        """Fit scalers, features, and parameters using ONLY train_rows (<= is_cutoff_date)."""

    @abstractmethod
    def predict(self, test_rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate predictions/returns causally for test_rows without mutating learned fit state."""

    @abstractmethod
    def get_artifact_fingerprint(self) -> str:
        """Return deterministic SHA-256 fingerprint of learned fold parameters/state."""
