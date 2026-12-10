# Policies, methods, and reproduction

## Interventions

All scored policies use the [pinned Qwen3-4B snapshot and verified step-24 LoRA](../adaptive-reasoning/integration/ARTIFACTS.md). The tokenizer uses an empty-thinking Low prefix and distinct Medium and High action prefixes. Medium and High have default reasoning ceilings of 2,048 and 8,192 tokens. A pressure-reduced or fixed-4K High retains its High prefix at the 4,096 ceiling. Reasoning ends naturally or through an injected closure; the answer has a separate 2,048-token allowance. The legacy scorer requires a normal completion and the matching boxed answer.

| Arm | Initial allocation | Pressure action at admission | In-flight action |
|---|---|---|---|
| Fixed 4K | High prefix, 4,096 ceiling | None | None |
| Fixed 8K | High prefix, 8,192 ceiling | None | None |
| Uniform-High admission | High at 8,192 | Reduce High ceiling to 4,096 | None |
| Probabilistic-only | Frozen 60% Medium / 40% High draw | None | None |
| Probabilistic + admission | Same draws | Reduce High ceiling to 4,096 | None |
| Probabilistic + admission/live | Same draws | Reduce High ceiling to 4,096 | Eligible High requests can be cut to 4,096 |
| Combined | Cached step-24 mode | Same as probabilistic + admission/live | Same cut control |
| Shuffle + load | Within-source permutation of cached modes | Same as combined | Same cut control |

The threshold is four same-phase waiting requests at 16 slots and eight at 32. Admission reads current pressure. A cut requires two consecutive scheduler steps at threshold and selects one eligible request per step, prioritizing remaining reasoning budget. Eligibility requires open reasoning, progress of at least 512 tokens, at least 1,024 tokens of remaining budget, and an initial ceiling above 4,096. Cuts do not reopen reasoning. Record requests and reconcile cuts against worker events. Optional combined and shuffle were implemented but were not scored in the bridge. The earlier Week 9 [policy package](../adaptive-reasoning/integration/POLICIES.md) covers standalone deployment and retry-stable hash assignment. The bridge replay uses persisted Python PRNG draws, with one assignment per scored request across its three probabilistic arms. Unscored filler uses the High prefix and 1,024-token ceiling in all arms.

## Design and validity

Two disjoint 36-question blocks each contain 12 GSM8K, 12 MATH, and 12 Omni-MATH questions. Construction uses the original archived order and source membership. The [frozen workload](bridge-workload.json) records generation seeds, coin seeds 151 and 411, the exact per-question draws (11 and 14 High), and optional cached/shuffled modes. It uses previously evaluated questions to test serving under new traffic.

Independent qualification used held-out calibration questions and no scored outcomes. Each device selected the first passing candidate pulse. All selected 30 seconds with a prefill wave, filler pulse, and staggered follow-on arrivals. The 16-slot replay has 56 requests per phase, the 32-slot replay 64. Each includes 36 scored requests. The two 32-slot traces match byte-for-byte. Qualification verifies both caps, natural and forced closure, concurrency, pressure, binding live cuts and isolation. The retry completes Block 1 before Block 2, with the primary contrast first. The 32-slot jobs interleave blocks independently.

The fixed deadline is 240 seconds from scheduled arrival. Administrative drain is separate. Phases require complete records, no client errors, client injection ≤100 ms and engine submission ≤250 ms. Correct-on-time goodput is correct timely answers per offered minute, using the last scheduled arrival plus the deadline as the window. Eventual accuracy includes valid late responses. The prespecified screen is ≥5% relative goodput improvement and ≤2 points eventual accuracy loss. Compare matched traces and report blocks separately, with pooled counts as descriptive summaries. The numeric-equivalence audit retains the completion contract and supplements frozen accuracy.

## Reproduce and verify

From the repository root, set `LARB_PYTHON` to the pinned Python 3.10 vLLM environment and stage to a new directory. The workload manifest in this package is sufficient for the scored replay; `stage.py` also copies the reference `freeze.json`.

```sh
repo="$PWD"
pkg="$repo/week9/scaling-bridge"
root="${SCRATCH:-$(mktemp -d)}/bridge-stage"
mkdir -p "$root"
"$LARB_PYTHON" "$pkg/stage.py" "$root/stage"
cp "$pkg/bridge-workload.json" "$root/stage/"
cp "$pkg/run.sbatch" "$root/"
cp "$repo/week9/adaptive-reasoning/integration/adapter.sha256" "$root/"
(
  cd "$root/stage"
  export PILOT_ROOT="$PWD" PYTHONPATH="$PWD:$PWD/repo/week7/scaled-serving/code"
  SLOTS=16 "$LARB_PYTHON" test_bridge.py
  SLOTS=32 "$LARB_PYTHON" test_bridge.py
  SLOTS=16 "$LARB_PYTHON" test_http_bridge.py
  "$LARB_PYTHON" preflight.py
)
(
  cd "$root"
  find stage -type f -not -path '*/__pycache__/*' -not -name '*.pyc' -print0 \
    | sort -z | xargs -0 sha256sum > input.sha256
  sha256sum run.sbatch adapter.sha256 >> input.sha256
  touch READY
)
python3 "$pkg/figures/build.py"  # Matplotlib
```

The launcher accepts `BRIDGE_ROOT` and `SLOTS`; set `LARB_PYTHON`, `LARB_MODEL_PATH` and `LARB_ADAPTER` in the GPU shell or submission environment. `run.sbatch` sets 8 CPUs, 48 GB RAM and a 5 h wall time; submit it with the target GPU profile:

```sh
# 16-slot L40S
sbatch --partition=coc-gpu --gres=gpu:l40s:1 \
  --export=ALL,BRIDGE_ROOT="$root",SLOTS=16 "$root/run.sbatch"
# 32-slot H100 or A100
sbatch --partition=ice-gpu --gres=gpu:h100:1 \
  --export=ALL,BRIDGE_ROOT="$root",SLOTS=32 "$root/run.sbatch"
```

The launcher copies inputs to node-local storage, verifies `input.sha256` and the adapter, and writes compact evidence incrementally under the staged root. For exact historical input identities see the checksum manifests. They refer to the staged archive and historical launcher at the time of execution. Published evidence removes workstation and scratch paths and trims verbose timing details from accepted records. Frozen outcomes and timing verdicts are preserved.

Run `python analyze.py RUN_DIRECTORY` for request-paired differences, `python summarize.py RUN_DIRECTORY` for block tables, and `python plot.py RUN_DIRECTORY` for a per-device SVG. See [accuracy audit](ACCURACY-AUDIT.md) and [validation script](verify_results.py) for the CPU diagnostics. The [final report](FINAL-REPORT.md) records observed qualification, actual runtime, and rejected phases.
