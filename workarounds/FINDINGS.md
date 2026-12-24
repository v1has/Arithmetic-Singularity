# Do recurring workarounds reveal missing words?
Fifth investigation, December 2026. Prior art: [`PRIOR_ART.md`](PRIOR_ART.md), written before any code. Predictions: [`PROTOCOL_5.md`](PROTOCOL_5.md), committed (`7d897ae`) before the evaluation. Raw results: `results/`.

> **Correction, 24 December 2026.** The explanation below that "good solvers erase the evidence" (30% trace, 53% no trace, 16% unsolved) is **substantially wrong**. An audit ([`../optimality/audit.py`](../optimality/audit.py), 1,521 statements) found that the solver's formula was often not the shortest, that every unsolved statement has a formula once the definition is written out, and that in 25% of cases an equally short formula *does* contain the missing word. Counting any shortest known formula, **76% keep a trace** (73% to 79%), and only 24% do not. Most of the loss came from this solver's limited search and its arbitrary choice among equals, not from shortness itself. The scorecard, detection and reconstruction results describe what these methods did with this solver, and stand. The original text is kept unchanged below.

## Answer
**No, not reliably.** The pre-registered hypothesis fails.

- **Detection** works moderately on statements made from a known vocabulary (AUC 0.71; the bar was 0.75) and is no better than chance on natural statements.
- **Reconstruction** puts the hidden word first in 36% of cases. Ordinary compression manages the same: 36% by syntax, 40% for Stitch.
- **Validation** succeeds partly. The proposed word gives 51% of the benefit of the true word on unseen statements, again level with ordinary compression (48% to 50%).

Two reasons, both measured:
1. **Good solvers erase the evidence.** In 53% of the statements that a missing word made harder, the shortest workaround contains no part that means the missing word. Another 16% are not solved at all. Only 30% leave a trace.
2. **"Missing" has no absolute meaning.** On natural statements a complete textbook vocabulary also has recurring workarounds, and naming them also helps on unseen statements. The signal says "a shorthand would be useful here", which is nearly always true.

The idea itself is old (FRINGE 1989, Haggis 2014 and others). We claim no new method.

## Set-up in brief
Formulas with three variables over finite worlds, evaluated exactly. A solver finds a shortest formula for each statement. One word is removed from the vocabulary, statements are solved again, and each method proposes one new word from the solutions. Proposals are judged by meaning, never by name.

- **Development:** arithmetic, relations. **Evaluation:** modular multiplication, maps, permutations, dynamics (a map with a marked subset).
- **Main run:** 24 blocks, 174 corpora where the removed word mattered, 96 with nothing removed, 72 where the removed word was never needed.
- **Proposed method (`semmdl`):** compression by exact meaning. **Main rivals:** syntactic compression (`mdl`), Stitch, Stitch after merging equal meanings (`canon_stitch`, standing in for babble), and `search`, which tries about 30 shortlisted words and keeps the one that shortens the training statements most.

Every word was removed in turn, not a random selection, so none could be picked to suit the method.

## Scorecard
| # | Claim | Expected | Result | Evidence (95% intervals) |
|---|---|---|---|---|
| 1 | Detects a missing word | holds | **fails** | AUC 0.71 (0.66 to 0.77), bar 0.75. Recall 0.52 and false alarms 0.08 did pass |
| 2 | Meaning beats syntax | fails | fails | +0.01 against `mdl`, −0.03 against Stitch |
| 3 | Beats library learning on unseen problems | fails | fails | +0.03 (−0.01 to +0.08) against `mdl`, +0.02 (−0.05 to +0.09) against Stitch |
| 4 | Correcting for the vocabulary's habits helps | fails | fails | −0.03 (−0.07 to +0.01) |
| 5 | Words out of the solver's reach are never recovered | holds | holds | 0 of 12, by any method |
| 6 | Trying words beats counting them | holds | holds | +0.18 (+0.12 to +0.25) of the true word's benefit |
| 7 | Meaning helps `search` | fails | fails, narrowly | +0.046 (+0.02 to +0.08), bar 0.05 |
| 8 | Detection survives natural statements | fails | fails | AUC 0.39 (0.29 to 0.50), false alarms 100% |
| 9 | Detection survives noise and skewed usage | holds | **fails**, narrowly | AUC 0.69, bar 0.70. False alarms rise to 0.38 |
| 10 | Recovered words are right on new worlds | holds | holds | 244 of 247 |
| 11 | Words transfer between domains | holds | holds | Beats random words in 3 of 3 targets |
| 12 | `search` stays ahead under other settings | holds | holds | 0.65 against 0.60, and 0.48 against 0.24 |

Ten of twelve predictions were right. The two wrong ones (1 and 9) were both too optimistic about detection. Claims 3 and 7 failing means, by the protocol, that the method **adds nothing demonstrable to existing library learning**.

## Detection
| Method | Uniform: AUC | recall / false alarms, complete vocabulary | Noise: AUC | Natural: AUC inside a block |
|---|---|---|---|---|
| `semmdl` (proposed) | 0.71 | 0.52 / 0.08 | 0.69 | 0.54 |
| `mdl` | 0.71 | 0.60 / 0.23 | 0.70 | 0.59 |
| Stitch | 0.73 | 0.41 / 0.04 | 0.71 | 0.61 |
| `search` | **0.88** | 0.60 / 0.01 | **0.83** | 0.63 |

- At the frozen threshold `semmdl` has precision 0.86 on uniform statements, where 51% of corpora were deficient. `search` has 0.97. Precision would fall where deficiency is rarer.
- **Number of different phrasings per meaning**, a signature I expected to be specific, was weak (0.65).
- **"Failure rate" and "mean cost" are not evidence.** Complete vocabularies solve everything cheaply by construction, so these look good for free (mean cost reaches 0.90). With noise, mean cost falls to 0.59.
- The natural column compares corpora of the same block only. The frozen threshold came from corpora of 60 statements, and natural ones are smaller, so the registered 100% false-alarm rate is partly a mismatch of size. The within-block figure, over all four natural domains, is free of that. It is still near chance for `semmdl` (0.43 to 0.64) and barely better for `search` (0.54 to 0.74).

**Size and cost.** On unseen statements the mean formula cost was 5.02 with the word missing, 4.72 after Stitch's proposal, 4.68 after `semmdl`, 4.58 after `search` and 4.24 with the true word. Choosing a word took under 1 ms for counting methods, 0.08 s for Stitch and 1.7 s for `search`, so `search` had a larger budget than the others.

## Where the traces go
`results/vanish.txt` has examples. Remove "f applied twice" and the statement "f(f(x)) = x" becomes "some y goes to x and back". Only part of the definition is needed, so the whole never appears. Among statements that got harder without that word but were still solved, **97 of 97** had no trace.

| Removed word | Example | What happens |
|---|---|---|
| Workaround short and self-contained | invariant set, symmetric, idempotent | Traces remain; most methods find it |
| Workaround merges with its surroundings | f applied twice, constant | Solved, but no trace |
| Workaround too long for the solver | prime, coprime, inversion | Mostly unsolved; no trace |

**The motivating example does not generalise.** In arithmetic, "even" came back as "y + y = n", never through "coprime". The coprime disguise arose earlier because that vocabulary had no cheaper route to "even".

That solutions can hide a shared abstraction is known: DreamCoder rewrites programs, and babble uses an equational theory, to bring hidden abstractions out. Merging equal *parts* by meaning, as here, does not do that, because the part is not there.

## "Complete" vocabularies are not complete
Natural statements were comparisons of graph invariants, and map behaviours from the last phase. With **nothing removed**, one proposed word still saved more on unseen statements than a random word did: +0.49 symbols (+0.28 to +0.70) for `semmdl`, +0.42 for Stitch. In permutations it helped more than returning a removed textbook word (mean cost 5.83 against 6.86); in the other three domains it helped less.

So these are false alarms only relative to the textbook. Caution: seen and unseen natural statements come from the same 15 invariants that I chose, so part of this saving may be specific to them.

## Exploratory: ignore recurrence, try every short meaning
Designed **after** the scorecard, so this suggests and does not confirm. On 88 fresh corpora, every meaning of cost 2 to 4 (a median of 590) was tried as a new word.

| | Hidden word first | Share of the true word's benefit |
|---|---|---|
| Try everything | 0.42 | **0.72** |
| `semmdl` | 0.42 | 0.56 |
| Stitch | 0.40 | 0.47 |

- Its advantage on unseen problems is +0.15 (+0.05 to +0.25) over `semmdl`, and it remains without "f applied twice" (0.68 against 0.57).
- **It does not name the hidden word more often.** It recovered 9 of 21 cases that had no trace, where every recurrence method got 0, but **all nine are one word**, "f applied twice", in three domains. Without that word it is worse (0.35 against 0.47).
- 18 of its 45 misses came from my cheap first filtering round.
- The cost limit of 4 suits the hidden words, whose workarounds mostly cost 4 or less. It is also much slower: about 19 s a corpus in total, against almost nothing for counting.

A useful word and the textbook word are different targets. This method finds the first more often than the second.

## Attempts to explain the signal away
| Suspect | Finding |
|---|---|
| Ordinary syntactic compression | Does as well in the registered comparison. In the noisy runs meaning did beat `mdl` (first place +0.13, interval +0.06 to +0.22) but not clearly Stitch (+0.04, −0.05 to +0.13). That comparison was not registered |
| Solver's choice among ties | In the first development run meaning led syntax 0.54 to 0.40, only when ties were broken at random |
| Weak baseline | Much of that lead was my error: Stitch had found the word inside larger templates and I had discarded it. Repaired before the evaluation |
| Cost function | It matters. With quantifiers costing 2, `semmdl` recovers 0.60 against 0.46 (`mdl`) and 0.37 (Stitch), from two seeds. Stitch's own costs were not changed to match, so that gap is not clean |
| Small-world coincidence | Not a problem: recoveries hold on larger worlds. But see "injective" below |
| Redundant words | False alarms 0.10 when the removed word was never needed |
| Dataset construction | Decisive: useful detection was seen only on statements built from the vocabulary |

## Proof against finite agreement
Of 67 distinct recovered formulas in the evaluation (45 in development):

- **Proved in structures of any size** by Z3: 40 (28 in development).
- **Checked on finite worlds only:** 21 in modular and ordinary arithmetic (17 in development). Lean proves the main arithmetic forms for all natural numbers (`Recovered.lean`).
- **True only on finite worlds:** 5 recover "injective" as "every point is a value". Those agree on finite sets, but Lean proves they differ in general. The method recovered a different concept that finite evidence cannot tell apart.
- **Not settled:** 1 ("least" as "covers nothing"), which Z3 could not decide.

The 3 failures under claim 10 were my checker's: the formulas were correct but carried a variable that made no difference. The registered figure stands; the corrected one is 247 of 247.

## Transfer
Words recovered over bare relations, read as statements about another domain, lowered unseen cost in all three targets: 8.99 to 6.86 in maps, 11.80 to 9.98 in permutations, 11.10 to 10.39 in dynamics. They beat random words of similar size in 14 of 18 runs. The dynamics gain over random words (+0.34) is small, with 4 of 6 runs in favour. The targets are all special relations, so this is near transfer.

## Status of each result
- **Known already:** repetition as a sign of a poor vocabulary; naming the repeated part; doing so up to meaning; hiding a word and recovering it; solutions hiding shared abstractions.
- **Measured here, and not found measured elsewhere in a limited search:** false-alarm rates against complete vocabularies; the split 30% trace, 53% vanished, 16% unsolved; the collapse on natural statements. These are measurements, not methods.
- **Negative:** recurrence by meaning, and recurrence beyond habit, add nothing demonstrable to compression.
- **Not established:** that trying every meaning is a good general method.

## Limitations
- Four evaluation domains, all small finite worlds. Intervals resample blocks, not domains, so they do not cover new kinds of domain.
- I wrote the domains, words and definitions. Some words (applied twice, injective) recur across domains, so the evaluation is not fully independent of development. Parity, primality, coprimality and symmetry were hidden only in development.
- Natural statements were kept only if the full vocabulary could express them, which favours detection. It failed anyway.
- Three-variable formulas and shortest solutions are one setting. A solver that is not optimal, such as a person or a language model, may leave **more** traces. That was not tested.
- FERMAT, Popper and babble were not run. Popper's rules cannot state "for all" directly. babble needs a hand-written theory per domain; `canon_stitch` is a substitute, not babble itself, and did worse than plain Stitch at reconstruction in the main run (0.24 against 0.40).
- **Incident:** the evaluation was once started by mistake before the protocol was committed. It was stopped within two minutes and its output deleted unread. Unfinished result files were also committed unread during the real run.

## What I would do next
**Test whether non-optimal solvers leave the traces that optimal ones erase.** The closest earlier claims, FRINGE and Haggis, concern greedy or human authors (decision trees, programmers); this study used a shortest-formula solver. Give the same statements to a greedy solver, or use proofs written by people, and measure the share with a trace. If it stays near 30%, drop recurrence as a detector. If it rises well above that, recurrence says something about authors, and is worth using on human mathematics.

The second choice is to register the "try everything" result properly: fresh domains, no early filter, words chosen by someone else, judged only by benefit on unseen problems.

I would stop trying to detect "incompleteness" in the abstract. The question that can be answered is "which one word would help most on this body of problems?"

## Reproduce
`PY=<python> sh run_all.sh <new directory>`: about 40 minutes on 4 cores for the development and registered runs, plus about 15 for the exploratory one. `test.py` takes a few seconds.
