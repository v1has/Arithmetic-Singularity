# Clockwork universes
Third investigation, December 2026. The Kaprekar work is untouched at commit `bf1c069`; everything new is in `observatory/`.
Reproduce every number with `./run_all.sh` (logs in `results/`).

## 1. The question
Can a program that knows no mathematics point at a transformation worth proving something about? We wrote four small grammars that generate laws, measured all of them the same way, and followed the best lead. It led to one mechanism and a proof. It also led to a proof of a published conjecture, **which we have since learned was already settled** by a note dated 17 November 2026. See [`PRIOR_NOTE.md`](PRIOR_NOTE.md).

## 2. The instruments, and how far to trust them
| Instrument | What it does | Blind test |
|---|---|---|
| Portrait (`graph.js`) | Exact cycles, basins, depths, images of a finite map, and a fingerprint of its shape | Finds 6174, 495 and the known Bulgarian solitaire cycles |
| Law finder (`laws.js`) | Fits a law on the earliest sizes, keeps it only if it predicts all later sizes | Recovers 40n² − 80n − 10 and ⅛q² − ½q + ⅜ from our earlier work. **0 false laws in 3,000 attempts** on random maps |
| Twin finder | Compares fingerprints at every size | 111 of 491 laws are relabelled copies of another |
| Row finder (`research/rows.js`) | Detects rows of Pascal-type triangles | Added later, see below |

Survey: 491 laws (315 digit laws, 108 folds, 45 heap games, 18 residue maps, 5 random controls), 380 distinct.

**What the automation did not do.** The law finder missed the decisive clue. Several heap games had recurrent counts such as 1, 3, 6, 7, 6, 3, 1, which a person (here, Claude) recognised while reading the table. The row finder was written afterwards. It flags exactly 4 of 491 laws, all of the kind below, but it was built knowing the answer, so that is not a blind success. We did not find a trustworthy automatic "interestingness" score. That failure is now studied in [`INTERESTINGNESS.md`](INTERESTINGNESS.md).

## 3. The law
Fix waits d₁, d₂, d₃, … ≥ 1. At each tick, the counters that arrive at the gate are numbered 1, 2, …, c. Counter j returns after d_j ticks. The number of counters n never changes.

*Heap games are examples.* Let a heap of p keep g(p) counters, with g and p − g(p) both non-decreasing and g(1) = 0, and let the removed counters form a new heap. Number each heap from the bottom. Removing the "picked" layers renumbers the rest without changing order, so the j-th counter of a new heap leaves after d_j moves, where d_j = 1 if layer j is picked and otherwise d_j = 1 + d_{g(j)}. After at most n moves there is one heap per age. Bulgarian solitaire is d_j = j.

## 4. Proved
**Theorem 1 (clocks).** Every start reaches a cycle on which, for each j, "at least j counters arrive" is periodic with period d_j.
*Proof.* Say a counter is on level j if it was last numbered j. After every counter has been numbered once, arrivals at one tick come from different levels, because level j receives at most one counter per tick and holds it exactly d_j ticks. So c arrivals have distinct levels ℓ₁ < … < ℓ_c with ℓ_i ≥ i, and renumbering sends ℓ_i to i. No counter ever rises. On a cycle none can fall. So a counter on level j stays there and returns every d_j ticks. ∎
*Check:* 4,000 random laws, 447,397 states, no exception.

**Corollary 2 (exact count).** Let X_j be the set of ticks with at least j arrivals. Recurrent states correspond one-to-one to nested families X₁ ⊇ X₂ ⊇ … with X_j + d_j = X_j and Σ_j |X_j ∩ one turn of d_j ticks| = n. A run of s levels with equal wait d, whose neighbours on both sides have waits coprime to d, contributes the coefficients of (1 + x + … + xˢ)ᵈ.

**Theorem 3 (freezing).** On a cycle whose arrivals range from m to M > m, levels ≤ m are full, levels > M are empty, and gcd(d_{m+1}, …, d_M) ≥ 2.
*Proof.* X_{M−1} contains X_M and is invariant under d_{M−1}, so it contains X_M + ⟨d_{M−1}, d_M⟩. Going down, X_{m+1} contains X_M + ⟨d_{m+1}, …, d_M⟩. If the gcd were 1, X_{m+1} would be all ticks, so m would not be the minimum. ∎

**Theorem 4 (limit shapes).** Let L_n be pick-layer sets, a_n → ∞, and suppose the fixed points of the L_n-solitaires have limit shape φ under the scaling a_n, in the sense of Eriksson, Jonsson and Sjöstrand (2020). Then any sequence of recurrent configurations with n cards has limit shape φ too. This is their Conjecture 1, for a_n → ∞. *Priority: Davis, 17 November 2026, with a stronger, uniform statement. The derivation below is ours, made before we knew of it, and is kept as a second proof.*
*Proof.* Write g for the keep function, σ(p) = p − g(p), and S(p) = Σ_{j≤p} d_j, the size of the fixed point whose largest heap is p.
1. On a cycle with arrivals in [m, M], the heap of age k lies between gᵏ(m) and gᵏ(M). Both bounds decrease with k, so the (K+1)-th largest heap lies between g^K(m) and g^K(M). Also S(m) ≤ n ≤ S(M), so the comparison fixed point (largest with at most n cards) has largest heap in [m, M] and obeys the same bounds.
2. The gap g^K(M) − g^K(m) is r, the number of levels j in W = (m, M] with d_j > K.
3. By Theorem 3 the waits in W share a factor ≥ 2. So no level of W is picked, σ is a constant s on [m, M], and g shifts W down by s. If |W| > s, some j and j − s both lie in W with d_j = 1 + d_{j−s}: coprime, a contradiction. So |W| ≤ s, and all images gⁱ(j) with j ∈ W, i ≥ 1 are ≤ m.
4. Those images are distinct while they survive (i < d_j). If gⁱ(u) = g^{i'}(v) with i < i', then u = g^{i'−i}(v), since gⁱ is injective on levels that survive i moves; but the left side is in W and the right side is ≤ m.
5. The r levels of step 2 therefore give, for i = 1, …, K, distinct levels ≤ m with waits d_j − i ≥ K + 1 − i. So S(m) ≥ rK(K+1)/2, and r ≤ 2n / (K(K+1)).
6. Take K = ⌊x a_n⌋. In rescaled height the difference is at most (a_n/n) r ≤ 2a_n / (K(K+1)) → 0 for each x > 0. The comparison fixed point has (1 − o(1))n cards by their Lemma 3. ∎
*Check:* 4,094 (law, n) pairs on real heaps, and every inequality of steps 3 to 5 on 3,072,989 windows over all 262,144 pick sets on 19 levels. No violation.

**Theorem 5 (the condition is needed).** With a_n = 1, L_n = {1, …, k} and n = 2k, k even, the fixed point is (3k/2, k/2), but (2k) → (k, k) → (2k) is also a cycle. The shapes stay apart. Their Definition 2 does not state a_n → ∞, though their Theorem 4 assumes it, so we read this as a missing hypothesis and not as an error of substance. *Priority: the same note has essentially this example, for every n ≥ 3.*

**Not refereed.** These proofs are short and were machine-tested in small cases, but no other mathematician has checked them.

## 5. Already known
- Cycles of Bulgarian solitaire: Brandt (1982), Akin and Davis (1985). The "nothing rises" argument is classical there.
- General pick rules and bounds on cycle length: [Olson (2016)](https://math.colgate.edu/~integers/q8/q8.pdf).
- L-solitaire, uniqueness of fixed points, the conjecture, and its proof for some q-proportion cases: [Eriksson, Jonsson, Sjöstrand (2020)](https://combinatorialpress.com/article/ojac/vol15/192.pdf). Their {1,4} example on 11 cards, births 6, 5, 6, 4, is waits 4 and 2 sharing the factor 2.
- **The limit-shape conjecture**, both the proof for a_n → ∞ and the counterexample at a_n = 1: [Davis, 17 November 2026](https://itsdavis.com/solved-conjectures/results/l-solitaire-limit-shapes/proof/) (unrefereed). It also contains Theorem 1 for heap games and the bound |W| ≤ s of step 3. Our searches missed it; the project's owner found it.
- Multinomial counts when the lowest k layers are picked: [Hopkins (2024)](https://math.colgate.edu/~integers/a9Proc23/a9Proc23.pdf). We rediscovered his k = 2 case.

## 6. Possibly new
**No main result.** What we have not seen elsewhere is small: Theorem 1 for waits that do not come from a heap game, Theorem 3 with its common factor for the whole moving run, and the count in Corollary 2 for general waits. The first is a short extension of an argument others already have. We have read only the papers named here, so "not seen" is weak evidence. [`PRIOR_NOTE.md`](PRIOR_NOTE.md) gives the comparison line by line.

*Correction.* Until 23 December 2026 this section listed Theorem 4 as possibly new. That was wrong.

## 7. Measured only
- **Breaking the law.** If each batch size independently gets unrelated waits with probability ε (12-tick memory, 40 random laws per cell), the median cycle for n = 12 to 192 stays near 10 for ε ≤ 0.1, starts to rise at 0.2, and at 0.4 grows from 24 to 1,967. At 0.7 and above it passes our limit of 60,000 ticks. This is a crossover in small samples. We do not know if there is a sharp transition.
- **Settling time.** For the cone and the waist it grows with n (cone: 30, 63, 97, 244, 397 for n = 10 to 160, worst of 40 starts). For bounded waits it stays small (constant 6: at most 5).

## 8. Failed approaches and mistakes
- The first row finder reported 182 hits; 178 were trivial sequences such as 1, 1, 1.
- The first test of step 4 reported 1,268,508 violations. The test followed layers that had already been picked. The lemma was right.
- One blind control asked for the wrong quantity and "failed" until its definition was corrected. The law finder was not changed for it.
- We first expected arrivals on a cycle to differ by at most one, as in Bulgarian solitaire. False: 661 cycles in the heap test have a wider range.
- Growth exponents from single random runs are noisy (0.29 to 0.92 where theory says 0.5), so position on the survey map is only a hint.

## 9. Open
1. Is there a sharp ε at which clocks break, as n → ∞?
2. A good bound on settling time in terms of the waits.
3. Which rules outside this class still settle? Nesting is sufficient; is something weaker enough?
4. The 229 distinct surveyed laws with machine-found formulas are conjectures. None has been proved or searched for in the literature except as stated above.

## 10. Mathematics and art in the instrument
*Mathematics:* ring circumference = wait, so all counters move at one speed; height = level; all rings meet at the gate; every fall drawn is a real drop. *Art:* colour, glow, even level spacing, when within a tick a fall is shown, and the order of states around a portrait.
