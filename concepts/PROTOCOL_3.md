# Protocol 3: does use in other fields tell laws from coincidences?
Written and committed after the pool, the families and the counts below were seen, and **before any method was scored**. Not edited afterwards.

## Question
Existing rules can form the missing word (FERMAT's HR-style rules rebuild "coprime" from *divides*, *equal*, *≤* and *one*). With little data, many formulas fit by accident. Simplicity is the usual tie-breaker. Pólya's alternative is analogy: trust a concept that has already explained something in an unrelated field. **Is that measurably better, in exact mathematics?** Learning a prior from other tasks is not a new idea (DreamCoder, Houdini). The test in this setting is what we have not found.

## Set-up
- **Concepts:** 1,140 predicates, from FERMAT's rules at two levels, evaluated exactly on 0..40.
- **Fields:** 37 two-parameter families of finite maps in 8 groups: modular, bits, heaps, table, cards, subsets, digits, and null (random maps). 13 behaviours each, fixed earlier for E4.
- **Formula:** one concept applied to terms among k, n, k±1, n±1, or two joined by "and", or the negation of either.
- **Task:** see only n ≤ 6 (primary; also 5, 8, 10). Choose a fitting formula. It is right if it also holds for every larger n measured (up to 14 to 38). "Law" here means *held on the whole range*, not proved.
- **Seen so far:** at n ≤ 6, 216 problems have a fitting formula, 62 have a true law, none in null. At n ≤ 8, 165 and 62 (60 of them with coincidences as well).

## Methods
R random; **O** simplicity (2^−construction cost); **T** the same code mixed with concept frequencies in the laws of the *other groups* (each group weight 1, α = 1); K evidence from the same group only, other families; A all other families; N evidence shuffled among concepts of equal cost and arity, 20 times. Ties are averaged.

## Predictions
1. T beats O by at least 0.10 at n ≤ 6 on problems with a law.
2. T beats at least 19 of 20 shuffles.
3. The gain of T over O is smaller at n ≤ 10 than at n ≤ 6.
4. K is at least as good as T: near fields teach more than far ones.
5. T separates problems that have a law from those that do not better than O (AUC of code length).
6. "Coprime" is among the five concepts with most evidence, though nothing names it.
7. **Popper**, an existing learner, given five words chosen by T recovers more true laws at n ≤ 6 than with the five simplest words or with none. Popper gets *divides*, *≤*, *one*, successor, each word and its negation, both orientations of each target, 8 seconds each; its smaller solution counts. Problems with a law only.

If 1 or 2 fails, the idea fails here and we say so. The groups were chosen by us, and laws within a family are not independent, so results are also given per group and with equal weight per group.
