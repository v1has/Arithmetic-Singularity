#!/bin/sh
# run_blocks.sh <python> <out dir> <budget> <domains> <seeds> <ties> <generator>  : blocks in parallel, 4 at a time
PY=$1; O=$2; B=$3; mkdir -p $O; export OMP_NUM_THREADS=1; cd "$(dirname "$0")"
for s in $5; do for d in $4; do echo "$d $s"; done; done | xargs -P 4 -L 1 sh -c "[ -s $O/\$0-\$1-$6-$7.jsonl ] || { $PY exp.py \$0 \$1 $6 $7 $B $O/.\$0-\$1-$6-$7.jsonl && mv $O/.\$0-\$1-$6-$7.jsonl $O/\$0-\$1-$6-$7.jsonl; }"
