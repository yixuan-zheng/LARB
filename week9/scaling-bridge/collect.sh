#!/bin/bash
# Retrieve compact outputs from a PACE bridge allocation. Safe during replay.
set -euo pipefail
host=${1:?PACE SSH host}
root=${2:?bridge scratch directory}
slots=${3:?slot count}
job=${4:?Slurm job ID}
target=${5:?destination directory}
[[ "$root" =~ ^/[a-zA-Z0-9/_.-]+$ ]]
[[ "$slots" == 16 || "$slots" == 32 ]]
[[ "$job" =~ ^[0-9]+$ ]]
mkdir -p "$target"
ssh -o BatchMode=yes "$host" bash -s -- "$root" "$slots" "$job" <<'PACE' | tar -xf - -C "$target"
set -euo pipefail
cd "$1"
results="results-$2-$3"
[[ -d "$results" ]] || { tar -cf - -T /dev/null; exit 0; }
cd "$results"
files=()
for item in server-config.json qualification traffic-lock.json validity cut-audit traces scored summaries.json paired.json TABLES.md status.json; do
    if [[ -e "$item" ]]; then files+=("$item"); fi
done
if (( ${#files[@]} == 0 )); then tar -cf - -T /dev/null; exit 0; fi
tar --exclude='*.partial' --exclude='*.tmp' -cf - -- "${files[@]}"
PACE
