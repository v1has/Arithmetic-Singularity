# Protocol 6: does optimising solutions suppress evidence of missing concepts?
**DRAFT, not yet the registered version: the second development run is still going.**
Committed together with `score.py`, after tuning on six development domains and **before any run on the four evaluation domains**. Not edited afterwards.

## Question
A solver works without some concept. Do shortest solutions hide traces of that concept that other solutions would keep, and if so, does keeping them help to recover the concept or to solve new problems?

## Set-up
Same language, solver and meaning-based judging as [`../workarounds`](../workarounds/PROTOCOL_5.md). For each hidden word: 60 statements to learn from, 80 unseen ones. **All conditions see the same statements** and differ only in how solutions are produced.

| Condition | Solutions per statement |
|---|---|
| `short1` | One shortest formula the solver finds, ties broken at random (last phase's setting) |
| `ties5`, `ties25` | Up to 5 or 25 different formulas of that same size |
| `near1/5/25`, `far1/5` | 1, 5 or 25 random formulas at most 2 (`near`) or 4 (`far`) symbols longer |
| `greedy1`, `greedy5` | Decision tree grown by information gain, once, or five randomised times |
| `big1`, `big5` | Shortest formulas from five times the search budget |
| `pad1` | **Control:** `short1` made as long as `far1` with parts such as "a and a", which add no meaning |
| `more` | **Control:** five times as many statements, one shortest formula each |
| `author`, `author5`, `author99` | **Reference, uses the hidden word:** a solution that uses the word, with its definition written out; then shortened by replacing any part of up to 5, or 99, symbols by a shortest equivalent |

**Ways of proposing a word** from the solutions: frequency; compression by meaning (`semmdl`); Stitch. With several solutions per statement the last two use *best-of-task* scoring, as DreamCoder and Stitch do: only the best solution counts, less its extra length. **Baselines without solutions:** try every short meaning (cost 2 to 4) as a word; a random one; the hidden word itself.

- **Development:** arithmetic, relations, modular, maps, permutations, dynamics. **Evaluation, never run:** graphs, partial orders, groupoids (groups, semigroups, random products), strings.
- **Two vocabularies per domain:** *textbook* words chosen by us, and *random* words: random meanings with a definition of 3 to 6 symbols. The second removes our choice of concepts.
- Every word is hidden in turn. 4 domains × 2 vocabularies × seeds 0 to 4.

## Measures
- **Trace:** share of the statements made harder by hiding the word whose solutions contain a part with exactly its meaning. Unsolved statements count as no trace. The same rate on statements that do *not* need the word is the check that a trace means something.
- **First place:** the hidden word is the top proposal, judged by meaning.
- **Benefit:** symbols saved on unseen statements by the proposed word, as a share of what the hidden word saves, pooled over corpora.
- Corpora where at least 3 of 60 statements got harder. 95% intervals resample blocks (domain, vocabulary, seed). `semmdl` unless stated.

## Claims
| # | Claim, with the bar it must clear | Expected |
|---|---|---|
| 1a | **Longer single solutions** recover the word more often than the shortest one (interval above 0, for `near1` or `far1`) | **fails** |
| 1b | They bring more benefit (same bar) | **fails** |
| 2 | **Length adds traces** when the number of solutions is equal: `far5` over `ties5` by at least 0.05 | **fails** |
| 3a | **Several equally short solutions** keep more traces than one: at least +0.10 | holds |
| 3b | They recover the word more often (interval above 0) | holds, small |
| 3c | They bring more benefit (interval above 0) | **fails** |
| 4 | Several solutions beat simply having five times the statements, in first place or benefit | **fails** |
| 5a | **Shortness and concepts are compatible:** full shortening of written-out definitions loses at most 0.20 of traces and leaves at least 0.65 | holds |
| 5b | At like size, those formulas recover the word far more often than the solver's (lower bound at least 0.20) | holds |
| 6 | **Search is a limit:** five times the budget adds at least 0.05 traces | EXPECT6 |
| 7 | Greedy solutions bring more benefit than shortest ones | **fails** |
| 8 | Several-solution methods, at their best, bring more benefit than trying every short meaning | **fails** |
| 9 | 3a and 5b in traces (at least +0.05 and +0.20) hold for textbook and random words alike | holds |

## What would count as an answer
- "Optimising itself suppresses useful structure" is **supported** only if (1a or 1b) and 2 hold.
- "Keeping alternatives is worth it downstream" is **supported** only if 3c and 4 hold.
- If 5a and 5b hold while 1 and 2 fail, the loss lies in **which** short solution is found and kept, not in shortness.

## Development results that shaped this (`results/dev1.txt`, `results/dev2.txt`)
- An audit of the last phase showed its "shortest" formulas were often not shortest and its lost traces mostly due to search and ties (`results/audit.txt`). That is why ties, budget and shortening are separate conditions here.
- I expected longer solutions to help. In development they did worse.
- **The benefit measure was changed during development.** Averaging a ratio per corpus gave +0.22 for claim 3c. Pooling, which is less noisy, gave +0.03. Pooling was adopted; it is the less favourable choice.
- `big1` and `big5` were added after the first development run.

## Not done, and why
- **Language-model solutions:** a model already knows the hidden words (injective, triangle-free) by name, so traces in its answers would not show that anything was discovered.
- **Human solutions:** no body of human work exists for these vocabularies. Writing them ourselves, knowing the hypothesis, would prove nothing. The `author` conditions bound what a concept-aware writer could leave.
- **babble** (needs hand-written equations per domain), **Popper** (cannot state "for all" directly). `ties25` and `near25` stand in for keeping equivalent programs.
