# Erratum to the first evaluation run
Written 24 December 2026, **before the corrected run**.

**Error.** To look up a formula's meaning, our code passed C++ the address of a temporary array (`pack(...).ctypes.data`). Python may free that array before it is read. NumPy keeps freed arrays intact only below 1,024 bytes, so larger tables were overwritten and the lookup failed without any message.

**Extent, measured.** 78% to 100% of these lookups failed in graphs, partial orders and strings. None failed in groupoids, in any of the six development domains, or anywhere in the previous phase (tables of 408 to 944 bytes). The audit of that phase stands.

**What it spoiled.** The step that shortens a written-out definition barely ran in three of four evaluation domains. Affected: `author5`, `author99`, `pick`, claims 5a, 5b and 9, and the post-hoc price check. The solver, the sampler and the proposal methods do not use this lookup.

**How it was found.** Rerunning four blocks gave 31 identical rows and one that differed. The domain without the fault was also the only one where shortening had removed many traces, which I had seen in the table and not questioned.

**What happens now.**
- Protocol, claims, bars, seeds and `score.py` stay as registered. The whole evaluation is rerun, not only the affected conditions, because all conditions share one random stream. Small changes in unaffected conditions are therefore expected.
- The corrected run is the result. The faulty one is kept in `results/faulty/`.
- I have seen the faulty scores, so this is not a blind rerun. What I expect: 5a loses more traces and may fail; 5b still holds; the claims on longer, several and greedy solutions do not change.
- `test.py` now checks that a stored meaning is shortened fully. That check fails on the old code.

## Outcome (added after the corrected run)
- **Shortening:** written-out definitions now keep a trace in 77% of statements, not 90%. 5a still holds its bar, but the loss is 14 points, not 2.
- **Choice among short formulas:** 5b still holds, more clearly (first place +0.32, was +0.27).
- **Claim 9 changes from fails to holds.** It had missed its bar narrowly (+0.14 against 0.15) and now passes (+0.18).
- **All other claims keep their verdict,** and no figure for them moved by more than 0.03. Both headline verdicts stay "not supported".
