# Missing words: what existing tools leave open, and one test of a remedy
Fourth investigation, December 2026. Tools: [TOOLS.md](TOOLS.md). Predictions fixed in advance: [PROTOCOL_3.md](PROTOCOL_3.md), [PROTOCOL_4.md](PROTOCOL_4.md). Reproduce: `run_all.sh`.

## Short answer
1. **Forming the missing word is solved.** HR's thirty-year-old rules, in FERMAT, build "coprime" from *divides* in two steps, among about 1,100 other concepts.
2. **Choosing the word is the open part.** With 14 examples, thousands of formulas fit by accident.
3. **Borrowing words that worked in other fields helped a lot at first:** the chosen formula was a real law 70% of the time, against 39% for the simplest formula.
4. **Most of that advantage did not survive our attacks.** It came mainly from one word, *coprime*. On random laws much of its use was as a stand-in for a simpler word we had left out, *even*. With that word supplied, the gain on random laws fell to 8 points at 14 examples, no better than the luckiest of ten shuffles.
5. **The stand-in is itself a clue.** When a tool keeps using an elaborate concept in an odd way, a simple word may be missing. That looks like the better research question.

## The question
Simplicity is the usual way to choose among formulas that fit. Pólya's alternative is analogy: trust an idea that has already worked elsewhere. Is that measurably better in exact mathematics, where "right" can be checked?

**Set-up.** FERMAT's rules form 1,145 predicates from *divides, equal, ≤, one*. We recomputed their values exactly on 0..40. There are 37 families of maps in 8 fields (modular arithmetic, bit patterns, heaps, billiards and tori, card deals, subsets, digits, random maps), with 13 behaviours each. A method sees sizes n ≤ 6 (14 examples) and picks a formula. "Law" means *held on every larger case measured*, not proved.

**Methods.** *Simplicity*: shortest construction. *Transfer*: the same, plus credit for concepts used in the laws of the **other** fields. This is a small version of the learned prior in DreamCoder. The method is not ours.

## Experiment 1: families we chose
Chance that the chosen formula is a law (61 problems that have one):

| Sizes seen | Random | Simplicity | Transfer | Transfer, evidence shuffled |
|---|---|---|---|---|
| n ≤ 5 | 0.02 | 0.37 | 0.48 | 0.34 |
| **n ≤ 6** | 0.03 | **0.39** | **0.70** | 0.35 |
| n ≤ 8 | 0.19 | 0.63 | 0.85 | 0.62 |
| n ≤ 10 | 0.38 | 0.80 | 0.94 | 0.78 |

(41 problems at n ≤ 5.) Transfer with 14 examples did better than simplicity with 27. Resampling whole fields, the gain at n ≤ 6 is 0.16 to 0.45 (95%).

## Experiment 2: laws nobody chose
1,500 random expressions gave 401 distinct laws. Evidence stayed frozen from Experiment 1, without the modular field.

| Sizes seen | Simplicity | Transfer | Transfer without *coprime* | Best of 10 shuffles |
|---|---|---|---|---|
| n ≤ 6 (103 problems) | 0.24 | 0.45 | 0.36 | 0.30 |
| n ≤ 8 (107) | 0.45 | 0.69 | 0.55 | 0.48 |
| n ≤ 10 (109) | 0.68 | 0.88 | 0.72 | 0.69 |

## The attacks (chosen after seeing the results)
**One word carries it.** In Experiment 1, without the evidence for *coprime* transfer falls from 0.70 to 0.45. With only that evidence it scores 0.64.

**A stand-in for a missing word.** In correct formulas for the random laws at n ≤ 8, 15 of 20 uses of *coprime* had both arguments made from one letter, such as "n−1 and n+1 are coprime". That says exactly "n is even" (proved in `proof.lean`). Our base had *one* but not *two*, so evenness could only be said the long way.

**Supplying *two*:**

| | Simplicity | Transfer | Without *coprime* | Best shuffle |
|---|---|---|---|---|
| Chosen families, n ≤ 6 | 0.43 | 0.71 | 0.54 | 0.45 |
| Random laws, n ≤ 6 | 0.29 | 0.37 | 0.38 | 0.37 |
| Random laws, n ≤ 8 | 0.54 | 0.67 | **0.72** | 0.61 |
| Random laws, n ≤ 10 | 0.82 | 0.87 | 0.88 | 0.87 |

On random laws, evidence for *coprime* now hurts slightly. **Fame misleads:** transfer picks "n is even and k is coprime to n−1" where evenness and something else was right.

**An HR measure instead.** HR's applicability in place of transferred evidence scored 0.26, or 0.33 when it favoured balanced concepts. Both are below simplicity (0.39).

## Experiment 3: does it help an existing tool?
Popper saw the same 61 problems at n ≤ 6 with its basic words, plus five extra words or none.

| Extra words | Real laws found |
|---|---|
| none | 19 |
| five simplest | 33 |
| five transferred | 39 |

Transferred words beat none clearly (24 problems won, 4 lost). Against the five simplest the split is 11 to 5, which chance could produce. This was not repeated with *two* supplied.

## Scorecard
| Prediction | Result |
|---|---|
| 3.1 transfer beats simplicity by 0.10 | yes, 0.31 |
| 3.2 beats 19 of 20 shuffles | yes, 20 |
| 3.3 smaller gain with more data | yes at n ≤ 10, but also smaller at n ≤ 5 |
| 3.4 near fields teach at least as much as far ones | **no**, 0.64 to 0.70 |
| 3.5 better at telling problems with a law from those without | yes, 0.84 to 0.77 |
| 3.6 *coprime* among the top five words | yes, first by a wide margin |
| 3.7 Popper gains | yes in count, weak against the simplest words |
| 4.1 beats simplicity on random laws by 0.05 | yes, 0.21 |
| 4.2 also on unseen truth tables, by less | yes, 0.18 to 0.33 |
| 4.3 no gain without *coprime* | **no**, 0.12 remained |
| 4.4 beats all shuffles | yes |
| 4.5 the modular field's evidence does no harm | **no**, narrowly (0.44 to 0.45) |

These score the vocabulary fixed in advance. The attack with *two* came later and changes what they mean.

## What kind of result is each
- **Known:** concept formation by rules (Colton's HR), learned libraries as priors (DreamCoder, Stitch), and detecting an inadequate vocabulary ([Stahl 1993](https://mlanthology.org/ecmlpkdd/1993/stahl1993ecml-predicate)). [Axiomatic Bridge Worlds](https://arxiv.org/abs/2612.18807) (December 2026) hides a definition in artificial worlds and scores its recovery.
- **Derived here:** the measurements above, and the parity stand-in.
- **Possibly new, unconfirmed:** a test with checkable truth of whether use in other fields predicts which small-data formulas survive, and the finding that the benefit can be a symptom of a missing simple word. We found no earlier test in a limited search.
- **Failed:** transfer as a general remedy, and HR's applicability as a ranker.
- **Open:** below.

## Mistakes caught
- Our evaluator first read two FERMAT argument orders wrongly. Checking against FERMAT's own values exposed both. The second was fixed after the protocol was committed; the first scores were deleted unread. The final pool has 1,145 predicates, where the protocol says 1,140, and 61 problems have a law, not 62.
- The first Popper parser would have reported every run as a failure. It was fixed and restarted.

## Limits
One kind of problem (yes or no behaviour of two-parameter maps), formulas of at most two parts, and fields, behaviours and terms picked by us. Problems within a family are related. Evidence from other fields used their full data. "Two" was the only vocabulary change tried.

## Next
**Use stand-ins to detect missing words.** Hide a simple concept, look for elaborate concepts used repeatedly in one odd way, let Stitch name the repeated part, and test whether the hidden word comes back and helps on new laws. Hiding several different words, chosen at random, would show whether this is general or only a story about *even*. The rival methods are Popper's predicate invention and plain Stitch.

A second, smaller question is transfer that remembers *how* a word was used, not only that it was used.
