"""Referral policies (SRS FR-05 and the section-4 idea): by conformal set size, and cost-aware (expected stratigraphic error cost).

Cost matrix: unit cost for any confusion; `boundary_cost` times higher when the confusion crosses the reservoir / non-reservoir boundary
(`reservoir` = set of class indices considered reservoir facies). Both the default reservoir set and the cost factor are USER CHOICES, not calibrated.
"""

from __future__ import annotations

from typing import Iterable, Optional

import numpy as np


def cost_matrix(k: int, reservoir: Iterable[int] = (), boundary_cost: float = 3.0) -> np.ndarray:
    c = 1.0 - np.eye(k)
    res = np.zeros(k, dtype=bool)
    res[list(reservoir)] = True
    cross = res[:, None] != res[None, :]
    c[cross] *= boundary_cost
    return c


def expected_cost(p: np.ndarray, sets: np.ndarray, pred: np.ndarray, cost: np.ndarray) -> np.ndarray:
    """Expected confusion cost of the chosen label if the truth is distributed as the classifier probabilities restricted to the conformal set."""
    q = np.where(sets, p, 0.0)
    q = q / np.clip(q.sum(axis=1, keepdims=True), 1e-12, None)
    return np.sum(q * cost[pred], axis=1)


def refer_by_size(sets: np.ndarray, max_set: int = 2) -> np.ndarray:
    return sets.sum(axis=1) > max_set


def refer_by_cost(p, sets, pred, cost, threshold: float) -> np.ndarray:
    return expected_cost(p, sets, pred, cost) > threshold


def threshold_for_rate(scores: np.ndarray, rate: float) -> float:
    """Threshold so that about `rate` of the scores are strictly above it (used to compare policies at a matched referral rate)."""
    return float(np.quantile(scores, 1.0 - rate))
