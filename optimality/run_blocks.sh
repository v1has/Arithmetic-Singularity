#!/bin/sh
# run_blocks.sh <python> <out dir> "<domains>" "<vocabularies>" "<seeds>"   4 blocks at a time, finished ones are skipped
PY=$1; O=$2; mkdir -p $O; export OMP_NUM_THREADS=1; cd "$(dirname "$0")"
for s in $5; do for v in $4; do for d in $3; do echo "$d $v $s"; done; done; done | xargs -P 4 -L 1 sh -c "[ -s $O/\$0-\$1-\$2.jsonl ] || { rm -f $O/.\$0-\$1-\$2.jsonl; $PY exp.py \$0 \$1 \$2 $O/.\$0-\$1-\$2.jsonl && mv $O/.\$0-\$1-\$2.jsonl $O/\$0-\$1-\$2.jsonl; }"
