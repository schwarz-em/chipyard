#!/bin/bash
# Build tests + simulators for the link-model alignment. Usage: align-build.sh CONFIG...
cd /scratch/schwarzem/chipyard-ucie-align
source env-align.sh
set -x
(cd tests && cmake -S . -B build -D CMAKE_BUILD_TYPE=Debug >/dev/null && cmake --build build --target ucie-dma ucie-dma-nophy 2>&1 | tail -5)
for c in "$@"; do
  (cd sims/vcs && make CONFIG=$c > ../../align-logs/build-$c.log 2>&1; echo "BUILD $c EXIT $?")
done
