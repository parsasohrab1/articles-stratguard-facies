import time

import numpy as np
import pandas as pd
import pytest

from stratguard import StratGuard, cost_matrix, expected_cost, load_seg2016, load_wells_csv, split_wells

NAMES = ["Sand", "Shale", "Lime"]


def _well(name, n=300, seed=0):
    rng = np.random.default_rng(seed)
    y = np.repeat(rng.integers(0, 3, n // 30 + 1), 30)[:n]                      # blocky facies sequence
    mu = {0: (30, 80), 1: (120, 8), 2: (25, 200)}
    d = pd.DataFrame({"depth": np.arange(n) * 0.5, "well": name, "y": y})
    d["GR"] = [rng.normal(mu[v][0], 12) for v in y]
    d["RES"] = [rng.normal(mu[v][1], 20) for v in y]
    d["DEN"] = 2.3 + 0.1 * y + rng.normal(0, 0.05, n)
    d["NEU"] = 0.3 - 0.05 * y + rng.normal(0, 0.03, n)
    return d


def _wells(k=6):
    return pd.concat([_well(f"W{i}", seed=i) for i in range(k)], ignore_index=True)


def test_loader_validation_and_label_mapping(tmp_path):
    p = tmp_path / "w.csv"
    pd.DataFrame({"depth": [1.0, 2.0, 3.0], "GR": [1, 2, 3], "RES": [1, 2, 3], "DEN": [2, 2, 2], "NEU": [.1, .2, .3], "facies": ["Sand", "Shale", "Sand"]}).to_csv(p, index=False)
    df, names = load_wells_csv(p)
    assert names == ["Sand", "Shale"] and list(df["y"]) == [0, 1, 0]
    (tmp_path / "bad.csv").write_text("depth,GR\n1,2\n")
    with pytest.raises(ValueError):
        load_wells_csv(tmp_path / "bad.csv")


def test_fit_predict_outputs_and_save_load(tmp_path):
    df = _wells()
    tr, ca = split_wells(df)
    assert set(tr["well"]).isdisjoint(set(ca["well"]))
    sg = StratGuard(["GR", "RES", "DEN", "NEU"], NAMES, alpha=0.1, n_trees=50).fit(tr, ca)
    sg.save(tmp_path / "m.pkl")
    out = StratGuard.load(tmp_path / "m.pkl").predict(_well("NEW", seed=99))
    assert list(out.columns) == ["depth", "predicted_facies", "argmax_facies", "set_members", "set_size", "referral_flag", "expected_cost"]
    assert out["set_size"].min() >= 1 and set(out["predicted_facies"]) <= set(NAMES)
    members = out["set_members"].str.split(";")
    assert all(p in m for p, m in zip(out["predicted_facies"], members))              # decoded label always inside its set


def test_cost_matrix_and_expected_cost():
    c = cost_matrix(3, reservoir=[0], boundary_cost=3.0)
    assert c[0, 1] == 3.0 and c[1, 2] == 1.0 and c[0, 0] == 0.0
    p = np.array([[0.5, 0.5, 0.0]])
    sets = np.array([[True, True, False]])
    assert abs(expected_cost(p, sets, np.array([1]), c)[0] - 1.5) < 1e-12


def test_performance_1000m_well():
    df = _wells(5)
    tr, ca = split_wells(df)
    sg = StratGuard(["GR", "RES", "DEN", "NEU"], NAMES, n_trees=100).fit(tr, ca)
    big = _well("BIG", n=6667, seed=5)                                                   # 1000 m at 0.15 m spacing
    t = time.time()
    sg.predict(big)
    assert time.time() - t < 30


def test_real_seg_data_loads():
    df, names = load_seg2016("data/seg2016_facies_vectors.csv")
    assert len(names) == 9 and df["well"].nunique() == 10 and df["y"].between(0, 8).all()
