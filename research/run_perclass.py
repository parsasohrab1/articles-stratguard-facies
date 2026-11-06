"""Per-well and per-class coverage of the StratGuard certified sets.

Protocol matches the SEG run already in results/: leave-one-well-out, 2 random
calibration wells, HistGradientBoosting, alpha=0.1. FORCE uses one seed.

The calibration-size check holds the classifier fixed. For each test well it draws
10 calibration wells, trains on the rest, then builds the threshold from the first
2, the first 5, and all 10 of that same draw.

Usage:
  python -m research.run_perclass <seg csv> [force train.csv] [--ncal]
  python -m research.run_perclass --force <force train.csv> [--ncal]
"""
import gc
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier

from . import certified, data


def make_clf():
    return HistGradientBoostingClassifier(max_iter=120, learning_rate=0.1, max_leaf_nodes=15, random_state=0)


def one(X, y, wells, test_well, classes, seed, alpha=0.1, n_cal=2):
    rng = np.random.default_rng(seed)
    others = np.array([w for w in np.unique(wells) if w != test_well])
    cal = rng.choice(others, n_cal, replace=False)
    tr = np.setdiff1d(others, cal)
    mtr, mca, mte = np.isin(wells, tr), np.isin(wells, cal), wells == test_well
    clf = make_clf().fit(X[mtr], y[mtr])
    idx = np.searchsorted(classes, clf.classes_)
    P = np.zeros((mte.sum(), len(classes)))
    Pc = np.zeros((mca.sum(), len(classes)))
    P[:, idx] = clf.predict_proba(X[mte])
    Pc[:, idx] = clf.predict_proba(X[mca])
    yc, yt = np.searchsorted(classes, y[mca]), np.searchsorted(classes, y[mte])
    q = certified.conformal_q(1 - Pc[np.arange(len(yc)), yc], alpha)
    S = certified.prediction_sets(P, q)
    return yt, S


def _dump(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1) + "\n", encoding="utf-8")


def run(X, y, wells, seeds, name, out="results", n_cal=2, extra=None):
    classes = np.unique(y)
    k = len(classes)
    hit = np.zeros(k)
    n = np.zeros(k)
    rows = []
    eligible = [w for w in np.unique(wells) if (wells == w).sum() >= 50]
    for i, w in enumerate(eligible, start=1):
        print(f"{name} well {i}/{len(eligible)} {w}", flush=True)
        for s in seeds:
            yt, S = one(X, y, wells, w, classes, s, n_cal=n_cal)
            cov = S[np.arange(len(yt)), yt]
            rows.append({"well": w, "seed": s, "n": len(yt), "coverage": float(cov.mean())})
            for c in range(k):
                m = yt == c
                hit[c] += cov[m].sum()
                n[c] += m.sum()
    pc = {
        str(classes[c]): {"support": int(n[c]), "coverage": round(float(hit[c] / n[c]), 3) if n[c] else None}
        for c in range(k)
    }
    pw = pd.DataFrame(rows).groupby("well", as_index=False).mean(numeric_only=True)
    payload = {
        "dataset": name,
        "seeds": list(seeds),
        "n_cal_wells": n_cal,
        "alpha": 0.1,
        "n_wells_evaluated": int(pw["well"].nunique()),
        "coverage_mean": float(pw["coverage"].mean()),
        "coverage_worst": float(pw["coverage"].min()),
        "n_wells_below_0.90": int((pw["coverage"] < 0.90).sum()),
        "n_wells_below_0.85": int((pw["coverage"] < 0.85).sum()),
        "pooled_per_class": pc,
        "classes_below_0.85": [key for key, v in pc.items() if v["coverage"] is not None and v["coverage"] < 0.85],
    }
    if extra:
        payload.update(extra)
    _dump(f"{out}/per_class_{name}.json", payload)
    pw.to_csv(f"{out}/per_well_{name}.csv", index=False)
    print(name, json.dumps({key: payload[key] for key in payload if key != "pooled_per_class"}))
    print(name, "per_class", json.dumps(pc))
    return payload


def ncal_one(X, y, wells, test_well, classes, seed, ks=(2, 5, 10), alpha=0.1):
    """One fit; thresholds from nested prefixes of the same calibration-well draw."""
    ks = tuple(ks)
    rng = np.random.default_rng(seed)
    others = np.array([w for w in np.unique(wells) if w != test_well])
    if len(others) < max(ks):
        raise ValueError(f"need at least {max(ks)} other wells, found {len(others)}")
    cal = rng.choice(others, max(ks), replace=False)
    tr = np.setdiff1d(others, cal)
    mtr, mte = np.isin(wells, tr), wells == test_well
    clf = make_clf().fit(X[mtr], y[mtr])
    idx = np.searchsorted(classes, clf.classes_)
    P = np.zeros((int(mte.sum()), len(classes)))
    P[:, idx] = clf.predict_proba(X[mte])
    yt = np.searchsorted(classes, y[mte])
    rows = []
    for k in ks:
        mca = np.isin(wells, cal[:k])
        Pc = np.zeros((int(mca.sum()), len(classes)))
        Pc[:, idx] = clf.predict_proba(X[mca])
        yc = np.searchsorted(classes, y[mca])
        q = certified.conformal_q(1 - Pc[np.arange(len(yc)), yc], alpha)
        S = certified.prediction_sets(P, q)
        covered = S[np.arange(len(yt)), yt]
        rows.append(
            {
                "well": str(test_well),
                "n_cal_wells": int(k),
                "n_cal_depths": int(mca.sum()),
                "n_test": len(yt),
                "coverage": float(covered.mean()),
                "set_size": float(S.sum(1).mean()),
                "q": float(q),
            }
        )
    return rows


def _ncal_summary(rows, k):
    sub = [r for r in rows if r["n_cal_wells"] == k]
    cov = np.array([r["coverage"] for r in sub])
    size = np.array([r["set_size"] for r in sub])
    depths = np.array([r["n_cal_depths"] for r in sub])
    q = np.array([r["q"] for r in sub])
    return {
        "n_cal_wells": int(k),
        "n_wells": len(sub),
        "coverage_mean": float(cov.mean()),
        "coverage_median": float(np.median(cov)),
        "coverage_worst": float(cov.min()),
        "n_wells_below_0.90": int((cov < 0.90).sum()),
        "n_wells_below_0.85": int((cov < 0.85).sum()),
        "set_size_mean": float(size.mean()),
        "set_size_median": float(np.median(size)),
        "n_wells_set_size_gt_6": int((size > 6).sum()),
        "q_median": float(np.median(q)),
        "n_cal_depths_mean": float(depths.mean()),
    }


def run_ncal(X, y, wells, seed=0, ks=(2, 5, 10), out="results", extra=None):
    classes = np.unique(y)
    eligible = [w for w in np.unique(wells) if (wells == w).sum() >= 50]
    partial = Path(out) / "ncal_FORCE2020.partial.jsonl"
    done = {}
    if partial.exists():
        for line in partial.read_text(encoding="utf-8").splitlines():
            if line.strip():
                batch = json.loads(line)
                done[batch[0]["well"]] = batch
    rows = []
    with partial.open("a", encoding="utf-8") as handle:
        for i, w in enumerate(eligible, start=1):
            key = str(w)
            if key in done:
                rows.extend(done[key])
                continue
            print(f"ncal well {i}/{len(eligible)} {w}", flush=True)
            batch = ncal_one(X, y, wells, w, classes, seed, ks=ks)
            handle.write(json.dumps(batch) + "\n")
            handle.flush()
            rows.extend(batch)
            gc.collect()
    payload = {
        "dataset": "FORCE2020",
        "seed": seed,
        "alpha": 0.1,
        "design": "one fit per test well; threshold from the first 2, 5, and 10 wells of one calibration draw",
        "by_n_cal": [_ncal_summary(rows, k) for k in ks],
        "per_well": rows,
    }
    if extra:
        payload["wells"] = extra
    _dump(f"{out}/ncal_FORCE2020.json", payload)
    partial.unlink(missing_ok=True)
    print("ncal", json.dumps(payload["by_n_cal"]))
    return payload


def run_force(path, out="results", ncal=False):
    X, y, wells, meta = data.prepare_force(path)
    print("FORCE wells", json.dumps(meta), flush=True)
    run(X, y, wells, (0,), "FORCE2020", out=out, extra=meta)
    if ncal:
        run_ncal(X, y, wells, out=out, extra=meta)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--ncal"]
    do_ncal = "--ncal" in sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    if args[0] == "--ncal-only":
        X, y, wells, meta = data.prepare_force(args[1])
        print("FORCE wells", json.dumps(meta), flush=True)
        run_ncal(X, y, wells, extra=meta)
    elif args[0] == "--force":
        run_force(args[1], ncal=do_ncal)
    else:
        X, y, w = data.load_seg(args[0])
        run(X, y, w, (0, 1, 2), "SEG2016")
        if len(args) > 1:
            run_force(args[1], ncal=do_ncal)
