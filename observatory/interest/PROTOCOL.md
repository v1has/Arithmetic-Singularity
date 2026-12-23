# Protocol: can an instrument tell meaningful relations from trivia?
Written and committed before any of these experiments was run. Results go in `INTERESTINGNESS.md`; this file is not edited afterwards.

## Definitions we will use
- **Trivial:** true of every finite map, or follows from other listed relations of the same system.
- **Coincidental:** true at the sizes used to find it, false at later sizes.
- **Explanatory:** a short property of the *law* that forces several otherwise rare *behaviours* at once.
- **Surprising:** rare among comparable laws (−log₂ of the base rate). This is relative to the family chosen.
Ground truth comes from a theorem, not from taste: heap rules whose keep function g is "layered" (g and p − g(p) non-decreasing) are provably clock universes. The theorem has been published by others (17 Nov 2026) and proved by us.

## E1. The flood
For the 380 distinct surveyed systems, list every equality between simple expressions in the ten measured features, n and N. Count instances, then those true of all maps, those that fail on later sizes, and the rank of the independent rest.
**Prediction:** at least 99% of raw instances are trivial, redundant or coincidental.

## E2. Would a generic detector have seen the clue?
Input is only the sequence of recurrent counts. Measures: LF (law finder succeeds), SM (smoother than its own shuffles), LZ (more repetitive than its shuffles), NULL (distance from a random map), PAL (more palindromic than its shuffles), UNEX (SM, but zero if the law finder already explains the sequence).
**PAL is contaminated:** we chose it knowing the answer. The others are generic.
(a) Retrospective: rank of the four clock systems among the 380. (b) Prospective: 60 random layered rules against 60 near-misses (a layered rule altered at two sizes) and 60 arbitrary rules, sizes 4 to 20. Report AUC.
**Predictions:** LF near 0.5 or below. At least one generic measure has AUC above 0.8 against arbitrary rules, but all generic measures stay below 0.8 against near-misses.

## E3. Can a machine find the explanation?
All 40,320 rules g with 0 ≤ g(p) < p, p ≤ 8, played on n = 1..8. Hypotheses about g: one or two inequalities of the form f(p+a) ≤ or ≥ f(p) + c, f being g or the loss p − g(p), a ∈ {1,2}, c ∈ {−1,0,1,2}. Behaviours: a fixed list of generic facts about cycles. Keep implications true of all rules, drop those that fail for random rules on n ≤ 14, merge hypotheses with the same extent.
Rank hypotheses by: SUPPORT (rules covered), SURPRISE (rarest single consequence), ICDL (support × surprise ÷ length), JOINT (bits of the joint consequence), and UNIFY = JOINT × (rules covered ÷ rules with all those behaviours) ÷ length.
**Target:** the hypothesis equivalent to "layered". **Predictions:** UNIFY ranks it in the top 5. SUPPORT and SURPRISE do not. One behaviour (each threshold level has its own period) is contaminated by our knowledge, so everything is also reported without it.

## What would count against us
If UNIFY fails, or works only with the contaminated behaviour, we say so. Success on one family is not a general measure of interestingness.
