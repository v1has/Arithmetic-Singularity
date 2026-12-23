# Second investigation: the ghost, the literature and the conjectures

December 2026. This follows `DISCOVERIES.md`, whose checkpoint is commit `65df918`. Scripts are in `research/phase2/`, logs in `results/logs/phase2/`.

**In brief**
- The proposed ghost basin formula, **N(b) = 40b² − 80b − 10 for even b ≥ 8, is correct** and is proved below. **It is not new:** the same three states and the same polynomial are in Galyavin's five-digit preprint of 18 November 2026 (Theorem 3), stated for b ≥ 30. Our proof is by hand and covers the sharp range b ≥ 8.
- **Conjecture 1 of `DISCOVERIES.md` ("one well") is false.** Nine-digit numbers have about b/30 fixed points on a line leading away from the well, and measured shares of numbers ending far away grow with the base.
- Conjectures 3, 4 and 5 are proved. Conjecture 2 is false on a boundary line and holds away from it.
- **Nearly every main result here already appears in preprints from 17–27 November 2026.** We found them after deriving ours. See section 1.

Notation: d digits, base b, gaps g₁ ≥ … ≥ g_m with m = ⌊d/2⌋. For d = 4 and 5 we write (x, y). All bᵈ digit strings count, leading zeros included. "State" means a gap vector.

---

## 1. What was already known

### Read in full or in the relevant part
| Source | What it settles |
|---|---|
| Hasse & Prichett, Crelle 299/300 (1978) 113–124. Opening and closing pages read. | The borrow cases of the four-digit map. All cycles for b = 5·2ⁿ (Theorem 4.1), including the extra cycles of length n+1 (n ≡ 0 mod 4) and 2n+2 (n ≡ 2 mod 4). |
| **Prichett, Crelle 303/304 (1978) 379–388.** Read in full. | **Every five-digit cycle in every base.** The ghost is his cycle T₂ (Theorem 2.1). The well cycles depend only on b mod 3 for b ≥ 14 (Table 4.2). A five-digit constant exists iff b ≡ 3 (mod 6), b ≠ 9. No basin sizes and no falling times. |
| Prichett, Ludington & Lapenta, Fib. Quart. 19 (1981) 45–52. Sections 1–2 and part of 3 read. | Decimal fixed points of every length. Theorem 2.2 gives the fixed points with all non-zero gaps equal to b/2 (the 495 family). |
| Thakur, *Kaprekar phenomena* (2019). Read in full. | For d = 7 only b = 4, and for d = 9 only b = 5, gives a constant. Jordan's (1964) staircase fixed point, **our "well" when m+1 divides b**. A guess (4.3) that cycles eventually repeat as the base grows by m+1. |
| Chen, Ono, Schwartz & Thakur, JIS 29 (2026) 26.4.7. Main statements read. | Odd bases, four digits: at most three steps, then doubling on pairs. Remark 28 lists, from numerical evidence, the even bases with one cycle. |
| Devlin & Zeng, arXiv 2010.11756. Relevant part read. | Longest four-digit falls. A conjecture on capture shares (section 5 below). |
| Kay & Downes-Ward, arXiv 2408.12257. Abstract and theorem list read. | Even bases with the base fixed and digit count varying. Does not contain the four-digit classification of section 4. |

### The Galyavin preprints (17–27 November 2026)
R. Galyavin posted a series on Zenodo ([collected record](https://doi.org/10.5281/zenodo.24577737)), some of it verified in Lean. We found it by searching **after** deriving our results. We read the abstracts, main theorems and the passages cited here, not every proof.

| Result there | Ours | Verdict |
|---|---|---|
| *Five-digit arrival-time law*, Theorem 3 and §8: the ghost basin is (m, m−1), (m+1, 0), (m, 0), with **40B² − 80B − 10** strings, B ≥ 30 | Section 2 | Same result. Ours extends it to b ≥ 8, shows that range is sharp, and replaces a solver check by a short argument |
| Same paper: time/B converges, support [0, 1/3], maximum B/3 + √B/3 + O(1). Exact core rule, bound −3 to 6 | Section 3 | Theirs is complete. Ours is a different form of the same rule, with a sketch |
| *Cycles … in even bases*: all four-digit cycles, Lean-verified | Section 4 | Same theorem |
| *Arrival times … even bases*: limits 1033/1125 and 94/125 | Section 5 | Same values |
| *Majorization … nine-digit arrival law*: large-base end points lie on (s, 2s−1, 3s−2, 1−s), 4/5 ≤ s ≤ 5/6, with positive mass | Section 6 | Same line. Ours is the exact integer version |
| *Off-centre cycles*: positive share of far cycles at 47 lengths, including 9, 15, 17, 21 | Section 6 | Theirs is a proof; ours is sampling |
| *Seven-digit dynamics*: first arrivals converge uniformly to (3/4, 1/2, 1/4) | Conjecture 1 | Settles d = 7 to within o(b) |

**Priority for all of these is Galyavin's**, except where earlier work above already had them. Chen et al.'s Remark 28 was also proved there first.

Kaya (Zenodo, 30 November 2026; abstract read) determines exactly which bases have six- or eight-digit fixed points, which partly answers our open question 4.

---

## 2. The ghost basin (d = 5)

**Theorem.** Let b = 2h ≥ 8. The states that ever reach the cycle (h+1, 0) ↔ (h, h−1) are exactly A = (h+1, 0), B = (h, h−1) and C = (h, 0). They hold exactly

**N(b) = 40b² − 80b − 10** of the b⁵ digit strings, a share asymptotic to 40/b³.

*Proof of the basin.* The digits of K are
- y ≥ 1: {b−1, x, b−x, y−1, b−1−y};
- y = 0 < x: {b−1, b−1, b−1, x−1, b−x}, so (x, 0) → (M, b−1−M) with M = max(x−1, b−x).

Directly, A → B, C → B and B → A. We find all preimages of A, B and C.

1. *Inner gap 0, from y = 0.* This needs M = b−1, so the image is (b−1, 0). That is A or C only if h ≤ 2.
2. *Inner gap 0, from y ≥ 1.* The digit b−1 is the largest, so the 2nd, 3rd and 4th digits must be equal. These are the top three of x, b−x, y−1, b−1−y. The pairs {x, b−x} and {y−1, b−1−y} have sums b and b−2, and at least one whole pair is among the top three.
   - If x = b−x = h, then one of y−1, b−1−y equals h, so y = h−1 or y = h+1. The second breaks y ≤ x. This is B, which maps to A.
   - If y−1 = b−1−y = h−1, then the larger of x, b−x equals h−1. That is impossible, because it is at least h.
   
   So A has the single preimage B, and C has none.
3. *Preimages of B, from y = 0.* M = h gives x = h or x = h+1: C and A.
4. *Preimages of B, from y ≥ 1.* The outer gap is h, so the smallest digit is h−1. From the second pair y = h, and from the first x ∈ {h−1, h, h+1}, so x ∈ {h, h+1}. Then (h, h) → (h, 1), which is B only for h = 2, and (h+1, h) → (h, 2), which is B only for h = 3.

For h ≥ 4 nothing else enters. ∎

*Proof of the count.* Fix the sorted digits D₁ ≥ … ≥ D₅ with D₁−D₅ = x, D₂−D₄ = y, and count arrangements. There are b−x choices of D₅.
- (x, 0): D₂ = D₃ = D₄ = t with D₅ ≤ t ≤ D₁. Each of the two end values gives 5!/4! = 5 arrangements, each of the x−1 interior values 5!/3! = 20. Total (b−x)(20(x−1) + 10).
  - C: h(20h − 10). A: (h−1)(20h + 10).
- (h, h−1): D₄ = D₅ or D₂ = D₁, two mirror cases. In the first, D₃ takes h values from D₄ to D₂: one end gives 5!/3! = 20, the other 5!/(2!2!) = 30, and the h−2 interior ones 5!/2! = 60. Total 2h(20 + 30 + 60(h−2)) = h(120h − 140).

The sum is 160h² − 160h − 10 = 40b² − 80b − 10. ∎

**Checks** (`ghost.py`): basin and count for every even b from 8 to 200, plus a separate enumeration of digit strings for b = 8, 10, 12, 14 (1910, 3190, 4790, 6710).

**The bound b ≥ 8 is sharp.** For b = 6 the basin has 5 states and 2330 strings (the formula gives 950). For b = 4 it has 9 states and 1020 strings (formula: 310).

**Novelty.** None for the main statement. The cycle is Prichett's (1978), and the basin and polynomial are Galyavin's (November 2026). The hand proof, the range 8 ≤ b < 30 and the failure at b = 4 and 6 are the only additions.

**A nine-digit relative.** The fixed point (h, h, h, 0), of the 495 family, had no other state in its basin for any even b from 8 to 36 (`ghost9.py`). Measured, not proved.

---

## 3. Five digits: convergence and falling time

### Convergence is a theorem
`DISCOVERIES.md` said convergence was unproven for d = 5. Prichett's classification settles it. For b ≥ 14 every cycle other than T₂ is in his Table 4.2, whose states all lie within 8/3 units of (2b/3, b/3) or closer. Every orbit ends in a cycle. So every non-repdigit outside the ghost basin reaches the well, up to that distance. Smaller bases are in his Table 4.3.

### An exact normal form (derived here)
Let c = b/2, p = |x−c|, r = |y−c| and q = c−p−r. For y ≥ 1, except the state (h, h):

| | image of (p, r, q) | valid when |
|---|---|---|
| p < r | (r, q+1, p−1) | q ≥ −1 |
| p > r | (p−1, q−1, r+2) | q ≥ 1 |
| p = r | (p, q, r) | q ≥ 0 |

So a step **permutes three numbers with fixed sum c and shifts them by one or two units**. The well is p = r = q. Checked for every b from 5 to 139 (`triple.py`).

### Falling time
Away from the walls the rule depends only on differences of p, r, q. In 231,361 difference states (a box of side ±240) every orbit ends in Prichett's cycles, and

time − ⅔(max − min) lies in **[−3.67, 8.00]** (`proof5_finite.py`).

Direct computation on the real map for p+r ≤ c, y ≥ 1 stayed inside the same range at each base tested from 50 to 1600 (`tau_formula.py`). Two steps lower the largest entry by 2 and raise the others by 1. Later the smallest entry rises by 1 per step on average, which is where ⅔ comes from.

For p+r > c, first replace (p, r) by (max(p, r), |p+r−c|). The real map differs from this by O(√b).

*Status:* the normal form is exact. Our time law is a derivation plus a finite check, **not a complete written proof**. Galyavin gives a complete one, including the sharp √b term.

### Boundary cases and the limit
- **The maximum is b/3 to leading order.** The "0.34 b" in `DISCOVERIES.md` was a finite-size effect of the √b term.
- **The limit is not uniform at y = 0.** There the borrow moves two more digits to b−1, so (x, 0) → (M, b−1−M). For example (2b/3, 0) lands next to the well at once, while its neighbours (2b/3, 1), (2b/3, 2), … take about b/3 steps: in base 1500 the times for y = 0, 1, 2 are 5, 509, 502. **Conjecture 2 therefore fails as stated**, because the limit is not continuous on the closed region. The law is for y ≥ 1.
- The same applies to any odd d. The continuum map assumes that every gap is positive. A state with j zero gaps has 2j+1 digits equal to b−1 and follows a different limiting map. The five-digit ghost lives on such a boundary stratum, which is why the continuum picture cannot see it.

### Volume preservation does not give convergence
`DISCOVERIES.md` stressed that each piece of the odd-digit map has determinant ±1. That is true, and it proves neither convergence nor even bounded distances.
- Volume can be kept while lengths stretch. The five-digit piece with both gaps below b/2 has determinant −1 and an eigenvalue of size 1.618.
- For d = 5 with p+r ≤ c, the limiting map only permutes (p, r, q), so max − min never changes and nothing converges in the limit. **Convergence comes entirely from the one-unit borrows.**
- d = 9: volume is kept and convergence is false (section 6).

---

## 4. Four digits in even bases: every cycle

**Theorem.** Let b = 2ᵏq with k ≥ 1 and q odd. The cycles that never meet a borrow line are the orbits of doubling on unordered pairs of distinct non-zero classes of (ℤ/q)/±1. The other non-zero cycles are:

| q | cycles that meet a borrow line |
|---|---|
| 1, k ≥ 2 | for each unordered {v, k−v}, 1 ≤ v ≤ k−1: one of length k and one of length k+2 (if v = k/2: k/2 and k/2+1). In all, **k²−1 states** |
| 3 | k odd: one, 3(k+1). k even: two, k+1 and 2(k+1) |
| 5 | k ≡ 0 mod 4: one, k+1. k ≡ 2 mod 4: one, 2(k+1). k odd: none |
| ≥ 7 | one of length k+1, through (2ᵏ, 0), if q divides 2ᵏ−1. Otherwise none |

**Corollary.** An even base b ≥ 4 has exactly one non-zero cycle iff b = 3·2ᵏ or 5·2ᵏ with k odd, or b = 7·2ᵏ with 3 ∤ k. This is the numerical statement in Remark 28 of Chen–Ono–Schwartz–Thakur. For q ≥ 9 there are at least two regular cycles by their own counting argument.

*Proof.* Track a gap z by its class b−z in ℤ/2b, up to sign. A regular step doubles both classes. There are two kinds of borrow event:
- **A(α):** y ≥ 1 and |2x−b| = |2y−b| = α. The next state is (α+1, |α−1|), with classes s = b−α−1 and t = b−α+1. α is even, so s and t are odd.
- **B(β):** the state (β, 0). The next gaps are β−1 and b−β, with classes s = b−β+1 and t = β.

After such a step, regular doubling goes on until the first later time j at which either 2ʲ·(class) ≡ b (a B event) or 2ʲ⁺¹(s ± t) ≡ 0 mod 2b (an A event).

*Case q ≥ 3.*

From A(α):
- An A event needs q | α, because s−t = −2 and s+t ≡ −2α. It produces α′ ≡ ±2ʲ⁺¹ (mod q), a unit.
- A B event needs q | α+1 or q | α−1. It comes at j = k, because s and t are odd. The other class gives 2ᵏ⁺¹ + b, so the new β is **2ᵏ⁺¹** (less than b, since q ≥ 3).

From B(β), s+t = b+1 is odd and prime to q, and s−t = b+1−2β is odd:
- An A event needs q | 2β−1 and comes at j = k. It gives α′ ≡ ±2ᵏ⁺¹β, a unit mod q.
- A B event needs q | β or q | β−1. It comes at j = k−e, where 2ᵉ is the exact power of 2 in that class. The other class shows that the new β is 2ᵏ⁻ᵉ. The one exception is β = 1 → β = b−1.

These conditions exclude one another. If none holds the orbit is regular for ever.

On a cycle, then, every α is a unit mod q, so each A event must lead to B(2ᵏ⁺¹). The exceptional β = 1 cannot recur, because nothing produces it (that would need e = k, the exception itself). So each β is 2ⁱ with 1 ≤ i ≤ k+1. Then q ∤ β, and a B event needs 2ⁱ ≡ 1 (mod q). Its class b+1−2ⁱ is odd, so e = 0 and the new β is 2ᵏ. The only possible links on a cycle are:

| link | condition mod q |
|---|---|
| B(2ⁱ) → B(2ᵏ) | 2ⁱ ≡ 1 |
| B(2ⁱ) → A | 2ⁱ⁺¹ ≡ 1 |
| A (arising from B(2ⁱ)) → B(2ᵏ⁺¹) | 2ᵏ⁺¹⁺ⁱ ≡ ±1; given 2ⁱ⁺¹ ≡ 1, this says 2ᵏ ≡ ±1 |

with i ∈ {k, k+1}. Each link takes k+1 steps. The closed walks are:
1. B(2ᵏ) → itself: 2ᵏ ≡ 1. Length k+1.
2. B(2ᵏ⁺¹) → A → B(2ᵏ⁺¹): 2ᵏ⁺² ≡ 1 and 2ᵏ ≡ ±1, so 4 ≡ ±1 and q = 3 (k even) or q = 5 (k ≡ 2 mod 4). Length 2(k+1).
3. B(2ᵏ⁺¹) → B(2ᵏ) → A → B(2ᵏ⁺¹): 2ᵏ⁺¹ ≡ 1 and 2ᵏ ≡ ±1, so 2 ≡ ±1 and q = 3 (k odd). Length 3(k+1).

*Case q = 1.* Doubling is nilpotent on ℤ/2ᵏ⁺¹, so every orbit has events.
- From A(α), α ≠ 0, let v be the exponent of 2 in α. The next event is A, at j = k−1−v, and the new α is 2ᵏ⁻ᵛ. (α = 0 leads to (1, 1) and then α = b−2.) So α alternates between 2ᵛ and 2ᵏ⁻ᵛ, taking k−v and v steps: length k.
- From B(β), exactly one class is even, with exact power 2ᵉ. For e < k the next event is B, at j = k−e, and the new β is 2ᵏ⁻ᵉ. (β = 1 → b−1 → 2ᵏ⁻¹.) So β alternates between 2ⁱ and 2ᵏ⁻ⁱ, taking k−i+1 and i+1 steps: length k+2. ∎

**Checks** (`classify4.py`, `automaton4.py`, `pow2.py`): complete brute force for every even b from 4 to 620 (4 to 520 in the saved logs); an independent jump map for 3500 further pairs (k, q); explicit power-of-two cycles for k up to 60.

**Three steps (Conjecture 4), odd b ≥ 5.** States with two distinct odd gaps are recurrent. Every other state reaches one in at most 3 steps, and ((b+1)/2, 0) → (M, M) → (2, 0) → (b−2, 1), with M = (b−1)/2, needs all three. This is Lemma 11 and Theorem 1 of Chen et al., so it is a rediscovery.

---

## 5. A published conjecture that fails

Devlin and Zeng (2020) let C_b be the share of four-digit strings reaching the fixed point (3b/5, b/5). They suggested, calling it "somewhat bold", that C_b → 3/4 for b = 5·2⁴ⁿ and → 15/16 for b = 5·2⁴ⁿ⁺².

**The limits are 1033/1125 = 0.91822… for b = 5·2⁴ⁿ and 94/125 = 0.752 for b = 5·2⁴ⁿ⁺².** The stated values are wrong, and the two cases appear to be swapped.

*Derivation.* As k grows, the classes (s, t) of a random string become uniform mod 5 and uniform in the 2-adic integers, independently. The jump rules of section 4 then decide which strings end on the extra cycle. Let V and m be the larger and smaller exponents of 2 in s and t.

| class of start | probability | k ≡ 0 mod 4 | k ≡ 2 mod 4 |
|---|---|---|---|
| neither divisible by 5, s ≢ ±t | 8/25 | 0 | 0 |
| neither divisible by 5, s ≡ ±t | 8/25 | 0 | 1/2 |
| exactly one divisible by 5 | 8/25 | 1/4 | 1/4 |
| both divisible by 5 | 1/25 | V−m ∈ {4, 8, …}: 2/45 | V−m ∈ {3, 7, …}: 4/45; or V = m: 1/9 |

Escaping shares: 2/25 + 2/1125 = 92/1125, and 4/25 + 2/25 + 1/125 = 31/125. ∎

| k | b | C_b | limit |
|---|---|---|---|
| 4 | 80 | 0.919988 (exact count) | 0.918222 |
| 6 | 320 | 0.752171 (exact count) | 0.752 |
| 8 | 1280 | 0.918320 (exact count) | 0.918222 |
| 12 | 20480 | 0.91820 ± 0.00019 (sampled) | 0.918222 |
| 18 | 1310720 | 0.75182 ± 0.00031 (sampled) | 0.752 |

Galyavin (2026) published the same two values against the same conjecture, so this is an independent confirmation, not a first.

---

## 6. Conjecture 1 is false: worlds with more than one well

**Theorem.** For d = 9 and any b ≥ 4, the state **(x, 2x−b, 3x−2b, b−x)** is a fixed point for every integer x with (4b−1)/5 ≤ x ≤ (5b−1)/6.

*Proof.* The digits of K are b−1 and x, 2x−b, 3x−2b, b−x−1 with x−1, 3b−1−3x, 2b−1−2x, b−x. In descending order they are

b−1, x, x−1, 2x−b, 3b−1−3x, 3x−2b, 2b−1−2x, b−x, b−x−1.

The order needs only 5x ≥ 4b−1 (4th ≥ 5th and 6th ≥ 7th), 6x ≤ 5b−1 (5th ≥ 6th) and x < b. The gaps between opposite digits are x, 2x−b, 3x−2b and b−x. ∎

There are about **b/30** of these, stretching from the well to a distance of about b/10. The first member is 864197532 in base 10. Checked for b = 4 to 699 (`line9.py`), including that no other x works.

**Consequences**
- The number of nine-digit cycles is unbounded. Prichett (1978) closed by saying that computer evidence suggested that, for each odd digit count 2n+1, cycles eventually "occur in an equivalent form modulo some factor of n+1". Read as a statement about the complete list of cycles, that fails at n = 4. So does guess 4.3 of Thakur (2019) read the same way. Each single point of the line does carry over from b to b+5, as Thakur's translation predicts, but new ones keep appearing. Neither author claimed a theorem.
- The far cycles catch many numbers. Random digit strings:

| d | b | farthest end point (units) | share ending more than 12 units away |
|---|---|---|---|
| 7 | 2000 | 3.0 | 0 |
| **9** | 500 / 1000 / 2000 | 35 / 79 / 141 | 4.7% / 11% / 15% |
| 11 | 2000 | 5.3 | 0 |
| 13 | 1000 | 6.6 | 0 |
| **15** | 500 / 1000 | 31 / 62 | 3.4% / 9.6% |
| **17** | 500 / 1000 / 2000 | 26 / 55 / 107 | 7.5% / 26% / 48% |
| 19 | 1000 | 6.0 | 0 |
| **21** | 1000 | 39 | 0.6% |

- **Why we missed it.** The checkpoint tested d = 9 only for b ≤ 22, where the line is under 3 units long. The "6.6 units" in that table was not scatter round the well. It was (h, h, h, 0).
- **495 family.** For d divisible by 3 and even b, gaps equal to b/2 repeated d/3 times, then zeros, give a fixed point at a distance proportional to b. It is Theorem 2.2 of Prichett–Ludington–Lapenta. This alone refutes Conjecture 1 for d = 9, but its basin is tiny.

**A linear-algebra search.** At the well the digits tie in pairs, and each way of breaking the ties gives an affine map. A line of fixed points needs eigenvalue 1 and a direction that respects the order. This has no solution for d = 5, 7, 11. It has one for d = 9 and several for 15, 17, 21 (`lines.py`), where integer witnesses lie at distances of about 0.075 b, 0.060 b and 0.058 b (`lines_check.py`). For d = 13 and 19 the search finds candidate directions but **no integer witness**, and random starts stayed near the well. The test covers fixed points only. Far cycles of longer period also exist at d = 9.

**Why these digit counts.** Our list of well-behaved d (5, 7, 11, 13, 19) matches a rule in Galyavin's papers. Doubling acts on 1, …, m modulo d and up to sign. When that is a single orbit, as for 5, 7, 11, 13, 19 and 23, the construction of far cycles has no room to work. For 9, 15, 17 and 21 it splits. The rule is about one construction, not a guarantee: the off-centre paper finds far fixed points at d = 23 on a sequence of bases.

---

## 7. Status of every earlier claim

| `DISCOVERIES.md` | Verdict |
|---|---|
| Conjecture 1, one well per odd d | **False** for d = 9, 15, 17, 21. True for d = 3 and (Prichett) d = 5. For d = 7 Galyavin proves arrival within o(b). Bounded distance is unsettled as far as we know for 7, 11, 13, 19, where it survives sampling |
| Conjecture 2, continuum limit for d = 5 | **False** on the closed region. Away from y = 0 we have a derivation; Galyavin proves convergence in distribution |
| Conjecture 3, starved ghost | **Proved**, with the exact count; also Galyavin |
| Conjecture 4, three steps | Proved; already in Chen et al. |
| Conjecture 5, powers of two | **Proved** and completed; also Galyavin |
| Question 1, why k and k+2 | Answered in section 4 |
| Question 2, rule for anomalous bases | Answered: q = 1, q = 3, q = 5 with k even, or q dividing 2ᵏ−1 |
| Question 3, five-digit landscape | Leading order ⅔(max − min) of (p, r, q); full law in Galyavin |
| Question 4, six and eight digits | Not touched here. Kaya classifies the bases with fixed points |
| "Deepest fall about 0.34 b" | Corrected to b/3 + O(√b) |
| d = 9 row of the distance table | Misleading; see section 6 |
| Staircase well, "derived here" | The fixed point is Jordan's (1964) when m+1 divides b |

## 8. Potentially novel contributions

**No main result in this document is claimed as new.** What is left after comparison is small, and "not found" means only that we did not see it in the passages we read:

1. For the ghost basin: the hand proof, the range 8 ≤ b < 30, and the exact failures at b = 4 and 6.
2. The exact integer range (4b−1)/5 ≤ x ≤ (5b−1)/6 for the nine-digit line, its two-line proof for every b ≥ 4, and the remark that it contradicts the literal reading of Prichett's closing sentence.
3. The form "permute (p, r, q), then shift by one or two units". Galyavin's core rule is equivalent on its domain.
4. The USp(4) reading of the four-digit limit, which is an observation and not a theorem.

Items 1 to 3 are refinements of published results.

## 9. Failed approaches and wrong turns

- **Convergence from volume preservation.** Cannot work; see section 3.
- **Extrapolating from small bases.** Conjecture 1 rested on 13 bases for d = 9.
- **"q divides 2ᵏ+1" as a second source of anomalous cycles.** Suggested by q = 5 and refuted by (q, k) = (9, 3) and (17, 4). The proof shows why: it needs 4 ≡ ±1.
- **A uniform error bound for the falling-time law including y = 0.** False: the true time there drops from about b/3 to 5. (Our formula itself is also wrong on that line, where it gives 0.44 b. An early draft quoted that figure as a real falling time.)
- **The normal form without exceptions.** Fails at (h, h), found when an assertion failed at b = 6.
- **Searching the literature last.** The first phase could read only search extracts. Several weeks-old preprints already held what we then derived.
- **Predicting which odd d have far cycles from the tie-breaking test alone.** It gives false positives at d = 13 and 19.

## 10. Unresolved

1. For which odd d is every cycle within a bounded number of units of the well? For d = 7, is there a bound independent of b?
2. The limiting shares of far cycles at d = 15, 17 and 21. Sampling suggests nearly half of all 17-digit strings by b = 2000, and rising. Galyavin proves only tiny positive lower bounds there and says that they are not typical values.
3. d = 13 and 19: do far cycles exist on some sequence of bases, as at 23?
4. Six and eight digits beyond fixed points.
5. A full comparison with the Galyavin and Kaya proofs, which we read only in part.

## 11. Reproducing

`bash research/phase2/run_all.sh` rewrites `results/logs/phase2/`. The two hand proofs that matter most, sections 2 and 6, are also tested in the JavaScript engine by `node test/phase2.js`, which shares no code with the Python.
