"""Depth-context features: rolling mean/std and first difference of every log inside each well (centered window), the usual missing ingredient of per-depth facies classifiers."""

from __future__ import annotations

from typing import List, Sequence, Tuple

import pandas as pd


def add_context(df: pd.DataFrame, features: Sequence[str], windows: Sequence[int] = (5, 15)) -> Tuple[pd.DataFrame, List[str]]:
    """Returns (frame with extra columns, full feature list). Rows must carry `well` and `depth`; windows are counted in samples and never cross wells."""
    out = df.sort_values(["well", "depth"]).reset_index(drop=True).copy()
    new: List[str] = list(features)
    g = out.groupby("well", sort=False)
    for f in features:
        for w in windows:
            out[f"{f}_m{w}"] = g[f].transform(lambda s: s.rolling(w, center=True, min_periods=1).mean())
            out[f"{f}_s{w}"] = g[f].transform(lambda s: s.rolling(w, center=True, min_periods=2).std()).fillna(0.0)
            new += [f"{f}_m{w}", f"{f}_s{w}"]
        out[f"{f}_d1"] = g[f].diff().fillna(0.0)
        new.append(f"{f}_d1")
    return out, new
