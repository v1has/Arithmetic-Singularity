#!/usr/bin/env bash
# Regenerates results/logs and results/plots. Usage: bash research/run_all.sh   (about a minute on 4 cores)
cd "$(dirname "$0")"; L=../results/logs; P=../results/plots; mkdir -p $L $P; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
run() { local n=$1; shift; local t=$SECONDS; if "$@" > "$L/$n.txt" 2>&1; then echo "ok    $n $((SECONDS-t))s"; else echo "FAIL  $n"; echo "$n" >> "$L/.failed"; fi; }
rm -f $L/.failed
export L P; export -f run
{ cat <<'J'
run 02_orbit_count_law python3 02_orbit_count_law.py
run 05_other_digit_counts python3 05_other_digit_counts.py
run 06_continuum_limit python3 06_continuum_limit.py
run 04_fields_2d python3 04_fields_2d.py ../results/plots
run 07_fields_3d python3 07_fields_3d.py ../results/plots
run 01_reduction_and_bases python3 01_reduction_and_bases.py
run 03_odd_digit_attractors python3 03_odd_digit_attractors.py
run 08_wells_3_digits python3 08_well_positions.py 3 4 1200
run 08_wells_5_digits python3 08_well_positions.py 5 6 260
run 08_wells_7_digits python3 08_well_positions.py 7 8 56
run 08_wells_9_digits python3 08_well_positions.py 9 10 22
run 09_entropy_and_powers_of_two python3 09_entropy_and_powers_of_two.py
run 10_ghost_cycle python3 10_ghost_cycle.py
run engine_test node ../test/engine.test.js
run claims node ../test/claims.js
J
} | xargs -P 4 -d '\n' -I{} bash -c '{}'
if [ -f $L/.failed ]; then rm $L/.failed; exit 1; fi; echo "all experiments completed"
