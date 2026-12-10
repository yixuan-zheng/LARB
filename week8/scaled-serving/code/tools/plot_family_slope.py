"""Paper-ready family slope figure: 4k vs 8k reasoning budget.

Reads the frozen Week 7 slope/bridge runs and the Week 8 P2A Omni preview,
pairs fixed4k with fixed8k by (condition, question, seed), grades with the
safe normalised rule (falling back to exact-normalised when math_verify is
not installed), and draws one line per question family.

Usage:
    PYTHONPATH=week8/scaled-serving/code:week7/scaled-serving/code \
        python week8/scaled-serving/code/tools/plot_family_slope.py

The default output is week8/scaled-serving/reports/figures/family-slope.pdf
plus a 300-dpi PNG with the same stem.  No paths are hardcoded; the roots
come from larb_week8.config.
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from larb_week8 import audit, config  # noqa: E402

BUDGET_ARMS = ("fixed4k", "fixed8k")
BUDGET_TOKENS = {"fixed4k": 4096, "fixed8k": 8192}
BUDGET_LABELS = {"fixed4k": "4k", "fixed8k": "8k"}
FAMILY_ORDER = ("AIME", "HMMT", "Omni-MATH", "CMIMC/SMT/Brumo")
COLORS = {
    "AIME": "#D55E00",
    "HMMT": "#0072B2",
    "Omni-MATH": "#009E73",
    "CMIMC/SMT/Brumo": "#CC79A7",
}
MARKERS = {"AIME": "o", "HMMT": "s", "Omni-MATH": "^", "CMIMC/SMT/Brumo": "D"}

DATA_GLOBS = (
    config.WEEK7_ROOT / "results/p1/runs/slope/requests/*.json",
    config.WEEK7_ROOT / "results/p1/runs/bridge/requests/*.json",
    config.WEEK8_ROOT / "results/p2a/preview/requests/*.json",
)


def family(question_id: str) -> str:
    if question_id.startswith("aime"):
        return "AIME"
    if question_id.startswith("hmmt"):
        return "HMMT"
    if question_id.startswith("omni"):
        return "Omni-MATH"
    return "CMIMC/SMT/Brumo"


def grader_name() -> str:
    return "normalized_safe" if importlib.util.find_spec("math_verify") else "normalized_exact"


def load_records() -> list[dict]:
    rows = []
    for pattern in DATA_GLOBS:
        for path in sorted(glob.glob(str(pattern))):
            rows.append(json.loads(Path(path).read_text()))
    if not rows:
        raise FileNotFoundError(f"no request records matched {DATA_GLOBS}")
    return rows


def paired_curves(records: list[dict], grader: str) -> dict[str, dict[str, tuple[int, int, float]]]:
    by_identity: dict[tuple[str, str, int], dict[str, dict]] = defaultdict(dict)
    for raw in records:
        by_identity[(raw["condition"], raw["question_id"], raw["seed"])][raw["arm"]] = raw
    curves: dict[str, dict[str, tuple[int, int, float]]] = defaultdict(dict)
    for identity, arms in by_identity.items():
        if not all(arm in arms for arm in BUDGET_ARMS):
            continue
        fam = family(identity[1])
        for arm in BUDGET_ARMS:
            graded = audit.grade_record(arms[arm], grader)
            n, k = curves[fam].get(arm, (0, 0, 0.0))[:2]
            curves[fam][arm] = (n + 1, k + int(graded["correct"]), 0.0)
    for fam, arms in curves.items():
        for arm, (n, k, _) in list(arms.items()):
            arms[arm] = (n, k, k / n if n else 0.0)
    return dict(curves)


def plot(curves: dict[str, dict[str, tuple[int, int, float]]], out_pdf: Path) -> None:
    plt.rcParams.update({
        "font.family": "Liberation Sans",
        "font.size": 9,
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })
    fig, ax = plt.subplots(figsize=(3.5, 2.55))
    for fam in FAMILY_ORDER:
        if fam not in curves:
            continue
        xs = [BUDGET_TOKENS[arm] for arm in BUDGET_ARMS]
        ys = [100.0 * curves[fam][arm][2] for arm in BUDGET_ARMS]
        is_primary = fam == "AIME"
        ax.plot(
            xs, ys,
            color=COLORS[fam],
            marker=MARKERS[fam],
            linewidth=2.3 if is_primary else 1.5,
            markersize=6.5 if is_primary else 5.8,
            markeredgecolor="white",
            markeredgewidth=0.7,
            label=fam,
            zorder=4 if is_primary else 3,
        )
    ax.set_xlim(3600, 8700)
    ax.set_ylim(0, 60)
    ax.set_xticks([BUDGET_TOKENS[arm] for arm in BUDGET_ARMS],
                  [BUDGET_LABELS[arm] for arm in BUDGET_ARMS])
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
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.02, facecolor="white")
    fig.savefig(out_pdf.with_suffix(".png"), dpi=300, bbox_inches="tight",
                pad_inches=0.02, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path,
                        default=config.REPORTS_DIR / "figures" / "family-slope.pdf",
                        help="output PDF path (a PNG with the same stem is also written)")
    args = parser.parse_args()
    grader = grader_name()
    curves = paired_curves(load_records(), grader)
    print(f"grader={grader}")
    print(f"{'family':18s} {'n':>4s} {'4k':>7s} {'8k':>7s} {'gain':>7s}")
    for fam in FAMILY_ORDER:
        if fam not in curves:
            continue
        n = curves[fam]["fixed4k"][0]
        a = 100.0 * curves[fam]["fixed4k"][2]
        b = 100.0 * curves[fam]["fixed8k"][2]
        print(f"{fam:18s} {n:4d} {a:6.1f}% {b:6.1f}% {b - a:+6.1f}")
    plot(curves, args.out)
    print(f"wrote {args.out} and {args.out.with_suffix('.png')}")


if __name__ == "__main__":
    main()
