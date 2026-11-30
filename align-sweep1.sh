#!/bin/bash
cd /scratch/schwarzem/chipyard-ucie-align
for d in 0 15 30 45 60 75 90 105 120 150 180 210; do
  for p in phy nophy; do ./align-mkbin.sh d$d-$p $p -DSOLO=0 -DN_REPEAT=6 -DCHIP2_DELAY=$d 2>/dev/null; done
  ./align-run.sh DualUcieSaturn1GHzConfig tests/align-bin/d$d-phy.riscv s1-rtl-d$d 1 &
  ./align-run.sh DualUcieNoPhyModelQueueSaturn1GHzConfig tests/align-bin/d$d-nophy.riscv s1-modelq-d$d 1 &
done
for s in 2 3; do
  ./align-run.sh DualUcieSaturn1GHzConfig tests/build/ucie-dma.riscv seed$s-rtl $s &
  ./align-run.sh DualUcieNoPhyModelQueueSaturn1GHzConfig tests/build/ucie-dma-nophy.riscv seed$s-modelq $s &
done
wait
