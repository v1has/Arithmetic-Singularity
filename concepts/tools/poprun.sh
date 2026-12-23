#!/bin/sh
# poprun.sh <task dir> <seconds> [extra]; Popper from a clone, SWI-Prolog from conda-forge
export PATH=/tmp/claude-0/s/399665596041/scratchpad/tools/mm/root/envs/pl/bin:$PATH; cd /home/user/logic-and-learning-lab/popper; d=$1; t=$2; shift 2; PYTHONDONTWRITEBYTECODE=1 timeout $((t+15)) /tmp/claude-0/s/399665596041/scratchpad/tools/mm/root/envs/pl/bin/python popper.py $d --timeout $t "$@" 2>&1
