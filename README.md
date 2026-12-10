# Reasoning Allocation Under Serving Deadlines — artifact

Artifact for the CS 6222 (Fall 2026) paper by Rustam Jumazhanov, Jeremy Wang,
and Yixuan Zheng. The paper asks how a shared LLM server should allocate
reasoning tokens when requests must finish before a deadline, and evaluates
queue-aware admission, live reasoning cuts, and learned or probabilistic budget
allocation for Qwen3-4B on vLLM.

## Try it first (no GPU)

```sh
bash examples/run_all.sh
```

This rebuilds every paper table and both figures from records committed to the
repository, runs the real admission/cut policy on CPU, regenerates one bridge
allocation's tables, and re-runs the CPU test suites. It takes a few seconds and
writes everything to `examples/output/`. Requirements: Python 3.9+ and
matplotlib. See [examples/README.md](examples/README.md) for the output map.

The two Figure 2 PNGs and the Figure 1 PNG produced this way are byte-identical
to the files used in the paper (`week8/scaled-serving/reports/figures/`).

## Paper artifact map

| Paper item | Evidence in this artifact | CPU regeneration | GPU experiment entry point |
|---|---|---|---|
| Introduction and §2.1: 95/100 vs 90/100 MATH-500 answers; median 74.5→54.7 s; p95 354.5→73.9 s | `week3/larb/stage3/` (600 attempts, summaries, raw scores) | `python3 examples/make_tables.py` | `week3/larb/code/run_stage3.sbatch` |
| §2.2: repeated continuations, +13.6 pp (CI +5.8…+22.4) | `week7/continuation-sampling/` (928 draws, `week7/continuation-sampling/results/full-summary.json`) | same table script | `week7/continuation-sampling/full.sbatch` |
| Figure 1: 4K→8K accuracy by problem family | `week8/scaled-serving/reports/figures/family-slope.png`; numbers in `week8/scaled-serving/reports/POOL-SLOPE-REANALYSIS.md` | `python3 examples/make_figures.py` | Week 7 P1 slope gates (`week7/scaled-serving/code/sbatch/p1_gates.sbatch`) + Week 8 P2A preview (`week8/scaled-serving/code/tools/run_candidate_preview.py`) |
| Figure 2 and §5.1: AIME live-cut versus admission-only (P2C, P3C) | `week8/scaled-serving/reports/figures/p2c-*`, `p3c-*`; `week8/scaled-serving/reports/P2C-RESULT.md`, `P3C-PREFILL-RESULT.md`, and the P2C/P3C configs | `python3 examples/make_figures.py`, `python3 examples/make_tables.py` | `"$LARB_PYTHON" -m larb_week8.pilot` and `"$LARB_PYTHON" -m larb_week8.prefill` |
| Table 3: eventual accuracy in the pre/post-burst windows and correct-on-time in the burst window | `examples/data/p3c-summary.json` (verbatim compact copy) | `python3 examples/make_tables.py` | P3C rerun (`larb_week8.prefill`) |
| §2.2 and §5.2: allocation headroom and the GRPO router | `week9/adaptive-reasoning/RESEARCH-NARRATIVE.md`, `week9/adaptive-reasoning/WORKLOAD-NOTE.md`, `week9/adaptive-reasoning/FINAL-REPORT.md`, `week9/adaptive-reasoning/results/closeout/evidence.json` | `python3 examples/make_tables.py` | `week9/adaptive-reasoning/backend/train.sbatch`, `screen/`, `serving/` |
| Tables 1–2 and §4.3: bridge workload, policy definitions, validity rules | `week9/scaling-bridge/protocol.json`, `week9/scaling-bridge/bridge-workload.json`, `week9/scaling-bridge/METHODS.md`, `week9/scaling-bridge/policy.py` | static method description in `week9/scaling-bridge/METHODS.md`; `python3 examples/demo_policy.py` exercises the policy | `week9/scaling-bridge/stage.py` → `run.sbatch` |
| Table 4 and §5.3: probabilistic + admission versus uniform-High, L40S/A100/H100 | `week9/scaling-bridge/results/` (committed summaries and scored records), `week9/scaling-bridge/FINAL-REPORT.md` | `python3 week9/scaling-bridge/verify_results.py`; `examples/run_all.sh` | bridge rerun as above |
| §5.4: accuracy audit, closure and answer-limit failures | `week9/scaling-bridge/ACCURACY-AUDIT.md`, `week9/scaling-bridge/results/accuracy-audit/` | `examples/run_all.sh` regenerates the audit | `week9/scaling-bridge/audit_accuracy.py` |
| §3.1 and §3.3: cut policy and 60/40 allocation | `week7/scaled-serving/code/larb_scaled/policy.py`, `week9/adaptive-reasoning/integration/policy.py` | `python3 examples/demo_policy.py` | used by the vLLM server overlay |

Detailed experiment records:
[Week 8 scaled serving](week8/scaled-serving/README.md),
[Week 9 scaling bridge](week9/scaling-bridge/README.md), and
[Week 9 adaptive reasoning](week9/adaptive-reasoning/README.md).

## Repository layout

| Path | Relationship to the paper |
|---|---|
| `week3/larb/` | Stage 3 MATH-500 budget sweep (Introduction, §2.1) |
| `week7/continuation-sampling/` | Repeated 4K/8K continuation experiment (§2.2) |
| `week7/scaled-serving/` | Frozen vLLM serving rig, AIME P1 slope records, policy/contract code |
| `week8/scaled-serving/` | AIME pool, P2A family-slope preview, P2C/P3C live cuts, P3D replication (Figures 1–2, Table 3) |
| `week9/adaptive-reasoning/` | Budget grids, GRPO router, closeout evidence, portable policy, eight-slot replays (§§2.2, 3.3, 5.2) |
| `week9/scaling-bridge/` | Mixed-math bridge on L40S/A100/H100 (Tables 1–2, Table 4, §§4.3, 5.3–5.4) |
| `examples/` | CPU-only reproductions of the paper tables/figures and a policy demo |
| `preflight/`, `week1/`, `week2/`, `week4/`, `week5/`, `week6/` | Earlier exploratory work; not required for the paper results |

## Environment the authors used

- **Hardware:** Georgia Tech PACE, one GPU per job: H100 80 GB (AIME, 32-slot
  bridge), L40S 48 GB (Stage 3, Week 7, eight-slot replays, 16-slot bridge), and
  A100 80 GB PCIe (32-slot bridge). Launchers use `ice-gpu` for Week 7/8 and
  `coc-gpu` for Stage 3 and the Week 9 GRPO/serving jobs. Host allocations were
  4–8 CPUs and 32–64 GB RAM.
- **OS and CUDA:** Red Hat Enterprise Linux 9 (PACE spack tree
  `linux-rhel9-x86_64_v3`, GCC 12.3.0; recorded in
  `week5/builder/one-waiter/results/attempt1-6663679-constant_pressure-startup-failed/server.log`).
  NVIDIA driver 615.71.09 with CUDA 12.8 is recorded for the L40S benchmark in
  `week2/decode-study/results/timing/job-6092480.json`; the serving jobs did not
  log driver versions separately.
- **Serving stack (reference pins):** Python 3.10, vLLM 0.11.2 (V1),
  PyTorch 2.9.0, Transformers 4.57.6, BF16, eager execution, prefix caching off,
  `max_num_batched_tokens=8192`, `max_model_len=12288`, 32 slots (16 on L40S),
  a 2,048-token answer allowance, and the frozen 14-token reasoning-closure cue.
  Model: `Qwen/Qwen3-4B` revision
  `1cfa9a7208912126459214e8b04321603b3df60c`.
- **Stage 3:** Python 3.10.13, PyTorch 2.9.1+cu128, CUDA 12.8, Transformers
  5.7.0, Math-Verify 0.9.0 (per-run manifest in
  `week3/larb/stage3/results/task-00-full/manifest.json`). This is a separate
  environment from serving.
- **Learned router and mixed-math arms:** the base snapshot plus a rank-16 LoRA
  adapter on `q_proj`/`v_proj`, exported at training step 24. See
  `week9/adaptive-reasoning/integration/ARTIFACTS.md`.

Dependency pins: `week9/adaptive-reasoning/integration/requirements-reference.txt`
(serving), `week3/larb/stage3/requirements-analysis.txt` (Stage 3), and
`examples/requirements.txt` (CPU examples).

## Expected resource use

| Experiment | Hardware | Wall time / compute | Disk |
|---|---|---|---|
| Stage 3 MATH-500 sweep | up to 6× L40S, 4 CPUs / 64 GB each | 1 h 28 m wall, 7.41 L40S GPU-hours | ~19 MB committed results |
| Repeated continuations | L40S, 5 serial allocations | 13 h 16 m allocation (~13.3 L40S GPU-hours) | 4.3 MB committed archive |
| P2C AIME burst | 1× H100 80 GB, 8 CPUs / 64 GB | 2 h 14 m | ~258 MB raw, summaries small |
| P3C prefilled-cohort stress | 1× H100 80 GB, 8 CPUs / 64 GB | ~2 h 16 m | ~331 MB raw |
| P3D admission replication | 1× H100 80 GB, 8 CPUs / 64 GB | 1 h 26 m | ~211 MB raw |
| Bridge, one configuration | 1× L40S / A100 / H100, 8 CPUs / 48 GB | 2 h 26 m / 2 h 08 m / 1 h 34 m (5 h limit) | 3.8 MB committed results total |
| Final eight-slot coin replay | 1× L40S | 43 m | included in the 2 MB closeout archive |
| GRPO router training | 1–2× L40S (planning estimate) | ~30–56 GPU-hours per seed; reduced-scope plan 7–14 GPU-hours | external adapter and training manifests, not committed |
| `examples/run_all.sh` | CPU only | a few seconds | <100 MB |

## Reproducing the GPU experiments

These commands require the external model snapshot and, for the mixed-math
arms, the LoRA adapter. Set `LARB_PYTHON` to the pinned vLLM interpreter,
`LARB_ANALYSIS_PYTHON` to the analysis environment (`math_verify`), and
`LARB_MODEL_PATH` to the Qwen3-4B snapshot. They are not runnable in the CPU-only
example environment.

A fresh checkout lacks the gitignored dataset caches under
`week7/scaled-serving/data/` and `week8/scaled-serving/data/`. Rebuild them
once with the serving interpreter (`tokenizers` is required) and the analysis
interpreter (`math_verify` is required):

```sh
export LARB_PYTHON=/path/to/serving/python
export LARB_ANALYSIS_PYTHON=/path/to/analysis/python
export LARB_MODEL_PATH=/path/to/Qwen3-4B
"$LARB_PYTHON" week7/scaled-serving/code/tools/fetch_datasets.py
PYTHONPATH=week7/scaled-serving/code \
  "$LARB_PYTHON" week7/scaled-serving/code/tools/build_cohort.py
PYTHONPATH=week7/scaled-serving/code \
  "$LARB_PYTHON" week7/scaled-serving/code/tools/build_traces.py
PYTHONPATH=week8/scaled-serving/code:week7/scaled-serving/code \
  bash week8/scaled-serving/code/tools/run_cpu_all.sh
```

The rebuild is deterministic and leaves the committed `artifacts/` manifests
unchanged. Stage 3 and the bridge do not need this step: their question/workload
files are committed.

**Stage 3 MATH-500 sweep.** From `week3/larb/`, on PACE, set
`PACE_ENV_ROOT` and `PACE_PROJECT_ROOT` as described in
[week3/larb/README.md](week3/larb/README.md); the launcher activates the Stage 3
Python and writes to its Hugging Face cache:

```sh
sbatch --output=stage3/logs/slurm-%A_%a.out code/run_stage3.sbatch
# In the separate Stage 3 analysis environment:
python code/grade_stage3.py --root stage3
MPLCONFIGDIR=/tmp/qwen-stage3-mpl python code/analyze_stage3.py --root stage3
```

**AIME live cuts (P2C and P3C).** The single entry points are the stage CLIs:

```sh
export ROOT=$PWD WEEK8=$PWD/week8/scaled-serving
export PYTHONPATH=$WEEK8/code:$ROOT/week7/scaled-serving/code
"$LARB_PYTHON" -m larb_week8.pilot   --stage build --which both
"$LARB_PYTHON" -m larb_week8.pilot   --stage plan  --which both
"$LARB_PYTHON" -m larb_week8.pilot   --stage run   --which a --out $WEEK8/results/p2c/pilot
"$LARB_PYTHON" -m larb_week8.pilot   --stage run   --which b --out $WEEK8/results/p2c/pilot
"$LARB_ANALYSIS_PYTHON" -m larb_week8.pilot   --stage analyse --out $WEEK8/results/p2c/pilot
"$LARB_PYTHON" -m larb_week8.prefill --stage build
"$LARB_PYTHON" -m larb_week8.prefill --stage plan
"$LARB_PYTHON" -m larb_week8.prefill --stage run --out $WEEK8/results/p3c/prefill
"$LARB_ANALYSIS_PYTHON" -m larb_week8.prefill --stage analyse --out $WEEK8/results/p3c/prefill
```

`run` refuses to start without `SLURM_JOB_ID` unless `LARB_ALLOW_NO_SLURM=1`;
`analyse` is CPU-only but needs `math_verify`. See
[week8/scaled-serving/README.md](week8/scaled-serving/README.md).

**Mixed-math bridge.** Stage the reference package into a fresh directory, copy
the frozen workload, and run the CPU checks before allocating a GPU:

```sh
root="$SCRATCH/bridge-stage"
stage="$root/stage"
mkdir -p "$root"
"$LARB_PYTHON" week9/scaling-bridge/stage.py "$stage"
cp week9/scaling-bridge/bridge-workload.json "$stage/"
cp week9/scaling-bridge/run.sbatch \
  week9/adaptive-reasoning/integration/adapter.sha256 "$root/"
(cd "$stage" && PILOT_ROOT="$PWD" \
  PYTHONPATH="$PWD:$PWD/repo/week7/scaled-serving/code" \
  SLOTS=16 "$LARB_PYTHON" test_bridge.py && \
  SLOTS=32 "$LARB_PYTHON" test_bridge.py && \
  "$LARB_PYTHON" preflight.py)
(cd "$root" && find stage -type f -not -path '*/__pycache__/*' \
  -not -name '*.pyc' -print0 | sort -z | xargs -0 sha256sum > input.sha256 && \
  sha256sum run.sbatch adapter.sha256 >> input.sha256 && touch READY)
# H100: --partition=ice-gpu --gres=gpu:h100:1 (SLOTS=32)
# A100: --partition=ice-gpu --gres=gpu:a100:1 (SLOTS=32)
# L40S: --partition=coc-gpu --gres=gpu:l40s:1 (SLOTS=16)
sbatch --partition=ice-gpu --gres=gpu:h100:1 \
  --export=ALL,BRIDGE_ROOT="$root",SLOTS=32 "$root/run.sbatch"
```

Set `LARB_PYTHON`, `LARB_MODEL_PATH`, and `LARB_ADAPTER` in the GPU
environment. After the run, audit the retrieved evidence with:

```sh
python3 week9/scaling-bridge/analyze.py   "$PILOT_EVIDENCE_DIR"
python3 week9/scaling-bridge/summarize.py "$PILOT_EVIDENCE_DIR"
python3 week9/scaling-bridge/plot.py      "$PILOT_EVIDENCE_DIR"
```

The committed results can be audited without a GPU by
`python3 week9/scaling-bridge/verify_results.py`. See
[week9/scaling-bridge/METHODS.md](week9/scaling-bridge/METHODS.md) for the full
staged workflow and the Python 3.10 requirement of the bridge tests.

**Learned router and eight-slot replays.** Historical training and serving
launchers are under `week9/adaptive-reasoning/backend/`, `screen/`, and
`serving/`; they expect externally staged training manifests
(`mixed-freeze.json`, `followup.sha256`, and per-experiment `input.sha256`) and
the verified adapter. The portable policy and reproduction notes are in
`week9/adaptive-reasoning/integration/`, including the
`run-reference.sh` replay. The committed
`week9/adaptive-reasoning/results/closeout/evidence.json` contains every scored
row used in §5.2.

## Data and reruns

Everything needed for the paper's figures and tables is committed: Stage 3
records, the 928-draw continuation archive, all bridge and adaptive-reasoning
summaries, and the compact P2C/P3C summaries and paired differences in
`examples/data/`. `examples/run_all.sh` rebuilds the figures and tables from
those files in seconds, with no model or raw-request archives.

The large raw vLLM dumps under `week7/scaled-serving/results/` and
`week8/scaled-serving/results/` are gitignored and are not needed for that
reproduction. A from-scratch GPU rerun rebuilds them from the experiment entry
points above after the one-time dataset bootstrap.

## Open issue

**Adapter availability.** The step-24 LoRA adapter required for the Table 4 and
§5.2 reruns is not in git, and the documented PACE path was account-specific.
The adapter must be deposited in a project-controlled location and read access
confirmed. All committed results and CPU checks work without it.

## Contact

Rustam Jumazhanov (rustam.jumazhanov@gatech.edu),
Jeremy Wang (jwang3221@gatech.edu), Yixuan Zheng (yzheng609@gatech.edu).
