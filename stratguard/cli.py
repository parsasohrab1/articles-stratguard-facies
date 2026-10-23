"""python -m stratguard fit wells.csv --out model.pkl | predict model.pkl well.csv --out out.csv | evaluate-seg data/seg2016_facies_vectors.csv --out results/loo.json"""

import argparse
import json
from pathlib import Path

from .data import DEFAULT_FEATURES, load_seg2016, load_wells_csv
from .evaluate import leave_one_well_out
from .pipeline import StratGuard, split_wells


def main(argv=None):
    ap = argparse.ArgumentParser(prog="stratguard")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fit")
    f.add_argument("wells")
    f.add_argument("--out", default="model.pkl")
    f.add_argument("--features", default=",".join(DEFAULT_FEATURES))
    f.add_argument("--well-col", default=None)
    f.add_argument("--alpha", type=float, default=0.1)
    f.add_argument("--max-set", type=int, default=2)
    p = sub.add_parser("predict")
    p.add_argument("model")
    p.add_argument("well")
    p.add_argument("--out", default="predictions.csv")
    p.add_argument("--well-col", default=None)
    e = sub.add_parser("evaluate-seg")
    e.add_argument("csv")
    e.add_argument("--out", default="results/loo.json")
    a = ap.parse_args(argv)
    if a.cmd == "fit":
        feats = a.features.split(",")
        df, names = load_wells_csv(a.wells, feats, well=a.well_col)
        tr, ca = split_wells(df)
        sg = StratGuard(feats, names, a.alpha, a.max_set).fit(tr, ca)
        sg.save(a.out)
        print(f"model saved to {a.out}; classes={names}; conformal threshold q={sg.q_:.3f}")
    elif a.cmd == "predict":
        sg = StratGuard.load(a.model)
        df, _ = load_wells_csv(a.well, sg.features, well=a.well_col)
        out = sg.predict(df)
        out.to_csv(a.out, index=False)
        print(f"{len(out)} depths -> {a.out}; referred: {int(out['referral_flag'].sum())}")
    else:
        df, names = load_seg2016(a.csv)
        r = leave_one_well_out(df, names)
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(r, indent=1), encoding="utf8")
        print(json.dumps(r["summary"], indent=1))


if __name__ == "__main__":
    main()
