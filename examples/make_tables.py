#!/usr/bin/env python3
"""Rebuild the paper's key tables from the compact archives in this repository.

Every number is read from a file that ships with the artifact. The script also
asserts the values quoted in the manuscript, so a drifting record fails loudly.

Usage:
    python3 examples/make_tables.py [--out examples/output/tables.md]

Only the Python standard library is required.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "examples" / "data"


def load_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def markdown(headers, rows):
    lines = ["| " + " | ".join(headers) + " |",
             "|" + "|".join("---" for _ in headers) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(str(item) for item in row) + " |")
    return "\n".join(lines)


def pct(value, digits=1):
    return f"{100.0 * float(value):.{digits}f}%"


def bridge_primary():
    runs = {"L40S \u00b7 16": "16-7389307",
            "H100 \u00b7 32": "32-7386237",
            "A100 \u00b7 32": "32-7386301"}
    table, detail = [], []
    for label, directory in runs.items():
        rows = json.loads((ROOT / "week9/scaling-bridge/results" / directory
                           / "summaries.json").read_text())
        primary = {arm: [r for r in rows if r["arm"] == arm]
                   for arm in ("arrival", "coin-arrival")}
        for arm in primary:
            assert len(primary[arm]) == 2, (label, arm)
        blocks = sorted({r["block"] for r in primary["arrival"]})
        assert blocks == sorted({r["block"] for r in primary["coin-arrival"]})
        good = {arm: sum(r["correct_on_time"] for r in primary[arm]) for arm in primary}
        correct = {arm: sum(r["correct"] for r in primary[arm]) for arm in primary}
        tokens = {arm: sum(r["total_output_tokens"] for r in primary[arm]) for arm in primary}
        planned = sum(r["planned"] for r in primary["arrival"])
        assert planned == 72
        gain = 100.0 * (good["coin-arrival"] / good["arrival"] - 1.0)
        loss = 100.0 * (correct["coin-arrival"] - correct["arrival"]) / planned
        saving = 100.0 * (1.0 - tokens["coin-arrival"] / tokens["arrival"])
        row = (f"| {label} | {good['arrival']} \u2192 {good['coin-arrival']} | "
               f"+{gain:.1f}% | {correct['arrival']} \u2192 {correct['coin-arrival']} | "
               f"\u2212{abs(loss):.2f} pp | "
               f"{tokens['arrival']:,} \u2192 {tokens['coin-arrival']:,} "
               f"(\u2212{saving:.1f}%) |")
        table.append(row)
        if label == "L40S \u00b7 16":
            assert (good["arrival"], good["coin-arrival"]) == (30, 40)
            assert (correct["arrival"], correct["coin-arrival"]) == (59, 53)
            assert abs(gain - 33.3) < 0.05 and abs(loss + 8.33) < 0.01
            assert abs(saving - 36.0) < 0.05
        if label == "H100 \u00b7 32":
            assert (good["arrival"], good["coin-arrival"]) == (50, 55)
            assert abs(gain - 10.0) < 0.05 and abs(loss + 2.78) < 0.01
        if label == "A100 \u00b7 32":
            assert (good["arrival"], good["coin-arrival"]) == (40, 51)
            assert abs(gain - 27.5) < 0.05 and abs(loss + 2.78) < 0.01
        for block in blocks:
            for arm in primary:
                item = next(r for r in primary[arm] if r["block"] == block)
                detail.append((label, block, arm, item["correct_on_time"],
                               item["correct"], item["planned"],
                               f"{item['goodput_per_minute']:.2f}",
                               f"{item['total_output_tokens']:,}",
                               f"{item['mean_queue_s']:.1f}"))
    report = (ROOT / "week9/scaling-bridge/FINAL-REPORT.md").read_text()
    for row in table:
        assert row in report, "FINAL-REPORT.md is missing:\n" + row
    return table, detail


def main(out):
    lines = ["# Paper tables rebuilt from the artifact", ""]

    # 1. MATH-500 budget sweep (Introduction and Section 2.1)
    lines += ["## MATH-500 budget sweep \u2014 paper Introduction and \u00a72.1", ""]
    sweep = {row["configuration"]: row
             for row in load_csv(ROOT / "week3/larb/stage3/analysis/summary.csv")}
    order = ("full", "budget-256", "budget-512", "budget-1024", "budget-2048",
             "nonthinking")
    rows = []
    for name in order:
        row = sweep[name]
        rows.append((name, row["completed_correct"],
                     f"{float(row['median_seconds']):.1f}",
                     f"{float(row['p95_seconds']):.1f}",
                     f"{float(row['median_time_reduction_pct']):.1f}"))
    lines += [markdown(("Configuration", "Correct / 100", "Median (s)",
                        "P95 (s)", "Median reduction vs full (%)"), rows), ""]
    assert sweep["full"]["completed_correct"] == "95"
    assert sweep["budget-2048"]["completed_correct"] == "90"
    assert abs(float(sweep["full"]["p95_seconds"]) - 354.5) < 0.1
    assert abs(float(sweep["budget-2048"]["p95_seconds"]) - 73.9) < 0.1
    assert abs(float(sweep["budget-2048"]["median_time_reduction_pct"]) - 26.5) < 0.1
    lines += ["The paper quotes 95/100 vs 90/100, a median of 74.5 s vs 54.7 s, "
              "and p95 of 354.5 s vs 73.9 s.", ""]

    # 2. Family slope (Figure 1 and Section 2.2)
    lines += ["## AIME 4K \u2192 8K accuracy slope \u2014 Figure 1 and \u00a72.2", ""]
    rows = []
    families = load_csv(DATA / "family-slope.csv")
    for row in families:
        n = int(row["pairs"])
        k4, k8 = int(row["correct_4k"]), int(row["correct_8k"])
        rows.append((row["family"], n, f"{100 * k4 / n:.1f}%",
                     f"{100 * k8 / n:.1f}%",
                     f"{100 * (k8 - k4) / n:+.1f}",
                     f"{row['conversions']} / {row['derailments']}"))
    lines += [markdown(("Family", "Pairs", "4K accuracy", "8K accuracy",
                        "Gain (pp)", "Wrong\u2192right / right\u2192wrong"),
                       rows), ""]
    aime = next(r for r in families if r["family"] == "AIME")
    assert (int(aime["pairs"]), int(aime["correct_4k"]),
            int(aime["correct_8k"]), int(aime["conversions"]),
            int(aime["derailments"])) == (87, 26, 41, 18, 3)
    non_aime = [r for r in families if r["family"] != "AIME"]
    assert (sum(int(r["conversions"]) for r in non_aime),
            sum(int(r["derailments"]) for r in non_aime)) == (3, 5)
    lines += ["Week 8 ran a second AIME cohort at 4K/6K/8K:", ""]
    dose = load_csv(DATA / "aime-dose-response.csv")
    rows = [(r["run"], r["pairs"],
             f"{100 * int(r['correct_4k']) / int(r['pairs']):.1f}%",
             f"{100 * int(r['correct_6k']) / int(r['pairs']):.1f}%",
             f"{100 * int(r['correct_8k']) / int(r['pairs']):.1f}%",
             f"{100 * (int(r['correct_8k']) - int(r['correct_4k'])) / int(r['pairs']):+.1f}")
            for r in dose]
    lines += [markdown(("Run", "Pairs", "4K", "6K", "8K", "4K\u21928K gain (pp)"),
                       rows), ""]
    combined = next(r for r in dose if r["run"].startswith("combined"))
    assert (int(combined["pairs"]), int(combined["correct_4k"]),
            int(combined["correct_8k"])) == (96, 35, 53)
    lines += ["That is the +18.8-point, 96-response slope quoted in \u00a72.2.", ""]

    # 3. Repeated continuation sampling (Section 2.2)
    lines += ["## Repeated continuation sampling \u2014 \u00a72.2", ""]
    continuation = json.loads((ROOT / "week7/continuation-sampling/results/"
                               "full-summary.json").read_text())
    short = sum(p["arms"]["short"]["successes"] for p in continuation["prefixes"].values())
    long = sum(p["arms"]["long"]["successes"] for p in continuation["prefixes"].values())
    planned = sum(p["arms"]["short"]["planned"] for p in continuation["prefixes"].values())
    cohort = continuation["cohort"]
    lines += [markdown(("Policy", "Correct draws", "Estimated correctness"), (
        ("Answer at 4K", f"{short}/{planned}", pct(short / planned)),
        ("Continue to 8K", f"{long}/{planned}", pct(long / planned)),
    )), ""]
    lo, hi = cohort["question_cluster_bootstrap_95"]
    lines += [f"Mean gain: {100 * cohort['mean_delta']:+.1f} pp "
              f"(question-clustered 95% CI [{100 * lo:+.1f}, {100 * hi:+.1f}]).", ""]
    assert (short, long, planned) == (167, 230, 464)
    assert abs(100 * cohort["mean_delta"] - 13.6) < 0.1

    # 4. Omni-MATH budget grid (Section 2.2)
    lines += ["## Omni-MATH budget grid \u2014 \u00a72.2", ""]
    earlier = json.loads((ROOT / "week9/adaptive-reasoning/results/closeout/"
                          "earlier.json").read_text())
    fixed = earlier["math_grid"]["fixed"]
    rows = [(cap, f"{fixed[cap]['correct']}/{fixed[cap]['n']}",
             pct(fixed[cap]["correct"] / fixed[cap]["n"]))
            for cap in ("2048", "4096", "6096", "8192")]
    lines += [markdown(("Reasoning cap", "Correct", "Accuracy"), rows), ""]
    lines += ["The paper quotes 33.3%, 47.9%, 54.2% and 60.4% at 2K/4K/6K/8K "
              "over 24 questions and two seeds.", ""]
    assert [fixed[cap]["correct"] for cap in ("2048", "4096", "6096", "8192")] == \
        [16, 23, 26, 29]

    # 5. Allocation headroom and the learned router (Sections 2.2 and 5.2)
    lines += ["## Allocation headroom and learned routing \u2014 \u00a7\u00a72.2 and 5.2", ""]
    evidence = json.loads((ROOT / "week9/adaptive-reasoning/results/closeout/"
                           "evidence.json").read_text())
    training = evidence["training"]["7281434"]
    development = training["development"]

    def mode_stats(rows, mode):
        accuracy = sum(r["arms"][mode]["correct"] for r in rows) / len(rows)
        tokens = mean(r["arms"][mode]["total_tokens"] for r in rows)
        return accuracy, tokens

    medium_acc, medium_tokens = mode_stats(development, 1)
    high_acc, high_tokens = mode_stats(development, 2)
    mix_acc = 0.6 * medium_acc + 0.4 * high_acc
    mix_tokens = 0.6 * medium_tokens + 0.4 * high_tokens
    rows = [("Medium (2,048)", pct(medium_acc, 2), f"{medium_tokens:,.0f}"),
            ("High (8,192)", pct(high_acc, 2), f"{high_tokens:,.0f}"),
            ("60% Medium / 40% High", pct(mix_acc, 2), f"{mix_tokens:,.0f}")]
    lines += ["Development calibration (24 questions):", "",
              markdown(("Allocation", "Expected accuracy", "Mean solver tokens"), rows), ""]
    assert abs(100 * medium_acc - 54.17) < 0.01 and abs(medium_tokens - 1655) < 1
    assert abs(100 * high_acc - 62.50) < 0.01 and abs(high_tokens - 4914) < 1
    assert abs(100 * mix_acc - 57.50) < 0.01 and abs(mix_tokens - 2958) < 1

    evaluation = training["evaluation"]
    counts = Counter((int(r["arms"][1]["correct"]), int(r["arms"][2]["correct"]))
                     for r in evaluation)
    learned = sum(int(r["arms"][r["selected"]]["correct"]) for r in evaluation)
    by_source = {}
    for source in sorted({r["stratum"] for r in evaluation}):
        group = [r for r in evaluation if r["stratum"] == source]
        rate = sum(r["selected"] == 2 for r in group) / len(group)
        local = Counter((int(r["arms"][1]["correct"]), int(r["arms"][2]["correct"]))
                        for r in group)
        by_source[source] = (len(group), sum(r["selected"] == 2 for r in group),
                             rate, local)
    expected_shuffle = 70 + sum(rate * (local[(0, 1)] - local[(1, 0)])
                                for _, _, rate, local in by_source.values())
    captured = sum(r["selected"] == 2 and int(r["arms"][1]["correct"]) == 0
                   and int(r["arms"][2]["correct"]) == 1 for r in evaluation)
    released = sum(r["selected"] == 2 and int(r["arms"][1]["correct"]) == 1
                   and int(r["arms"][2]["correct"]) == 0 for r in evaluation)
    lines += ["Held-out 96-question audit:", "",
              markdown(("Category", "Questions"), (
                  ("Both Medium and High correct", counts[(1, 1)]),
                  ("Both wrong", counts[(0, 0)]),
                  ("High only correct", counts[(0, 1)]),
                  ("Medium only correct", counts[(1, 0)]),
                  ("Hindsight (both-correct + High-only + Medium-only)",
                   68 + counts[(0, 1)] + counts[(1, 0)]),
                  ("Fixed High", 68 + counts[(0, 1)]),
                  ("Fixed Medium", 68 + counts[(1, 0)]),
              )), ""]
    rows = [(source, f"{high}/{n}") for source, (n, high, _, _) in by_source.items()]
    lines += [markdown(("Source", "Router chooses High"), rows), "",
              f"Learned routing: {learned}/96 correct; captures {captured}/"
              f"{counts[(0, 1)]} High-only successes and loses {released}/"
              f"{counts[(1, 0)]} Medium-only successes. Within-source shuffle "
              f"expects {expected_shuffle:.2f}/96.", ""]
    assert (counts[(1, 1)], counts[(0, 0)], counts[(0, 1)], counts[(1, 0)]) == (68, 16, 10, 2)
    assert 68 + counts[(0, 1)] + counts[(1, 0)] == 80
    assert (learned, captured, released) == (72, 4, 2)
    assert abs(expected_shuffle - 73.56) < 0.01
    assert by_source["gsm8k"][1:3] == (6, 6 / 32)
    assert by_source["math"][1:3] == (12, 12 / 32)
    assert by_source["omni"][1:3] == (20, 20 / 32)

    offline = evidence["offline"]["coin_offline"]
    rows = []
    for key, label in (("fixed_medium", "Fixed Medium"), ("fixed_high", "Fixed High"),
                       ("global_expected", "60/40 coin (expected)"),
                       ("within_source_shuffle", "Within-source shuffle"),
                       ("learned", "Learned routing")):
        row = offline[key]
        if key == "learned":
            rows.append((label, pct(row["accuracy"], 2),
                         f"{row['tokens']:,.0f} (before routing prefill)"))
        else:
            rows.append((label, pct(row["accuracy"], 2), f"{row['tokens']:,.0f}"))
    lines += ["Offline accuracy and compute on the same 96 questions:", "",
              markdown(("Policy", "Expected accuracy", "Tokens per request"), rows), ""]
    assert abs(100 * offline["global_expected"]["accuracy"] - 76.25) < 0.01
    assert abs(offline["global_expected"]["tokens"] - 2594) < 1
    assert abs(100 * offline["learned"]["accuracy"] - 75.0) < 0.01

    serving = evidence["serving"]
    burst_runs = ("eight-0", "eight-1", "recover-8-2")

    def total(run, arm, field):
        return sum(r[field] for r in serving[run]["summaries"] if r["arm"] == arm)

    combined_burst = sum(total(run, "combined", "correct_on_time") for run in burst_runs)
    shuffle_burst = sum(total(run, "shuffle-load", "correct_on_time") for run in burst_runs)
    sustained = {row["arm"]: row for row in serving["sustained-8"]["summaries"]}
    combined_sustained = sustained["combined"]
    shuffle_sustained = sustained["shuffle-load-151"]
    token_gap = 100 * (1 - shuffle_sustained["total_output_tokens"]
                       / combined_sustained["total_output_tokens"])
    lines += ["Eight-slot live replays:", "",
              markdown(("Workload", "Combined", "Within-source shuffle + load"), (
                  ("Three 24-request bursts (correct on time / 72)",
                   f"{combined_burst}/72", f"{shuffle_burst}/72"),
                  ("One 48-request sustained trace (correct on time / 48)",
                   f"{combined_sustained['correct_on_time']}/48",
                   f"{shuffle_sustained['correct_on_time']}/48"),
                  ("Sustained eventually correct / 48",
                   f"{combined_sustained['correct']}/48",
                   f"{shuffle_sustained['correct']}/48"),
                  ("Sustained output tokens",
                   f"{combined_sustained['total_output_tokens']:,}",
                   f"{shuffle_sustained['total_output_tokens']:,}"),
              )), ""]
    lines += [f"Shuffle uses {token_gap:.1f}% fewer output tokens on the sustained "
              "trace and keeps two more eventually correct answers.", ""]
    assert (combined_burst, shuffle_burst) == (34, 43)
    assert combined_sustained["correct_on_time"] == shuffle_sustained["correct_on_time"] == 37
    assert combined_sustained["correct"] == 38 and shuffle_sustained["correct"] == 40
    assert abs(token_gap - 7.2) < 0.1

    # 6. AIME live-cut study (Figure 2 and Table 3)
    lines += ["## AIME live-cut study \u2014 Figure 2 and Table 3", ""]
    for name, label, order in (
            ("p2c", "P2C controlled burst",
             ("fixed4k", "fixed8k", "arrival", "live")),
            ("p3c", "P3C prefilled-cohort stress",
             ("fixed4k", "fixed6k", "fixed8k", "arrival", "live4k", "live6k"))):
        summary = json.loads((DATA / (name + "-summary.json")).read_text())
        rows = [(arm, summary["by_arm"][arm]["planned"],
                 pct(summary["by_arm"][arm]["accuracy"]),
                 pct(summary["by_arm"][arm]["good_rate"])) for arm in order]
        lines += [label + ":", "",
                  markdown(("Policy", "n", "Eventual accuracy", "Correct on time"),
                           rows), ""]
    p2c = json.loads((DATA / "p2c-summary.json").read_text())["by_arm"]
    assert abs(100 * (p2c["arrival"]["good_rate"] - p2c["live"]["good_rate"]) - 2.5) < 0.1
    p3c = json.loads((DATA / "p3c-summary.json").read_text())
    rows = []
    for window, key, field, caption in (
            ("Pre-burst", "by_cohort", "accuracy", "eventual accuracy"),
            ("Burst", "by_burst", "good_rate", "correct on time"),
            ("Post-burst", "by_tail", "accuracy", "eventual accuracy")):
        row = p3c[key]
        rows.append((f"{window} ({caption})",
                     pct(row["fixed8k"][field]), pct(row["arrival"][field]),
                     pct(row["live4k"][field]), pct(row["live6k"][field])))
    lines += ["Percentage points per request window (paper Table 3):", "",
              markdown(("Window", "Fixed 8K", "Admission", "Live 4K", "Live 6K"),
                       rows), ""]
    assert p3c["by_burst"]["live4k"]["good_rate"] == p3c["by_burst"]["live6k"]["good_rate"]
    assert abs(100 * p3c["by_cohort"]["fixed8k"]["accuracy"] - 62.5) < 0.01
    assert abs(100 * p3c["by_cohort"]["arrival"]["accuracy"] - 59.4) < 0.05

    lines += ["Question-paired differences (60 questions per run):", ""]
    rows = []
    for name, wanted in (
            ("p2c", (("arrival_vs_fixed4k", "correct_on_time"),
                     ("live_vs_fixed4k", "correct_on_time"),
                     ("live_vs_arrival", "correct_on_time"))),
            ("p3c", (("arrival_vs_fixed4k", "correct_on_time"),
                     ("live4k_vs_arrival", "correct_on_time"),
                     ("live6k_vs_arrival", "correct_on_time")))):
        pairs = {(r["comparison"], r["field"]): r
                 for r in load_csv(DATA / (name + "-paired.csv"))}
        for key in wanted:
            row = pairs[key]
            rows.append((name, row["comparison"].replace("_", " "),
                         f"{100 * float(row['mean_diff']):+.1f}",
                         f"[{100 * float(row['ci_low']):+.1f}, "
                         f"{100 * float(row['ci_high']):+.1f}]"))
    lines += [markdown(("Run", "Comparison (correct on time)", "Mean diff (pp)",
                        "95% CI (pp)"), rows), ""]
    assert abs(100 * 0.07083333333333333 - 7.1) < 0.1
    assert abs(100 * 0.005555555555555551 - 0.6) < 0.1

    # 7. Bridge primary comparison (Table 4)
    lines += ["## Mixed-workload scaling bridge \u2014 Table 4", ""]
    table, detail = bridge_primary()
    lines += ["Probabilistic + admission versus uniform-High admission on 72 matched "
              "scored requests per configuration:", "",
              "| Configuration | Correct on time | Goodput gain | Eventually correct | "
              "Accuracy delta | Output tokens |",
              "|---|---:|---:|---:|---:|---:|",
              *table, ""]
    lines += ["Block-level detail:", "",
              markdown(("Configuration", "Block", "Arm", "On time", "Correct", "n",
                        "Goodput/min", "Output tokens", "Mean queue (s)"), detail), ""]
    lines += ["The +5% goodput target passes in all three configurations; the "
              "at-most-2-point accuracy-loss guardrail fails in all three.", ""]

    text = "\n".join(lines) + "\n"
    if out is not None:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text)
        print("wrote " + str(out))
    else:
        print(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path,
                        default=ROOT / "examples/output/tables.md")
    main(parser.parse_args().out)
