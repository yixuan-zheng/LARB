#!/usr/bin/env python3
"""Rebuild the paper's two figures from data shipped with the artifact.

Figure 1 (family slope) is rendered from the real per-request records when the
raw Week 7/8 request archives are present; otherwise it is rendered from the
published per-family counts in examples/data/family-slope.csv. Figure 2 (both
P2C and P3C panels) is delegated to the paper's plotting script using the
compact arm summaries in examples/data/.

Usage:
    python3 examples/make_figures.py [--out examples/output/figures]
"""
import argparse
import csv
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "examples" / "data"
FAMILIES = ("AIME", "HMMT", "Omni-MATH", "CMIMC/SMT/Brumo")
COLORS = {"AIME": "#D55E00", "HMMT": "#0072B2", "Omni-MATH": "#009E73",
          "CMIMC/SMT/Brumo": "#CC79A7"}
MARKERS = {"AIME": "o", "HMMT": "s", "Omni-MATH": "^", "CMIMC/SMT/Brumo": "D"}


def raw_slope_is_present():
    paths = (
        ROOT / "week7/scaled-serving/results/p1/runs/slope/requests",
        ROOT / "week7/scaled-serving/results/p1/runs/bridge/requests",
        ROOT / "week8/scaled-serving/results/p2a/preview/requests",
    )
    return all(path.is_dir() and any(path.glob("*.json")) for path in paths)


def run(command, env=None):
    print("+ " + " ".join(str(item) for item in command))
    subprocess.run([str(item) for item in command], check=True, env=env)


def figure_one(out):
    pdf = out / "family-slope.pdf"
    if raw_slope_is_present():
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join((
            str(ROOT / "week8/scaled-serving/code"),
            str(ROOT / "week7/scaled-serving/code"),
            env.get("PYTHONPATH", ""),
        ))
        run([sys.executable,
             ROOT / "week8/scaled-serving/code/tools/plot_family_slope.py",
             "--out", pdf], env=env)
        return pdf, "raw Week 7/8 request records"

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = {}
    with (DATA / "family-slope.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            rows[row["family"]] = row
    plt.rcParams.update({
        "font.family": "Liberation Sans", "font.size": 9,
        "axes.labelsize": 10, "xtick.labelsize": 9, "ytick.labelsize": 9,
        "legend.fontsize": 9, "pdf.fonttype": 42, "ps.fonttype": 42,
    })
    fig, ax = plt.subplots(figsize=(3.5, 2.55))
    for family in FAMILIES:
        row = rows[family]
        n = int(row["pairs"])
        xs = [4096, 8192]
        ys = [100.0 * int(row["correct_4k"]) / n,
              100.0 * int(row["correct_8k"]) / n]
        primary = family == "AIME"
        ax.plot(xs, ys, color=COLORS[family], marker=MARKERS[family],
                linewidth=2.3 if primary else 1.5,
                markersize=6.5 if primary else 5.8,
                markeredgecolor="white", markeredgewidth=0.7,
                label=family, zorder=4 if primary else 3)
    ax.set_xlim(3600, 8700)
    ax.set_ylim(0, 60)
    ax.set_xticks([4096, 8192], ["4k", "8k"])
    ax.set_yticks(range(0, 61, 10))
    ax.set_xlabel("Reasoning budget (tokens)")
    ax.set_ylabel("Accuracy (%)")
    ax.grid(axis="y", color="0.86", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(direction="out", length=3, width=0.8)
    ax.legend(loc="lower left", frameon=False, handlelength=2.2,
              borderaxespad=0.4, labelspacing=0.35)
    fig.tight_layout()
    fig.savefig(pdf, bbox_inches="tight", pad_inches=0.02, facecolor="white")
    fig.savefig(pdf.with_suffix(".png"), dpi=300, bbox_inches="tight",
                pad_inches=0.02, facecolor="white")
    plt.close(fig)
    print("wrote " + str(pdf) + " (from examples/data/family-slope.csv)")
    return pdf, "published per-family counts"


def figure_two(out):
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join((
        str(ROOT / "week8/scaled-serving/code"),
        str(ROOT / "week7/scaled-serving/code"),
        env.get("PYTHONPATH", ""),
    ))
    run([sys.executable,
         ROOT / "week8/scaled-serving/code/tools/plot_accuracy_on_time.py",
         "--p2c", DATA / "p2c-summary.json",
         "--p3c", DATA / "p3c-summary.json",
         "--out-dir", out, "--png"], env=env)
    return [out / "p2c-accuracy-vs-on-time.png",
            out / "p3c-accuracy-vs-on-time.png"]


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    pdf, source = figure_one(out)
    panels = figure_two(out)
    missing = [path for path in [pdf, *panels] if not path.exists()]
    if missing:
        raise SystemExit("missing outputs: " + ", ".join(map(str, missing)))
    print("Figure 1 source: " + source)
    print("wrote " + str(out / "p2c-accuracy-vs-on-time.png"))
    print("wrote " + str(out / "p3c-accuracy-vs-on-time.png"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path,
                        default=ROOT / "examples/output/figures")
    main(parser.parse_args().out)
