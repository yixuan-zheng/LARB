# H100 bridge recovery assessment and cross-configuration audit

Job 7386237 completed nine valid scored phases on the 32-slot H100. The primary comparison is complete on both blocks. Probabilistic + admission delivered 55/72 correct on time and 57/72 eventual, compared with 50/72 and 59/72 for uniform-High admission. This is +10.0% relative goodput, −2.78 percentage points eventual accuracy, and 39.0% fewer output tokens. Block 2 met the point screen. The pooled result missed the accuracy guardrail.

Block 2 probabilistic + admission/live failed the frozen 250 ms engine-submission gate. Block 1 probabilistic + admission/live and Block 2 probabilistic-only never ran. Test-only H100 requests for 1h 15m, 1h 45m, and 2h 15m all estimated December 1 at 1:04 a.m. Eastern. An alternate H100 partition rejected the account's QoS. No recovery was submitted in the current reporting window. A credible partial recovery would run both missing live arms and Block 2 probabilistic-only, with an admission-only rerun on each block as a same-allocation control. It would replay the 30-second pulse, eight-waiting threshold, frozen request manifests and original timing gate after unscored qualification. The A100 was left unchanged.

## L40S to H100 paired accuracy

The audit joins scored, timing-valid requests by block, arm, question ID and generation seed, and checks the mode against the frozen roster. Offered traffic and slot count differ between configurations.

| Arm | Matched questions | Eventually correct on L40S | Eventually correct on H100 | H100 gained / lost |
|---|---:|---:|---:|---:|
| Uniform-High admission | 72 | 59 | 59 | 2 / 2 |
| Probabilistic + admission | 72 | 53 | 57 | 6 / 2 |
| Probabilistic-only, Block 1 | 36 | 28 | 30 | 2 / 0 |
| Fixed 4K | 72 | 60 | 58 | 0 / 2 |
| Fixed 8K | 72 | 60 | 61 | 2 / 1 |

For probabilistic + admission, seven High requests received a different initial cap. Those moved from 7/7 eventually correct on L40S to 6/7 on H100. Among the 65 requests with the same cap, correctness rose from 46 to 51. Six previously unsuccessful requests became correct. Two had the same extracted correct answer on both configurations and failed the L40S reasoning-close audit. One produced `12.00` on L40S versus the exact integer reference `12` on H100. The other three produced different mathematical answers. One same-cap L40S success reached the answer allowance on H100 and was scored as an answer-cap failure. The differing-cap failure was an Omni-MATH request that was correct under 4K on L40S and incorrect under 8K on H100.

The net improvement was +2 questions on GSM8K, +3 on MATH, and −1 on Omni-MATH. Medium accounted for three of the four net gains, despite identical 2K ceilings. The difference reflects different sampled reasoning and answer trajectories, including completion-format effects, as well as admission-cap changes on some High requests. The observed H100 advantage is conditional on these runs. The archives do not isolate GPU architecture from batching, concurrency, or traffic, and the frozen grading contract is unchanged.

[H100 validated phases](results/32-7386237/TABLES.md) · [Paired requests](results/l40s-h100/cross-hardware-requests.csv) · [Stratified summary](results/l40s-h100/cross-hardware-summary.json)
