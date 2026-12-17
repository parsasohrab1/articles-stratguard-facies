import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

from . import conformal, decode, referral, synthetic

LOGS = ["GR", "RES", "DEN", "NEU"]


def _xy(wells):
    d = pd.concat(wells)
    return d[LOGS].values, d["facies"].values


def _safe_accuracy(y_true, y_pred):
    return float(accuracy_score(y_true, y_pred)) if len(y_true) else float("nan")


def run(wells, alpha=0.1, max_size=2, boundary_max_size=1, seed=0,
        class_conditional=False, min_class_count=20):
    """Split whole wells into 50% train, 25% calibration, 25% test.

    Returns a summary containing pooled and class-wise metrics, plus test-depth
    predictions carrying well_id so per-well performance can be audited.
    The existing pooled conformal mode remains the default; class-conditional
    calibration is an opt-in comparison for imbalanced facies.
    """
    if len(wells) < 6:
        raise ValueError("At least 6 wells are required for train/calibration/test split")

    n = len(wells)
    a, b = max(1, n // 2), max(2, (3 * n) // 4)
    tr, ca, te = wells[:a], wells[a:b], wells[b:]
    if not tr or not ca or not te:
        raise ValueError("Split produced an empty train, calibration, or test partition")

    Xtr, ytr = _xy(tr)
    Xca, yca = _xy(ca)
    clf = RandomForestClassifier(200, min_samples_leaf=3, random_state=seed, n_jobs=1).fit(Xtr, ytr)
    cp = conformal.SplitConformal(
        alpha, class_conditional=class_conditional, min_class_count=min_class_count
    ).fit(clf.predict_proba(Xca), yca)

    rows, well_metrics = [], []
    base_v = dec_v = miss = 0

    for test_index, w in enumerate(te):
        well_id = str(w.attrs.get("well_name") or f"test_well_{test_index + 1}")
        P = clf.predict_proba(w[LOGS].values)
        y = w["facies"].values
        S = cp.sets(P)
        base = P.argmax(1)
        path = decode.viterbi(P, S, synthetic.GRAMMAR)
        r_plain = referral.plain(S, max_size)
        r_cost = referral.cost_aware(S, path, max_size, boundary_max_size)
        covered = S[np.arange(len(y)), y]
        keep = ~r_plain
        keep_cost = ~r_cost

        base_v += synthetic.violations(base)
        dec_v += synthetic.violations(path)
        miss += int((~S[np.arange(len(path)), path]).sum())

        rows.append(pd.DataFrame({
            "well_id": well_id,
            "depth": w["depth"].values,
            "true": y,
            "base": base,
            "decoded": path,
            "covered": covered,
            "set_size": S.sum(1),
            "referral": r_plain,
            "referral_cost_aware": r_cost,
            "set_members": ["|".join(synthetic.FACIES[k] for k in np.where(s)[0]) for s in S],
        }))

        well_metrics.append({
            "well_id": well_id,
            "n_depths": int(len(y)),
            "coverage": float(covered.mean()),
            "base_accuracy": _safe_accuracy(y, base),
            "decoded_accuracy": _safe_accuracy(y, path),
            "non_referred_accuracy": _safe_accuracy(y[keep], path[keep]),
            "non_referred_cost_aware_accuracy": _safe_accuracy(y[keep_cost], path[keep_cost]),
            "referral_rate": float(r_plain.mean()),
            "referral_rate_cost_aware": float(r_cost.mean()),
            "mean_set_size": float(S.sum(1).mean()),
        })

    d = pd.concat(rows, ignore_index=True)
    keep = ~d.referral
    keep_c = ~d.referral_cost_aware

    classwise = []
    for class_idx, label in enumerate(synthetic.FACIES):
        class_rows = d[d.true == class_idx]
        classwise.append({
            "class_index": int(class_idx),
            "class": str(label),
            "support": int(len(class_rows)),
            "coverage": float(class_rows.covered.mean()) if len(class_rows) else None,
            "decoded_accuracy": float((class_rows.decoded == class_rows.true).mean()) if len(class_rows) else None,
        })

    well_coverages = np.asarray([m["coverage"] for m in well_metrics], dtype=float)
    s = {
        "alpha": alpha,
        "target_coverage": 1 - alpha,
        "empirical_coverage": float(well_coverages.mean()),
        "coverage_min_well": float(well_coverages.min()),
        "coverage_p10_well": float(np.quantile(well_coverages, 0.10)),
        "coverage_max_well": float(well_coverages.max()),
        "n_test_wells": int(len(well_metrics)),
        "per_well": well_metrics,
        "classwise": classwise,
        "calibration": cp.calibration_info,
        "base_accuracy": _safe_accuracy(d.true, d.base),
        "decoded_accuracy": _safe_accuracy(d.true, d.decoded),
        "accuracy_non_referred_base": _safe_accuracy(d.true[keep], d.base[keep]),
        "accuracy_non_referred_decoded": _safe_accuracy(d.true[keep], d.decoded[keep]),
        "accuracy_non_referred_cost_aware": _safe_accuracy(d.true[keep_c], d.decoded[keep_c]),
        "referral_rate": float(d.referral.mean()),
        "referral_rate_cost_aware": float(d.referral_cost_aware.mean()),
        "grammar_violations_base": int(base_v),
        "grammar_violations_decoded": int(dec_v),
        "decoded_outside_set": int(miss),
        "mean_set_size": float(d.set_size.mean()),
        "n_depths": int(len(d)),
    }
    return s, d
