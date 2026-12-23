# Protocol 2: does the score transfer?
Written and committed after E1 to E3 were seen, and before E4 was run or its code executed. Not edited afterwards.

**Seen so far.** E3 failed in part: UNIFY put the target 4th with the contaminated behaviour and 8th of 42 without it. The rule placed first ("g never decreases") already implies most of what the target implies. That suggests a missing idea: credit a hypothesis only for what no weaker hypothesis already gives. We define that score now, *because of* E3, so its result on E3 is not evidence.

- **GAIN** = log₂( J′ ÷ J ) × (covered ÷ J) ÷ length. J = number of laws with all of H's consequences. J′ = the smallest such number among strictly weaker hypotheses (strictly larger extent containing H's), or all laws if there is none. Related to the Dalmatian heuristic and to improvement constraints in rule mining; not a new idea.

## E4
Maps x → ax + c mod m, every 0 ≤ a, c < m, 2 ≤ m ≤ 24. Conjunctions of one to three of 16 arithmetic conditions on (a, c, m), 13 generic behaviours of the portrait, implications re-tested on 25 ≤ m ≤ 40. Length = number of conditions. Scores exactly as in E3, plus GAIN.

**Targets, all textbook facts chosen beforehand:**
- A (Hull and Dobell 1962): gcd(c, m) = 1, every prime of m divides a − 1, and 4 | m ⇒ 4 | a − 1. One cycle through everything.
- B: gcd(a, m) = 1. Nothing is lost.
- C: gcd(a − 1, m) = 1. Exactly one fixed point.
- D: every prime of m divides a. Everything falls into one fixed point.

**Predictions:** UNIFY and GAIN each put all four in their top 10. SUPPORT and SURPRISE each miss at least two. Rank ties are reported at their middle rank.
