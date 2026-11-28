# Research narrative

## 1. Reasoning is a shared serving resource

A reasoning token can improve one answer while occupying decode capacity that another request needs before its deadline. A fixed cap can spend too much on easy or unsalvageable requests and too little on requests that would benefit from a longer reasoning trajectory. The objective is correct answers delivered before deadlines, with eventual accuracy and token consumption as guardrails.

## 2. The allocation opportunity

In the 24-question, two-seed Omni-MATH grid, accuracy increased from **33.3% at 2K** to **47.9%, 54.2%, and 60.4%** at 4K, 6K, and 8K. In 58 archived 4K checkpoints, repeated continuations improved correctness from 167/464 to 230/464. The estimated gain was **13.6 points**, with a question-grouped 95% interval of **+5.8 to +22.4**. The earlier 33-question hindsight allocation saved **56% of tokens** while preserving fixed-High successes by selecting among observed outcomes. The mixed-workload audit found 10 High-only successes and two Medium-only successes on 96 questions. These experiments establish budget sensitivity and allocation headroom in the tested workloads. They do not establish an observable optimal budget per question. [Budget sensitivity and workload evidence](../adaptive-reasoning/WORKLOAD-NOTE.md)

## 3. From predictors to learned mode choice

| Method | What the tests established |
|---|---|
| Prompt-based selection | The constrained Qwen3-4B selector returned valid choices but chose 2K on all 24 questions. Prompt variants changed label distributions without demonstrating better allocation. |
| Hidden states and prefix readers | Some 4K checkpoint features predicted long-branch correctness. On 329 protected checkpoints, the extension-allocation gain over prompt-only was +2.24 points with an interval crossing zero. Full-prefix reader costs exceeded estimated break-even. These checkpoint results apply to requests still reasoning at 4K. |
| Marginal gain and short-budget risk | Difficulty, risk of failing at 4K, and the difference in correctness between caps are distinct. At matched compute on the archived admission test, prefill gain and gain-per-token underperformed same-feature short-answer risk. The cheap length-based risk baseline reached 44.8%. |
| GRPO mode choice | Training gave Qwen3-4B native Low/Medium/High choices, with verified correctness and mode-dependent length rewards. In the mixed run, step 24 learned broad source preferences, yet assigned High to only four of ten observed High-only successes versus an expected 4.56 for within-source shuffling. It also assigned High to both Medium-only successes. |

Our experiments do not identify a single cause of the learned policy's shortfall. Sparse paired outcomes, modest training scale, weaker signals within each source, extraction overhead, and the difference between per-answer training rewards and shared deadlines are plausible contributors. The trained policy did not consistently outperform cheap or shuffled controls. Multi-turn agent state as a stronger signal remains untested. [Full predictor and training record](../adaptive-reasoning/RESEARCH-NARRATIVE.md)

## 4. Why try a probabilistic policy

Within-source shuffle preserves the learned source-specific mode histogram while breaking the match between individual questions and modes. Its competitive live results made heterogeneous budgets a useful control in their own right. Shuffle as tested needs both the evaluation roster and source labels. The global 60% Medium / 40% High policy was calibrated on development questions, requires no route-model call or dataset labels, and uses a single seeded draw per request. On 96 held-out questions its expected offline result was **76.25% at 2,594 solver tokens** versus **76.63% at 2,852** for within-source shuffle and **75.0% at 3,161** for learned routing before its roughly 109-token routing prefill. In the archived eight-slot live replay, both probabilistic-plus-load seeds matched shuffle goodput while using fewer tokens, with a load-related accuracy trade-off. The research contribution is the empirical comparison of allocation mechanisms and their interaction with load control. [Offline and live evidence](../adaptive-reasoning/FINAL-REPORT.md)

## 5. Connect to the AIME scaling study

The scaling team's 32-slot H100 work measured **+14.6 points** in AIME eventual accuracy from 4K to 8K in its controlled burst. Queue-aware admission led fixed 4K directionally across three comparisons, with the smallest replication gain **+2.8 points**, 95% interval **[−3.3, +9.4]**. In the full-cohort stress test, 4K/6K live cuts improved burst-window timeliness while sacrificing running-cohort accuracy. The best live arm was **+0.6 points** against admission on overall correct-on-time rate, with an interval crossing zero. This motivated testing heterogeneous initial effort with admission alone on our mixed workload. [Team consolidated results](../../week8/scaled-serving/reports/CONSOLIDATED-FINDINGS.md)

## 6. Scaling bridge

On two disjoint blocks with 72 total scored questions, probabilistic + admission versus uniform-High + admission delivered **+33.3%, +27.5%, and +10.0%** relative goodput on the 16-slot L40S, 32-slot A100, and 32-slot H100, respectively. Output tokens fell **36.0%, 41.4%, and 39.0%**. Eventual accuracy fell **8.33, 2.78, and 2.78 points**. None of the pooled comparisons met the +5% goodput and at-most-two-point accuracy-loss screen together. The A100 and H100 traces matched byte-for-byte. The L40S traffic and slot count differ, so comparisons across all three describe reproduction across configurations. [Final results](FINAL-REPORT.md)

## 7. What remains open

- **Congestion and accuracy.** Token savings repeated. The size of the deadline gain varied by block and device. The small, reused question sample limits estimates of generalization and the accuracy margin. Independent, prespecified workloads and more paired blocks would sharpen both.
- **Live cuts.** L40S's scored cuts did not bind. Both 32-slot runs demonstrated binding cuts in unscored qualification and rejected their first scored live phase for timing. There is no scored evidence here isolating a live-cut benefit. Future cut work could test heterogeneous deadlines or request values with separate foreground and background accuracy guardrails.
- **Completion failures.** The audit separates wrong numeric answers from closure, answer-limit, and formatting failures. Supplemental numeric equivalence does not rescue the primary guardrail. Root-cause work could examine request-linked closure tokens and per-stage latency without changing the archived grading protocol. [Accuracy audit](ACCURACY-AUDIT.md)
