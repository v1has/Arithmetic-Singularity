# Does optimising solutions hide the concepts behind them?
Sixth and last experiment of the concept-discovery line, 24 December 2026. Prior art: [`PRIOR_ART.md`](PRIOR_ART.md), written before any code. Predictions: [`PROTOCOL_6.md`](PROTOCOL_6.md), committed (`5f9b12d`) before any evaluation run. The assessment of the whole line is in [`../ASSESSMENT.md`](../ASSESSMENT.md).

## Answer
**Partly, but relaxing the optimisation does not bring the concepts back.**

1. **There is a real cost, in about a third of cases.** For 34% (28% to 39%) of the statements that a hidden concept made harder, no shortest formula we know contains that concept. Keeping it visible costs 1 or 2 extra symbols in 19% and more in 15%.
2. **Most of the loss is not due to shortness.** One shortest formula shows the concept in 25% of cases, although a formula at least as short shows it in 66%. The solver picked one of many equals, or missed the shortest.
3. **Longer solutions do not help.** Single longer formulas recovered the concept *less* often. Five longer ones contained it no more often than five shortest ones.
4. **Several equally short solutions help a little.** They beat one solution per statement, but not the same number of solutions spread over more statements.

The registered hypotheses, "optimising itself suppresses useful structure" and "keeping alternatives is worth it downstream", are both **not supported**.

**These are figures from a second run.** The first contained a programming error of ours that spoiled three of the 18 conditions and the price check. The error was found after scoring, fixed, and the whole evaluation rerun with the protocol and scorer unchanged, so the rerun was not blind. Both headline verdicts are the same in the two runs; one claim (9) changed from narrowly failing to holding. Details: [`ERRATUM.md`](ERRATUM.md). Faulty results: `results/faulty/`.

## Set-up in brief
A word is hidden from the solver's vocabulary. The same 60 statements are then solved in 18 different ways. From each set of solutions a method proposes one new word, judged by meaning and by the symbols it saves on 80 unseen statements.

- **Development:** the six domains of the previous phase. **Evaluation:** graphs, partial orders, groupoids and strings, never used before.
- **Words:** chosen by us (*textbook*) or drawn at random (*random*), half each.
- **Size:** 40 blocks, 300 corpora where the hidden word mattered, 3,522 statements made harder.

## Main results
| Solutions per statement | Contains the concept | Same, where not needed | Concept proposed first | Share of the true word's benefit |
|---|---|---|---|---|
| One shortest | 0.24 | 0.00 | 0.31 | 0.50 |
| **Five equally short** | **0.41** | 0.00 | 0.37 | **0.58** |
| 25 equally short | 0.44 | 0.00 | 0.39 | 0.57 |
| One, up to 2 longer | 0.24 | 0.00 | 0.22 | 0.43 |
| One, up to 4 longer | 0.23 | 0.01 | 0.17 | 0.42 |
| Five, up to 4 longer | 0.42 | 0.02 | 0.28 | 0.46 |
| 25, up to 2 longer | 0.48 | 0.02 | 0.37 | 0.58 |
| One, padded with empty length | 0.24 | 0.00 | 0.26 | 0.47 |
| One greedy | 0.24 | 0.02 | 0.19 | 0.18 |
| Five greedy | 0.27 | 0.07 | 0.16 | 0.16 |
| **One shortest, five times the statements** | 0.24 | 0.00 | **0.44** | **0.63** |
| One shortest, five times the search | 0.22 | 0.00 | 0.21 | 0.52 |
| *Uses the word: best choice among equally short* | 0.45 | 0.00 | 0.63 | 0.68 |
| *Uses the word: definition written out* | 0.91 | 0.02 | 0.94 | 0.99 |
| *Uses the word: definition written out, then shortened* | 0.77 | 0.00 | 0.83 | 0.94 |

Proposals by compression up to meaning. Stitch gives the same picture, usually a little lower (`results/eval.txt`). Trying every short meaning as a word, without looking at solutions, gives 0.24 and 0.58.

## Scorecard
| # | Claim | Expected | Result | Evidence (95% intervals) |
|---|---|---|---|---|
| 1a | Longer single solutions recover the word more often | fails | fails, **no meaningful gain** | −0.09 (−0.14 to −0.05), −0.14 (−0.19 to −0.10) |
| 1b | They bring more benefit | fails | fails, **no meaningful gain** | −0.07 (−0.13 to 0.00), −0.09 (−0.14 to −0.03) |
| 2 | Length adds traces, five against five | fails | fails, **no meaningful gain** | +0.01 (0.00 to +0.02) |
| 3a | Several equally short ones keep more traces | holds | holds | +0.17 (+0.14 to +0.20) |
| 3b | They recover the word more often | holds | holds | +0.06 (+0.02 to +0.09) |
| 3c | They bring more benefit | fails | **holds** | +0.08 (+0.03 to +0.14) |
| 4 | Several solutions beat five times the statements | fails | fails, **no meaningful gain** | −0.07 (−0.13 to −0.02), −0.06 (−0.11 to 0.00) |
| 5a | Shortening written-out definitions keeps most traces | holds | holds, **but see below** | 0.91 to 0.77, a loss of 0.14 (0.12 to 0.16) |
| 5b | The choice among short solutions matters | holds | holds | first place +0.32 (+0.25 to +0.38), benefit +0.18 (+0.12 to +0.26) |
| 6 | Five times the search adds traces | fails | fails | −0.02 (−0.04 to 0.00), +0.03 (+0.01 to +0.04) |
| 7 | Greedy solutions bring more benefit | fails | fails | −0.42 (−0.53 to −0.31) |
| 8 | Several solutions beat trying every short meaning | fails | fails | they are level: difference 0.01 (−0.06 to +0.11) |
| 9 | 3a and 5b hold for textbook and random words | holds | holds | several +0.19 and +0.14; choice +0.18 and +0.23 |

Twelve of thirteen predictions were right. I was wrong to doubt 3c.

## A caution on claim 5a
Claim 5a passed its bar, but **its label is misleading**. "Full shortening" replaces a part only when the solver has stored its meaning, so it can stop before the shortest formula. The 77% is not a statement about shortest formulas. (In the faulty run the step barely worked, which gave 90%.)

A per-statement check, designed **after** scoring (`price.py`, 16 fresh blocks, 1,443 statements), compares the shortest formula known from any source with the shortest known one that shows the concept:

| Extra symbols allowed | Concept can be kept visible |
|---|---|
| 0 | 66% (61 to 72) |
| 1 | 77% (72 to 83) |
| 2 | 85% (81 to 89) |
| 4 | 95% (91 to 98) |

This is the measurable trade-off between optimality and recoverability. Two cautions:
- **Neither end is certified.** Shorter formulas, with or without the concept, may exist. Where blind search also reached the shortest known size, the first row is 62% (55 to 68).
- **It says what is possible, not what a solver would find.** The formulas with the concept often come from expanding it. Where the concept costs nothing, blind search does show it in one of its samples in 96% of cases, but in only half of the formulas it finds.

## Why relaxing the optimum does not help
**A short argument.** Suppose a word saves symbols on a statement: the best formula with it has size *a*, uses it *m* times, and the best without it has size *o* > *a*. Writing out a definition of size *c* gives a formula of size at most *a + m(c − 1)*. So a formula showing the concept always exists at most *m(c − 1) − 1* symbols above the shortest. (If the word is used with a repeated argument, as in "R(x, x)", what appears is that special case.)

So the evidence is never destroyed, only moved a bounded distance away. The difficulty is that formulas without the concept are also there, in greater number. Sampling 25 formulas up to 2 symbols longer raises traces from 0.44 to 0.48, but brings about 20 different meanings per statement instead of 8, and no more benefit (0.58 against 0.57).

This matches Kashtan and others (2009) on evolved circuits: non-modular solutions are "far more numerous", so relaxing the pressure does not make structure return.

**Derivation histories.** The solver's table of intermediate results contains every short meaning, including the hidden one. It therefore holds the concept and no evidence for it. Testing each entry is exactly the "try every short meaning" baseline, which is level with keeping five solutions and took 27 s a corpus against 0.2 s.

## Where the first explanation was wrong
The previous phase said good solvers *erase* the evidence in 53% of cases. [An audit](results/audit.txt) before this experiment showed that was substantially wrong, and [a note](../workarounds/FINDINGS.md) there says so. The new domains agree: a genuine cost exists in about a third of cases.

One more earlier lead did not repeat. Trying every short meaning brought 0.72 of the benefit against 0.56 for compression last time. Here it is 0.58 against 0.58 when compression sees five solutions, though still ahead of one solution (0.50).

## Checks
- **Generators:** 2,825 formulas from all solution methods have exactly the right meaning and size (`test.py`).
- **Controls:** padding adds no traces, as designed, and costs Stitch 0.15 in first places. So length alone can hurt a syntactic method.
- **False signs:** the concept almost never appears where it is not needed (0.00 to 0.02; five greedy 0.07).
- **Meaning beyond small worlds:** 404 distinct trace formulas from fresh statements (`verify.py`). Z3 proves 301 equal to the hidden word in every structure of the kind. Another 84 hold on larger finite structures only: Z3 could not decide them, or found an exception such as an infinite or one-point structure. **19 were coincidences of the small worlds**, all in groupoids and from two words (such as "absorbing and commutative" for "absorbing on both sides"). Trace figures for groupoids are therefore slightly too high.
- **Repeatability:** after the fix, eight blocks were run again (two development, four evaluation domains; 64 corpora). All were identical apart from timings. The price check was not repeated in full.

## Status of each result
- **Known before:** shortest solutions can hide shared structure; non-modular solutions outnumber modular ones; keep several programs and count the best (DreamCoder, Stitch); choose solutions jointly (Librarian).
- **Proved here, elementary:** the bound above.
- **Measured here, not found measured elsewhere in a limited search:** separate effects of *longer* and *several* on recovering a known concept, with padding and equal-count controls; the price of keeping a concept visible.
- **Negative:** relaxed, greedy and larger-budget solvers as a remedy.

## Limits
- One formula language with three variables, tiny finite worlds, one cost function (symbols), one solver family.
- Definitions are short (textbook ones at most 13 symbols, random ones 3 to 6). Deep concepts were not tested.
- "Greedy" is one decision-tree method. It solved fewer statements, and its poor showing may not carry over to others.
- Statements are generated from the full vocabulary, which favours recovery. The previous phase found that signals weaken on natural statements; that was not retested.
- No human or language-model solutions. The `author` rows bound what a concept-aware writer could leave, and are not evidence about real people.
- Intervals resample blocks, not kinds of domain. Four domains do not show generality.

## Reproduce
`PY=<python> sh run_all.sh <new directory>`: about 35 minutes for the evaluation on 4 cores, 15 for the price check. `test.py` takes about half a minute.
