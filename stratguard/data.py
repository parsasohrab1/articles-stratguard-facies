"""Well-log input (SRS FR-01): CSV with depth, log columns and a facies label; plus an adapter for the public SEG 2016 facies data."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

DEFAULT_FEATURES = ["GR", "RES", "DEN", "NEU"]
SEG_FEATURES = ["GR", "ILD_log10", "DeltaPHI", "PHIND", "PE", "NM_M", "RELPOS"]
SEG_FACIES = ["SS", "CSiS", "FSiS", "SiSh", "MS", "WS", "D", "PS", "BS"]     # SEG 2016 facies codes 1..9


def load_wells_csv(path, features: Sequence[str] = DEFAULT_FEATURES, label: str = "facies", depth: str = "depth", well: Optional[str] = None) -> Tuple[pd.DataFrame, List[str]]:
    """Returns (frame with columns depth, well, y, features...; class names). String labels are mapped to 0..K-1 in sorted order."""
    df = pd.read_csv(path)
    need = [depth, label, *features] + ([well] if well else [])
    miss = [c for c in need if c not in df]
    if miss:
        raise ValueError(f"missing columns: {miss}")
    out = pd.DataFrame({"depth": df[depth].astype(float), "well": df[well].astype(str) if well else "well_1"})
    for f in features:
        out[f] = pd.to_numeric(df[f], errors="coerce")
    lab = df[label]
    names = sorted(lab.astype(str).unique()) if lab.dtype == object else [str(v) for v in sorted(lab.unique())]
    mapping = {n: i for i, n in enumerate(names)}
    out["y"] = lab.astype(str).map(mapping).astype(int)
    out = out.dropna(subset=list(features)).sort_values(["well", "depth"]).reset_index(drop=True)
    return out, names


def load_seg2016(path) -> Tuple[pd.DataFrame, List[str]]:
    """SEG 2016 ML-contest facies vectors (Kansas Hugoton wells). PE gaps are filled with the median; the 'Recruit F9' partial well is kept (train only)."""
    d = pd.read_csv(path)
    d["PE"] = d["PE"].fillna(d["PE"].median())
    out = pd.DataFrame({"depth": d["Depth"].astype(float), "well": d["Well Name"].astype(str), "y": d["Facies"].astype(int) - 1})
    for f in SEG_FEATURES:
        out[f] = d[f].astype(float)
    return out.sort_values(["well", "depth"]).reset_index(drop=True), SEG_FACIES
