#!/usr/bin/env python3
"""Walk through the paper's allocation and cut policy on CPU, with no vLLM.

The pure policy code used by the GPU controller lives in
`week7/scaled-serving/code/larb_scaled/policy.py` (queue pressure, cut
eligibility, victim choice) and
`week9/adaptive-reasoning/integration/policy.py` (60/40 coin assignment and
admission caps). This script imports those exact functions and prints what they
decide for a small, readable scenario.

Usage:
    python3 examples/demo_policy.py
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "week7/scaled-serving/code"))

from larb_scaled.contract import RequestControl  # noqa: E402
from larb_scaled.policy import (  # noqa: E402
    PressureTracker, admission_budget, apply_cut, choose_victim, eligible,
    pressure_threshold, remaining_budget,
)

spec = importlib.util.spec_from_file_location(
    "adaptive_policy", ROOT / "week9/adaptive-reasoning/integration/policy.py")
adaptive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(adaptive)


def state(key, progress, budget=8192, arrival=100.0):
    control = RequestControl(key, [1] * progress, budget, [7, 9, 6], 9, 0,
                             answer_cap=2048)
    control.arrival_ts = arrival
    return control


def main():
    print("Queue-pressure threshold (25% of slots, minimum 4)")
    for slots in (4, 8, 16, 32, 48):
        print(f"  {slots:2d} slots -> cut when {pressure_threshold(slots)} "
              "same-phase requests wait")

    print("\nTwo scheduler steps of persistence are required before a live cut")
    tracker = PressureTracker(threshold=8, persistence_steps=2)
    for step, waiting in enumerate((0, 8, 8, 7, 8, 9), 1):
        print(f"  step {step}: waiting={waiting:2d} -> pressure={tracker.update(waiting)}")

    print("\nAdmission budgets (4K/8K modes; threshold 8)")
    for arm, waiting in (("fixed4k", 0), ("fixed8k", 0), ("fixed8k", 8),
                         ("arrival", 7), ("arrival", 8), ("live", 8)):
        print(f"  {arm:8s} waiting={waiting:2d} -> "
              f"{admission_budget(arm, waiting, 8)} reasoning tokens")

    print("\n60/40 coin assignment (40% High, stable per request ID)")
    request_ids = [f"request-{i}" for i in range(1000)]
    modes = [adaptive.coin_mode(request_id, seed=151) for request_id in request_ids]
    high = sum(mode == 2 for mode in modes)
    print(f"  {high}/1000 requests assigned High ({high / 10:.1f}%)")
    print("  same ID re-drawn on retry:", all(
        adaptive.coin_mode(request_id, 151) == mode
        for request_id, mode in zip(request_ids[:5], modes[:5])))
    for request_id, mode in list(zip(request_ids[:5], modes[:5])):
        cap = adaptive.MODES[mode]
        print(f"  {request_id}: mode={('Low', 'Medium', 'High')[mode]} "
              f"cap={cap} admission_cap={admission_budget('arrival', 8, 8) if mode == 2 else cap}")

    print("\nLive-cut eligibility: at least 512 tokens generated, at least 1024 "
          "tokens of budget left, still reasoning, original cap above 4096")
    states = [state("just-started", 400), state("early", 600),
              state("mid", 3000), state("nearly-done", 7300),
              state("already-4k", 1000, budget=4096)]
    for item in states:
        print(f"  {item.key:12s} progress={len(item.output):4d} "
              f"budget={item.budget} remaining={remaining_budget(item):4d} "
              f"eligible={eligible(item)}")

    print("\nGreedy victim choice: largest remaining budget first, then earliest arrival")
    candidates = [state("a", 1000, arrival=90.0),
                  state("b", 600, arrival=100.0),
                  state("c", 1000, arrival=50.0),
                  state("just-started", 100, arrival=10.0)]
    victim = choose_victim(candidates)
    print(f"  chose {victim.key} (remaining {remaining_budget(victim)} tokens)")
    print(f"  apply_cut -> {apply_cut(victim)}; budget is now {victim.budget}")
    print(f"  second apply_cut -> {apply_cut(victim)} (the policy is downward only)")

    print("\nA live-cut step cuts at most one request; the next scheduler step "
          "re-evaluates pressure and candidates.")


if __name__ == "__main__":
    main()
