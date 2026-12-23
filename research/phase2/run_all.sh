#!/usr/bin/env bash
# Regenerates results/logs/phase2. Usage: bash research/phase2/run_all.sh  (about 100 seconds on 4 cores)
cd "$(dirname "$0")"; export L=../../results/logs/phase2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; mkdir -p $L; rm -f $L/.failed
run() { local n=$1; shift; local t=$SECONDS; if python3 "$@" > "$L/$n.txt" 2>&1; then echo "ok    $n $((SECONDS-t))s"; else echo "FAIL  $n"; echo "$n" >> "$L/.failed"; fi; }
export -f run
{ cat <<'J'
run lines_check_21 lines_check.py 21
run classify4_jump_a classify4.py jump 1 2 3
run classify4_jump_b classify4.py jump 4 5 6
run classify4_jump_c classify4.py jump 7 8 9 10 11 12 13 14
run triple_1600 triple.py 1600
run tau_formula_1600 tau_formula.py 1600
run lines_check_9_17 lines_check.py 9 11 13 15 17
run lines_check_19 lines_check.py 19
run triple_check triple.py check
run triple triple.py 50 100 200 400 800
run tau_formula tau_formula.py 50 101 200 400 801
run classify4_brute_a classify4.py brute 4 400
run classify4_brute_b classify4.py brute 402 520
run ghost ghost.py
run ghost9 ghost9.py
run cycles5 cycles5.py
run proof5_finite proof5_finite.py
run pow2 pow2.py
run automaton4 automaton4.py
run line9 line9.py
run lines lines.py
run far9 far9.py
run strat strat.py
J
for k in 2 4 6 8 12 16 18; do echo "run devlin_$k devlin.py $k"; done
for a in "5 40" "7 60" "9 40" "11 40" "13 40"; do echo "run strata_${a/ /_} strata.py $a"; done
for a in "7 2000 2500" "9 500 4000" "9 1000 4000" "9 2000 2500" "11 2000 1500" "13 1000 2500" "15 1000 2500" "17 1000 2500" "17 2000 1500" "19 1000 2500" "21 1000 2500"; do set -- $a; echo "run share_$1_$2 share9.py $a"; done
} | xargs -P 4 -d '\n' -I{} bash -c '{}'
if [ -f $L/.failed ]; then rm $L/.failed; exit 1; fi; echo "all phase 2 experiments completed"
