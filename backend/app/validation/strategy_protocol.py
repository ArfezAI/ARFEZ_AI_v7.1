"""ARFEZ AI v7.1 — P1-3 Fold-Scoped Fit/Predict Strategy Protocol."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Sequence


class LookaheadError(RuntimeError):
    """Raised if a strategy attempts to access OOS/future observations during fit()."""


class FoldStrategy(ABC):
    """Contract enforcing fresh per-fold fit() on purged IS data and causal predict() on feature-only OOS data."""

    @abstractmethod
    def fit(self, train_rows: Sequence[Dict[str, Any]], *, is_cutoff_date: str) -> None:
        """Fit scalers, features, and parameters using ONLY train_rows (<= is_cutoff_date)."""

    @abstractmethod
    def predict(self, test_features: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate causal forecasts/positions from allowlisted OOS features only.

        Realized returns/labels (raw_return, total_return, forward_return, label, y, etc.)
        are strictly stripped before calling predict(). Strategies must emit causal
        signals (e.g. 'position', 'signal', or 'weight'), never realized 'net_return'.
        """

    @abstractmethod
    def get_artifact_fingerprint(self) -> str:
        """Return deterministic SHA-256 fingerprint of learned fold parameters/state."""

    def get_learned_parameters(self) -> Dict[str, Any] | None:
        """Return structured finite numeric parameters learned during fit(), or None if unsupported.

        Strategies that do not expose verifiable learned numeric parameters are marked
        UNVERIFIED (retrained_per_fold=False) by WalkForwardRunner.
        """
        return None
