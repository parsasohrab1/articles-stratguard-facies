"""Split conformal prediction with optional class-conditional (Mondrian) calibration."""
from __future__ import annotations

import numpy as np


class SplitConformal:
    """Split conformal sets.

    When class_conditional=True, each class receives its own score quantile.
    Classes with fewer than min_class_count calibration observations fall
    back to the pooled quantile; this avoids unstable tiny-class calibration.
    """

    def __init__(self, alpha: float = 0.1, class_conditional: bool = False,
                 min_class_count: int = 20):
        if not 0.0 < alpha < 1.0:
            raise ValueError("alpha must be strictly between 0 and 1")
        if min_class_count < 1:
            raise ValueError("min_class_count must be >= 1")
        self.alpha = float(alpha)
        self.class_conditional = bool(class_conditional)
        self.min_class_count = int(min_class_count)
        self.qhat: float | None = None
        self.class_qhat: dict[int, float] = {}
        self.class_counts: dict[int, int] = {}
        self.fallback_classes: list[int] = []

    def _quantile(self, scores: np.ndarray) -> float:
        """Finite-sample split-conformal quantile (higher order statistic)."""
        n = len(scores)
        if n == 0:
            return float("inf")
        k = int(np.ceil((n + 1) * (1 - self.alpha)))
        if k > n:
            return float("inf")
        return float(np.sort(scores)[k - 1])

    def fit(self, proba_cal: np.ndarray, y_cal: np.ndarray) -> "SplitConformal":
        proba_cal = np.asarray(proba_cal, dtype=float)
        y_cal = np.asarray(y_cal, dtype=int)
        if proba_cal.ndim != 2 or y_cal.ndim != 1 or len(proba_cal) != len(y_cal):
            raise ValueError("proba_cal must be 2-D and aligned with 1-D y_cal")
        if len(y_cal) == 0:
            raise ValueError("calibration data must not be empty")
        if np.any(y_cal < 0) or np.any(y_cal >= proba_cal.shape[1]):
            raise ValueError("y_cal contains a class index outside proba_cal columns")
        if not np.isfinite(proba_cal).all():
            raise ValueError("proba_cal contains non-finite values")

        scores = 1.0 - proba_cal[np.arange(len(y_cal)), y_cal]
        self.qhat = self._quantile(scores)
        self.class_qhat = {}
        self.class_counts = {}
        self.fallback_classes = []

        if self.class_conditional:
            for class_idx in range(proba_cal.shape[1]):
                class_scores = scores[y_cal == class_idx]
                count = int(len(class_scores))
                self.class_counts[class_idx] = count
                if count >= self.min_class_count:
                    self.class_qhat[class_idx] = self._quantile(class_scores)
                else:
                    self.class_qhat[class_idx] = self.qhat
                    self.fallback_classes.append(class_idx)
        return self

    def sets(self, proba: np.ndarray) -> np.ndarray:
        """Return boolean (n, K) membership; always include the argmax class."""
        if self.qhat is None:
            raise RuntimeError("fit must be called before sets")
        proba = np.asarray(proba, dtype=float)
        if proba.ndim != 2 or not np.isfinite(proba).all():
            raise ValueError("proba must be a finite 2-D array")
        if self.class_conditional and proba.shape[1] != len(self.class_qhat):
            raise ValueError("prediction class count differs from calibration class count")

        thresholds = np.full(proba.shape[1], self.qhat, dtype=float)
        if self.class_conditional:
            for class_idx, value in self.class_qhat.items():
                thresholds[class_idx] = value
        membership = (1.0 - proba) <= thresholds[None, :]
        membership[np.arange(len(proba)), proba.argmax(1)] = True
        return membership

    @property
    def calibration_info(self) -> dict:
        return {
            "method": "class_conditional" if self.class_conditional else "pooled",
            "alpha": self.alpha,
            "pooled_qhat": self.qhat,
            "class_qhat": {str(k): v for k, v in self.class_qhat.items()},
            "class_counts": {str(k): v for k, v in self.class_counts.items()},
            "fallback_classes": list(self.fallback_classes),
            "min_class_count": self.min_class_count,
        }


def coverage(sets: np.ndarray, y: np.ndarray) -> float:
    return float(sets[np.arange(len(y)), y].mean())
