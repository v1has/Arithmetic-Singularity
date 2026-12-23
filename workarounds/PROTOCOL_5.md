# Protocol 5: do recurring workarounds reveal missing words?
Committed after tuning on the two development domains and **before any run on the evaluation domains**. Not edited afterwards.

## Set-up
- **Language:** formulas with three variables over finite worlds. Cost = number of symbols; a word with its arguments costs 1.
- **Domains.** Development: arithmetic (0 to 14), relations on 3 points. Evaluation: modular multiplication (m = 4 to 9), maps on 4 points, permutations with order (4 and 5 points), maps with a marked subset (dynamics). Words and definitions are in `domains.py`, all fixed now. Hidden words include even, prime, coprime, two (development), unit, square, divisibility, injective, involution, idempotent, constant, derangement, inversion, invariant sets.
- **Solver:** lists meanings from cheapest up, to a budget of 60,000 distinct meanings, then tries every AND / OR of two of them. Ties among cheapest formulas are broken at random, or by a fixed rule ("canonical").
- **Statements.** *Uniform*: from everything the full vocabulary can say, cost level 3 to 5 uniform, then number of free variables uniform (0 or 1 where there are many worlds, else 1 or 2), then meaning uniform. *Stress*: each word gets a random popularity (0.05 to 1), and up to 12 of 60 training statements are noise. *Natural*: not made from any vocabulary. For arithmetic, behaviours of the 438 maps of the last phase; for relations, maps and permutations, comparisons of graph invariants. Only natural statements the full vocabulary can express are kept, **which favours detection**.
- **Corpora:** 60 training and 100 unseen statements. *Hidden*: one word removed, statements unchanged (every word in turn). *Complete*: nothing removed (4 per block). *Unused*: a word removed, and the statements come from people who never had it (3 per block, random).
- **Leakage:** removed words have no name or definition in the vocabulary, and no other word may have the same meaning up to argument order and complement. Checked by a test.
- **Materially deficient:** at least 3 of the 60 training statements got harder. Primary analyses use these. All words are run, whatever the outcome.

## Methods
Random; simplest new meaning; frequency of syntactic subformulas; syntactic compression (`mdl`); Stitch (run at each arity 0 to 3; templates with formula-shaped holes are credited with the largest word inside them; ranked by its own utility); Stitch after rewriting every subformula to one form per meaning (`canon_stitch`, standing in for babble); frequency by meaning; number of different syntaxes per meaning; **compression by meaning (`semmdl`), the proposed mechanism**; the same after subtracting recurrence expected from the vocabulary's own random statements (`excess`, `excess_mdl`); search (try up to about 30 shortlisted words, keep the one that shortens training statements most), also with its shortlist drawn from syntax only or from meaning only; oracle. All propose one word and are then solved with the same budget. Search costs more, and its time is reported.

**Known artefact.** With uniform statements a complete vocabulary solves everything cheaply by construction, so "failure rate" and "mean cost" detect deficiency trivially. They are reported but not counted as evidence.

## Measures
AUC of each method's top score, deficient against complete and unused; recall and false alarms at thresholds frozen from development (`results/thresholds.json`, 90th percentile of controls); top-1 and top-5 recovery judged by meaning; share of the oracle's cost saving on unseen statements; chance that the cheapest formula fitting a small sample is right everywhere; time. Intervals resample whole blocks (domain and seed). Recovered formulas are checked on fresh larger worlds and, outside arithmetic and modular, by Z3 in all structures.

## Claims under test, and what I expect after development
Evaluation domains; uniform statements and random ties unless stated.

| # | Claim, with the bar it must clear | Expected |
|---|---|---|
| 1 | **Detection.** `semmdl` AUC at least 0.75; at the frozen threshold, recall at least 0.5 and false alarms on complete vocabularies at most 0.20 | holds |
| 2 | **Meaning beats syntax.** `semmdl` top-1 exceeds both `mdl` and `stitch` by at least 0.05 | **fails** (level in development) |
| 3 | **Beyond library learning.** `semmdl` gives a larger share of the oracle's gain than each of `mdl`, `stitch`, `canon_stitch`, every interval above 0 | **fails** |
| 4 | **Recurrence beyond the vocabulary's habits.** `excess_mdl` beats `semmdl` in top-1 by at least 0.05 | **fails** |
| 5 | **Out of reach means invisible.** Words whose workaround the solver cannot reach are recovered at most 2% of the time by every method | holds |
| 6 | **Trying words beats counting them.** `search` beats `semmdl` and `stitch` in gain, intervals above 0 | holds |
| 7 | **Meaning helps search.** `search_sem` (shortlist by meaning) beats `search_syn` (shortlist by syntax) in top-1 by at least 0.05 | **fails** |
| 8 | **Detection survives nature.** On natural statements about maps and permutations, `semmdl` AUC at least 0.70 and false alarms on complete vocabularies at most 0.20 | **fails** |
| 9 | **Detection survives stress.** `semmdl` AUC at least 0.70 | holds, narrowly |
| 10 | **Recovered words are right.** At least 95% of top-1 recoveries keep their meaning on fresh worlds | holds |
| 11 | **Transfer.** Words recovered over bare relations, read as statements about maps, dynamics and permutations, beat random relation meanings of equal size in at least 2 of 3 targets | holds |
| 12 | **Robustness.** The order `search` above `semmdl` in top-1 holds when quantifiers cost 2 and when the budget is 20,000 | holds |

## What would count as failure
- The hypothesis as stated ("reliably indicate") **fails** if 1 or 8 fails.
- The claim to add anything to library learning **fails** if 3 and 7 fail.

## Runs
Uniform, random ties: 4 domains, seeds 0 to 5. Canonical ties and stress: seeds 0 to 2. Natural: arithmetic, relations, maps, permutations, seeds 0 to 3. Quantifier cost 2 and budget 20,000: seeds 0 and 1. Transfer: 3 targets, seeds 0 to 5.

## What development changed (`results/dev.txt`)
- The mechanism I expected to win (`excess`, recurrence beyond habit) did no better than plain compression by meaning, so the latter became the proposal.
- In a first development run meaning beat syntax clearly (top-1 0.54 against 0.40 for `mdl` and 0.38 for Stitch). That was partly a weak baseline: Stitch had often found the word inside a larger template and I had discarded it. With that repaired, and statements allowed one free variable, the lead is gone (0.38, 0.35, 0.39).
- **Incident.** The evaluation was once started by mistake before this file was committed. It was stopped within two minutes and its output deleted unread; only file names, a crash message and the number of available statements per domain were seen. The last of these led to the change in how statements are drawn.
- `search_syn` and `search_sem` were added after the final development run and have no development results.
- Popper is not used: these statements need "for all", which its rules cannot state directly, as the last phase showed.
