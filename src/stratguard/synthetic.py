"""Synthetic wells: Markov facies sequence obeying a stratigraphic grammar, with GR / RES / DEN / NEU logs.

Lab data only. The grammar forbids geologically odd contacts (e.g. sand directly on dolomite).
"""
import numpy as np
import pandas as pd

FACIES = ["Sand", "ShalySand", "Shale", "Limestone", "Dolomite"]
RESERVOIR = {0, 1, 3, 4}
# allowed contacts (row = facies above, column = facies below); the diagonal is always allowed
GRAMMAR = np.array([
    [1, 1, 1, 1, 0],
    [1, 1, 1, 0, 0],
    [1, 1, 1, 1, 0],
    [1, 0, 1, 1, 1],
    [0, 0, 1, 1, 1]], bool)
_P = np.array([
    [0.70, 0.20, 0.05, 0.05, 0.0],
    [0.20, 0.60, 0.20, 0.0, 0.0],
    [0.05, 0.15, 0.70, 0.10, 0.0],
    [0.04, 0.0, 0.06, 0.80, 0.10],
    [0.0, 0.0, 0.05, 0.15, 0.80]])
# mean logs per facies: GR (API), RES (log10 ohm.m), DEN (g/cc), NEU (v/v)
_MU = np.array([[40, 1.6, 2.30, 0.18], [75, 1.1, 2.42, 0.25], [115, 0.5, 2.55, 0.38], [30, 2.0, 2.62, 0.08], [28, 2.2, 2.78, 0.05]], float)
_SD = np.array([18, 0.45, 0.07, 0.07])


def generate_well(depth_max=300, dz=0.15, seed=0, noise=2.0):
    rng = np.random.default_rng(seed)
    n = int(depth_max / dz)
    f = np.zeros(n, int)
    f[0] = rng.integers(0, 5)
    for i in range(1, n):
        f[i] = rng.choice(5, p=_P[f[i - 1]])
    mu = _MU[f]
    x = mu + rng.normal(size=(n, 4)) * _SD * noise
    k = np.ones(3) / 3                                   # light vertical smoothing as in real tools
    x = np.stack([np.convolve(x[:, j], k, mode="same") for j in range(4)], 1)
    return pd.DataFrame({"depth": np.arange(n) * dz, "GR": x[:, 0], "RES": x[:, 1], "DEN": x[:, 2], "NEU": x[:, 3], "facies": f})


def generate_field(n_wells=10, **kw):
    return [generate_well(seed=100 + i, **kw) for i in range(n_wells)]


def to_csv(df, path):
    out = df.copy()
    out["facies"] = [FACIES[i] for i in out["facies"]]
    out.to_csv(path, index=False)


def from_csv(path):
    d = pd.read_csv(path)
    if not pd.api.types.is_numeric_dtype(d["facies"]):
        d["facies"] = d["facies"].map({n: i for i, n in enumerate(FACIES)})
    return d


def violations(path_idx):
    """Number of contacts in a facies sequence that the grammar forbids."""
    p = np.asarray(path_idx)
    return int(sum(not GRAMMAR[a, b] for a, b in zip(p[:-1], p[1:])))
