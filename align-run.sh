#!/bin/bash
# Run one sim. Usage: align-run.sh CONFIG BINARY TAG [SEED] [verbose]
# Output: align-logs/runs/TAG/{log,err}. err (monitor printfs) is kept only with "verbose".
CY=/scratch/schwarzem/chipyard-ucie-align
source $CY/env-align.sh
cfg=$1; bin=$(readlink -f $2); tag=$3; seed=${4:-1}; verbose=$5
d=$CY/align-logs/runs/$tag; mkdir -p $d; cd $d
vflag=""; errf2=$d/err
if [ "$verbose" = verbose ]; then vflag=+verbose; fi
timeout ${ALIGN_TIMEOUT:-3600} $CY/sims/vcs/simv-chipyard.harness-$cfg +permissive +dramsim \
  +dramsim_ini_dir=$CY/generators/testchipip/src/main/resources/dramsim2_ini \
  +max-cycles=10000000 +uartlog=$d/uart +chip_id0=0x00004080:0x1 +chip_id1=0x00004080:0x2 +ntb_random_seed=$seed $vflag +permissive-off $bin </dev/null 2> >(grep -a "^ucie-\|^aln-\|riting" > $errf2) > $d/log
echo "EXIT $?" >> $d/log
