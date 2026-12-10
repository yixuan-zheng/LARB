# Pool slope re-analysis: why only AIME carries the 4k→8k accuracy slope

**Status:** independent re-analysis (2026-11-30) of the frozen Week 7/8
records. It reproduces the headline tables in
[SLOPE-ANALYSIS.md](SLOPE-ANALYSIS.md) and
[POOL-DECISION.md](POOL-DECISION.md), and sharpens the mechanism. The
headline conclusion stands; the causal emphasis on the 2,048-token answer
cap needs to be revised.

## 1. What was re-read

Every request record keeps the full `raw_output`, `token_ids`, `cue_start`,
`answer_cap`, `capped`, `reference`, `source`, `exposure` and `answer_type`.
The model outputs are not in the `.jsonl` trace files; those are workload
manifests. The outputs are in the per-run `requests/` directories.

| experiment | path | records | 4k/8k pairs |
|---|---|---:|---:|
| Week 7 P1 slope | `week7/scaled-serving/results/p1/runs/slope/requests/` | 216 | 72 |
| Week 7 P1 bridge (AIME 2025) | `week7/scaled-serving/results/p1/runs/bridge/requests/` | 120 | 60 |
| Week 8 P2A Omni preview | `week8/scaled-serving/results/p2a/preview/requests/` | 72 | 24 |
| Week 8 P2B AIME 24-item gate | `week8/scaled-serving/results/p2b/preview24/requests/` | 72 | 24 |
| Week 8 P2B AIME 48-item, seed 900000 | `week8/scaled-serving/results/p2b/preview48-exploratory/requests/` | 144 | 48 |
| Week 8 P2B AIME 48-item, seed 910000 | `week8/scaled-serving/results/p2b/seed2/requests/` | 144 | 48 |
| **total** | | **768** | **276** |

The official summaries are
`p2a/preview/preview-24.json`,
`p2b/preview24/preview-24.json`,
`p2b/preview48-exploratory/preview-48.json` and
`p2b/seed2/preview-48.json`. The frozen question set is
`week7/scaled-serving/data/processed/questions.jsonl`.

**Grading note.** The analysis environment used for this re-read does not
have `math_verify`. The audit rule was re-implemented as
`normalized_exact` plus a SymPy fallback for non-integer answers. AIME is
100% integer, so its numbers are the safe grader's exact branch and match
the published AIME table to the third decimal. The HMMT arms are both about
3 points lower than the published safe-grader numbers (missing Math-Verify
`\dfrac` fixes), but the 4k→8k gap is unchanged at −3.0 points. The family
conclusion is therefore not a grader artefact.

## 2. The headline result reproduces

| family | pairs | 4k acc | 8k acc | gain | conversions / derailments | sign-test p | 4k answer-cap rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| AIME (2023 + 2025 + 2026) | 87 | 0.299 | 0.471 | **+0.172** | 18 / 3 | 0.0015 | 0.241 |
| HMMT (Feb 2024 + 2025/26) | 33 | 0.303 | 0.273 | −0.030 | 2 / 3 | 1.00 | 0.212 |
| Omni-MATH hard | 24 | 0.333 | 0.292 | −0.042 | 1 / 2 | 1.00 | 0.042 |
| CMIMC / SMT / Brumo | 12 | 0.250 | 0.250 | 0.000 | 0 / 0 | – | 0.333 |
| **non-AIME pooled** | **69** | **0.304** | **0.275** | **−0.029** | **3 / 5** | **0.73** | **0.174** |
| *all pairs* | *156* | *0.301* | *0.385* | *+0.083* | *21 / 8* | *0.024* | *0.212* |

Re-graded from the raw records: AIME 0.299 → 0.471 (+0.172), Omni 0.333 →
0.292 (−0.042), CMIMC/SMT/Brumo 0.250 → 0.250 (0.000), non-AIME −0.029.
The all-pairs gain is +0.083. The AIME effect is the entire positive
component; the non-AIME pooled estimate is flat/slightly negative.

Week 8 reproduces it independently:

| run | 4k | 6k | 8k | 4k→8k gain | conversions / derailments | caps 4k / 6k / 8k |
|---|---:|---:|---:|---:|---:|---:|
| 24-item gate, seed 900000 | 8/24 | 8/24 | 10/24 | +8.3 | 2 / 0 | 7 / 6 / 5 |
| 48-item, seed 900000 | 18/48 | 22/48 | 27/48 | +18.8 | 11 / 2 | 8 / 4 / 3 |
| 48-item, seed 910000 | 17/48 | 22/48 | 26/48 | +18.8 | 11 / 2 | 12 / 7 / 4 |
| **combined (96 pairs)** | **35/96 (36.5%)** | **44/96 (45.8%)** | **53/96 (55.2%)** | **+18.8** | **22 / 4** | **20 / 11 / 7** |

The 6k arm is the clean dose-response check: accuracy rises monotonically
36.5% → 45.8% → 55.2%, cap rate falls 20.8% → 11.5% → 7.3%, and the median
answer channel shrinks 1,431 → 1,244 → 1,115 tokens. A monotone response to
a three-point budget manipulation is strong evidence that the budget, not
noise, is the causal variable.

## 3. What the 2,048-token answer allowance is actually used for

The contract is implemented in
`week7/scaled-serving/code/larb_scaled/contract.py` and configured in
`week7/scaled-serving/configs/protocol.json`:

- When the thinking budget is reached, the controller forces a 14-token cue:
  `\n\nI will stop checking and give the final answer now.\n</think>\n\n`.
- The `</think>` token opens the answer allowance. The controller forces
  EOS when `answer_tokens >= 2048`. Capped records therefore show **2,049**
  counted post-close tokens: 2,048 generated tokens plus the forced EOS.
- The allowance is intended as *answer space*, not thinking space.

The model does not use it that way. It treats the forced close as a
restart-and-retry signal:

| measurement (Week 7 4k records) | AIME | HMMT | Omni-MATH | CMIMC/SMT/Brumo |
|---|---:|---:|---:|---:|
| answer channels that start with a solution-restart phrase | 84/87 (97%) | 25/33 (76%) | 19/24 (79%) | 8/12 (67%) |
| answer channels containing a “Final Answer” heading | 60/87 (69%) | 23/33 (70%) | 19/24 (79%) | 5/12 (42%) |
| first `\boxed{}` position as fraction of answer channel (median) | 0.987 | 0.992 | 0.985 | 0.993 |
| words before the first `\boxed{}` (median) | 628 | 554 | 595 | 548 |

The first boxed answer appears at the very end of the channel. The actual
AIME answer is a short integer in 0–999 (usually three digits), i.e. a few
tokens. More than 98% of the answer channel is therefore derivation, not
answer. The 2,048-token
allowance is a **second attempt budget** — a full re-derivation after the
first attempt was cut at 4k/8k — not an answer-length budget.

The substitution is visible in the token totals. As the thinking budget
grows, the answer channel shrinks:

| family | arm | median answer tokens | answer share of generated tokens | answer-cap rate |
|---|---|---:|---:|---:|
| AIME | 4k | 1,417 | 26% | 24.1% |
| AIME | 8k | 1,264 | 15% | 10.3% |
| HMMT | 4k | 1,270 | 25% | 21.2% |
| HMMT | 8k | 1,078 | 14% | 18.2% |
| Omni-MATH | 4k | 1,110 | 22% | 4.2% |
| Omni-MATH | 8k | 888 | 11% | 4.2% |
| CMIMC/SMT/Brumo | 4k | 1,422 | 26% | 33.3% |
| CMIMC/SMT/Brumo | 8k | 1,204 | 13% | 8.3% |

The effective reasoning budget is `thinking + answer`, roughly 5.2–5.5k
tokens at the 4k setting and 9.1–9.5k at the 8k setting, not 4k versus 8k. The
nominal 2× contrast is effectively about 1.7×. The remaining slope is
therefore, if anything, an *underestimate* of the pure thinking-budget
effect. It is not an artefact of the answer cap.

### 3.1 Why AIME hits the cap

AIME does not have the highest cap rate — CMIMC/SMT/Brumo is 33% at 4k and
HMMT is 21% — but AIME has the longest answer channel (median 1,417 tokens)
and the longest derivations. At 4k the forced cue lands mid-derivation. A
representative 4k AIME thinking tail ends:

> “… the number of three-digit numbers with maximum digit exactly 9 is
> equal to the total number of three-digit numbers with at …”

The cue is then injected, and the model restarts the whole solution in the
answer channel (“To solve the problem, we are given …”). If that second
attempt exceeds 2,048 tokens, the record is an `answer_cap`: no complete
box, graded wrong. Examples from the raw records:

- `aime2025-029` (4k): capped at 2,049 answer tokens, ends mid-shoelace
  formula, no box. At 8k the same question finishes the derivation and boxes
  the correct `104`.
- `aime2023-II-015` (4k): capped mid-fraction, no box.
- `aime2025-012` (8k): still capped at 2,049, ends at `C = (2…`, no box.

The cap rate falls as the thinking budget rises — AIME 24% at 4k, 10% at
8k; the Week 8 three-point run is 20.8% → 11.5% → 7.3%. That is exactly the
signature of spillover from an interrupted first attempt, not of long final
answers. The final answers are integers.

**But the cap is not the cause of the slope.** Decomposing the 87 AIME
pairs:

- 21 records were capped at 4k; 4 of them are correct at 8k, so cap relief
  contributes 4 of the net +15 correct responses.
- The other 66 were not capped at 4k; they go from 26/66 (39.4%) to 37/66
  (56.1%), a **+16.7-point** gain. That is 11 of the net +15.
- 14 of the 18 conversions are therefore 4k responses that had already
  produced a complete, wrong boxed answer — not cap records.

The answer cap explains roughly a quarter of the measured AIME gain; the
rest is genuinely better reasoning on answers the model had already
committed to.


## 4. Why only AIME

### 4.1 It is the only pool with a large “solvable at 8k, not at 4k” stratum

Aggregating the 156-pair history set (Week 7 slope/bridge + Week 8 P2A
Omni preview) by unique question:

| family | questions | ever solved at 4k | ever solved at 8k | only at 8k | lost at 8k | never solved |
|---|---:|---:|---:|---:|---:|---:|
| AIME | 57 | 18 | 32 (56%) | **14** | **0** | 25 (44%) |
| HMMT | 33 | 9 | 8 (24%) | 2 | 3 | 22 (67%) |
| Omni-MATH | 24 | 8 | 7 (29%) | 1 | 2 | 15 (62%) |
| CMIMC / SMT / Brumo | 12 | 3 | 3 (25%) | 0 | 0 | 9 (75%) |

The AIME “only at 8k” questions are spread across years, not one lucky
subset: 3 from AIME 2023-I, 4 from AIME 2023-II and 7 from AIME 2025. No
AIME question is lost at 8k. The same pattern holds in Week 8: in the
48-item two-seed run, AIME 2025 has 6 questions only at 8k and 0 lost;
fresh AIME 2026 has 5 only at 8k and 0 lost.

This is the difficulty-band effect the dataset note predicted. At 4k all
four families are in the same 25–33% range; at 8k AIME rises to 47% (Week 8:
55%), inside the required 35–75% band, while HMMT, Omni and CMIMC/SMT/Brumo
stay at 24–29%, below the band. The non-AIME pools are mostly too hard for
Qwen3-4B: 62–75% of their questions are never solved at either budget, and
only 0–2 questions per family are solved only at 8k. More thinking cannot
help a question the model cannot solve; it can only produce another wrong
answer.

### 4.2 AIME’s 4k errors are recoverable; the other families’ are not

The decisive transition is the fate of a **complete but wrong** 4k answer:

| family | 4k wrong with a complete box | becomes correct at 8k | same wrong answer | different wrong answer |
|---|---:|---:|---:|---:|
| AIME | 42 | **14 (33%)** | 3 (7%) | 25 (60%) |
| HMMT | 17 | **0 (0%)** | 5 (29%) | 12 (71%) |
| Omni-MATH | 15 | **0 (0%)** | 3 (20%) | 12 (80%) |
| CMIMC / SMT / Brumo | 5 | **0 (0%)** | 1 (20%) | 4 (80%) |
| **non-AIME pooled** | **37** | **0 (0%)** | **9 (24%)** | **28 (76%)** |

This is the cleanest mechanistic result in the whole data set. Once a
non-AIME response has committed to a wrong boxed answer at 4k, additional
budget **never** recovers it: 0 of 37. It usually produces a different
wrong answer (76%). AIME recovers a third of its committed wrong answers
(14 of 42). The extra thinking is therefore not generic “churn”; on AIME
it is convergent search, on the other pools it is unproductive churn.

Concrete examples:

- `aime2026-019` (fresh): 4k boxes `261` after counting three-digit
  numbers but missing the two-digit case; 8k boxes the correct `279`.
- `aime2025-004`: 4k boxes `101`; 8k boxes the correct `117`.
- `aime2025-012`: 4k boxes `2051`; 8k boxes the correct `510`.
- `hmmt-feb2025-012`: 4k boxes the correct `29`; 8k re-cases the problem
  and boxes `9` — a derailment.
- `omni-3915`: 4k boxes `3` and `3n-2`; 8k boxes `n` and `3n`; the
  reference is a two-part sentence. The extra thinking changes the wrong
  answer, never the right one.

The AIME failure mode is “correct approach, incomplete execution” —
missed cases, arithmetic slips, premature finalisation — which more
thinking can repair. The non-AIME failure mode is “wrong approach or out
of reach”, which more thinking cannot repair and sometimes worsens.

### 4.3 Answer format helps, but is not sufficient

AIME is 100% integer-answer (87/87 pairs). HMMT and Omni contain
expression-answer subsets, and those subsets are flat or negative
(HMMT expression −7.7 points; Omni expression −12.5 points). But the
integer-only HMMT slice is also exactly flat: 20 pairs, 4k 0.300,
8k 0.300, 1 conversion / 1 derailment. So “integer answer” is not enough;
the pool also has to sit on the model’s capability frontier. AIME satisfies
both conditions, which is why it is the only family that works.

### 4.4 It is not just contamination, though exposure may amplify it

AIME 2023 and AIME 2025 are almost certainly in pretraining data; AIME 2026
is labelled `fresh`. In the Week 8 48-item two-seed run:

| half | pairs | 4k | 8k | gain | conversions / derailments | sign-test p | 4k wrong-boxed → correct |
|---|---:|---:|---:|---:|---:|---:|---:|
| AIME 2025 (`exposed`) | 48 | 17/48 (35.4%) | 28/48 (58.3%) | **+22.9** | 14 / 3 | 0.013 | 11/24 (46%) |
| AIME 2026 (`fresh`) | 48 | 18/48 (37.5%) | 25/48 (52.1%) | **+14.6** | 8 / 1 | 0.039 | 5/20 (25%) |

The fresh half carries a positive, significant slope of its own, with 5
questions solved only at 8k and none lost. That rules out pure
memorisation as the explanation. The exposed half is larger, so exposure
may amplify the effect; contamination remains an unremovable caveat, but it
does not explain the fresh result.

### 4.5 The interaction is statistically meaningful

AIME has 18 conversions and 3 derailments; non-AIME has 3 conversions and
5 derailments. A two-sided Fisher exact test on that 2×2 table gives
**p = 0.019**; the difference-in-differences in accuracy is
+17.2 − (−2.9) = **+20.1 points**. The individual non-AIME arms are small
(33, 24 and 12 pairs) and individually underpowered, but the pooled 69-pair
estimate and the 0-of-37 recoveries are enough to rule out a large positive
effect.


## 5. Confounds that were checked and rejected

| candidate explanation | test | verdict |
|---|---|---|
| rig / cue not firing | thinking is truncated at exactly 4096 / 6096 / 8192 in 92–100% of 4k and 80–92% of 8k responses, in every family; the P1 bridge reproduces the Week 5 reference | not the rig |
| answer cap | AIME not-capped subset gains +16.7; 14/18 conversions are non-capped wrong-boxed answers; non-AIME cap rates are similar (HMMT 21%, CMIMC 33%) but their committed wrong-boxed answers never convert | symptom, not cause |
| grader | AIME is all integer and matches the safe grader exactly; HMMT's 4k→8k gap is −3.0 under both raw and safe grading; Omni was robust across safe/loose/exact | not the grader |
| answer type | AIME is all integer; HMMT/Omni expression subsets are flat/negative, but the integer HMMT slice is also 0.0 over 20 pairs | helps, not sufficient |
| pool size / power | AIME 87 pairs vs non-AIME 69 pooled; non-AIME arms are individually small, but 0/37 wrong-boxed recoveries and the p=0.019 interaction rule out a large positive effect | not just power |
| contamination | fresh AIME 2026 still gains +14.6 points, 8 conversions / 1 derailment, 5 only-at-8k questions, 0 lost; exposed AIME 2025 gains more (+22.9) | not solely contamination; exposure may amplify |
| measurement noise / batch composition | 24-item single wave is noisy and understates 8k (0/48 identical sequences; +20.8 to +25.0 inside the 48-item traces); the 48-item two-seed run reproduces +18.8 twice | 48-item result is reliable |

## 6. Corrections to the existing reports

The headline conclusions in `SLOPE-ANALYSIS.md` and `POOL-DECISION.md`
stand. Three causal statements should be made more precise:

1. **The answer cap is not the main mediator.** `POOL-DECISION.md` says
   AIME items are “still deriving when the 4k budget ends (long answer
   channel, 24% capped at 4k), so more thinking converts.” The data show
   the 4k **thinking** budget is the binding constraint. The answer channel
   is spillover/second attempt, and cap relief accounts for only about a
   quarter of the gain (4 of the net +15). The not-capped AIME subset gains
   +16.7 points on its own.

2. **Omni does not usually re-derive the *same* wrong answer.** The report
   says Omni “re-derives the same wrong answer.” At the extracted-answer
   level, only 3 of 15 Omni wrong-boxed 4k answers are unchanged at 8k; 12
   of 15 are different wrong answers. The correct statement is that the
   extra thinking does not converge to the reference, not that it repeats
   the identical string.

3. **AIME is not the most cap-prone family.** CMIMC/SMT/Brumo caps 33% of
   4k answers and HMMT 21%, versus AIME 24%. The distinguishing property is
   not cap frequency; it is the fraction of committed wrong answers that
   the extra budget can repair (33% for AIME, 0% for the other three).

## 7. Implications

- **Pool selection.** The AIME choice is justified, but the reason is not
  the AIME label. It is that AIME is the only measured pool with a large
  mid-band stratum of questions that are solvable at 8k and not at 4k, and
  with recoverable 4k errors. A future pool should be qualified by the
  same test: on a disjoint preview, measure how many questions are solved
  only at the long budget and how many committed wrong answers the long
  budget repairs. In this data a pool with no material only-at-long-budget
  stratum (here, under ~10% of questions) cannot carry the study; the answer
  change ≥10% criterion in `04-datasets.md` is necessary but not sufficient.
- **Fresh data.** The fresh AIME 2026 half is the strongest evidence that
  the slope is not purely memorisation. It should be reported separately
  and given more weight than the exposed half.
- **Answer contract.** The legacy 2,048-token answer allowance compresses
  the nominal 4k/8k contrast to about 1.7× and introduces a cap failure
  mode. For a clean thinking-budget experiment, use the `short_boxed`
  contract (128-token answer cap, forced `\boxed{`) or count post-close
  tokens as part of the thinking budget. Changing it now would break
  comparability with P1/P2A, so the current choice is defensible for
  continuity; it should be declared as a confound rather than treated as
  a pure answer budget.
- **Reporting.** Report cap-censored and non-censored pairs separately,
  and report the fate of 4k wrong-boxed answers. That table is more
  informative than the aggregate accuracy gain.

## 8. Reproduction

The published script still works when `math_verify` is available:

```sh
export PYTHONPATH=week8/scaled-serving/code:week7/scaled-serving/code
python week8/scaled-serving/code/tools/analyze_slope_history.py
```

It covers the 156 Week 7 + P2A pairs. The 48-item Week 8 numbers are in
`p2b/preview48-exploratory/preview-48.json` and `p2b/seed2/preview-48.json`;
the 24-item gate is in `p2b/preview24/preview-24.json`. The raw per-request
records with `raw_output` and `token_ids` are in the `requests/` folders
listed in section 1.

