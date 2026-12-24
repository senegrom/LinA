"""The scripts of the rounds after a given one, for the tests that ask whether every script that names the current
corpus is classified. An adoption round classifies the scripts up to its own number. What came later is classified by
the next adoption round; until then test_r747_headline_claims_reread.py asks that a test of its own round names it."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Older files that name the current corpus only since a later round, by that round's number.
OLDER_READERS = {
    757: {"analysis/r655_clean_core_reader.py",      # the note that it writes at the head of its page names the folder
          "analysis/r700_reading_edition.py",        # it says at each record what has been corrected since
          "tools/repo_audit.py"},                    # it asks that the file is there
}


def scripts_after(number: int) -> set:
    """The scripts analysis/rNNN_*.py with NNN above `number`, and the older files that name the current corpus since a
    round above it, as paths from the repository's root."""
    rounds = ((re.match(r"r(\d{3})_", p.name), p) for p in (ROOT / "analysis").glob("r*.py"))
    return ({p.relative_to(ROOT).as_posix() for m, p in rounds if m and int(m.group(1)) > number}
            | {f for later, files in OLDER_READERS.items() if later > number for f in files})
