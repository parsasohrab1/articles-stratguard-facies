"""Split conformal prediction with the least-ambiguous-classifier score s = 1 - p(true class)."""
import numpy as np


class SplitConformal:
    def __init__(self, alpha=0.1):
        self.alpha = alpha

    def fit(self, proba_cal, y_cal):
        s = 1 - proba_cal[np.arange(len(y_cal)), y_cal]
        n = len(s)
        k = min(int(np.ceil((n + 1) * (1 - self.alpha))), n)
        self.qhat = float(np.sort(s)[k - 1])
        return self

    def sets(self, proba):
        """Boolean (n, K) membership; the arg-max class is always included so sets are never empty."""
        m = (1 - proba) <= self.qhat
        m[np.arange(len(proba)), proba.argmax(1)] = True
        return m


def coverage(sets, y):
    return float(sets[np.arange(len(y)), y].mean())
