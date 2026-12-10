"""Paper-ready accuracy vs correct-on-time figures for the P2C and P3C runs.

One marker per policy: x is eventual accuracy, y is correct-on-time accuracy.
The dashed diagonal is y = x, the no-late-answer bound, so the vertical gap
below it is the accuracy that arrives after the 240 s deadline.  A faint grey
line joins the fixed-budget arms in budget order, and all four figures share
one axis frame so they can be compared directly.

Reads the authoritative generated results (`by_arm[*].accuracy` and
`by_arm[*].good_rate`) written by `larb_week8.pilot` / `larb_week8.prefill`.

Usage:
    PYTHONPATH=week8/scaled-serving/code:week7/scaled-serving/code \
        python week8/scaled-serving/code/tools/plot_accuracy_on_time.py

Writes four PDFs (P2C and P3C, each with and without admission-only) into
week8/scaled-serving/reports/figures.  Add --png for 300-dpi companions.
The Week 8 serving and analysis venvs do not ship matplotlib, so run this with
a matplotlib-capable interpreter.  No paths are hardcoded: roots come from
`larb_week8.config`, and the inputs and output directory can be overridden on
the command line.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MultipleLocator  # noqa: E402

from larb_week8 import config  # noqa: E402

POLICIES = {
    "fixed4k": {"color": "#0072B2", "marker": "o", "size": 7.0, "label": "fixed 4k"},
    "fixed6k": {"color": "#56B4E9", "marker": "^", "size": 7.5, "label": "fixed 6k"},
    "fixed8k": {"color": "#009E73", "marker": "s", "size": 7.0, "label": "fixed 8k"},
    "arrival": {"color": "#000000", "marker": "D", "size": 6.6, "label": "admission-only"},
    "live": {"color": "#D55E00", "marker": "*", "size": 11.0, "label": "live 4k"},
    "live4k": {"color": "#D55E00", "marker": "*", "size": 11.0, "label": "live 4k"},
    "live6k": {"color": "#CC79A7", "marker": "p", "size": 8.0, "label": "live 6k"},
}

CASES = {
    "p2c": {
        "order": ("fixed4k", "fixed8k", "arrival", "live"),
        "default": ("results/p2c/final/pilot.json", "results/p2c/pilot/pilot.json"),
        "description": "P2C controlled burst",
    },
    "p3c": {
        "order": ("fixed4k", "fixed6k", "fixed8k", "arrival", "live4k", "live6k"),
        "default": ("results/p3c/final/prefill.json", "results/p3c/prefill/prefill.json"),
        "description": "P3C prefilled-cohort burst",
    },
}

STYLE = {
    "font.family": "Liberation Sans",
    "font.size": 9,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
}


def resolve_result(path: Path | None, candidates: tuple[str, ...]) -> Path:
    if path is not None:
        if not path.exists():
            raise FileNotFoundError(f"result file not found: {path}")
        return path
    for relative in candidates:
        candidate = config.WEEK8_ROOT / relative
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        "no generated result found; looked for "
        + ", ".join(str(config.WEEK8_ROOT / item) for item in candidates))


def load_points(result_path: Path, order: tuple[str, ...]) -> dict[str, dict]:
    """Return percentage (accuracy, correct-on-time) per policy from a result file."""
    data = json.loads(result_path.read_text())
    by_arm = data.get("by_arm") or {}
    missing = [arm for arm in order if arm not in by_arm]
    if missing:
        raise KeyError(f"{result_path} has no by_arm entry for {missing}")
    points = {}
    for arm in order:
        entry = by_arm[arm]
        accuracy = entry.get("accuracy")
        good_rate = entry.get("good_rate")
        if accuracy is None or good_rate is None:
            raise KeyError(f"{result_path}: {arm} lacks accuracy/good_rate")
        points[arm] = {
            "x": 100.0 * float(accuracy),
            "y": 100.0 * float(good_rate),
            "n": entry.get("planned"),
        }
    return points


def padded_range(values: list[float], min_span: float = 6.0,
                 pad: float = 0.14) -> tuple[float, float]:
    low, high = min(values), max(values)
    span = max(high - low, min_span)
    return low - pad * span, high + pad * span


def plot(points: dict[str, dict], order: tuple[str, ...], include_arrival: bool,
         out_pdf: Path, write_png: bool, xlim: tuple[float, float],
         ylim: tuple[float, float]) -> None:
    plt.rcParams.update(STYLE)
    arms = [arm for arm in order if include_arrival or arm != "arrival"]

    fig, ax = plt.subplots(figsize=(3.5, 2.55))
    ax.axline((0.0, 0.0), slope=1.0, color="0.72", linewidth=0.8,
              linestyle=(0, (4, 3)), zorder=1)
    static = [arm for arm in order if arm.startswith("fixed") and arm in points]
    if len(static) > 1:
        ax.plot([points[arm]["x"] for arm in static],
                [points[arm]["y"] for arm in static],
                color="0.45", linewidth=0.8, alpha=0.30, zorder=2)
    for arm in arms:
        style = POLICIES[arm]
        ax.plot([points[arm]["x"]], [points[arm]["y"]], linestyle="none",
                marker=style["marker"], markersize=style["size"],
                color=style["color"], markeredgecolor="white",
                markeredgewidth=0.7, label=style["label"], zorder=3)

    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.xaxis.set_major_locator(MultipleLocator(4))
    ax.yaxis.set_major_locator(MultipleLocator(2))
    ax.set_xlabel("Eventual accuracy (%)")
    ax.set_ylabel("Correct-on-time (%)")
    ax.grid(True, color="0.88", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(direction="out", length=3, width=0.8)
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 1.01), ncols=2,
              frameon=False, handletextpad=0.35, columnspacing=1.1,
              borderaxespad=0.0, labelspacing=0.3)
    fig.tight_layout(pad=0.2)

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_pdf, bbox_inches="tight", pad_inches=0.02, facecolor="white")
    if write_png:
        fig.savefig(out_pdf.with_suffix(".png"), dpi=300, bbox_inches="tight",
                    pad_inches=0.02, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--p2c", type=Path, help="override the P2C result JSON")
    parser.add_argument("--p3c", type=Path, help="override the P3C result JSON")
    parser.add_argument("--out-dir", type=Path,
                        default=config.REPORTS_DIR / "figures",
                        help="output directory (default: reports/figures)")
    parser.add_argument("--png", action="store_true",
                        help="also write 300-dpi PNG companions")
    args = parser.parse_args()

    overrides = {"p2c": args.p2c, "p3c": args.p3c}
    loaded = {}
    for name, spec in CASES.items():
        result_path = resolve_result(overrides[name], spec["default"])
        loaded[name] = (result_path, load_points(result_path, spec["order"]))

    # One axis frame for all four figures: the two runs span almost the same
    # range, so shared limits make the panels directly comparable.
    every_point = [item for _, points in loaded.values() for item in points.values()]
    xlim = padded_range([item["x"] for item in every_point])
    ylim = padded_range([item["y"] for item in every_point])

    for name, spec in CASES.items():
        result_path, points = loaded[name]
        for variant, include_arrival in (("", True), ("-no-arrival", False)):
            stem = f"{name}-accuracy-vs-on-time{variant}.pdf"
            plot(points, spec["order"], include_arrival,
                 args.out_dir / stem, args.png, xlim, ylim)
            print(f"wrote {args.out_dir / stem}")

        print(f"\n{name}  ({spec['description']}; source {result_path})")
        print(f"{'policy':14s} {'n':>5s} {'accuracy':>9s} {'on-time':>8s}")
        for arm in spec["order"]:
            item = points[arm]
            n = item["n"] if item["n"] is not None else 0
            print(f"{POLICIES[arm]['label']:14s} {n:5d} {item['x']:8.1f}% {item['y']:7.1f}%")
        print()


if __name__ == "__main__":
    main()
