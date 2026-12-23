# Our clock results against the note of 17 November 2026
**Note:** [*The limit-shape conjecture for generalized Bulgarian solitaire*](https://itsdavis.com/solved-conjectures/results/l-solitaire-limit-shapes/proof/) ([PDF](https://itsdavis.com/solved-conjectures/files/results/l-solitaire-limit-shapes/proof.pdf)), from a collection credited to OpenAI Codex and Cinna Davis. Four pages, unrefereed. Ours: `CLOCKWORK.md`, December 2026, written without knowledge of it.

**Verdict.** The note settles the conjecture first and more strongly. Our Theorems 4 and 5 are independent rediscoveries. We found no error in the note. What remains ours is small and lies outside the conjecture.

## Statement by statement
| Topic | The note | Ours | Assessment |
|---|---|---|---|
| Truth for a_n → ∞ | Uniform for x ≥ ε, all rules and all recurrent states at once: difference ≤ 4/(aε²) + √2/(ε√n) when aε ≥ 2 | Theorem 4: same limit, pointwise in x, with the main term bounded and the mass correction left as o(1) | **Overlap. Theirs is stronger** |
| Falsity at a_n = 1 | Picks the lowest B = ⌊n/2⌋ + 1 layers, every n ≥ 3; limits ¾, ¼ against 1 | Theorem 5: lowest k layers, n = 2k, k even; same limits | **Overlap. Theirs is more complete**, since ours gives only a subsequence of n |
| The authors' 2017 version, scaled by the largest heap | Also refuted | Not considered | Theirs only |
| Clock periods | Lemma 1, for heap games | Theorem 1, for any waits d_j | **Overlap on heap games.** Their argument uses only the waits, so it extends to ours almost word for word |
| Width of the range of arrivals | Lemma 2: f(M) ≤ m | Step 3: &#124;W&#124; ≤ s | **Same fact, same idea** (waits t and t + 1 are coprime) |
| Interlacing ζᵢ₊₁ ≤ ρᵢ and ρᵢ₊₁ ≤ ζᵢ | Stated and proved | Not noticed | Theirs only, and the cleanest statement in either text |
| Difference of i-th heaps | ≤ 2s/(i(i−1)), from interlacing in one line | ≤ 2n/(K(K+1)) with K = i − 1, from steps 4 and 5 | **Same bound up to s against n.** Our route is longer than needed |
| Common factor of all moving waits | Uses only pairs t, t + 1 | Theorem 3: gcd of the whole run ≥ 2 | Not in the note |
| How many recurrent states | Not treated | Corollary 2 | Not in the note |
| Reaching the cycle | Not treated; the proof starts on a cycle | Theorem 1 shows levels only fall | Not in the note, but classical in spirit |

## Assumptions
Both take any pick set containing layer 1, and both compare with the same reference, the largest fixed point of at most n cards. Both read the 2020 paper alike: its Theorem 4 assumes a_n → ∞, but its Definition 3 and Conjecture 1 do not. We relied on that paper's Lemma 3 for the mass gap. The note proves it again, so it is more self-contained.

## Techniques
Both rest on the same quantity, the sum of the ranks of the arriving counters.
- **Note:** on a cycle, the arriving ranks total at least 1 + 2 + … + b, and over a full period the totals must agree, so equality holds at every step.
- **Ours:** follow each counter; its level never rises, and on a cycle cannot fall. This also covers the time before the cycle.

After that the note bounds whole profiles by two fixed points one column apart. We count disjoint images of the moving levels. The note's step is shorter and better.

## Is the note correct?
**We believe so.** We checked every step by hand:
- **Lemma 1.** The rank-sum comparison holds, and equality forces the first b ranks.
- **Lemma 2.** Two nested sets of times, invariant under coprime shifts, cannot be both non-empty and non-full, so the contradiction is genuine.
- **Interlacing.** The reference top lies in [m, M] because fixed-point mass strictly increases with its top.
- **Final bound.** ⌊ax⌋ ≥ aε/2 when aε ≥ 2 gives 4/(aε²), and the mass gap √(2n) gives √2/(ε√n).

We then wrote our own test from the statements alone (`research/prior_note_check.js`, `prior_note_bound.js`):
| Check | Result |
|---|---|
| Their published counts for decks of 1 to 14 | Reproduced exactly: 16,383 rules, 1,768,137 pairs, 20,531 cycles, 48,426 recurrent states |
| Lemmas 1 and 2, interlacing, mass gap, difference bound on all of these | No violation |
| Final bound, 400 random rules, 30 to 1,529 cards, 930,174 comparisons | No violation; the largest difference was 24.5% of the bound |
| Counterexample, n = 3 to 20,000 | No failure |

**Not checked by us:** their Lean files and their claim of independent kernel replay. Their site says "Priority remains uncertain", and we cannot settle whether anyone was earlier still.

## What is left on our side
1. Theorem 3, the common factor of the whole moving run.
2. Corollary 2, exact counts of recurrent states for any waits. [Hopkins (2024)](https://math.colgate.edu/~integers/a9Proc23/a9Proc23.pdf) has the case of the lowest k layers.
3. Clock universes that are not heap games, the law-breaking and settling measurements, and the instrument.

None of these is a major result, and we have not shown any of them to be new.

## What this says about our method
Our searches in December missed a page dated about five weeks earlier. It is not on arXiv or in a journal. A repeat search on 23 December, naming the conjecture and its authors, did surface the collection's index. The lesson is narrow: search for the *conjecture by name together with "counterexample" or "solved"*, not only for its topic, before calling anything possibly new.
