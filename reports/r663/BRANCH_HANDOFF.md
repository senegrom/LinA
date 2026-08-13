# Branch handoff — R656–R663

Target branch: `agent/r654-consensus-edition`.

Latest reviewed master base at bundle freeze:
`7b8df8d9c661b8f8f31c22b771371fc449476d90`.
That commit only converts R654's packaging to plain readable sources/JSON; it
uses none of the round numbers R656–R663 and changes none of the frozen corpus,
R620 crosswalk, R646 residue table, or R655 clean-core census used here.

The batch is additive: all paths are new. Fast-forward the branch to current
`master`, copy the bundle paths, rerun the six existing and two new round
scripts, and run the full test suite. In the available local checkout:

- all eight scripts reran byte-identically;
- 38 tests passed;
- Python compilation passed;
- repository audit reported zero errors (only pre-existing archive warnings).

Scientific changes:

1. R655's "corpus-unrepeated" description is corrected to "below the
   frequency-three gate" (93 occurrences, 85 types, 8 frequency-two types).
2. Most clean-core `*NNN` signs are already codepoint-mapped; seven true R620
   gaps remain.
3. R530's 0.449 logography index is bracketed at 0.486–0.525 under mixed-sign
   alternatives, while the register gradient survives.
4. A held-out deployment classifier promotes only `*118`, and only to
   `SYLLABOGRAM_CONTROL_LIKE_DEPLOYMENT`.
5. `*118` is a secure dual-deployment sign, but no productive suffix, sound,
   or gloss is identified.

No READ/FUNCTION/OPAQUE grade, phonetic value, named morpheme, or affiliation
estimate changes.
