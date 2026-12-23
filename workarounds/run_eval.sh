#!/bin/sh
# run_eval.sh <python> <results dir>   every evaluation run of Protocol 5 (about 45 minutes on 4 cores). Finished blocks are skipped.
P=$1; O=$2; cd "$(dirname "$0")"; ALL="modular maps permutations dynamics"
sh run_blocks.sh $P $O/eval 60000 "$ALL" "0 1 2 3 4 5" random uniform
sh run_blocks.sh $P $O/eval 60000 "arithmetic relations maps permutations" "0 1 2 3" random natural
sh run_blocks.sh $P $O/eval 60000 "$ALL" "0 1 2" canonical uniform
sh run_blocks.sh $P $O/eval 60000 "$ALL" "0 1 2" random stress
QC=2 sh run_blocks.sh $P $O/qc2 60000 "$ALL" "0 1" random uniform
sh run_blocks.sh $P $O/b20 20000 "$ALL" "0 1" random uniform
mkdir -p $O/transfer; for s in 0 1 2 3 4 5; do for t in maps dynamics permutations; do echo $t $s; done; done | xargs -P 4 -L 1 sh -c "[ -s $O/transfer/\$0-\$1.json ] || OMP_NUM_THREADS=1 $P transfer.py $O/dev \$0 \$1 60000 $O/transfer/\$0-\$1.json"
echo ALLDONE
