"""Distribution summaries for the measured SEG 2016 and FORCE 2020 runs.

No model is refit. The script reads the result files already produced by
leave-one-well-out evaluation and writes results/scientific_layer.json:
well-coverage dispersion, which lithologies miss the nominal 0.90 coverage,
and the cost of buying coverage with more calibration wells.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"

SEG_NAMES = {
    "1": "SS",
    "2": "CSiS",
    "3": "FSiS",
    "4": "SiSh",
    "5": "MS",
    "6": "WS",
    "7": "D",
    "8": "PS",
    "9": "BS",
}
FORCE_NAMES = {
    "30000": "Sandstone",
    "65000": "Shale",
    "65030": "Sandstone/Shale",
    "70000": "Limestone",
    "70032": "Chalk",
    "74000": "Dolomite",
    "80000": "Marl",
    "86000": "Anhydrite",
    "88000": "Halite",
    "90000": "Coal",
    "93000": "Basement",
    "99000": "Tuff",
}


def well_stats(path: Path) -> dict:
    frame = pd.read_csv(path)
    # one row per well: mean across seeds when a seed column is present
    if "seed" in frame.columns:
        frame = frame.groupby("well", as_index=False)["coverage"].mean()
    cov = frame["coverage"].to_numpy(float)
    order = np.argsort(cov)
    return {
        "n_wells": int(cov.size),
        "mean": float(cov.mean()),
        "median": float(np.median(cov)),
        "p10": float(np.quantile(cov, 0.10)),
        "p90": float(np.quantile(cov, 0.90)),
        "worst": float(cov.min()),
        "best": float(cov.max()),
        "n_below_0.90": int(np.sum(cov < 0.90)),
        "n_below_0.85": int(np.sum(cov < 0.85)),
        "worst_well": str(frame.iloc[int(order[0])]["well"]),
        "best_well": str(frame.iloc[int(order[-1])]["well"]),
        "sorted_wells": [
            {"well": str(frame.iloc[int(i)]["well"]), "coverage": float(frame.iloc[int(i)]["coverage"])}
            for i in order
        ],
    }


def classes(path: Path, names: dict) -> list:
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for key, row in payload["pooled_per_class"].items():
        rows.append({"code": key, "name": names[key], "support": row["support"], "coverage": row["coverage"]})
    rows.sort(key=lambda item: item["coverage"])
    return rows


def run() -> dict:
    loo = json.loads((RES / "loo.json").read_text(encoding="utf-8"))
    context = json.loads((RES / "context_features.json").read_text(encoding="utf-8"))
    ncal = json.loads((RES / "ncal_FORCE2020.json").read_text(encoding="utf-8"))
    return {
        "hypothesis": (
            "A nominal 0.90 conformal coverage, estimated on other wells, does not "
            "protect the worst well or the thin lithologies that matter for completion."
        ),
        "seg_loo_summary": loo["summary"],
        "seg_context": {"baseline": context["baseline"], "context": context["context"]},
        "seg_wells": well_stats(RES / "per_well_SEG2016.csv"),
        "force_wells": well_stats(RES / "per_well_FORCE2020.csv"),
        "seg_classes": classes(RES / "per_class_SEG2016.json", SEG_NAMES),
        "force_classes": classes(RES / "per_class_FORCE2020.json", FORCE_NAMES),
        "force_calibration_wells": ncal["by_n_cal"],
        "cost_note": (
            "In loo.json the cost-aware referral uses reservoir classes SS and CSiS "
            "with a boundary factor of 3. The threshold is matched to the size-policy "
            "referral rate on the test well, so it is not a deployable cutoff."
        ),
    }


def figures(result: dict) -> None:
    fig_dir = RES / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)

    def class_chart(rows, title, path, nominal=0.90):
        fig, ax = plt.subplots(figsize=(8.4, 4.4))
        names = [row["name"] for row in rows]
        cov = [row["coverage"] for row in rows]
        ax.barh(names, cov, color="#4c78a8")
        ax.axvline(nominal, color="black", ls="--", lw=0.8)
        ax.set_xlim(0, 1.02)
        ax.set_xlabel("Pooled coverage")
        ax.set_title(title)
        fig.tight_layout()
        fig.savefig(path, dpi=160)
        plt.close()

    class_chart(result["seg_classes"], "SEG 2016 coverage by facies", fig_dir / "fig01_seg_facies.png")
    class_chart(result["force_classes"], "FORCE 2020 coverage by lithology", fig_dir / "fig02_force_lithology.png")

    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    for label, block, color in (
        ("SEG 2016", result["seg_wells"], "#4c78a8"),
        ("FORCE 2020", result["force_wells"], "#f58518"),
    ):
        cov = [row["coverage"] for row in block["sorted_wells"]]
        ax.plot(np.arange(1, len(cov) + 1) / len(cov), cov, label=label, color=color)
    ax.axhline(0.90, color="black", ls="--", lw=0.8)
    ax.set_xlabel("Well quantile")
    ax.set_ylabel("Coverage")
    ax.set_title("Well coverage is not the mean coverage")
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_dir / "fig03_well_quantiles.png", dpi=160)
    plt.close()

    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    labels = ["coverage", "worst well", "argmax acc.", "decoded acc."]
    base = result["seg_context"]["baseline"]
    ctx = result["seg_context"]["context"]
    keys = ["coverage", "worst_well_coverage", "acc_argmax", "acc_decoded"]
    x = np.arange(len(keys))
    ax.bar(x - 0.18, [base[k] for k in keys], 0.36, label="7 logs")
    ax.bar(x + 0.18, [ctx[k] for k in keys], 0.36, label="depth context")
    ax.set_xticks(x, labels, rotation=15, ha="right")
    ax.set_ylim(0, 1.05)
    ax.set_title("SEG: context features versus the decoder")
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_dir / "fig04_context.png", dpi=160)
    plt.close()

    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    cal = result["force_calibration_wells"]
    xs = [row["n_cal_wells"] for row in cal]
    ax.plot(xs, [row["coverage_mean"] for row in cal], marker="o", label="mean coverage")
    ax.plot(xs, [row["coverage_worst"] for row in cal], marker="s", label="worst well")
    ax.plot(xs, [row["set_size_median"] / 12 for row in cal], marker="^", label="median set size / 12")
    ax.set_xlabel("Calibration wells")
    ax.set_ylim(0, 1.05)
    ax.set_title("FORCE: extra calibration wells widen the set")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(fig_dir / "fig05_calibration_cost.png", dpi=160)
    plt.close()

    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    summary = result["seg_loo_summary"]
    labels = ["all depths", "size policy\nkept", "cost policy\nkept"]
    costs = [
        summary["mean_cost_all"],
        summary["mean_cost_kept_size_policy"],
        summary["mean_cost_kept_cost_policy"],
    ]
    ax.bar(labels, costs, color="#4c78a8")
    ax.set_ylabel("Mean confusion cost")
    ax.set_title("SEG cost on kept depths (matched referral rate)")
    fig.tight_layout()
    fig.savefig(fig_dir / "fig06_cost.png", dpi=160)
    plt.close()


def main() -> None:
    result = run()
    dest = RES / "scientific_layer.json"
    # sorted well lists are long; keep them for the figure and the manuscript table of extremes
    dest.write_text(json.dumps(result, indent=1), encoding="utf-8")
    figures(result)
    print("wrote", dest)


if __name__ == "__main__":
    main()
