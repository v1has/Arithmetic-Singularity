#!/bin/sh
# Reproduces every number in CLOCKWORK.md, PRIOR_NOTE.md and INTERESTINGNESS.md. About a minute on 4 cores. Needs Node 18+; browser test needs Playwright.
set -e; cd "$(dirname "$0")"; L=results; T=$(mktemp -d); mkdir -p $L
seq 0 15 | xargs -P 4 -I{} node survey.js {} 16 "$T"
node atlas_data.js "$T" > $L/survey.log; node research/rows.js "$T" > $L/rows.log
node validate.js > $L/validate.log & a=$!; node research/clocks_check.js > $L/clocks_check.log & b=$!; node research/lsolitaire_check.js > $L/lsolitaire_check.log & c=$!; node research/window_lemma.js 19 > $L/window_lemma.log & d=$!
wait $a; wait $b; wait $c; wait $d
node research/counterexample.js > $L/counterexample.log & a=$!; node research/settle.js > $L/settle.log & b=$!; node test/clock.test.js > $L/test.log & c=$!
for e in 0,.05,.1,.2 .4 .7,1; do node research/break_clocks.js 12 $e > "$T/b$e" & p="$p $!"; done
wait $a; wait $b; wait $c; for q in $p; do wait $q; done
cat "$T"/b0,.05,.1,.2 "$T"/b.4 "$T"/b.7,1 > $L/break_clocks.log; p=
(node research/prior_note_check.js 1 12; node research/prior_note_check.js 13 13; node research/prior_note_check.js 14 14; node research/prior_note_bound.js) > $L/prior_note.log & p="$p $!"
(node interest/e1_flood.js "$T"; node interest/e2_clue.js "$T") > $L/interest_e1_e2.log & p="$p $!"
(node interest/e3_explain.js; node interest/e6_lead.js) > $L/interest_e3_e6.log & p="$p $!"
(node interest/e4_transfer.js; node interest/e5_attack.js) > $L/interest_e4_e5.log & p="$p $!"
for q in $p; do wait $q; done; rm -r "$T"; tail -n 30 $L/*.log
