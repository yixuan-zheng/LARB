# Incremental bridge results

| Block | Arm | On time and correct | Eventually correct | Goodput/min | Output tokens | Mean queue (s) | p95 latency (s) | Reductions | Cuts/binding |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| block-1 | arrival | 18/36 | 31/36 | 3.69 | 96,882 | 112.8 | 418.2 | 24 | 0/0 |
| block-1 | coin-arrival | 21/36 | 26/36 | 4.30 | 60,076 | 83.3 | 290.4 | 10 | 0/0 |
| block-1 | fixed4k | 19/36 | 31/36 | 3.89 | 91,458 | 106.6 | 423.0 | 0 | 0/0 |
| block-1 | fixed8k | 18/36 | 31/36 | 3.69 | 117,859 | 114.9 | 621.7 | 0 | 0/0 |
| block-1 | coin | 21/36 | 28/36 | 4.30 | 68,006 | 90.3 | 374.0 | 0 | 0/0 |
| block-1 | coin-live | 20/36 | 27/36 | 4.10 | 62,005 | 85.4 | 304.0 | 10 | 1/0 |
| block-2 | arrival | 12/36 | 28/36 | 2.46 | 114,700 | 129.3 | 489.1 | 24 | 0/0 |
| block-2 | coin-arrival | 19/36 | 27/36 | 3.89 | 75,285 | 94.4 | 401.9 | 9 | 0/0 |
| block-2 | fixed4k | 15/36 | 29/36 | 3.07 | 100,172 | 123.0 | 442.2 | 0 | 0/0 |
| block-2 | fixed8k | 10/36 | 29/36 | 2.05 | 141,726 | 136.3 | 675.1 | 0 | 0/0 |
| block-2 | coin | 17/36 | 24/36 | 3.48 | 92,547 | 101.5 | 591.4 | 0 | 0/0 |
| block-2 | coin-live | 21/36 | 27/36 | 4.30 | 76,323 | 87.4 | 369.6 | 9 | 2/0 |

| Block | Treatment | Control | Goodput gain | Accuracy delta (pp) | Point screen |
|---|---|---|---:|---:|---|
| block-1 | coin-arrival | arrival | +16.7% | -13.89 | False |
| block-1 | coin-arrival | coin | +0.0% | -5.56 | False |
| block-1 | coin-arrival | coin-live | +5.0% | -2.78 | False |
| block-1 | coin | fixed4k | +10.5% | -8.33 | False |
| block-1 | coin | fixed8k | +16.7% | -8.33 | False |
| block-1 | coin-arrival | fixed4k | +10.5% | -13.89 | False |
| block-1 | coin-arrival | fixed8k | +16.7% | -13.89 | False |
| block-1 | coin-live | fixed4k | +5.3% | -11.11 | False |
| block-1 | coin-live | fixed8k | +11.1% | -11.11 | False |
| block-2 | coin-arrival | arrival | +58.3% | -2.78 | False |
| block-2 | coin-arrival | coin | +11.8% | +8.33 | True |
| block-2 | coin-arrival | coin-live | -9.5% | +0.00 | False |
| block-2 | coin | fixed4k | +13.3% | -13.89 | False |
| block-2 | coin | fixed8k | +70.0% | -13.89 | False |
| block-2 | coin-arrival | fixed4k | +26.7% | -5.56 | False |
| block-2 | coin-arrival | fixed8k | +90.0% | -5.56 | False |
| block-2 | coin-live | fixed4k | +40.0% | -5.56 | False |
| block-2 | coin-live | fixed8k | +110.0% | -5.56 | False |
| pooled | coin-arrival | arrival | +33.3% | -8.33 | False |
| pooled | coin-arrival | coin | +5.3% | +1.39 | True |
| pooled | coin-arrival | coin-live | -2.4% | -1.39 | False |
| pooled | coin | fixed4k | +11.8% | -11.11 | False |
| pooled | coin | fixed8k | +35.7% | -11.11 | False |
| pooled | coin-arrival | fixed4k | +17.6% | -9.72 | False |
| pooled | coin-arrival | fixed8k | +42.9% | -9.72 | False |
| pooled | coin-live | fixed4k | +20.6% | -8.33 | False |
| pooled | coin-live | fixed8k | +46.4% | -8.33 | False |
