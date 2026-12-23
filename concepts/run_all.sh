#!/bin/sh
# Reproduce the concepts study.  PY=<python with tools/requirements-main.txt> FPY=<python for FERMAT> FERMAT=<clone at 43c4c8d> sh run_all.sh
# Without FERMAT the stored concept pools are used. About 6 minutes on 4 cores. Popper (about 12 minutes) is separate: see popper_test.py.
set -e; cd "$(dirname "$0")"; PY=${PY:-python3}; export OMP_NUM_THREADS=1
node families.js > results/families.json; node mechanical.js 20261223 1500 > results/mechanical.json
if [ -n "$FERMAT" ]; then $FPY pool.py "$FERMAT" results/pool.npz; $FPY pool.py "$FERMAT" results/pool_two.npz two; $FPY check_pool.py "$FERMAT"; fi
for s in 5 6 8 10; do $PY transfer.py run $s & done; wait
for s in 5 6 8 10; do $PY report.py $s; done > results/report.txt
(POOL=_two $PY transfer.py run 6; POOL=_two $PY report.py 6 > results/report_6_two.txt) & $PY ablate.py 6 > results/ablate_6.txt & $PY ablate.py 8 > results/ablate_8.txt & POOL=_two $PY ablate.py 6 > results/ablate_6_two.txt & wait
$PY hrbase.py 6 > results/hrbase.txt & for s in 6 8 10; do $PY mechanical.py run $s > results/mechanical_$s.txt & done; wait
for s in 6 8 10; do POOL=_two $PY mechanical.py run $s > results/mechanical_${s}_two.txt & done; wait
$PY boot.py > results/boot.txt; python3 popper_report.py > results/popper.txt; cat results/report.txt results/mechanical_*.txt results/popper.txt
