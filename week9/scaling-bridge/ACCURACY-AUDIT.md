# Bridge accuracy audit

The frozen endpoint remains a normal completion with an exact-match boxed answer. This offline audit covers the 31 timing-valid phases through November 28, 2026. The 12 L40S retry phases, nine H100 phases, nine A100 phases, and original L40S baseline are kept separate. Repeated questions across arms and hardware are not independent observations.

The supplemental numeric-equivalence metric preserves normal-completion requirements. It uses exact rational arithmetic over complete numeric forms, including integers, decimals, fractions, and bounded integer powers. It credits a formatting-only mismatch when the extracted value equals the frozen reference numerically. It leaves the frozen grade and correct-on-time metrics unchanged. A reasoning-closure or answer-limit failure remains incorrect even when the extracted answer would otherwise match.

## Failure breakdown and supplemental accuracy

Figures are eventually correct counts. Each row aggregates the available valid blocks for that arm and job. Runtime and grading failures are mutually exclusive in the table. Mathematical error means the normalized numeric values differ.

| Run | Arm | Scored | Frozen correct | Numeric-equivalent correct | Math error | Closure | Answer limit | Format only |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| L40S retry | Fixed 4K | 72 | 60 | 62 | 9 | 0 | 1 | 2 |
| L40S retry | Fixed 8K | 72 | 60 | 62 | 9 | 0 | 1 | 2 |
| L40S retry | Uniform-High admission | 72 | 59 | 61 | 9 | 0 | 2 | 2 |
| L40S retry | Probabilistic-only | 72 | 52 | 54 | 10 | 6 | 2 | 2 |
| L40S retry | Probabilistic + admission | 72 | 53 | 55 | 10 | 6 | 1 | 2 |
| L40S retry | Probabilistic + admission/live | 72 | 54 | 56 | 8 | 6 | 2 | 2 |
| H100 | Fixed 4K | 72 | 58 | 60 | 10 | 0 | 2 | 2 |
| H100 | Fixed 8K | 72 | 61 | 63 | 8 | 0 | 1 | 2 |
| H100 | Uniform-High admission | 72 | 59 | 61 | 9 | 0 | 2 | 2 |
| H100 | Probabilistic-only, Block 1 | 36 | 30 | 31 | 0 | 4 | 1 | 1 |
| H100 | Probabilistic + admission | 72 | 57 | 58 | 7 | 4 | 3 | 1 |
| A100 | Fixed 4K | 72 | 60 | 62 | 9 | 0 | 1 | 2 |
| A100 | Fixed 8K | 72 | 61 | 63 | 8 | 0 | 1 | 2 |
| A100 | Uniform-High admission | 72 | 59 | 61 | 9 | 0 | 2 | 2 |
| A100 | Probabilistic-only, Block 1 | 36 | 30 | 31 | 0 | 4 | 1 | 1 |
| A100 | Probabilistic + admission | 72 | 57 | 59 | 7 | 4 | 2 | 2 |
| Original L40S, Block 1 | Uniform-High admission | 36 | 31 | 32 | 4 | 0 | 0 | 1 |

Across the 1,116 scored request records, the audit found 126 mathematical errors, 34 reasoning-closure failures, 25 answer-limit failures, and 30 formatting-only mismatches (values such as `4^2` versus `16` and `12.00` versus `12`). Thirteen closure failures extracted the literal reference. There were no unresolved or extraction-only failures among otherwise normal completions.

## What this changes

- On L40S, the primary comparison's eventual accuracy gap stays at −8.33 points under numeric equivalence. Both arms gain two correct answers.
- On A100, the primary accuracy gap stays at −2.78 points. Probabilistic + admission rises to 59/72 and uniform-High admission rises to 61/72.
- On H100, the eventual accuracy gap widens from −2.78 points under exact match to −4.17 points under numeric equivalence. Probabilistic + admission gains one answer, and uniform-High admission gains two.
- The H100 versus L40S gain for probabilistic + admission shrinks from four answers to three under numeric equivalence. Two matched H100 gains were valid completions with the same extracted answer as the L40S response. One was the `12.00` versus `12` formatting change. Closure and answer-limit failures therefore remain an important part of the hardware-crossing comparison.

[Per-block and per-arm counts](results/accuracy-audit/accuracy-by-arm.csv) · [Request-level classifications](results/accuracy-audit/accuracy-by-request.csv) · [Cross-hardware audit](RESULTS-32-H100.md)
