# Prior art: has "recurring workarounds reveal a missing word" been used before?
Written December 2026, before any code or experiment in this directory. **Read** = we read the relevant passage in the paper itself. **Extract** = seen only through a search summary or abstract.

## Verdict
**The idea is old. Several fields have it, and one states it almost in our words.** What we did not find is a controlled measurement of it as a *detector*: how often it fires when nothing is missing, against ordinary compression, with the truth known. That is a gap in testing, not a new idea, and our search was limited.

## Closest work
| Work | What it already does | What it leaves open for us | Basis |
|---|---|---|---|
| **FRINGE**, [Pagallo 1989](https://www.ijcai.org/Proceedings/89-1/Papers/102.pdf) | Repeated tests in a decision tree are named the *replication problem*, a "representational shortcoming". New features are built from the repeated part and learning is rerun | Repetition is taken as the sign of a poor vocabulary, with no test of false alarms on an adequate one | Read |
| **Haggis**, [Allamanis and Sutton 2014](https://arxiv.org/abs/1404.0417) | Mines repeated code patterns. "Bad" idioms "may compensate for deficiencies of a programming language or an API", for example repeated catch blocks before Java added multi-catch | Stated as a remark; not measured | Read |
| **Semantic loop idioms**, [Allamanis and others](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/11/coils.pdf) | The same with semantic patterns; finds that LINQ would benefit from an Enumerate operator | Usefulness shown by case studies; no hidden truth | Read |
| **babble**, [Cao and others 2023](https://arxiv.org/abs/2212.04596) | Library learning *modulo an equational theory*: finds abstractions that purely syntactic learners miss | The theory must be supplied. It compresses; it does not decide whether anything is missing | Read |
| **Stitch**, [Bowers and others 2023](https://arxiv.org/abs/2211.16605); **DreamCoder**, [Ellis and others](https://arxiv.org/abs/2006.08381) | Learn libraries by compression. DreamCoder, started without them, rediscovers *fold* and *unfold* | That is reconstruction with a word left out. False alarms are not the question asked | Read in part |
| **Definitions from proofs**, [Vyskočil, Stanovský, Urban 2010](https://www.karlin.mff.cuni.cz/~stanovsk/math/komprese.pdf) | Repeated patterns in automatic proofs suggest new definitions that shorten them | Syntactic patterns; judged by shortening | Read |
| **Knorf**, [Dumančić, Guns, Cropper](https://arxiv.org/abs/2004.09931) | Invents predicates after learning by removing redundancy from what was learned | Judged by size and later learning, not detection | Read in part |
| **Stahl** [1993](https://mlanthology.org/ecmlpkdd/1993/stahl1993ecml-predicate), [1994](https://mlanthology.org/ecmlpkdd/1994/stahl1994ecml-utility), [1995](https://mlanthology.org/mlj/1995/stahl1995mlj-appropriateness) | Theory of when inventing a predicate helps. A learner cannot decide in general whether its vocabulary is sufficient, so insufficiency must be assumed heuristically | We study one such heuristic | Extract |
| **AQ17**, [Wnek and Michalski](https://mars.gmu.edu/handle/1920/1675) | Strong patterns in learned rules become new attributes for the next round | As for FRINGE | Extract |
| **HR** (Colton), **FERMAT** | Form concepts by rules. HR records concepts with the same examples and scores how different their definitions look | Equivalences are used as conjectures, not as signs of a missing word | Read in part |
| **Axiomatic Bridge Worlds**, [December 2026](https://arxiv.org/abs/2612.18807) | Hides a definition in synthetic worlds and scores its recovery by usefulness, not by name | Tests language models. The solver is told a bridge is missing | Read |
| **Prospective compression**, [2026](https://arxiv.org/abs/2605.09985) | People choose abstractions for future tasks; compression of past ones does not explain them | A warning for any score based only on past solutions | Read in part |

## What is and is not distinct
- **Not distinct:** treating repetition as a sign of a poor language; naming the repeated part; doing so up to meaning; hiding a word and recovering it.
- **Measured here because we did not find it measured:** (1) *detection*, with false-alarm rates on vocabularies known to be complete; (2) whether recurrence by exact meaning adds anything to recurrence by syntax, and when; (3) whether recurrence beyond what the vocabulary's own habits predict beats plain compression.

## Two consequences for the design
1. Plain compression, Stitch, and compression by meaning are the real competitors. Beating only random choice would mean nothing.
2. A solver that keeps one expression per meaning makes syntax and meaning coincide by construction. How the solver chooses among equal answers must therefore be an experimental factor.

Not run: babble (Rust, needs a hand-written theory for each domain). Its stand-in here is stronger in one respect: subexpressions are merged by exact finite evaluation, and Stitch then runs on the merged corpus.
