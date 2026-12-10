#!/usr/bin/env bash
# CPU-only tour of the artifact: rebuild the paper tables and figures, exercise
# the admission/cut policy, and verify the committed scaling-bridge records.
# No GPU, model weights, or network access are required.
#
# Usage: bash examples/run_all.sh
set -euo pipefail

ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
PYTHON=${PYTHON:-python3}
OUT="$ROOT/examples/output"
BRIDGE="$ROOT/week9/scaling-bridge"

cd "$ROOT"
rm -rf "$OUT"
mkdir -p "$OUT/figures"

echo "== paper tables =="
"$PYTHON" examples/make_tables.py --out "$OUT/tables.md"

echo
echo "== paper figures =="
"$PYTHON" examples/make_figures.py --out "$OUT/figures"

echo
echo "== allocation and cut policy demo =="
"$PYTHON" examples/demo_policy.py | tee "$OUT/policy-demo.txt"

echo
echo "== scaling-bridge report and link verification =="
"$PYTHON" "$BRIDGE/verify_results.py" | tee "$OUT/bridge-verification.txt"

echo
echo "== regenerate one bridge allocation's tables, paired CSV and figure =="
cp -r "$BRIDGE/results/32-7386301" "$OUT/a100-7386301"
(
  cd "$BRIDGE"
  "$PYTHON" summarize.py "$OUT/a100-7386301"
  "$PYTHON" analyze.py "$OUT/a100-7386301"
  "$PYTHON" plot.py "$OUT/a100-7386301"
)
diff -u "$BRIDGE/results/32-7386301/TABLES.md" "$OUT/a100-7386301/TABLES.md"
echo "regenerated TABLES.md matches the committed table"

echo
echo "== bridge accuracy audit (paper Section 5.4) =="
(
  cd "$BRIDGE"
  PYTHONPATH="$ROOT/week7/scaled-serving/code" "$PYTHON" audit_accuracy.py \
    bridge-workload.json "$OUT/accuracy-audit" \
    results/16-7389307 results/16-7386236 results/32-7386237 results/32-7386301
)
"$PYTHON" - "$OUT/accuracy-audit/accuracy-by-arm.csv" <<'PY'
import csv
import sys
rows = list(csv.DictReader(open(sys.argv[1])))
total = sum(int(row["n"]) for row in rows)
print(f"{len(rows)} arm/block rows, {total} scored requests: "
      f"{sum(int(r['mathematical_error']) for r in rows)} mathematical errors, "
      f"{sum(int(r['reasoning_closure']) for r in rows)} reasoning-closure failures, "
      f"{sum(int(r['answer_limit']) for r in rows)} answer-limit failures, "
      f"{sum(int(r['formatting_only']) for r in rows)} formatting-only mismatches")
assert total == 1116
PY

echo
echo "== frozen Week 7 policy and contract tests =="
PYTHONPATH="$ROOT/week7/scaled-serving/code" \
  "$PYTHON" -m unittest discover -s "$ROOT/week7/scaled-serving/code/tests" \
  -p 'test_*.py'

echo
echo "== Week 8 CPU tests =="
PYTHONPATH="$ROOT/week8/scaled-serving/code:$ROOT/week7/scaled-serving/code" \
  "$PYTHON" -m unittest discover -s "$ROOT/week8/scaled-serving/code/tests" \
  -p 'test_*.py'

echo
echo "== Week 9 portable-policy test =="
if "$PYTHON" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'; then
  (cd "$ROOT/week9/adaptive-reasoning/integration" && "$PYTHON" -m unittest test_policy)
else
  echo "skipped: week9/adaptive-reasoning/integration/test_policy.py needs Python >= 3.10"
fi

echo
echo "Done. Human-readable outputs are in $OUT/"
find "$OUT" -maxdepth 2 -type f | sort
