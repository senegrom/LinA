"""The scripts of the rounds after a given one, for the tests that ask whether every script that names the current
corpus is classified. An adoption round classifies the scripts up to its own number. What came later is classified by
the next adoption round; until then test_r747_headline_claims_reread.py asks that a test of its own round names it."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def scripts_after(number: int) -> set:
    """The scripts analysis/rNNN_*.py with NNN above `number`, as paths from the repository's root."""
    rounds = ((re.match(r"r(\d{3})_", p.name), p) for p in (ROOT / "analysis").glob("r*.py"))
    return {p.relative_to(ROOT).as_posix() for m, p in rounds if m and int(m.group(1)) > number}
