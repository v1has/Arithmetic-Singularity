# Can an instrument tell meaningful relations from trivia?
Fourth investigation, 23 December 2026. Predictions were committed before the runs: [`interest/PROTOCOL.md`](interest/PROTOCOL.md) (commit `f7f17c5`) and [`interest/PROTOCOL_2.md`](interest/PROTOCOL_2.md) (commit `5317c5f`). Logs: `results/interest_*.log`.

## Short answer
**Partly, and only inside a vocabulary someone has already chosen.** Trivial relations can be removed almost mechanically. Coincidences mostly can. Ranking what is left by explanatory value worked on one family with textbook answers and poorly on the family we cared about. The miss that started this was mainly **a missing word, not a bad ranking**: the law finder had no way to write down the pattern, so no score could have surfaced it.

## 1. What others have done
We read the first four in part (abstract, method, conclusions) and the rest only as abstracts or search extracts.

| Work | Idea | What it means here |
|---|---|---|
| [Colton, Bundy, Walsh (2000)](https://cgi.cse.unsw.edu.au/~tw/IJHCS00.pdf) | Five discovery programs judged results by plausibility, novelty, surprisingness, applicability, comprehensibility and utility | Our scores are versions of these |
| [What makes a theorem interesting? (2026)](https://arxiv.org/pdf/2611.02905) | Predicts which Mathlib theorems people single out. A mix of features reaches AUROC 0.78 to 0.83 and beats every single feature | No single proxy is enough. Needs a labelled library, which we do not have |
| [Learning to Discover Interesting Mathematics (2026)](https://arxiv.org/abs/2609.28603) | Interest = proof length ÷ statement length; correlates 0.76 with later usefulness | Needs formal proofs. The authors say it does not capture unification |
| [Flood and Harvest (2026)](https://arxiv.org/pdf/2606.14688) | In a formal model, a perfect proof checker cannot supply taste, and wide coverage forces endless trivia | A theorem about a model, not about our instrument, but it warns against hoping for a perfect filter |
| [FERMAT / EvoAbstract (2025)](https://arxiv.org/abs/2511.14778) | Evolves interestingness programs, beating HR's fixed measures | Learned measures are tied to their domain |
| Graffiti's Dalmatian heuristic, as described for [TxGraffiti](https://arxiv.org/abs/2409.19379) | Keep a conjecture only if it says something the accepted ones do not | Direct ancestor of GAIN below |
| Minimum improvement in rule mining ([Bayardo and others 2000](https://doi.org/10.1023/A:1009895914772)), [confidence boost](https://arxiv.org/pdf/1103.4778) | Credit a rule only for its advantage over simpler rules | Closest relative of GAIN |
| [Subjective interestingness](https://arxiv.org/pdf/1008.3314) | Information gained, given prior beliefs, ÷ description length | Basis of our ICDL |
| [Implication bases](https://www.wikipedia.org/wiki/Implication_(information_science)) in formal concept analysis | A smallest set of implications that yields all others | The standard cure for redundancy, better than ours |
| [Compression progress](https://arxiv.org/abs/0812.4360) | Interest is improvement in compressing what one has seen | Relative to an observer, as we also find |

**So the problem is well explored.** We claim no new method. What we add is one worked case, with predictions fixed first and the failures reported.

## 2. Four words, made testable
- **Trivial:** true of every finite map, or implied by other listed relations.
- **Coincidental:** true at the sizes examined, false later.
- **Surprising:** rare among comparable laws. This depends on which laws are compared.
- **Explanatory:** a short property of the *law* that forces several otherwise rare *behaviours* at once.

## 3. Predictions and outcomes
| Prediction | Outcome |
|---|---|
| E1: at least 99% of raw relations are trivial, redundant or coincidental | **Held, narrowly:** 99.07% |
| E2: the law finder is no better than chance at spotting clock laws | **Held:** AUC 0.53 |
| E2: some generic measure exceeds 0.8 against arbitrary rules | **Failed:** best is 0.78 |
| E2: all generic measures stay below 0.8 against near-misses | **Held:** best is 0.60 |
| E3: UNIFY ranks the true explanation in its top 5 | **Failed in the fair version:** 8th of 42. It is 4th only if we include a behaviour we already knew mattered |
| E3: SUPPORT misses the top 5 | **Held:** 38th |
| E3: SURPRISE misses the top 5 | **Failed with the known behaviour:** 4th. Without it, tied for 4th to 9th |
| E4: GAIN puts four textbook theorems in its top 10 | **Held:** 6th, joint 3rd, joint 3rd and 1st of 287 |
| E4: UNIFY does the same | **Failed:** two of four |
| E4: SUPPORT and SURPRISE each miss at least two | **Held:** they miss two and four |

## 4. What each experiment showed
**E1, the flood.** Across 375 distinct systems (the 380 less five random controls), 262 simple expressions gave 107,056 equalities. 1.05% hold for every map, 0.41% fail at later sizes, 97.61% are redundant, and 0.93% (991) are independent. In 135 systems nothing is left. The bulk of the flood is repetition, which algebra removes without any notion of taste.

**E2, the missed clue.** Smoothness, repetitiveness, distance from a random map and "smooth but unexplained" all failed to single out the clock laws. Two detectors work (AUC 0.93 and 0.91 against arbitrary rules), a palindrome test and the row finder, but **we built both knowing the answer**. That is the whole difficulty in one line: the detector is easy to write once you have had the idea.

**E3, finding the explanation.** Over all 40,320 heap rules on up to 8 counters, the program compared 42 distinct conditions on the rule. The true one, "g and the loss both never decrease", was 4th or 8th. UNIFY put the simpler "g never decreases" first. That is not a silly answer: it already gives most of the listed behaviours. The program was asked for generic facts and found the best explanation *of those*. It had no way to say that periods attached to levels matter more.

**E4, does it transfer?** For x → ax + c mod m we chose four textbook facts, among them Hull and Dobell's condition for a single full cycle. GAIN credits a hypothesis only for what no weaker hypothesis gives. It found all four near the top. Its number one, "every prime of m divides a", is exactly the condition for everything to fall into one point.

**E5, attacks on E4, chosen after seeing it.**
- "Exactness ÷ length", a much simpler score, already gets three of four. GAIN's advantage is one theorem.
- Adding eight meaningless conditions, in six random draws, changed none of GAIN's four ranks and put no junk in its top ten.
- Removing the condition "primes of m divide a − 1" makes Hull and Dobell's theorem unsayable, and then no score finds it.
- On E3, GAIN gives 4th and 7th. It was invented because of E3, so this is not evidence, and it is no real improvement either.

**E6, a lead that dissolved.** One rule that outranked the target is not nested, yet seemed to give clocks.
- "Arrivals differ by at most 1" held for every rule up to 8 counters and for the held-out rules up to 14. **At 15 it fails.** Held-out testing at slightly larger sizes is weak protection.
- "Each threshold has its own period" never failed, in 150 rules and 3,349 moving cycles. But no cycle was longer than 6 ticks, so for high thresholds the test passes almost automatically. True, and close to empty.

## 5. Where the limit lies
| Task | Can it be automated? |
|---|---|
| Remove trivia | Yes, given a list of universal facts and a redundancy check |
| Remove coincidences | Mostly. Needs sizes far beyond those used to find them, and in the end a proof |
| Measure surprise | Only against a chosen comparison class. Rarity alone was the worst score in E4 |
| Rank explanations | Partly, for conditions already in the vocabulary and behaviours already on the list |
| Invent the right word | **Not by anything we built.** In both families, whoever chose the vocabulary did the decisive work |

**Limits of this study.** Two small families. We chose the vocabulary, the behaviours and the four E4 targets. "Top 10" is an arbitrary line. Four targets are too few for a statistical claim. Every score measures generality and economy, not what mathematicians value.

## 6. A direction worth testing
Not started. Treat the vocabulary as the thing to be searched for:
1. Let the program build new conditions and new *behaviours* from simple parts, and keep one only if adding it raises the GAIN of the best explanation on **held-out laws**.
2. Judge it by rediscovery with a word removed. Delete "primes of m divide a − 1" and see if it is rebuilt from divisibility alone. Then delete "period of a threshold" in the heap family.
3. Fix the tests in advance, include families we have not studied, and count junk words invented on random maps as the false-discovery rate.
4. Replace our redundancy check by an implication basis.

If step 2 fails, the honest conclusion is that this instrument is a good filter and a poor source of ideas.
