#!/bin/sh
# Reproduce the whole study: PY=<python with ../concepts/tools/requirements-main.txt> sh run_all.sh [results dir]
# Needs a C++ compiler. About 50 minutes on 4 cores. Finished blocks are skipped, so give a new directory to recompute everything.
set -e; cd "$(dirname "$0")"; PY=${PY:-python3}; O=${1:-$PWD/results}; mkdir -p $O; export OMP_NUM_THREADS=1
$PY test.py
sh run_dev.sh $PY $O; $PY analyse.py $O/dev $O/thresholds.json > $O/dev.txt
sh run_eval.sh $PY $O
$PY score.py $O > $O/scorecard.txt & $PY analyse.py $O/eval $O/thresholds.json > $O/eval.txt & $PY posthoc.py $O > $O/posthoc.txt & $PY verify.py $O/eval > $O/verify.txt & wait
$PY vanish.py > $O/vanish.txt
mkdir -p $O/exhaust      # exploratory
$PY -c "
import domains as D
for s in range(3):
    for mk in D.EVAL:
        d = mk()
        for w in list(d.words) + ['none']: print(d.name, w, s)
        print(d.name, 'none', s + 3)" | xargs -P 4 -L 1 sh -c "[ -s $O/exhaust/\$0-\$1-\$2.json ] || $PY exhaust.py \$0 \$1 \$2 $O/exhaust/\$0-\$1-\$2.json"
$PY exhaust_report.py $O/exhaust > $O/exhaust.txt; cat $O/scorecard.txt
echo 'Lean: lean Recovered.lean   (Lean 4.37.1, no libraries)'
