"""Measured: effect of depth-context features on the same leave-one-well-out protocol (real SEG 2016 wells)."""
import json
from pathlib import Path

from stratguard.data import SEG_FEATURES, load_seg2016
from stratguard.evaluate import leave_one_well_out
from stratguard.features import add_context

df, names = load_seg2016("data/seg2016_facies_vectors.csv")
base = leave_one_well_out(df, names, seeds=(0, 1, 2))
dfc, feats = add_context(df, SEG_FEATURES)
ctx = leave_one_well_out(dfc, names, seeds=(0, 1, 2), features=feats)
out = {"baseline_features": len(SEG_FEATURES), "context_features": len(feats), "baseline": base["summary"], "context": ctx["summary"]}
Path("results").mkdir(exist_ok=True); Path("results/context_features.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
