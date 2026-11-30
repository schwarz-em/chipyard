#!/bin/bash
# Build a ucie-dma-sweep variant. Usage: align-mkbin.sh NAME phy|nophy [-DX=Y ...]
# Output: tests/align-bin/NAME.riscv
CY=/scratch/schwarzem/chipyard-ucie-align
source $CY/env-align.sh
# ALIGN_GCC16=1: storev's GCC 16 toolchain (the paper table's binary) instead of as3's GCC 13
if [ -n "$ALIGN_GCC16" ]; then R=/scratch/schwarzem/riscv-tools-gcc16; export PATH=$R/bin:$PATH LD_LIBRARY_PATH=$R/lib; fi
cd $CY/tests; mkdir -p align-bin
name=$1; phy=$2; shift 2
def=""; [ "$phy" = phy ] && def=-DUCIE_PHY
riscv64-unknown-elf-gcc -g -std=gnu99 -O2 -Wall -Wextra -Wno-implicit-function-declaration -fno-common \
  -fno-builtin-printf -mabi=lp64d -mcmodel=medany -specs=htif_nano.specs -march=rv64gcv $def "$@" \
  -Wl,--wrap=atexit -static -T htif.ld ucie-dma-sweep.c atexit-workaround.c -o align-bin/$name.riscv
