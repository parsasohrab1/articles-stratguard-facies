"""SRS FR-06 report and the leave-one-well-out evaluation on real wells, including a matched-referral-rate comparison of size-based vs cost-aware referral."""

from __future__ import annotations

from typing import Dict, Sequence

import numpy as np
import pandas as pd

from .core import prediction_sets
from .pipeline import StratGuard
from .referral import expected_cost, refer_by_size, threshold_for_rate

SEG_ADJ = [[1, 2], [0, 2], [0, 1], [4], [3, 5], [4, 6, 7], [5, 7], [5, 6, 8], [6, 7]]       # contest-defined adjacent facies (0-based)


def adjacent_accuracy(y: np.ndarray, yh: np.ndarray) -> float:
    return float(np.mean([a == b or b in SEG_ADJ[a] for a, b in zip(y, yh)]))


def well_report(sg: StratGuard, test: pd.DataFrame) -> Dict:
    """One held-out well: coverage, set size, accuracies, referral rate, and the cost of confusions with/without referral."""
    t = test.sort_values("depth").reset_index(drop=True)
    p = sg._proba(t)
    sets = prediction_sets(p, sg.q_)
    from .core import constrained_viterbi
    path = constrained_viterbi(p, sets, sg.trans_, sg.trans_weight)
    am, y = p.argmax(1), t["y"].values
    ref_size = refer_by_size(sets, sg.max_set)
    rate = float(ref_size.mean())
    cost_dec = expected_cost(p, sets, path, sg.cost_)
    ref_cost = cost_dec > threshold_for_rate(cost_dec, rate) if 0 < rate < 1 else ref_size
    err_cost = sg.cost_[y, path]                                  # realised confusion cost of the decoded label
    def acc(mask): return float((path[~mask] == y[~mask]).mean()) if (~mask).any() else float("nan")
    def mean_cost(mask): return float(err_cost[~mask].mean()) if (~mask).any() else float("nan")
    return {"coverage": float(sets[np.arange(len(y)), y].mean()), "mean_set_size": float(sets.sum(1).mean()), "acc_argmax": float((am == y).mean()),
            "acc_decoded": float((path == y).mean()), "adjacent_acc_decoded": adjacent_accuracy(y, path), "referral_rate_size": rate,
            "acc_kept_size_policy": acc(ref_size), "acc_kept_cost_policy": acc(ref_cost),
            "mean_cost_all": float(err_cost.mean()), "mean_cost_kept_size_policy": mean_cost(ref_size), "mean_cost_kept_cost_policy": mean_cost(ref_cost)}


def leave_one_well_out(df: pd.DataFrame, class_names: Sequence[str], seeds=(0, 1, 2), alpha: float = 0.1, reservoir=(0, 1), boundary_cost: float = 3.0,
                       exclude_from_test=("Recruit F9",), n_trees: int = 150, features: Sequence[str] = None) -> Dict:
    features = list(features) if features is not None else ["GR", "ILD_log10", "DeltaPHI", "PHIND", "PE", "NM_M", "RELPOS"]
    rows = []
    wells = sorted(df["well"].unique())
    for seed in seeds:
        rng = np.random.default_rng(seed)
        for tw in [w for w in wells if w not in exclude_from_test]:
            others = [w for w in wells if w != tw]
            pool = [w for w in others if w not in exclude_from_test]
            cal = list(rng.choice(pool, size=2, replace=False))
            sg = StratGuard(features, class_names, alpha=alpha, reservoir=reservoir, boundary_cost=boundary_cost, n_trees=n_trees, seed=seed)
            sg.fit(df[df["well"].isin([w for w in others if w not in cal])], df[df["well"].isin(cal)])
            rows.append({"well": tw, "seed": seed, **well_report(sg, df[df["well"] == tw])})
    r = pd.DataFrame(rows)
    num = r.drop(columns=["well"]).groupby("seed").mean().mean().to_dict()
    num["worst_well_coverage"] = float(r.groupby("well")["coverage"].mean().min())
    return {"alpha": alpha, "reservoir_classes": list(reservoir), "boundary_cost": boundary_cost, "seeds": list(seeds), "summary": num,
            "per_well": r.groupby("well").mean(numeric_only=True).drop(columns="seed").round(3).to_dict("index")}
