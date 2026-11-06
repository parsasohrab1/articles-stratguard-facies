import numpy as np
import pandas as pd

from research.data import prepare_force
from research.run_perclass import ncal_one


def test_force_filter_reports_file_and_kept_wells(tmp_path):
    rows = []
    for name, n in (("A", 30), ("B", 15), ("C", 9)):
        for i in range(n):
            rows.append(
                {
                    "WELL": name,
                    "DEPTH_MD": float(i),
                    "GR": 80.0,
                    "RHOB": 2.4,
                    "NPHI": 0.3,
                    "RDEP": 2.0,
                    "DTC": 100.0,
                    "PEF": 3.0,
                    "CALI": 8.5,
                    "FORCE_2020_LITHOFACIES_LITHOLOGY": 65000,
                }
            )
    path = tmp_path / "train.csv"
    pd.DataFrame(rows).to_csv(path, sep=";", index=False)
    _x, _y, wells, meta = prepare_force(path, step=10, min_rows=2)
    assert meta["n_wells_file"] == 3
    assert meta["n_wells_after_filter"] == 2
    assert set(wells) == {"A", "B"}


def test_ncal_prefixes_share_one_fit_and_stay_inside_unit_interval():
    rng = np.random.default_rng(0)
    wells = np.repeat([f"W{i}" for i in range(8)], 40)
    y = rng.integers(0, 3, len(wells))
    x = rng.normal(size=(len(wells), 4)) + y[:, None]
    rows = ncal_one(x, y, wells, "W0", np.unique(y), seed=0, ks=(2, 4))
    assert [r["n_cal_wells"] for r in rows] == [2, 4]
    assert rows[0]["n_cal_depths"] < rows[1]["n_cal_depths"]
    for row in rows:
        assert 0.0 <= row["coverage"] <= 1.0
        assert row["set_size"] >= 1.0
