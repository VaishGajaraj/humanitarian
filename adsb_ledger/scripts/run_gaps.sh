#!/usr/bin/env bash
# Count cruise gaps on the same 35 sample days as run_sample.sh (test H5).
set -u
cd "$(dirname "$0")/.."
mkdir -p cache/gaps
for y in 2024 2025 2026; do
  for m in 01 02 03 04 05 06 07 08 09 10 11 12; do
    d="$y.$m.15"
    [[ "$d" > "2026.11.15" ]] && break
    out="cache/gaps/$y-$m-15.csv"
    [[ -s "$out" ]] && continue
    python3 scripts/day_gaps.py "$d" "$out.tmp" && mv "$out.tmp" "$out" && mv "$out.json" "${out%.csv}.json" || echo "FAILED $d"
  done
done
