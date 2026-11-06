"""Two coverage figures from the result tables. Numbers are read from those tables.

  python -m research.plot_coverage
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

SEG_NAMES = {1: "SS", 2: "CSiS", 3: "FSiS", 4: "SiSh", 5: "MS", 6: "WS", 7: "D", 8: "PS", 9: "BS"}
FORCE_NAMES = {
    30000: "Sandstone",
    65030: "Sandstone/Shale",
    65000: "Shale",
    80000: "Marl",
    74000: "Dolomite",
    70000: "Limestone",
    70032: "Chalk",
    88000: "Halite",
    86000: "Anhydrite",
    99000: "Tuff",
    90000: "Coal",
    93000: "Basement",
}
TARGET = 0.90
ABOVE = "#4C78A8"
BELOW = "#E45756"


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _class_rows(payload, names):
    rows = []
    for key, item in payload["pooled_per_class"].items():
        if item["coverage"] is None:
            continue
        code = int(key)
        rows.append((names.get(code, str(code)), item["coverage"], item["support"]))
    return rows


def plot_wells(seg_csv, force_csv, dest):
    frames = [
        ("SEG 2016", pd.read_csv(seg_csv), True),
        ("FORCE 2020", pd.read_csv(force_csv), False),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.2), sharey=True)
    for ax, (title, df, label_wells) in zip(axes, frames):
        df = df.sort_values("coverage")
        cov = df["coverage"].to_numpy()
        color = [BELOW if c < TARGET else ABOVE for c in cov]
        ax.bar(range(len(cov)), cov, color=color, width=0.86)
        ax.axhline(TARGET, color="black", ls="--", lw=1, label="target 0.90")
        ax.set_ylim(0.40, 1.03)
        ax.set_title(title)
        ax.set_ylabel("coverage" if ax is axes[0] else "")
        if label_wells:
            ax.set_xticks(range(len(df)))
            ax.set_xticklabels(df["well"], rotation=60, ha="right", fontsize=7)
        else:
            ax.set_xlabel("wells, sorted by coverage")
            ax.tick_params(axis="x", labelbottom=False)
        ax.legend(frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(dest.with_suffix(".png"), dpi=200)
    fig.savefig(dest.with_suffix(".pdf"))
    plt.close(fig)


def plot_classes(seg_json, force_json, dest):
    panels = [
        ("SEG 2016", _class_rows(_load(seg_json), SEG_NAMES)),
        ("FORCE 2020", _class_rows(_load(force_json), FORCE_NAMES)),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 5.0), sharex=True)
    for ax, (title, rows) in zip(axes, panels):
        rows = sorted(rows, key=lambda r: r[1])
        color = [BELOW if c < TARGET else ABOVE for _, c, _ in rows]
        ypos = range(len(rows))
        ax.barh(list(ypos), [c for _, c, _ in rows], color=color)
        ax.axvline(TARGET, color="black", ls="--", lw=1, label="target 0.90")
        ax.set_yticks(list(ypos))
        ax.set_yticklabels([name for name, _, _ in rows], fontsize=8)
        ax.set_xlim(0, 1.08)
        ax.set_title(title)
        ax.set_xlabel("coverage")
        for y, (_, cov, _support) in zip(ypos, rows):
            ax.text(min(cov + 0.02, 1.0), y, f"{cov:.2f}", va="center", fontsize=7)
        ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(dest.with_suffix(".png"), dpi=200)
    fig.savefig(dest.with_suffix(".pdf"))
    plt.close(fig)


def main(root="results"):
    root = Path(root)
    fig = root / "figures"
    fig.mkdir(parents=True, exist_ok=True)
    plot_wells(root / "per_well_SEG2016.csv", root / "per_well_FORCE2020.csv", fig / "per_well_coverage")
    plot_classes(root / "per_class_SEG2016.json", root / "per_class_FORCE2020.json", fig / "per_class_coverage")
    print(f"wrote {fig / 'per_well_coverage.png'} and {fig / 'per_class_coverage.png'}")


if __name__ == "__main__":
    main()
