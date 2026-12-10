# Examples

Ready-to-run, CPU-only reproductions of the paper's tables and figures, plus a
live demo of the allocation and cut policy. No GPU, model weights, or network
access is needed.

```sh
bash examples/run_all.sh
```

Everything is written to `examples/output/` (gitignored). The full run takes a
few seconds on a laptop-class CPU and needs roughly 100 MB of free disk space.

## What each output is

| Output | Paper artifact | Source |
|---|---|---|
| `output/tables.md` | Introduction, §2.1–2.2, §5.2–5.3, Table 3, Table 4 | compact archives listed below |
| `output/figures/family-slope.png` | Figure 1 | gitignored raw Week 7/8 request records if present, otherwise `data/family-slope.csv` |
| `output/figures/p2c-accuracy-vs-on-time.png` | Figure 2, left panel | `data/p2c-summary.json` |
| `output/figures/p3c-accuracy-vs-on-time.png` | Figure 2, right panel | `data/p3c-summary.json` |
| `output/policy-demo.txt` | §3.1 (cut policy) and §3.3 (60/40 allocation) | `week7/.../larb_scaled/policy.py`, `week9/.../integration/policy.py` |
| `output/bridge-verification.txt` | Table 4 and the validity/timing rules | `week9/scaling-bridge/verify_results.py` |
| `output/a100-7386301/TABLES.md`, `request-paired.csv`, `bridge-comparison.svg` | bridge block tables and paired changes | regenerated from the committed A100 records |
| `output/accuracy-audit/*.csv` | §5.4 accuracy audit | `week9/scaling-bridge/audit_accuracy.py` |

The two Figure 2 PNGs and the Figure 1 PNG are byte-identical to the files in
`week8/scaled-serving/reports/figures/` when generated with the versions below.

## Scripts

| Script | Purpose |
|---|---|
| `run_all.sh` | runs everything below and checks the expected values |
| `make_tables.py` | rebuilds the paper's numeric tables; asserts the quoted numbers |
| `make_figures.py` | rebuilds Figures 1 and 2 using the paper's plotting scripts |
| `demo_policy.py` | prints what the real pressure/coin/cut functions decide on small inputs |
| `data/` | compact copies/transcriptions of the records behind the figures |

`make_tables.py` reads only files that ship with the artifact, so it also serves
as a consistency check: if a committed record changes, the assertions fail. No
raw vLLM request archives or model weights are needed.

### Result converters for the GPU experiments

| Experiment | Raw result → human-readable | Paper presentation |
|---|---|---|
| Stage 3 MATH-500 sweep | `week3/larb/code/analyze_stage3.py`; `examples/make_tables.py` | accuracy/latency table and `analysis/accuracy-time.png` |
| Repeated continuations | `week7/continuation-sampling/score.py`; `examples/make_tables.py` | +13.6 pp summary |
| AIME P2C/P3C | `week8/scaled-serving/code/tools/plot_accuracy_on_time.py`; `examples/make_tables.py` | Figures 2 and Table 3 |
| Mixed-math bridge | `week9/scaling-bridge/summarize.py`, `plot.py`, `verify_results.py`; `examples/make_tables.py` | Table 4 and block tables |
| Learned router / eight-slot replays | `week9/adaptive-reasoning/figures/build.py`; `examples/make_tables.py` | §5.2 tables and closeout figures |

## Environment

Tested with Python 3.9.25 and matplotlib 3.9.4. The research scripts were run on
PACE with Python 3.10 (see the top-level README); `make_tables.py`,
`make_figures.py` and `demo_policy.py` avoid Python-3.10-only syntax. Install
the CPU dependencies with `pip install -r examples/requirements.txt`.

- Figure regeneration needs `matplotlib` (the paper figures used 3.9.2).
- `run_all.sh` also runs the Week 7 and Week 8 CPU unit tests. The Week 9
  portable-policy test is skipped below Python 3.10. The staged bridge tests
  (`test_bridge.py`, `test_http_bridge.py`) and `preflight.py` also require
  Python 3.10 plus `aiohttp` and NumPy; they are not part of `run_all.sh`.
- The exact SVG bytes depend on the matplotlib version; the PNGs used in the
  paper match matplotlib 3.9.x. `week9/adaptive-reasoning/figures/build.py`
  regenerates the committed closeout CSVs exactly and the SVGs approximately.

## Re-running an experiment on a GPU

The examples do not start vLLM or download Qwen3-4B. The top-level README maps
each paper artifact to its experiment entry point, hardware, and expected
runtime. In short:

| Experiment | Entry point |
|---|---|
| MATH-500 budget sweep | `week3/larb/code/run_stage3.sbatch` |
| AIME 4K/8K slope | `week7/scaled-serving/code/sbatch/p1_gates.sbatch` + Week 8 P2A preview |
| Repeated continuations | `week7/continuation-sampling/full.sbatch` |
| AIME live cuts (P2C/P3C) | `python -m larb_week8.pilot` / `python -m larb_week8.prefill` |
| Mixed-math scaling bridge | `week9/scaling-bridge/stage.py` → `run.sbatch` |
| Learned router screens | `week9/adaptive-reasoning/backend/train.sbatch` and `screen/` |

The mixed-math arms require the step-24 LoRA adapter, which is not committed.
See `week9/adaptive-reasoning/integration/ARTIFACTS.md` for its hash and the
transfer notes. The historical GRPO training and serving launchers also expect
externally staged manifests (`mixed-freeze.json`, `followup.sha256`, and
per-experiment `input.sha256`); the committed closeout evidence is the
auditable record for §5.2. Reruns write fresh raw results; the gitignored
historical request archives are not required.
