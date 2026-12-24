# Reproducing everything

## Versions used
Python 3.13.18, numpy 2.5.3, matplotlib 3.11.2, Node 22.24.0, Playwright 1.63.0 with Chromium (software WebGL). Linux, 4 cores. Any recent versions should do.

## Run the instrument
Open `index.html` in a WebGL2 browser. No server, build or install is needed. Without a network connection it falls back to system fonts.

## Rerun every experiment
```sh
pip install -r research/requirements.txt
bash research/run_all.sh
```
This takes about 12 seconds on 4 cores and rewrites `results/logs/` and `results/plots/`. Each line should begin `ok`, ending with `all experiments completed`. Apart from millisecond timings in `engine_test.txt`, the output is deterministic.

| Finding in `DISCOVERIES.md` | Script | Log or plot |
|---|---|---|
| Reduction to gaps; first survey of bases (§1) | `01_reduction_and_bases.py` | `01_reduction_and_bases.txt` |
| Four-digit law, orbit count, anomalous and single-attractor bases (§2) | `02_orbit_count_law.py` | `02_orbit_count_law.txt` |
| Longest fall in odd bases; 1/4/12/96 wells; constant-speed fall (§2, §3) | `test/claims.js` | `claims.txt` |
| Odd-digit attractors stay small (§3) | `03_odd_digit_attractors.py` | `03_odd_digit_attractors.txt` |
| Falling-time fields, 4 and 5 digits | `04_fields_2d.py` | `fields_2d_infall_time.png` |
| 6- and 8-digit cycles; falling-time scaling (§3, §8) | `05_other_digit_counts.py` | `05_other_digit_counts.txt` |
| Continuum limit (§3) | `06_continuum_limit.py` | `06_continuum_limit.txt` |
| Falling-time slices, 7 digits (top) and 6 digits (bottom) | `07_fields_3d.py` | `fields_3d_slices.png` |
| Distance of cycles from the predicted well (§3) | `08_well_positions.py d bmin bmax` | `08_wells_*_digits.txt` |
| Exact counts, entropy ledger, powers of two (§4, §8) | `09_entropy_and_powers_of_two.py` | `09_entropy_and_powers_of_two.txt` |
| The ghost cycle (§3) | `10_ghost_cycle.py` | `10_ghost_cycle.txt` |

`kap.py` (plain Python) and `fast.py` (numpy) hold the arithmetic; `weights.py` counts numbers per gap pattern. `js/engine.js` is a separate implementation, checked by brute force.

Two logs contain extra material. `08_wells_5_digits.txt` reports distances up to 86.7 because it includes the ghost cycle; `10_ghost_cycle.txt` gives the figure without it, 2.67. `06_continuum_limit.txt` ends with "strobe" lines from a flow-visualisation idea that was tried and dropped.

## Second investigation
```sh
bash research/phase2/run_all.sh   # about 100 seconds on 4 cores; rewrites results/logs/phase2/
node test/phase2.js               # ghost basin, nine-digit line and four-digit cycles, in the JavaScript engine
```
Each line should begin `ok`, ending with `all phase 2 experiments completed`. The findings are in `INVESTIGATION_2.md`.

## Tests
```sh
node test/engine.test.js      # brute force against the engine, plus key claims
node test/claims.js           # figures quoted in the text
node test/browser/interactions.js /tmp                 # needs Playwright and Chromium
node test/browser/screenshots.js results/screenshots 6174:1:.5 the-well:60:.5 twelve:9:.4
```
Screenshots of large worlds use a random sample of numbers, so they match in structure, not pixel for pixel.

## Restore the Git history from the bundle
```sh
git clone -b claude/dazzling-knuth-pr36he arithmetic-singularity.bundle Arithmetic-Singularity
cd Arithmetic-Singularity
git remote set-url origin https://github.com/v1has/Arithmetic-Singularity.git
git push -u origin claude/dazzling-knuth-pr36he
```

## Third investigation: the observatory
```sh
cd observatory
./run_all.sh            # survey, blind tests, theorem checks, unit tests: about 30 s on 4 cores
node test/browser.js    # drives the page in Chromium; needs Playwright
python3 -m http.server  # then open http://localhost:8000 (the page fetches survey.json, so file:// will not do)
```
Findings and proofs are in `observatory/CLOCKWORK.md`, the comparison with prior work in `observatory/PRIOR_NOTE.md`, and the interestingness experiments in `observatory/INTERESTINGNESS.md` (predictions fixed beforehand in `observatory/interest/PROTOCOL.md` and `PROTOCOL_2.md`); logs are in `observatory/results/`.

## Fourth investigation: missing words
```
PY=<python with concepts/tools/requirements-main.txt> sh concepts/run_all.sh
```
About 6 minutes. Needs numpy and Node only; the concept pools are stored. Rebuilding them needs a FERMAT clone, and the Popper test needs Popper: see `concepts/run_all.sh` and `concepts/TOOLS.md`. `concepts/proof.lean` checks with Lean 4.37.1 alone.

## Fifth investigation: workarounds
```
cd workarounds
PY=<python with concepts/tools/requirements-main.txt> sh run_all.sh <new results directory>
```
About 55 minutes on 4 cores; needs a C++ compiler. Without a directory it keeps the stored blocks and only redoes the reports. `$PY test.py` alone takes a few seconds. `Recovered.lean` checks with Lean 4.37.1 alone. Predictions are in `workarounds/PROTOCOL_5.md`, committed before the evaluation; findings are in `workarounds/FINDINGS.md`.

## Sixth investigation: optimality
```
cd optimality
PY=<python with concepts/tools/requirements-main.txt> sh run_all.sh <new results directory>
```
About 50 minutes on 4 cores; needs a C++ compiler. It ends by comparing the new blocks with the stored ones. Without a directory it only redoes the reports. Predictions are in `optimality/PROTOCOL_6.md`, committed before the evaluation. `verify.py` additionally needs `z3-solver`.

## Shared fate (creative experiment)
Open `worlds/index.html`. Checks: `node worlds/test/law.test.js gl` and `node worlds/test/hands.js` (Playwright with Chromium). The research before it is frozen at commit `d3975d6`.
