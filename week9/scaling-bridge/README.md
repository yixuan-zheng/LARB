# Mixed-workload scaling bridge

**Status: experimental phase closed.** Start with the [final results](FINAL-REPORT.md), [research narrative](RESEARCH-NARRATIVE.md), and [presentation guide with SVG and PNG figures](PRESENTATION.md). The [policy and methodology reference](METHODS.md) documents the complete experiment and reproduction commands.

- Per-configuration evidence: [L40S](RESULTS-16.md), [H100](RESULTS-32-H100.md), and [A100](RESULTS-32-A100.md).
- [Accuracy audit and numeric equivalence](ACCURACY-AUDIT.md) · [All presentation figures](figures/).

This screen tests whether a frozen probabilistic allocation improves deadline goodput over the scaled AIME study's queue-aware admission rule when both run the Week 9 mixed math workload. It also separates queue-aware admission from live cutting. All arms use the same verified step-24 adapter and base snapshot. There is no additional training. See the [Week 9 policy contract](../adaptive-reasoning/integration/POLICIES.md) and the [scaled AIME findings](../../week8/scaled-serving/reports/CONSOLIDATED-FINDINGS.md).

## Frozen design

- Two 36-question blocks, each with 12 GSM8K, 12 MATH, and 12 Omni-MATH questions. Each archived candidate is used exactly once. Source membership and predetermined ordering determine the blocks. Previously evaluated questions are reused to study serving under new traffic.
- A seeded Bernoulli draw gives Medium with 60% probability and High with 40%. Seeds 151 and 411 are assigned to blocks 1 and 2 respectively and shared across all three probabilistic arms. They cannot be treated as independent replicates of either block. Generation and filler seeds are frozen. Background filler is fixed at a 1,024-token reasoning ceiling and excluded from scoring.
- Medium uses a 2,048-token reasoning cap. High uses 8,192, or 4,096 when reduced. A High prefix remains High under the shorter ceiling. The final answer has a separate 2,048-token allowance.
- The same-phase queue-length threshold is eight at 32 slots and four at 16 slots. This preserves the team's one-quarter policy, with immediate admission adjustment and two scheduler steps of persistence for live cuts. Both fixed controls and both admission-only arms must log zero live cuts.
- The six core arms are fixed 4K, fixed 8K, uniform High admission-only, probabilistic-only, probabilistic plus admission-only, and probabilistic plus admission/live. Combined and within-source shuffle plus load are optional as a pair after both core blocks finish. The learned routes are cached and their online inference overhead is excluded.
- Prespecified pulse delays are 30 and 50 seconds. Each configuration qualifies independently using disjoint calibration questions. The first candidate with timing validity, all slots active, backlog at threshold, admission reductions, and a worker-verified binding cut is frozen. The 16-slot phase has 56 requests and the 32-slot phase has 64, including 36 scored in each. No scored answer determines traffic selection. Runtime status and the traffic lock are written before the first scored arm.
- Deadline is 240 seconds from scheduled arrival. Client lag ≤100 ms and engine submission lag ≤250 ms, full request coverage, correct modes and budgets, and reconciled cuts are required. Administrative drain is separate. The primary comparison is probabilistic plus admission-only versus uniform High admission-only. The screen is +5% relative goodput with at most −2 percentage points eventual accuracy. Two blocks do not establish deployment-level generalization or a noninferiority margin. Differences between the L40S and the 32-slot card also reflect hardware and traffic.

## Reproduce

From a checkout containing the merged Week 9 reference and this directory, stage into a fresh path and copy the frozen workload:

```sh
bridge=week9/scaling-bridge
stage="$SCRATCH/bridge-stage"
"$LARB_PYTHON" "$bridge/stage.py" "$stage"
cp "$bridge/bridge-workload.json" "$stage/"
(
  cd "$stage"
  export PILOT_ROOT="$PWD" PYTHONPATH="$PWD:$PWD/repo/week7/scaled-serving/code"
  SLOTS=16 "$LARB_PYTHON" test_bridge.py
  SLOTS=32 "$LARB_PYTHON" test_bridge.py
  "$LARB_PYTHON" preflight.py
)
```

`stage.py` copies the reference pilot manifest (`freeze.json`) with the stage. `bridge-workload.json` is the frozen bridge workload; `freeze.py` is only needed to rebuild that file from an archived replication. The bridge GPU entry point is `bridge.py` in the stage. Run inside a single GPU allocation, with a node-local staged copy, `SLOTS`, `LARB_THRESHOLD`, `LARB_MAX_NUM_SEQS`, the pinned `LARB_MODEL_PATH`, and verified `LARB_ADAPTER`. Set `PILOT_EVIDENCE_DIR` to a unique shared output directory. The launcher sets the queue threshold and maximum concurrency from `SLOTS`, and verifies the input and adapter hashes. The 32-slot A100 and H100 allocations each qualify and score independently. Compare their matched-arm results separately. The recorded `race-32.json` is submission provenance from the earlier single-winner plan and is no longer used at runtime. See [METHODS.md](METHODS.md#reproduce-and-verify) for the `input.sha256`/`READY` setup and the `sbatch` resource flags.

Each validated arm writes compact rows and a summary in `scored/`. The program updates `summaries.json`, `paired.json`, and `TABLES.md` after each arm. `traffic-lock.json`, `qualification/`, `validity/`, and `cut-audit/` record the eligibility checks. Run `python summarize.py RESULTS_DIR` to regenerate tables, and `python plot.py RESULTS_DIR` with Matplotlib to regenerate the presentation figure once scored results exist.

Retrieve compact records from PACE with `bash collect.sh PACE_HOST BRIDGE_ROOT SLOTS JOB_ID LOCAL_RESULTS_DIR`. Result directories are per allocation so a rejected trace or partial matrix is never silently pooled into another cell.

## Submitted allocations

| Job | Profile | Role |
|---|---|---|
| 7386236 | L40S, 16 slots, 5 h | Core bridge |
| 7386237 | H100, 32 slots, 5 h | Independent 32-slot run |
| 7386301 | A100 constrained to 80 GB, 32 slots, 5 h | Independent 32-slot run |

Each requests 8 CPUs and 48 GB of host RAM. PACE scratch run directory is `larb-scaling-bridge.zNA35mYL`. `input-7386236.sha256` pins the L40S stage before adding the 32-slot queue selection. The L40S policy and traffic are unchanged. The current 32-slot stage runs both allocations independently.

Run `python analyze.py RESULTS_DIR` to audit request-level sums and export paired gains and losses for each completed contrast. Keep blocks separate when showing the outcome changes. A pooled count summarizes these particular traces.

## 16-slot recovery

The first allocation passed live qualification and scored Block 1 uniform-High admission-only. The next arm rejected all 20 background requests because the server attempted a probabilistic lookup before applying their fixed filler policy. The corrected handler delegates filler inputs directly to the fixed 1,024-token ceiling without a coin lookup or live-cut eligibility.

The retry preserves the qualified 30-second pulse and rechecks it before scoring. It completes the six core arms in Block 1 before starting Block 2, with both primary arms first in each. The original valid baseline remains available as an independent observation. The retry reruns that baseline so the primary comparison shares the same allocation and server. No optional arm runs in this recovery.

In a staged directory, run `SLOTS=16 "$LARB_PYTHON" test_http_bridge.py` to exercise the real HTTP request handler and replay client for all six arms with deterministic model responses. The fixture checks quiet and pressured High, Medium, and an unscored filler request with no coin assignment. GPU timing and cut qualification remain separate.
