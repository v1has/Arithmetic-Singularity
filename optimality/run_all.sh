#!/bin/sh
# PY=<python with concepts/tools/requirements-main.txt> sh run_all.sh [new results directory]
# With a directory: reruns the registered evaluation (about 35 min on 4 cores) and the post-hoc price check (about 15). Without: only redoes the reports from the stored blocks.
set -e; cd "$(dirname "$0")"; PY=${PY:-python3}; export OMP_NUM_THREADS=1; O=${1:-results}
$PY test.py
if [ -n "$1" ]; then
  mkdir -p "$O/price"; O=$(cd "$O" && pwd); sh run_blocks.sh "$PY" "$O/eval" 'graphs posets groupoids strings' 'textbook random' '0 1 2 3 4'
  for s in 10 11; do for v in textbook random; do for d in graphs posets groupoids strings; do echo $d $v $s; done; done; done | xargs -P 4 -L 1 sh -c "$PY price.py \$0 \$1 \$2 $O/price/\$0-\$1-\$2.jsonl"
fi
$PY score.py "$O/eval" 2>/dev/null; $PY report.py "$O/eval" 2>/dev/null; $PY price_report.py "$O/price"
if [ -n "$1" ]; then $PY same.py results/eval "$O/eval"; $PY same.py results/price "$O/price"; fi
# also: python audit.py <old domain> <seed> (audit of the previous phase), python verify.py <domain> <textbook|random>
