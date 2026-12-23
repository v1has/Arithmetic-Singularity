# What kind of universe does Kaprekar's routine generate?

**Short answer.** 6174 is not much of a black hole. It is a closed orbit in a chaotic, angle-doubling space, and numbers fall onto it only because 10 is even. Numbers with an *odd* count of digits do generate something like a gravity well: smooth, with the same shape in every large base, and centred on one predictable point.

> **Corrected December 2026.** Conjecture 1 below is false for 9 digits, Conjecture 2 fails on a boundary line, and most of the other conjectures are now proved. Much of this was published first by others. See [`INVESTIGATION_2.md`](INVESTIGATION_2.md). The text below is the original checkpoint, with notes marked **[2026-12]**.

Labels: **[P]** proven below, **[M]** measured by computation over the stated range, **[I]** interpretation. "Derived here" means we worked it out in this project. It is not a claim of novelty (see *Prior work*).

## 1. Charge space
Sort the digits D₁ ≥ … ≥ D_d in base b and let m = ⌊d/2⌋, gᵢ = Dᵢ − D_{d+1−i}. Then K(n) = Σ gᵢ(b^{d−i} − b^{i−1}).

**[P, well known]** K(n) depends only on g₁ ≥ … ≥ g_m. After one step a d-digit number is a point in an m-dimensional simplex: 10,000 four-digit numbers occupy 55 points. Those gaps are the axes of the visualisation.

## 2. The four-digit law
Let (x, y) be the outer and inner gaps.

**[P]** If y ≥ 1 and |2x−b| ≠ |2y−b|, then K sends {x, y} to {|2x−b|, |2y−b|}, *exactly*.

*Proof.* For y ≥ 1 the digits of K are x, y−1, b−1−y, b−x. They form two pairs: {x, b−x}, of width α = |2x−b| and sum b, and {y−1, b−1−y}, of width β = |2y−b| and sum b−2. The widths have the same parity, so if they differ they differ by at least 2, and the pair centres differ by only 1. The wider pair therefore encloses the narrower one, and the new gaps are the two widths. ∎

If α = β > 0 the pairs interleave and the gaps become (α+1, α−1). If α = β = 0 (even b, x = y = b/2) they become (1, 1). If y = 0 < x the borrow passes through and the digits are x−1, b−1, b−1, b−x. These cases are the "borrow lines". Their preimages under doubling are the threads visible in *Strings*.

With s = b − x, the map x → |2x−b| is the tent map on 0…b, which is multiplication by 2 on ℤ/2b modulo ±1.

**Count of regular orbits. [P]** Write b = 2ᵛq with q odd. The states on cycles that avoid the borrow lines number exactly **C((q−1)/2, 2)**.

*Proof.* The recurrent elements of doubling on ℤ/2b are the multiples of 2^{v+1}, a group of odd order q. Modulo ± there are (q−1)/2 non-zero classes. A regular state is an unordered pair of distinct classes. Doubling is injective on classes, so the pair stays distinct and every such pair is recurrent. Each class is non-zero, so y ≥ 1 along the whole orbit (y = 0 is s = b, which is not a multiple of 2^{v+1} for q odd). ∎

Checked for every base 4–400 (`02_orbit_count_law.py`).

- **Attraction comes from the factors of 2 in the base; orbits come from its odd part.** In every odd base from 5 to 399 no fall lasts longer than three charge-steps **[M]**.
- For base 10, q = 5 and the count is 1. That one state is 6174.
- A single non-zero attractor that is a fixed point occurs for b = 5, 10, 40, 160 among 4 ≤ b ≤ 400 **[M]**, agreeing with the reported Hasse–Prichett classification (5 and 10·4ⁿ).

### 6174 is a pentagon
**[P]** Put θ = π(1 − g/b) and take the points e^{±iθ}. Off the borrow lines one step doubles every θ. For gaps (6, 2) in base 10 the angles are 72° and 144°, the four non-trivial fifth roots of unity. Doubling permutes them.

As b → ∞, unordered pairs {±θ₁, ±θ₂} are the conjugacy classes of USp(4), and the step becomes the squaring map g → g². The limiting map has slope ±2 on both axes, so both Lyapunov exponents are ln 2.

## 3. Odd digit counts: the real wells
For d = 2m+1 the middle digit borrows and becomes b−1. In the limit b → ∞, let u = g/b and sort pᵢ = max(uᵢ, 1−uᵢ) downwards. The digits are 1, p₁…p_m, 1−p_m…1−p₁, so

u′₁ = p₁,  u′ᵢ = pᵢ₋₁ + pᵢ − 1.

**[P]** (**[2026-12]** This alone does not imply convergence; see the second investigation, section 3.) Each smooth piece of this map has determinant ±1 (it is triangular with unit diagonal, up to signs and permutation), against 2^m for even d. Odd worlds fold without expanding volume. Even worlds stretch, then fold.

**[P]** It has the fixed point **u = (m, m−1, …, 1)/(m+1)**.

*Proof.* In units of 1/(m+1) the sorted pᵢ are m, m, m−1, m−1, …. Consecutive sums are 2m, 2m−1, 2m−2, …. Subtracting m+1 gives m−1, m−2, m−3, …, which with p₁ = m reproduces the list. ∎

Equivalently, the digits form an even staircase. Its mirror images (gᵢ → b−gᵢ, and permutations) give 1, 4, 12 and 96 wells for d = 3, 5, 7, 9. The 12 are the vertices of a cuboctahedron.

**[M]** Non-zero cycles found, and their greatest distance from the predicted point:

| d | bases | distance (digit units) | note |
|---|---|---|---|
| 3 | 4–1200 | 0.5 | |
| 5 | 8–260 | 2.7 | excluding the ghost, below |
| 7 | 8–56 | 3.5 | |
| 9 | 10–22 | 6.6 | short range. **[2026-12] Misleading:** the distance grows with the base, to 141 units at b = 2000 |

**[M] A continuum limit.** Five-digit falling time ÷ b converges. The mean change on doubling the base to 200, 400, 800, 1600 is 0.0226, 0.0092, 0.0064, 0.0024. The same test in four digits gives a correlation of only 0.32–0.33 (bases 400, 800, 1600): no sign of a limit. The deepest five-digit fall is about 0.34 b. **[2026-12]** The limit is b/3; the excess is of order √b.

**[P] Three digits fall at constant speed.** x → max(b−x, x−1), so beyond the middle each step moves exactly one unit.

### The ghost
**[M, all even bases 8–260]** Five-digit space has a second attractor at the centre of the four wells: (b/2+1, 0) ↔ (b/2, b/2−1), which is 53955 ↔ 59994 in base 10. In the six bases where we counted (10, 20, 40, 80, 160, 260), only three gap patterns ever reach it. They hold 3.2% of numbers in base 10 and 0.0002% in base 260.

## 4. Forgetting as light
Let M_t(g) be the exact number of starting numbers at g after t steps. A number moving g → g′ loses log₂(M_{t+1}(g′)/M_t(g)) bits. Averaged over all numbers this equals the entropy drop H_t − H_{t+1} **[P]**.

The renderer uses it as brightness. Landauer's principle (erasure must dissipate heat) motivates the choice **[I]**. The consequence is not a choice: cycles erase nothing, so singularities are dark.

Four digits, base 10: 13.29 → 5.39 → 4.06 → 3.25 → 2.65 → 1.93 → 1.09 → 0.01 bits. The last 0.01 bit distinguishes the ten repdigits.

## 5. The analogy, audited
| | Holds? |
|---|---|
| No hair | Yes, exactly: ⌊d/2⌋ charges |
| Singularity | Odd d: one point up to symmetry. Even d: generally many orbits |
| Horizon | **No.** Every step is irreversible everywhere, so none is drawn |
| Acceleration | **No.** Constant speed for d = 3 |
| Information paradox | **No.** Information is plainly destroyed, and countable |
| Photon ring | Suggestive only: closed orbits in an exponentially unstable map |
| Coordinate independence | **No.** Changing the base changes the physics |

## 6. Conjectures
**[C]** marks a pattern seen in every case computed and not proven.

1. **[2026-12: FALSE for d = 9, 15, 17, 21] One well.** For every odd d = 2m+1 there is a constant c(d) such that, in every base, each non-zero cycle lies within c(d) digit units of (m, …, 1)/(m+1)·b or a mirror image, apart from the 5-digit ghost. (Ranges in the table of section 3. Other digit counts may have exceptions we did not reach.)
2. **[2026-12: false on the line y = 0, holds off it] Continuum limit.** For d = 5, falling time ÷ b converges to a continuous function on the space of gap fractions as b → ∞. (Bases 100–1600.)
3. **[2026-12: PROVED, with exactly 40b² − 80b − 10 strings] Starved ghost.** In every even base b ≥ 8 the 5-digit ghost cycle exists, and exactly three gap patterns reach it. (Existence: all even bases 8–260. Count of three: six bases.)
4. **[2026-12: PROVED, already known] Three steps.** In odd bases b ≥ 5 every four-digit fall ends within three charge-steps. (Bases 5–399. The 2026 paper listed below is reported to prove a statement of this kind.)
5. **[2026-12: PROVED] Powers of two.** For b = 2ᵏ, k ≥ 3, four-digit cycles include ⌊(k−1)/2⌋ of length k+2 and ⌊(k−1)/2⌋ of length k. (k = 3 to 10.)

## 7. Limitations
- **Finite ranges.** Every [M] and [C] statement rests only on the bases listed with it. The 9-digit evidence is the thinnest: 13 bases, all small.
- **The odd-digit argument is incomplete.** We prove where the fixed point is and that volume is not expanded. We do not prove that all orbits drift to it, except for d = 3.
- **The limiting map is not the real map.** Fixed points and Lyapunov exponents describe b → ∞. Finite bases differ by borrows of one unit, and those decide the final cycles.
- **Leading zeros count.** "All numbers" means all bᵈ digit strings, including repdigits, which go to zero.
- **Visual sampling.** Large worlds draw 90,000 random numbers. Entropy and capture shares always use exact counts. Double-precision floats hold them, so shares and bits are rounded at about 15 digits.
- **Not peer reviewed.** The proofs are short and were checked numerically, but no one else has refereed them.
- **Software.** Tested in Chromium with software rendering only, not on a physical GPU, Safari or Firefox.

## 8. Open questions
**[2026-12]** Questions 1–3 are answered in `INVESTIGATION_2.md`.

1. **Powers of two.** For b = 2ᵏ, 3 ≤ k ≤ 10, four-digit cycles include lengths exactly k+2 and k, each ⌊(k−1)/2⌋ times. For even k there are a few extra. With q = 1 none are regular, so all live on borrow effects. Why these lengths?
2. **Anomalous even bases.** Up to 400: 4, 6, 8, 12, 16, 20, 24, 32, 48, 56, 64, 80, 96, 128, 192, 240, 256, 320, 384. Is there a rule?
3. The closed form of the five-digit falling-time landscape, and a proof of convergence.
4. Six and eight digits. The inner pairs {z−1, b−1−z} are off-centre, so the doubling law holds only to within one unit. No pattern found.

## Prior work
arXiv was not reachable from the environment where this was made, so these were consulted only as **search extracts**. Check them before claiming anything here is new.

- Chen, Ono, Schwartz, Thakur, [*Four-digit Kaprekar dynamics in odd bases*](https://arxiv.org/abs/2606.20439) (2026): reported to show that orbits enter a region where the map is conjugate to projective doubling. Section 2 overlaps with this for odd b.
- Hasse and Prichett: four-digit constants, as reported in [arXiv:1710.06308](https://arxiv.org/abs/1710.06308).
- [*Information funnels and multiscale gap-space dynamics*](https://arxiv.org/abs/2512.05124) and [*Coarse-grained drift fields and attractor-basin entropy*](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12839880/): entropy and gap-space views.
- Visualisations: [Looney](https://www.oranlooney.com/post/kaprekar/) (step-count grids), [Karve](https://vaibhavkarve.github.io/6174.html) (circular paths), and several interactive graphs.

**[2026-12]** The main papers have since been read; the second investigation, section 1, replaces this list.

Our searches found no mention of the tent-map limit for all bases, the odd-digit staircase wells, or the USp(4) reading. That is weak evidence, not proof of novelty.
