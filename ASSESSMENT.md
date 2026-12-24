# Can a program notice, find and trust a missing mathematical concept?
Consolidated assessment of the concept-discovery line, 24 December 2026. It covers four studies: [interestingness](observatory/INTERESTINGNESS.md), [borrowed concepts](concepts/FINDINGS.md), [workarounds](workarounds/FINDINGS.md) and [optimality](optimality/FINDINGS.md). The Kaprekar and clock results are separate and not assessed here.

## Recommendation
**Do not write a paper now. Archive the line, unless you want one narrow validation, described at the end.**

The work gives a clear answer, mostly negative, to a question whose main ideas were already published. What is ours is careful measurement in one small artificial setting. That is not enough for a general claim, and the two facts that would make it matter, whether it holds with existing library-learning systems and on real mathematics, were not tested.

## 1. What questions were investigated?
| Study | Question | Answer |
|---|---|---|
| Interestingness | Can a score separate meaningful relations from trivia? | Trivia yes, explanations only partly, and only inside a vocabulary someone chose |
| Borrowed concepts | Does a concept that worked in other fields help pick true laws from few examples? | At first yes. Most of the gain was one word standing in for a simpler missing one |
| Workarounds | Do recurring, complicated expressions reveal a missing word? | Not reliably, and no better than ordinary compression |
| Optimality | Does optimising solutions hide the evidence? | In about a third of cases. Relaxing it does not help |

## 2. Which hypotheses survived, and which failed?
**Survived a test fixed in advance**
- Several equally short solutions per statement beat one: +0.06 first place, +0.08 benefit.
- Which short solution is kept matters more than how short it is: +0.32 first place for the best choice at equal length. That choice needs the answer, so it shows an upper limit, not a method.

**Measured, not a registered claim:** compression of ordinary solutions recovers a hidden word in a minority of cases: 31% to 44% as first proposal, with 50% to 63% of its benefit.

**Failed**
- Recurring workarounds as a detector of missing words: AUC 0.71 against a bar of 0.75, and about chance on natural statements.
- Recurrence by meaning beats existing library learning.
- A complete vocabulary gives no signal. It nearly always does, because some shorthand always helps.
- Longer, greedy or larger-budget solutions preserve more usefully.
- Several solutions per statement beat more statements.
- Transfer of concepts as a general remedy.
- One general score for interestingness.

**Our own claims that we withdrew**
- "Good solvers erase the evidence in 53% of cases." An audit showed most of that was the solver's arbitrary choices and limited search. The better figure is about a third.
- "Trying every short meaning is clearly better than compression" (exploratory, 0.72 to 0.56). On new domains the two are level (0.58).
- "Shortening a written-out definition keeps 90% of traces." A programming error of ours had disabled most of the shortening. The corrected figure is 77% ([erratum](optimality/ERRATUM.md)).

## 3. What generalises beyond single concepts and domains?
Supported in all four fresh domains, and for words drawn at random as well as words we chose:
- One shortest solution shows the concept in only 19% to 30% of the statements that need it. Five equally short ones show it in 35% to 46%.
- Five longer solutions show it no more often than five short ones, and recover the word less often.

Supported by argument, for any language where a definition can be written out:
- A word that saves symbols always has a trace within a bounded distance of the shortest solution. Evidence is displaced and diluted, not destroyed.

**Not shown to generalise:** anything beyond small finite worlds, three-variable formulas and short definitions. Four domains sharing one language and one solver are one kind of evidence, not four.

## 4. What differs from existing work?
**Little in ideas:**
| Idea | Already in |
|---|---|
| Repetition as a sign of a poor vocabulary | FRINGE (1989), Haggis (2014) |
| Naming the repeated part, also up to meaning | Stitch, DreamCoder, babble |
| Optimal solutions are less modular, and non-modular ones outnumber modular ones | Kashtan and Alon (2005), Kashtan and others (2009) |
| Short proofs can be shortcuts that do not generalise | Zombori and others (2019) |
| Keep several solutions; mine all derivations; choose solutions jointly | DreamCoder; Schulz's `epcllemma`; Librarian (2025) |
| Hide a definition and score its recovery | Axiomatic Bridge Worlds (December 2026) |

**Something in measurement.** In a limited search we found no study that:
1. hides known concepts and varies *only* how solutions are produced, separating *longer* from *several* with controls for length and number;
2. measures how many extra symbols it costs to keep a concept visible;
3. reports false alarms of recurrence as a detector on vocabularies with nothing removed.

DreamCoder keeps five programs per task. We found no published test of whether that helps, and here it does, a little. That is the most practical result.

## 5. Strongest limitations
1. **One artificial setting.** One language, one cost (symbols), tiny worlds, statements generated from the full vocabulary.
2. **"Shortest" is not certified.** The solver's budget is limited, and this already misled us once.
   Separately, a silent error of ours spoiled part of the last evaluation. It was caught by a repeat run, fixed and rerun in full, but the rerun was not blind. More errors of this kind may remain.
3. **We wrote everything:** domains, textbook words, solver, scorer and rival conditions. Random words reduce this but do not remove it.
4. **Rivals only partly tested.** Stitch was run directly. DreamCoder, babble, Librarian and Popper's invention were not run on this question.
5. **Short definitions only.** Real missing concepts, such as a group or a limit, are not a dozen symbols away.
6. **Uncertainty is understated.** Intervals resample blocks inside four domains, not new kinds of domain.
7. **Post-hoc parts.** The price of visibility was designed after scoring and has not been confirmed on a registered run.
8. **Limited literature search.** Several sources were read only in part.

## 6. What can be reproduced independently?
| Item | How | Status |
|---|---|---|
| Interestingness | `observatory/run_all.sh` | Reruns gave the same results |
| Borrowed concepts | `concepts/run_all.sh` | Identical on rerun. The Popper part ran once |
| Workarounds | `workarounds/run_all.sh` | Deterministic by seed; predictions committed first (`7d897ae`) |
| Optimality | `optimality/run_all.sh` | 64 corpora repeated after the fix, all identical; the price check was not repeated in full; predictions committed first (`5f9b12d`) |
| Formal parts | `concepts/proof.lean`, `workarounds/Recovered.lean`, Z3 in `verify.py` | Machine-checked |

Timings may differ between machines. Nobody outside this project has rerun any of it.

## 7. Is there enough for a focused preprint?
**Not yet.** The strongest honest paper today would be a short negative report on a toy setting, and a referee could fairly ask "does this affect any system people use?" We cannot answer that. There is enough for a public technical note, which the repository already is.

## 8. If you did pursue it
**Central contribution:** *"Several, not longer: how solution choice, not solution length, limits the recovery of hidden concepts in library learning."* A controlled measurement, not a method.

**Essential before submission, in this order:**
1. **An existing system.** Repeat the *several* against *longer* against *more statements* comparison inside DreamCoder or Stitch, on their own published tasks. **If the effect is absent there, stop.**
2. **Certified optima** on a small sub-language, with the price of visibility registered in advance.
3. **Real mathematics.** Hide a definition from a formal library such as Mathlib and use human proofs, where authors were not optimising length.
4. **Someone else's words and domains.**
5. A full literature review by someone who knows library learning.

Step 1 decides it, and is the only one I would do before choosing. It is a self-contained experiment with a clear stopping rule.

## What the whole line taught
Every study met the same obstacle. Producing candidate concepts is easy: existing rules, or simple enumeration, already contain the right one. The evidence for it is usually present, close to the best solutions. What is scarce is a reason to prefer it over many others that fit equally well, and in these experiments that came from **more problems**, not from better scores or richer solutions.
