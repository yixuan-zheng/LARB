# Incremental bridge results

| Block | Arm | On time and correct | Eventually correct | Goodput/min | Output tokens | Mean queue (s) | p95 latency (s) | Reductions | Cuts/binding |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| block-1 | arrival | 27/36 | 32/36 | 5.70 | 113,719 | 21.6 | 412.8 | 12 | 0/0 |
| block-2 | coin-arrival | 27/36 | 28/36 | 5.70 | 76,941 | 20.6 | 275.9 | 7 | 0/0 |
| block-1 | coin-arrival | 28/36 | 29/36 | 5.91 | 69,728 | 18.0 | 222.6 | 5 | 0/0 |
| block-2 | arrival | 23/36 | 27/36 | 4.85 | 126,621 | 22.8 | 389.9 | 12 | 0/0 |
| block-1 | fixed4k | 29/36 | 31/36 | 6.12 | 90,474 | 20.4 | 277.0 | 0 | 0/0 |
| block-2 | fixed8k | 21/36 | 29/36 | 4.43 | 144,618 | 26.2 | 400.3 | 0 | 0/0 |
| block-1 | fixed8k | 27/36 | 32/36 | 5.70 | 116,776 | 21.5 | 381.1 | 0 | 0/0 |
| block-2 | fixed4k | 25/36 | 27/36 | 5.28 | 101,187 | 23.9 | 269.7 | 0 | 0/0 |
| block-1 | coin | 28/36 | 30/36 | 5.91 | 70,969 | 17.2 | 189.3 | 0 | 0/0 |

| Block | Treatment | Control | Goodput gain | Accuracy delta (pp) | Point screen |
|---|---|---|---:|---:|---|
| block-1 | coin-arrival | arrival | +3.7% | -8.33 | False |
| block-1 | coin-arrival | coin | +0.0% | -2.78 | False |
| block-1 | coin | fixed4k | -3.4% | -2.78 | False |
| block-1 | coin | fixed8k | +3.7% | -5.56 | False |
| block-1 | coin-arrival | fixed4k | -3.4% | -5.56 | False |
| block-1 | coin-arrival | fixed8k | +3.7% | -8.33 | False |
| block-2 | coin-arrival | arrival | +17.4% | +2.78 | True |
| block-2 | coin-arrival | fixed4k | +8.0% | +2.78 | True |
| block-2 | coin-arrival | fixed8k | +28.6% | -2.78 | False |
| pooled | coin-arrival | arrival | +10.0% | -2.78 | False |
| pooled | coin-arrival | fixed4k | +1.9% | -1.39 | False |
| pooled | coin-arrival | fixed8k | +14.6% | -5.56 | False |
