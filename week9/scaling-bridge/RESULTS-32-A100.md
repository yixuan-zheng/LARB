# A100 32-slot results

Job **7386301**, one A100 80 GB PCIe, ended after **2h 07m 53s** with nine valid phases. It reached 32 running slots, 31 waiting requests and 12 binding cuts in the unscored live fixture. The admission-only fixture logged zero cuts. See the [timing-valid block tables](results/32-7386301/TABLES.md) and [request-paired contrasts](results/32-7386301/request-paired.csv).

| Block | Correct on time, uniform → probabilistic | Eventually correct, uniform → probabilistic | Goodput gain | Output tokens, uniform → probabilistic |
|---|---:|---:|---:|---:|
| 1 | 23 → 27 | 31 → 30 | +17.4% | 115,594 → 68,136 |
| 2 | 17 → 24 | 28 → 27 | +41.2% | 131,152 → 76,399 |
| Pooled | 40 → 51 | 59 → 57 | +27.5% | 246,746 → 144,535 |

Each primary block exceeded the goodput threshold and lost one eventual answer out of 36 (−2.78 points). On Block 1, probabilistic + admission versus probabilistic-only was 27 vs 26 correct on time and 30 eventual for both. The Block 2 probabilistic-only arm never ran. Neither live arm was eligible for scoring. The rejected Block 2 live phase retained full coverage, but three background requests exceeded the 250 ms engine-submission timing limit. Their delays were predominantly before handler entry. [Rejected timing record](results/32-7386301/validity/block-2-coin-live.json)

The two 32-slot configurations share byte-identical scored traces. On the four arms completed over both blocks, the A100 had greater mean queues than the H100. That describes these runs under the frozen workload. It does not isolate a hardware effect. [Congestion comparison](figures/a100-h100-congestion.svg) · [Final report](FINAL-REPORT.md)
