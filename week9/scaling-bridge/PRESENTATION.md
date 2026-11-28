# Group presentation guide

Lead with the question **how should a shared server allocate reasoning tokens under deadlines?** Report the main comparison as a screening result, with the accuracy cost on the same slide as goodput.

| Slide | Claim to present | Evidence or figure |
|---|---|---|
| 1 · Motivation | More reasoning can improve one answer and delay another. Measure correct-on-time goodput and eventual accuracy together. | [Research narrative](RESEARCH-NARRATIVE.md) |
| 2 · Budget opportunity | The 2K→8K Omni-MATH grid rose from 33.3% to 60.4%. The 56% hindsight saving quantifies headroom on a separate cohort. | [Budget and allocation diagnostic](../adaptive-reasoning/WORKLOAD-NOTE.md) · [Allocation opportunity SVG](../adaptive-reasoning/figures/allocation-opportunity.svg) |
| 3 · Predictor and GRPO limits | A valid prompt selector collapsed to 2K. Hidden-state prediction of long-branch correctness did not establish marginal allocation gains. The GRPO router chose High for 4/10 rescues vs 4.56 expected under shuffle. | [Predictor and training details](RESEARCH-NARRATIVE.md#3-from-predictors-to-learned-mode-choice) |
| 4 · Why a frozen coin | At 96 held-out questions, expected 60/40 allocation, shuffle, and learned routing reached 76.25%, 76.63%, and 75.0%. The coin required fewer tokens and neither route inference nor source labels. This panel is offline accuracy–compute. | [SVG](figures/learned-vs-randomized.svg) · [PNG](figures/learned-vs-randomized.png) |
| 5 · Admission versus live cuts | AIME validated budget sensitivity at 32 slots. Admission was the lead candidate, with uncertain replication. A live cut helped the burst cohort at a cost to already-running requests. | [Team P3C report](../../week8/scaled-serving/reports/P3C-PREFILL-RESULT.md) · [Policy definitions](METHODS.md) |
| 6 · Bridge result | Probabilistic admission saved 36–41% of output tokens. Goodput improved 10–33%, with eventual accuracy losses of 2.78–8.33 points. All three pooled comparisons missed the accuracy guardrail. | [SVG](figures/bridge-primary.svg) · [PNG](figures/bridge-primary.png) · [Final table](FINAL-REPORT.md#primary-comparison) |
| 7 · Congestion and validity | A100 and H100 used identical 32-slot traces. Mean queueing and block p95 differed. Nine valid phases per device support the primary comparison. The scored live phases failed the timing rule. | [SVG](figures/a100-h100-congestion.svg) · [PNG](figures/a100-h100-congestion.png) |
| 8 · Closeout | Heterogeneous admission improves efficiency with a measured accuracy cost. Closure and answer limits remain relevant even after numeric formatting is accounted for. Scored binding-cut value and broader robustness remain open. | [Accuracy audit](ACCURACY-AUDIT.md) · [Limitations](RESEARCH-NARRATIVE.md#7-what-remains-open) |

The congestion plot uses the mean of the equal-sized block mean queue times on the left. Its right panel shows each block's p95 latency as a separate dot, with lines connecting the two observed block values. The primary figure uses pooled counts within each configuration. These plots do not combine performance measurements across devices.
