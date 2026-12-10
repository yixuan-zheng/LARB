# Compact data used by the examples

These files are small, human-readable extracts of the experiment records that
back the paper. They are copies or transcriptions, not new measurements.

| File | Source | Purpose |
|---|---|---|
| `p2c-summary.json` | verbatim copy of `week8/scaled-serving/results/p2c/final/summary.json` (gitignored) | Figure 2 left panel and the P2C rows of the live-cut table |
| `p3c-summary.json` | verbatim copy of `week8/scaled-serving/results/p3c/final/summary.json` (gitignored) | Figure 2 right panel, Table 3 (pre/post-burst eventual accuracy and burst-window correct-on-time), and the P3C rows of the live-cut table |
| `p2c-paired.csv`, `p3c-paired.csv` | verbatim copies of the `paired.csv` files beside the two summaries (gitignored) | question-paired differences and bootstrap intervals quoted in §5.1 |
| `family-slope.csv` | transcribed from `week8/scaled-serving/reports/POOL-SLOPE-REANALYSIS.md` §2 | Figure 1 (4K vs 8K accuracy by problem family) and the conversion/derailment counts in §2.2 |
| `aime-dose-response.csv` | transcribed from `POOL-SLOPE-REANALYSIS.md` §2 | the 4K/6K/8K AIME dose-response quoted in §2.2 |

The `week8/scaled-serving/results/` tree is gitignored because it contains large
raw vLLM request dumps. The two `*-summary.json` files keep every aggregate
number needed by the plotting and table scripts while staying under 30 KB each.
The CSV transcriptions let the figure/table presentation be rebuilt without
restoring those archives. `make_figures.py` automatically uses the raw request
trees for Figure 1 when they are present, and otherwise falls back to
`family-slope.csv`; both routes produce the same PNG.

`examples/output/` is generated and should not be committed.
