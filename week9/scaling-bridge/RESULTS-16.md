# 16-slot bridge results

PACE job **7389307** finished November 27, 2026 at 8:07 p.m. Eastern after 2h 26m 05s on one L40S. All six core arms completed on both independent 36-question blocks. Each phase received its 36 scored and 20 background requests. All 12 phases were timing-valid, with zero client errors. The maximum scored client injection and engine submission lags were 16.8 ms and 170.7 ms, respectively. The 30-second pulse qualified at 16 running slots and 37–38 waiting requests. Unscored live qualification recorded 11 cuts, six binding. Qualification is excluded from the scored comparison.

## Main comparison

| Block | Coin seed | Uniform-High admission correct on time / eventual | Probabilistic + admission correct on time / eventual | Relative goodput | Eventual accuracy delta |
|---|---:|---|---|---:|---:|
| 1 | 151 | 18/36 · 31/36 | 21/36 · 26/36 | +16.7% | −13.89 pp |
| 2 | 411 | 12/36 · 28/36 | 19/36 · 27/36 | +58.3% | −2.78 pp |
| Pooled | | 30/72 · 59/72 | 40/72 · 53/72 | +33.3% | −8.33 pp |

Probabilistic + admission reduced output tokens by 36.0% and mean queue latency from 121.0 to 88.9 seconds versus uniform-High admission. Eleven requests changed from failing the correct-on-time endpoint to passing, and one changed in the opposite direction. Two requests gained eventual correctness and eight lost it. Both blocks exceeded the +5% relative goodput target. The eventual accuracy loss exceeded the two-point allowance in each block and in the pooled comparison.

## All core arms

| Arm | Correct on time / 72 | Eventually correct / 72 | Goodput/min | Output tokens | Mean queue, s | Reductions | Cuts / binding |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed 4K | 34 | 60 | 3.48 | 191,630 | 114.8 | 0 | 0 / 0 |
| Fixed 8K | 28 | 60 | 2.87 | 259,585 | 125.6 | 0 | 0 / 0 |
| Uniform-High admission | 30 | 59 | 3.07 | 211,582 | 121.0 | 48 | 0 / 0 |
| Probabilistic-only | 38 | 52 | 3.89 | 160,553 | 95.9 | 0 | 0 / 0 |
| Probabilistic + admission | 40 | 53 | 4.10 | 135,361 | 88.9 | 19 | 0 / 0 |
| Probabilistic + admission/live | 41 | 54 | 4.20 | 138,328 | 86.4 | 19 | 3 / 0 |

Adding admission to the probabilistic policy met the pooled point screen versus probabilistic-only, with +5.3% goodput, +1.39 points eventual accuracy, and 15.7% fewer output tokens. Block 1 tied goodput and lost two eventual answers. Block 2 gained two on-time answers and three eventual answers. Adding live-cut eligibility produced one more on-time and one more eventual answer overall. None of the three scored cuts bound, so the observed difference cannot establish a benefit from active reasoning truncation. No probabilistic arm cleared the joint point screen against either fixed budget. Combined and shuffle were outside this retry's core matrix.

The 16-slot mixed-math result supports heterogeneous caps as a way to reduce congestion, with a substantial accuracy trade-off against uniform High. It also gives a block-dependent positive signal for applying admission to the probabilistic policy. The larger AIME study used a different workload and capacity profile. Its queue-aware admission result remains informative, while this run supplies the matched policy comparison on our workload. The 32-slot bridge remains pending at this report. Two blocks cannot establish the two-point accuracy margin, and the questions were previously evaluated.

Job 7386236's Block 1 baseline remains individually valid, with 19/36 correct on time and 31/36 eventual. Its second arm failed on the filler dispatch bug. It is excluded from the matched retry matrix.

[Per-block tables](results/16-7389307/TABLES.md) · [Request-paired changes](results/16-7389307/request-paired.csv) · [Presentation figure](results/16-7389307/bridge-comparison.svg)
