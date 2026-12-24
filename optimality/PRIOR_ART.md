# Prior art: does optimising a solution destroy evidence of useful abstractions?
Written December 2026, before any code or experiment in this directory. **Read** = we read the relevant passage in the paper itself. **Extract** = search summary only.

## Verdict
**The general idea is known, in at least four fields, and the evidence does not all point one way.** We found no controlled measurement that hides a known concept, varies only how solutions are generated, and checks whether the concept can then be recovered and is useful. That is a gap in testing. Our search was limited, and the pieces needed to predict the answer were already published.

## What is already known
| Field | What it says | Bearing on us | Basis |
|---|---|---|---|
| **Circuits and evolution**: [Kashtan and others 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2661363/) and Kashtan and Alon 2005 | Non-modular solutions "are far more numerous than modular designs, and are usually more optimal. Even if a modular solution is provided as an initial condition, evolution in simulations rapidly moves towards non-modular solutions" | **The closest statement of our hypothesis, in another setting.** It also predicts a limit: if non-modular solutions are *more numerous*, merely relaxing optimality should not bring the structure back. The cure there is varying the goals | Read (2009; it summarises the 2005 paper) |
| **Proof search**: [Zombori and others](https://arxiv.org/abs/1905.13100) | "Many problems have 'shortcuts' that allow for shorter proofs, but that do not generalize well" | Our hypothesis in one sentence, as an observed failure of a learned prover | Read |
| **Learning from several proofs**: [Kühlwein and Urban 2013](https://easychair.org/publications/open/Pc) | The best proof beat a random one; the union of two or more did worse: "easy to introduce so much redundancy" | **Evidence against** the hypothesis: more and longer solutions can bury the signal | Read |
| **Partial label learning for proofs**, [2025](https://arxiv.org/abs/2507.03314) | From one proof, the shortest works best. Learning jointly from all proofs, balanced, works better still | Suggests *several* helps and *longer* does not. This separates two things our question runs together | Read |
| **DreamCoder**, [Ellis and others](https://arxiv.org/abs/2006.08381) | Keeps the five best programs per task, and rewrites programs "to expose reused semantic patterns" | Designed around the problem: a found program need not show the shared part | Read |
| **Stitch**, [Bowers and others](https://arxiv.org/abs/2211.16605) | Implements DreamCoder's *best-of-task* score: with several programs per task, only the one that compresses best counts | The proper way to score several solutions. We must use it as a baseline | Read |
| **babble**, [Cao and others](https://arxiv.org/abs/2212.04596) | Learns from all programs equivalent under given equations | The limit case of keeping alternatives | Read |
| **Lemmas from whole derivations**: Schulz's `epcllemma`, described in [Kaliszyk and Urban](https://arxiv.org/abs/1402.3578) | Picks lemmas from "the typically very large number of lemmas produced during the (possibly unfinished) ATP runs", not only the final proof | Mining intermediate derivations is an existing tool, from about 2000 | Read |
| **Cut elimination and introduction**, [Hetzl and others](https://arxiv.org/abs/1401.4330) | Normalising a proof removes its lemmas; recovering them is a research field | Known loss of structure under *normalisation*. Note that it makes proofs longer, not shorter | Extract |
| **Macros from plans**, [Castellanos-Paez and others 2021](https://www.scitepress.org/Papers/2021/103051/103051.pdf) | Compares extraction from optimal and suboptimal plans | Measures counting errors only: "we did not address planner performance or macro quality" | Read |
| **Prospective compression**, [2026](https://arxiv.org/abs/2605.09985) | People's abstractions are not explained by compressing past solutions | A warning about judging by compression | Read in part |

## What this means for the design
1. **Separate *longer* from *several*.** Prior results suggest they act in opposite directions.
2. **Longer formulas have more parts.** More traces of the hidden word mean nothing unless compared with traces where the word is not needed, and unless recovery improves.
3. **Score several solutions the established way** (best-of-task), or the comparison is unfair to existing tools.
4. **Separate *erased* from *never there*.** An author who thinks with a concept and spells it out leaves traces that optimisation may remove. A solver that never had the concept may leave none at any length.

## Added while the evaluation was running (24 December 2026, results not seen)
| Work | What it says | Bearing on us | Basis |
|---|---|---|---|
| **Librarian**, [Kovačič and others 2025](https://arxiv.org/abs/2506.11058) | Samples K joint refactorings of several programs and keeps the one with the smallest total description length; larger K gives better compression | Choosing solutions **jointly**, so that they share structure, is an existing method, with language models | Read in part |
| **CBM-Cortex**, [Zhang and Hou, 22 December 2026](https://arxiv.org/abs/2612.36184) | When *mother* and *father* repeatedly fill the same place in otherwise identical rules, a new predicate for their union is introduced, and checked on training graphs | Recurrence used to invent a missing concept, judged on unseen queries. Does not vary how solutions are found | Read in part |

A search for a study that varies the number of solutions per task (DreamCoder keeps five) and measures abstraction recovery found none. That is a limited search, not proof of absence.
