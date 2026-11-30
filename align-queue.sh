#!/bin/bash
# Run a file of align-run.sh argument lines, at most $2 (default 8) at once, so
# other users keep VCS licenses. Usage: align-queue.sh JOBFILE [MAXJOBS]
cd /scratch/schwarzem/chipyard-ucie-align
xargs -a "$1" -P "${2:-8}" -L 1 ./align-run.sh
