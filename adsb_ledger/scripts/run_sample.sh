#!/usr/bin/env bash
# Count the pre-registered sample: the 15th of every month, Jan 2024 to Nov 2026.
set -u
cd "$(dirname "$0")/.."
mkdir -p cache/cells
for y in 2024 2025 2026; do
  for m in 01 02 03 04 05 06 07 08 09 10 11 12; do
    d="$y.$m.15"
    [[ "$d" > "2026.11.15" ]] && break
    out="cache/cells/$y-$m-15.csv"
    [[ -s "$out" ]] && continue
    python3 scripts/day_cells.py "$d" "$out.tmp" && mv "$out.tmp" "$out" && mv "$out.json" "${out%.csv}.json" || echo "FAILED $d"
  done
done
