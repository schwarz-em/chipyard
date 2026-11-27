#!/usr/bin/env bash
# Build the NoC and crossbar Iris study VCS simulators, then run every benchmark on each.
#
#   tests/noc-bench/run.sh [out_dir]       (from a sourced chipyard env.sh)
#
# Env: CONFIGS (default "IrisStudyNoCRTLConfig IrisStudyXbar16RTLConfig"), JOBS (make -j, default 16).
# Logs: <out_dir>/<config>-<benchmark>.log; the result lines are echoed.
# simv runs without +dramsim (fixed-latency SimDRAM): DRAM timing isn't what this measures.
set -eo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CY="$(cd "$HERE/../.." && pwd)"
CONFIGS="${CONFIGS:-IrisStudyNoCRTLConfig IrisStudyXbar16RTLConfig}"
JOBS="${JOBS:-16}"
OUT="${1:-$HERE/build/results}"
mkdir -p "$OUT"

make -C "$HERE"

for cfg in $CONFIGS; do
  echo "== build $cfg"
  make -C "$CY/sims/vcs" CONFIG="$cfg" -j"$JOBS" > "$OUT/$cfg-build.log" 2>&1 \
    || { echo "build failed: $OUT/$cfg-build.log"; exit 1; }
  simv="$CY/sims/vcs/simv-chipyard.harness-$cfg"
  pids=()
  for elf in "$HERE"/build/dma_compare.riscv "$HERE"/build/dma_paths.riscv "$HERE"/build/noc_probe-[sz]*.riscv; do
    t=$(basename "$elf" .riscv)
    "$simv" +permissive +max-cycles=100000000 +loadmem="$elf" +permissive-off "$elf" \
      </dev/null > "$OUT/$cfg-$t.log" 2>&1 &
    pids+=($!)
  done
  for p in "${pids[@]}"; do wait "$p" || true; done
  for log in "$OUT/$cfg"-{dma,noc}*.log; do
    echo "== $cfg $(basename "$log" .log | sed "s/^$cfg-//")"
    grep -aE "PASS|FAIL|^DMA |^PATH |^SIZE |^SAT |TRAP|Assertion" "$log" | sed 's/^/   /'
  done
done
