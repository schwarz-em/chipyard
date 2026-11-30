# Environment for the UCIe link-model alignment work on as3 (worktree of chipyard-study-iris).
source /scratch/schwarzem/miniforge3/etc/profile.d/conda.sh
conda activate /scratch/schwarzem/chipyard/.conda-env
source /scratch/schwarzem/chipyard/scripts/fix-open-files.sh
export USE_CHISEL7=1
export FIRTOOL_BIN=/scratch/schwarzem/firtool/firtool-1.139.0/bin/firtool
export PATH=/scratch/schwarzem/firtool/firtool-1.139.0/bin:$PATH
# VCS's generated C needs gcc <= 13 (see /nscratch/schwarzem/TOOLS.md)
mkdir -p /scratch/schwarzem/chipyard-ucie-align/.vcs-gcc
ln -sf /usr/bin/gcc /scratch/schwarzem/chipyard-ucie-align/.vcs-gcc/gcc
export ALIGN_VCS="PATH=/scratch/schwarzem/chipyard-ucie-align/.vcs-gcc:\$\$PATH vcs -full64"
