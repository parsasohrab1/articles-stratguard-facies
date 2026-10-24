"""Expert-referral policies: plain (set size) and cost-aware (stricter near reservoir boundaries)."""
import numpy as np

from .synthetic import RESERVOIR


def boundary_mask(path, window=10):
    """True within `window` samples of a reservoir / non-reservoir contact in the decoded sequence."""
    res = np.isin(path, list(RESERVOIR))
    edge = np.where(res[1:] != res[:-1])[0]
    m = np.zeros(len(path), bool)
    for e in edge:
        m[max(0, e - window): e + window + 2] = True
    return m


def plain(sets, max_size=2):
    return sets.sum(1) > max_size


def cost_aware(sets, path, max_size=2, boundary_max_size=1, window=10):
    """A mistake at a reservoir boundary costs more, so a set of two facies is already enough to refer there."""
    size = sets.sum(1)
    return np.where(boundary_mask(path, window), size > boundary_max_size, size > max_size)
