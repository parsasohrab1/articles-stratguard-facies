import argparse
import json
import pathlib

from . import pipeline, synthetic


def main(argv=None):
    ap = argparse.ArgumentParser(prog="stratguard")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="train, calibrate, decode and report on a set of wells")
    r.add_argument("--wells", type=int, default=10, help="synthetic wells (ignored with --csv)")
    r.add_argument("--csv", nargs="*", help="well CSVs with columns depth,GR,RES,DEN,NEU,facies (first 50% train, next 25% calibrate)")
    r.add_argument("--depth", type=float, default=300)
    r.add_argument("--alpha", type=float, default=0.1)
    r.add_argument("--seed", type=int, default=0)
    r.add_argument("--out", default="results")
    a = ap.parse_args(argv)
    wells = [synthetic.from_csv(p) for p in a.csv] if a.csv else synthetic.generate_field(a.wells, depth_max=a.depth)
    s, d = pipeline.run(wells, a.alpha, seed=a.seed)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    d.to_csv(out / "predictions.csv", index=False)
    (out / "summary.json").write_text(json.dumps(s, indent=1))
    print(json.dumps({k: round(v, 4) if isinstance(v, float) else v for k, v in s.items()}, indent=1))


if __name__ == "__main__":
    main()
