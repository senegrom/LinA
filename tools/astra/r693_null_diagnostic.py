"""Demonstrate the support-exclusion issue in LinA R693.

This is a self-contained diagnostic of the sampler's mathematics, NOT a rerun
of R693 on the Linear A corpus. The toy prefixes are deliberately invented.
No third-party packages or network access are required.

R693 builds P(first), P(second|first), and P(second) from the same word types
whose attested prefix set it subsequently excludes. Consequently, every
conditional-bigram proposal is excluded. All accepted proposals come from the
independent-marginal fallback, conditioned on an unattested pair.

Run: python r693_null_diagnostic.py
"""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
import json
import random


def main() -> None:
    # Three invented words, with distinct first and second syllables.
    words = ["KA-NA-TA", "MI-RO-TE", "SU-PA-RA"]
    first: Counter[str] = Counter()
    second: Counter[str] = Counter()
    conditional: dict[str, Counter[str]] = defaultdict(Counter)
    observed: set[tuple[str, str]] = set()
    for word in sorted(words):
        a, b, *_ = word.split("-")
        first[a] += 1
        second[b] += 1
        conditional[a][b] += 1
        observed.add((a, b))

    bigram_support = {(a, b) for a, row in conditional.items() for b in row}
    assert bigram_support == observed
    assert not (bigram_support - observed)

    # The exact accepted-proposal law: normalize P(a)P(b) off observed support.
    n = sum(first.values())
    unnormalised = {
        (a, b): Fraction(na * nb, n * n)
        for a, na in sorted(first.items())
        for b, nb in sorted(second.items())
        if (a, b) not in observed
    }
    mass = sum(unnormalised.values(), Fraction(0))
    accepted_law = {pair: p / mass for pair, p in unnormalised.items()}
    assert all(p == Fraction(1, 6) for p in accepted_law.values())

    # Instrument the two branches used by R693; collect proposals rather than
    # stopping at a set-size target. Duplicate removal cannot revive a branch
    # with zero accepted proposals.
    rng = random.Random(693)
    proposed = Counter()
    accepted = Counter()
    for _ in range(100_000):
        a = rng.choices(sorted(first), weights=[first[x] for x in sorted(first)])[0]
        row = conditional[a]
        if rng.random() < 0.85:
            branch = "conditional_bigram"
            b = rng.choices(sorted(row), weights=[row[x] for x in sorted(row)])[0]
        else:
            branch = "independent_fallback"
            b = rng.choices(sorted(second), weights=[second[x] for x in sorted(second)])[0]
        proposed[branch] += 1
        if (a, b) not in observed:
            accepted[branch] += 1

    assert accepted["conditional_bigram"] == 0
    assert accepted["independent_fallback"] > 0
    print(json.dumps({
        "scope": "invented-data diagnostic, not a Linear A corpus rerun",
        "observed_prefixes": ["-".join(p) for p in sorted(observed)],
        "conditional_support_equals_excluded_set": True,
        "proposals_by_branch": dict(proposed),
        "accepted_by_branch": {
            "conditional_bigram": accepted["conditional_bigram"],
            "independent_fallback": accepted["independent_fallback"],
        },
        "exact_accepted_proposal_probabilities": {
            "-".join(pair): str(p) for pair, p in sorted(accepted_law.items())
        },
        "conclusion": "All accepted proposals are independent-marginal draws conditioned on an unattested prefix."
    }, indent=2))


if __name__ == "__main__":
    main()
