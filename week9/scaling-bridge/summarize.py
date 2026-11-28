"""Generate incremental matched comparisons from validated phases."""
import json
import sys
from pathlib import Path

CONTRASTS = (
    ("coin-arrival", "arrival"), ("coin-arrival", "coin"),
    ("coin-arrival", "coin-live"), ("coin", "fixed4k"),
    ("coin", "fixed8k"), ("coin-arrival", "fixed4k"),
    ("coin-arrival", "fixed8k"), ("coin-live", "fixed4k"),
    ("coin-live", "fixed8k"), ("combined", "shuffle-load"),
)


def contrasts(summaries):
    by_phase = {(row["block"], row["arm"]): row for row in summaries}
    paired = []
    for block in sorted({row["block"] for row in summaries}):
        for treatment, control in CONTRASTS:
            a = by_phase.get((block, treatment))
            b = by_phase.get((block, control))
            if a is None or b is None:
                continue
            if a["trace_sha256"] != b["trace_sha256"]:
                raise ValueError(f"Unmatched traces: {block}, {treatment}, {control}")
            paired.append(calculate(block, treatment, control, [a], [b]))
    for treatment, control in CONTRASTS:
        matched = [r["block"] for r in paired if (r["treatment"], r["control"]) == (treatment, control)]
        if len(matched) >= 2:
            paired.append(calculate("pooled", treatment, control,
                [by_phase[(block, treatment)] for block in matched],
                [by_phase[(block, control)] for block in matched]))
    return paired


def calculate(block, treatment, control, a, b):
    good_a = sum(r["correct_on_time"] for r in a)
    good_b = sum(r["correct_on_time"] for r in b)
    gain = good_a / good_b - 1 if good_b else None
    n = sum(r["planned"] for r in a)
    delta = 100*(sum(r["correct"] for r in a) - sum(r["correct"] for r in b))/n
    return dict(block=block, treatment=treatment, control=control, n=n,
                good_a=good_a, good_b=good_b, relative_goodput=gain,
                accuracy_delta_pp=delta, meets_screen=gain is not None and gain >= .05-1e-12
                and delta >= -2-1e-12)


def write_tables(root, summaries, paired):
    lines = ["# Incremental bridge results", "",
             "| Block | Arm | On time and correct | Eventually correct | Goodput/min | Output tokens | Mean queue (s) | p95 latency (s) | Reductions | Cuts/binding |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in summaries:
        lines.append(f'| {r["block"]} | {r["arm"]} | {r["correct_on_time"]}/{r["planned"]} | '
                     f'{r["correct"]}/{r["planned"]} | {r["goodput_per_minute"]:.2f} | '
                     f'{r["total_output_tokens"]:,} | {r["mean_queue_s"]:.1f} | '
                     f'{r["p95_latency_s"]:.1f} | {r["reductions"]} | {r["cuts"]}/{r["binding_cuts"]} |')
    lines.extend(["", "| Block | Treatment | Control | Goodput gain | Accuracy delta (pp) | Point screen |",
                  "|---|---|---|---:|---:|---|"])
    for r in paired:
        gain = "—" if r["relative_goodput"] is None else f'{r["relative_goodput"]:+.1%}'
        lines.append(f'| {r["block"]} | {r["treatment"]} | {r["control"]} | {gain} | '
                     f'{r["accuracy_delta_pp"]:+.2f} | {r["meets_screen"]} |')
    path = root / "TABLES.md"
    temp = path.with_suffix(".tmp")
    temp.write_text("\n".join(lines)+"\n")
    temp.replace(path)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    summaries = json.loads((root/"summaries.json").read_text())
    write_tables(root, summaries, contrasts(summaries))
