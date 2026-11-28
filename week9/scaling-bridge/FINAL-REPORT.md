# Scaling bridge closeout

**Probabilistic allocation with queue-aware admission improved deadline goodput and reduced output tokens on all three tested configurations. It missed the eventual-accuracy guardrail on all three pooled comparisons.** The H100 and A100 both completed the primary comparison, though each stopped before completing the live-cut comparison.

## Jobs and validity

| Job | Configuration | State and elapsed | Scored evidence |
|---|---|---|---|
| 7389307 | L40S, 16 slots | Completed, 2h 26m 05s | 12 valid phases, six arms on both blocks |
| 7386237 | H100, 32 slots | Failed, 1h 33m 58s | Nine valid phases |
| 7386301 | A100 80 GB PCIe, 32 slots | Failed, 2h 07m 53s | Nine valid phases |
| 7386236 | Original L40S, 16 slots | Failed, 51m 40s | One valid baseline archived separately |

The A100 ended November 28 at 4:08:49 a.m. Eastern. It reached 32 active slots and 31 waiting requests, with 12 binding cuts in qualification and zero cuts in admission-only. The nine accepted A100 phases each recorded all 64 requests with no client errors. Their worst client injection and engine-submission lags were 25.5 ms and 165.2 ms.

Both 32-slot jobs stopped at Block 2 probabilistic + admission/live. On A100, three filler requests arrived at the ASGI handler late, with engine-submission lags of 875, 626, and 376 ms against the frozen 250 ms limit. All 64 had receipts and the client reported zero request errors. H100's worst delay was 1,183 ms, mostly between handler setup and stream dispatch, with a second request delayed before the handler. The logs localize the delay intervals. Their underlying cause remains unverified. Both failed phases are excluded. Block 1 probabilistic + live and Block 2 probabilistic-only never ran on either card. Combined and within-source shuffle were not reached.

## Primary comparison

Probabilistic + admission-only versus uniform-High admission-only. Each row compares the same 72 scored requests within one configuration. The A100 and H100 traces are byte-identical. The L40S uses a different traffic shape and slot count.

| Configuration | Correct on time, uniform → probabilistic | Relative goodput | Eventually correct, uniform → probabilistic | Accuracy delta | Output tokens, uniform → probabilistic |
|---|---:|---:|---:|---:|---:|
| L40S · 16 | 30 → 40 | +33.3% | 59 → 53 | −8.33 pp | 211,582 → 135,361 (−36.0%) |
| H100 · 32 | 50 → 55 | +10.0% | 59 → 57 | −2.78 pp | 240,340 → 146,669 (−39.0%) |
| A100 · 32 | 40 → 51 | +27.5% | 59 → 57 | −2.78 pp | 246,746 → 144,535 (−41.4%) |

On A100, Block 1 improved goodput by 17.4% (23 → 27 correct on time), and Block 2 by 41.2% (17 → 24). Each lost one eventual answer out of 36. Mean queue time fell from 34.7 to 30.3 seconds across the two blocks. The A100's pooled probabilistic + admission arm also beat fixed 4K and fixed 8K in goodput by 37.8% and 27.5%, with accuracy losses of 4.17 and 5.56 points. On the one A100 block with a probabilistic-only match, adding admission increased correct-on-time answers from 26 to 27, with eventual correctness unchanged at 30/36. That is a 3.8% goodput gain on one block.

The +5% relative goodput criterion passed in all three pooled comparisons. The at-most-two-point accuracy loss criterion failed in all three. Both 32-slot configurations show the same pooled two-answer accuracy cost and similar token savings, while the goodput gains differ. The two blocks are screens, and the repeated questions and seed assignments cannot support a hardware-generalization or noninferiority claim.

L40S's three scored live cuts were nonbinding. Both larger cards demonstrated binding cuts in unscored qualification, and neither yielded a valid scored live comparison. The scaling team's AIME results show that cutting can transfer timeliness at a cost to the running cohort. This mixed-math experiment adds direct scale evidence for probabilistic + admission-only and leaves active truncation's incremental value unresolved.

Under supplemental numeric equivalence on A100, probabilistic + admission moves from 57/72 to 59/72 eventual, and uniform-High admission from 59/72 to 61/72. The −2.78-point gap is unchanged. The frozen normalized exact-match endpoint remains primary. The audit distinguishes mathematical mistakes, reasoning-closure and answer-limit failures, and formatting-only mismatches.

[L40S report](RESULTS-16.md) · [H100 report](RESULTS-32-H100.md) · [A100 block-level tables](results/32-7386301/TABLES.md) · [A100 request-paired changes](results/32-7386301/request-paired.csv) · [A100 figure](results/32-7386301/bridge-comparison.svg) · [Accuracy audit](ACCURACY-AUDIT.md)
