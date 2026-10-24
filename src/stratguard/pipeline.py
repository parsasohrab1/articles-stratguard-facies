import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

from . import conformal, decode, referral, synthetic

LOGS = ["GR", "RES", "DEN", "NEU"]


def _xy(wells):
    d = pd.concat(wells)
    return d[LOGS].values, d["facies"].values


def run(wells, alpha=0.1, max_size=2, boundary_max_size=1, seed=0):
    """Wells are split by well: 50% train, 25% calibration, 25% test. Returns (summary dict, per-depth DataFrame of the test wells)."""
    n = len(wells)
    a, b = max(1, n // 2), max(2, (3 * n) // 4)
    tr, ca, te = wells[:a], wells[a:b], wells[b:]
    Xtr, ytr = _xy(tr)
    Xca, yca = _xy(ca)
    clf = RandomForestClassifier(200, min_samples_leaf=3, random_state=seed, n_jobs=1).fit(Xtr, ytr)
    cp = conformal.SplitConformal(alpha).fit(clf.predict_proba(Xca), yca)
    rows, cov, base_v, dec_v, miss = [], [], 0, 0, 0
    for w in te:
        P = clf.predict_proba(w[LOGS].values)
        y = w["facies"].values
        S = cp.sets(P)
        base = P.argmax(1)
        path = decode.viterbi(P, S, synthetic.GRAMMAR)
        r_plain = referral.plain(S, max_size)
        r_cost = referral.cost_aware(S, path, max_size, boundary_max_size)
        cov.append(conformal.coverage(S, y))
        base_v += synthetic.violations(base)
        dec_v += synthetic.violations(path)
        miss += int((~S[np.arange(len(path)), path]).sum())
        rows.append(pd.DataFrame({"depth": w["depth"].values, "true": y, "base": base, "decoded": path, "set_size": S.sum(1),
                                  "referral": r_plain, "referral_cost_aware": r_cost,
                                  "set_members": ["|".join(synthetic.FACIES[k] for k in np.where(s)[0]) for s in S]}))
    d = pd.concat(rows, ignore_index=True)
    keep = ~d.referral
    keep_c = ~d.referral_cost_aware
    s = {"alpha": alpha, "target_coverage": 1 - alpha, "empirical_coverage": float(np.mean(cov)), "base_accuracy": accuracy_score(d.true, d.base),
         "decoded_accuracy": accuracy_score(d.true, d.decoded),
         "accuracy_non_referred_base": accuracy_score(d.true[keep], d.base[keep]) if keep.any() else float("nan"),
         "accuracy_non_referred_decoded": accuracy_score(d.true[keep], d.decoded[keep]) if keep.any() else float("nan"),
         "accuracy_non_referred_cost_aware": accuracy_score(d.true[keep_c], d.decoded[keep_c]) if keep_c.any() else float("nan"),
         "referral_rate": float(d.referral.mean()), "referral_rate_cost_aware": float(d.referral_cost_aware.mean()),
         "grammar_violations_base": base_v, "grammar_violations_decoded": dec_v, "decoded_outside_set": miss, "mean_set_size": float(d.set_size.mean()), "n_depths": len(d)}
    return s, d
