# What existing tools can already do
Installed and run in December 2026 on 4 cores and 15 GB, no GPU, except where marked *read only*. One shared probe where it applies: **the word "coprime" is hidden** and the tool sees x → ax + c (mod m).

| Tool | Licence | What it did here | Where it stops | Role |
|---|---|---|---|---|
| **FERMAT** (commit 43c4c8d), HR's concept-forming rules in Python | Apache-2.0 | Forms "coprime" from *divides* in two steps. 396 concepts at level 1, over 606,000 at level 2 in 40 s | Values are sampled: 93 of 4,434 decided checks called a universal true that fails further out. Its learning experiments need a paid model; the rules do not | **Used** to form concepts; values recomputed exactly |
| **HR / HR3** | not checked | *Read only.* Source of the rules and measures; access to HRLPlus was declined here | Old and hard to run | Method, through FERMAT |
| **Popper** 5.0.0 (commit 1048be9) | MIT | Finds "common divisor above 1" in 1.5 s. Given "coprime", solves two tasks exactly in 1 to 3 s | Without it, fails when the definition needs a "for all" inside. Its README advises against predicate invention | **Used** as the consumer of new words |
| **Stitch** 0.1.29 | not stated in the package | Shown three formulas written out by hand, extracts "coprime" as a shared part in 0.01 s | Names what is already repeated in solved problems | Good candidate for naming words |
| **TxGraffiti** 0.4.1 | MIT | Conjectures from a table in 0.1 s; with a gcd column finds real bounds | Without the column, only trivial bounds. Text columns crash one mode | Baseline for conjecturing |
| **PySR** 2.7.3 | Apache-2.0 | Given gcd as an operator: m / gcd(a, m), exact | Without it: loss 25 after 30 s | Formula fitting |
| **SageMath** 10.8 by pip (passagemath) | GPL-2.0+ | Finite dynamical systems, invariants, and Bulgarian solitaire built in | Large; GPL matters if we ship it | Computation, cross-checks |
| **SymPy** 1.14.0 | BSD | Exact arithmetic and congruences | Slower than Sage or PARI | Light computation |
| **Z3** 5.5.0 | MIT | Checks "coprime ⇒ nothing lost" for each m from 2 to 24 in 3.3 s | "unknown" on the general statement | Bounded checks |
| **Lean** 4.37.1, no Mathlib | Apache-2.0 | Proves that general statement in 0.7 s | We had to write the proof | Final certificate |
| **concepts** 0.9.2 (formal concept analysis) | MIT | From a table, recovers "coprime = permutation = one cycle" | Finds equivalences only among columns it is given | Merging equivalent concepts |
| **TheoremDB** API v0.10.0 | client MIT; data licence not stated | Anonymous search of problems, attempts and failures | **No result for Bulgarian solitaire, Kaprekar or Hull–Dobell**: it would not have caught our novelty mistake | One source among several |
| **FindStat** | not checked | Site and API respond | Only its own collections of objects | Not used |

## Reading of the table
**Solved well enough to reuse:** computing, bounded checking, proving a stated lemma, conjecturing over given columns, fitting with given operators, forming concepts in bulk, naming repeated parts.

**The shared gap:** every conjecturing or fitting tool worked with the right word and failed without it. Forming words is easy. Choosing among a thousand of them on little data is not. That choice is what [FINDINGS.md](FINDINGS.md) tests.

**How they join.** Plain tables of integers, plus Prolog facts for Popper, were enough. A server wrapper would add nothing to the research yet. Popper needed conda's SWI-Prolog 10 and Python 3.14, and FERMAT an older Z3, so each has its own environment. Exact versions are in `tools/`.
