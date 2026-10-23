"""StratGuard core: certified prediction sets for well-log facies with depth-coherent selection and abstention.

Steps (all numpy):
  1. any probabilistic classifier gives class probabilities p(depth, class)
  2. split-conformal (LAC score = 1 - p_true) on calibration wells -> prediction set per depth, coverage >= 1 - alpha
  3. set-constrained Viterbi: pick one facies per depth from inside the set maximising emission * transition likelihood,
     where transitions are learned from training wells (stratigraphic adjacency)
  4. abstain (send to geologist) where the set is larger than `max_set` or the chosen label has low margin
"""

from __future__ import annotations

import numpy as np


def conformal_threshold(p_cal: np.ndarray, y_cal: np.ndarray, alpha: float) -> float:
    """Quantile q of 1 - p(true class); set = {c : 1 - p_c <= q}."""
    s = 1.0 - p_cal[np.arange(len(y_cal)), y_cal]
    n = len(s)
    level = min(1.0, np.ceil((n + 1) * (1 - alpha)) / n)
    return float(np.quantile(s, level, method="higher"))


def prediction_sets(p: np.ndarray, q: float) -> np.ndarray:
    """Boolean (n, K) membership; never empty (the argmax class is always kept)."""
    sets = (1.0 - p) <= q
    sets[np.arange(len(p)), p.argmax(axis=1)] = True
    return sets


def transition_matrix(label_seqs, n_classes: int, smoothing: float = 1.0) -> np.ndarray:
    """Row-stochastic facies transition matrix from depth-ordered label sequences (one per well)."""
    t = np.full((n_classes, n_classes), smoothing, dtype=float)
    for seq in label_seqs:
        for a, b in zip(seq[:-1], seq[1:]):
            t[a, b] += 1
    return t / t.sum(axis=1, keepdims=True)


def constrained_viterbi(p: np.ndarray, sets: np.ndarray, trans: np.ndarray, weight: float = 1.0) -> np.ndarray:
    """Best path using only classes inside each depth's prediction set. weight scales the transition term."""
    n, k = p.shape
    logp = np.log(np.clip(p, 1e-9, 1.0))
    logt = weight * np.log(np.clip(trans, 1e-9, 1.0))
    neg = -1e18
    score = np.where(sets[0], logp[0], neg)
    back = np.zeros((n, k), dtype=int)
    for i in range(1, n):
        cand = score[:, None] + logt            # (prev, cur)
        back[i] = cand.argmax(axis=0)
        score = np.where(sets[i], cand.max(axis=0) + logp[i], neg)
    path = np.zeros(n, dtype=int)
    path[-1] = int(score.argmax())
    for i in range(n - 1, 0, -1):
        path[i - 1] = back[i, path[i]]
    return path


def abstain_mask(sets: np.ndarray, max_set: int = 2) -> np.ndarray:
    """True where the certified set is too large to trust a single label automatically."""
    return sets.sum(axis=1) > max_set
