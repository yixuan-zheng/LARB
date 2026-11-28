# Incremental bridge results

| Block | Arm | On time and correct | Eventually correct | Goodput/min | Output tokens | Mean queue (s) | p95 latency (s) | Reductions | Cuts/binding |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| block-1 | arrival | 23/36 | 31/36 | 4.85 | 115,594 | 33.4 | 568.7 | 12 | 0/0 |
| block-2 | coin-arrival | 24/36 | 27/36 | 5.07 | 76,399 | 33.1 | 390.2 | 7 | 0/0 |
| block-1 | coin-arrival | 27/36 | 30/36 | 5.70 | 68,136 | 27.5 | 259.8 | 5 | 0/0 |
| block-2 | arrival | 17/36 | 28/36 | 3.59 | 131,152 | 36.1 | 528.6 | 12 | 0/0 |
| block-1 | fixed4k | 22/36 | 31/36 | 4.64 | 93,675 | 34.4 | 365.3 | 0 | 0/0 |
| block-2 | fixed8k | 17/36 | 30/36 | 3.59 | 135,848 | 38.0 | 614.4 | 0 | 0/0 |
| block-1 | fixed8k | 23/36 | 31/36 | 4.85 | 120,845 | 35.9 | 562.5 | 0 | 0/0 |
| block-2 | fixed4k | 15/36 | 29/36 | 3.17 | 106,215 | 38.8 | 407.8 | 0 | 0/0 |
| block-1 | coin | 26/36 | 30/36 | 5.49 | 68,739 | 27.4 | 335.9 | 0 | 0/0 |

| Block | Treatment | Control | Goodput gain | Accuracy delta (pp) | Point screen |
|---|---|---|---:|---:|---|
| block-1 | coin-arrival | arrival | +17.4% | -2.78 | False |
| block-1 | coin-arrival | coin | +3.8% | +0.00 | False |
| block-1 | coin | fixed4k | +18.2% | -2.78 | False |
| block-1 | coin | fixed8k | +13.0% | -2.78 | False |
| block-1 | coin-arrival | fixed4k | +22.7% | -2.78 | False |
| block-1 | coin-arrival | fixed8k | +17.4% | -2.78 | False |
| block-2 | coin-arrival | arrival | +41.2% | -2.78 | False |
| block-2 | coin-arrival | fixed4k | +60.0% | -5.56 | False |
| block-2 | coin-arrival | fixed8k | +41.2% | -8.33 | False |
| pooled | coin-arrival | arrival | +27.5% | -2.78 | False |
| pooled | coin-arrival | fixed4k | +37.8% | -4.17 | False |
| pooled | coin-arrival | fixed8k | +27.5% | -5.56 | False |
