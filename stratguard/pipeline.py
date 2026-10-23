"""StratGuard pipeline (SRS FR-02..FR-06): classifier, conformal sets, set-constrained Viterbi decoding, referral flags, save/load."""

from __future__ import annotations

import pickle
from pathlib import Path
from typing import List, Optional, Sequence

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from .core import abstain_mask, conformal_threshold, constrained_viterbi, prediction_sets, transition_matrix
from .referral import cost_matrix, expected_cost


class StratGuard:
    def __init__(self, features: Sequence[str], class_names: Sequence[str], alpha: float = 0.1, max_set: int = 2, trans_weight: float = 1.0, n_trees: int = 200,
                 reservoir: Sequence[int] = (), boundary_cost: float = 3.0, seed: int = 0):
        self.features, self.class_names = list(features), list(class_names)
        self.alpha, self.max_set, self.trans_weight, self.n_trees, self.seed = alpha, max_set, trans_weight, n_trees, seed
        self.reservoir, self.boundary_cost = tuple(reservoir), boundary_cost

    @property
    def k(self) -> int:
        return len(self.class_names)

    def _proba(self, df: pd.DataFrame) -> np.ndarray:
        p = np.zeros((len(df), self.k))
        p[:, self.clf_.classes_] = self.clf_.predict_proba(df[self.features])
        return p

    def fit(self, train: pd.DataFrame, calib: pd.DataFrame) -> "StratGuard":
        """FR-02/FR-03: train the base classifier on `train` wells; calibrate conformal threshold on separate `calib` wells; learn transition grammar from train wells."""
        self.clf_ = RandomForestClassifier(self.n_trees, min_samples_leaf=3, random_state=self.seed, n_jobs=-1).fit(train[self.features], train["y"])
        self.q_ = conformal_threshold(self._proba(calib), calib["y"].values, self.alpha)
        seqs = [g.sort_values("depth")["y"].values for _, g in train.groupby("well")]
        self.trans_ = transition_matrix(seqs, self.k)
        self.cost_ = cost_matrix(self.k, self.reservoir, self.boundary_cost)
        return self

    def predict(self, df: pd.DataFrame) -> pd.DataFrame:
        """FR-04/FR-05: one well (depth-ordered) -> predicted facies (decoded), set members, referral flag."""
        df = df.sort_values("depth").reset_index(drop=True)
        p = self._proba(df)
        sets = prediction_sets(p, self.q_)
        path = constrained_viterbi(p, sets, self.trans_, self.trans_weight)
        ref = abstain_mask(sets, self.max_set)
        names = np.array(self.class_names)
        return pd.DataFrame({"depth": df["depth"], "predicted_facies": names[path], "argmax_facies": names[p.argmax(1)],
                             "set_members": [";".join(names[s]) for s in sets], "set_size": sets.sum(1), "referral_flag": ref,
                             "expected_cost": expected_cost(p, sets, path, self.cost_)})

    def save(self, path) -> None:
        with open(path, "wb") as f:
            pickle.dump(self, f)

    @staticmethod
    def load(path) -> "StratGuard":
        with open(path, "rb") as f:
            return pickle.load(f)


def split_wells(df: pd.DataFrame, seed: int = 0, calib_fraction: float = 0.25):
    """Whole-well split into train / calibration (needs >= 3 wells). With one well: contiguous blocks (first 60% train, next 20% calibration) — a weaker guarantee."""
    wells = sorted(df["well"].unique())
    if len(wells) >= 3:
        rng = np.random.default_rng(seed)
        rng.shuffle(wells)
        n_cal = max(1, int(round(calib_fraction * len(wells))))
        cal = wells[:n_cal]
        return df[~df["well"].isin(cal)], df[df["well"].isin(cal)]
    d = df.sort_values("depth").reset_index(drop=True)
    n = len(d)
    return d.iloc[: int(0.6 * n)], d.iloc[int(0.6 * n): int(0.8 * n)]
