"""Probe 2: disambiguate ideogram-NI (fig, followed by a quantity) from
syllabogram-NI (the AB sign 'ni' inside words / as a bare syllabic token), and
characterise the 'TE' token that follows VIN/NI in header lines.

Decision rule to test: NI counts as the FIG ideogram iff it is a BARE 'NI'
token (no '-' inside) AND the next content token (skipping word-dividers) is a
numeral OR is itself another bare NI in a repeated-ideogram run OR is 'TE' /
word-divider / damage in a header position.  We tabulate each case so the census
rule is auditable.

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
data = json.loads(DATA.read_text(encoding="utf-8"))

SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
DAMAGE = "\U0001076b"
WDIV = {"\U00010101", "\U00010100", "\U00010102"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
AEGEAN_WEIGHT = {"double mina"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s):
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if any(c.isalpha() and c.isascii() for c in s) and s not in AEGEAN_WEIGHT:
        return False
    if s in AEGEAN_WEIGHT:
        return True
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if re.match(r"^\.\d+$", s):
        return True
    return False


def next_content(toks, i):
    """Return next non-divider token after index i, or None."""
    j = i + 1
    while j < len(toks):
        t = toks[j]
        if isinstance(t, str) and t.strip() and t.strip() not in WDIV and t != "\n":
            return t
        j += 1
    return None


# Classify every bare 'NI' token occurrence.
cases = collections.Counter()
followers = collections.Counter()
ni_ideogram_recs = collections.Counter()   # records where NI is fig-ideogram
ni_syll_examples = []

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    name = rec.get("name") or tid
    for i, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        nt = norm_sub(t).strip()
        if nt == "NI":          # bare NI (ideogram candidate)
            nxt = next_content(tw, i)
            nn = norm_sub(nxt).strip() if isinstance(nxt, str) else ""
            if nxt is None:
                cases["NI_then_END"] += 1
            elif is_numeral(nxt):
                cases["NI_then_NUMERAL (FIG ideogram)"] += 1
                ni_ideogram_recs[name] += 1
            elif nn == "NI":
                cases["NI_then_NI (repeated ideogram)"] += 1
                ni_ideogram_recs[name] += 1
            elif nn == "TE":
                cases["NI_then_TE (header)"] += 1
            elif DAMAGE in (nxt or ""):
                cases["NI_then_DAMAGE"] += 1
            else:
                cases["NI_then_OTHER"] += 1
                followers[nn] += 1
        elif nt.startswith("NI-") or nt.endswith("-NI") or ("-NI-" in nt):
            cases["NI_inside_word (syllabogram)"] += 1
            if len(ni_syll_examples) < 25:
                ni_syll_examples.append((name, t.strip()))

print("### Classification of bare 'NI' token occurrences:")
for k, n in cases.most_common():
    print(f"   {k:<40} {n}")

print("\n### Followers when NI_then_OTHER (these are ambiguous/non-quantity):")
for f, n in followers.most_common():
    print(f"   {f!r:<24} {n}")

print(f"\n### Records where NI is a FIG ideogram (NI+numeral or NI+NI): "
      f"{len(ni_ideogram_recs)}")

print("\n### Examples of NI as syllabogram inside words:")
for name, tok in ni_syll_examples:
    print(f"   {name:<12} {tok!r}")

# Now: the 'TE' token role. TE follows VIN and NI in header lines (VIN TE, NI TE).
# Is TE a commodity, an operator, or a header tag? Count TE contexts.
te_left = collections.Counter()
te_right = collections.Counter()
te_recs = set()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    name = rec.get("name") or tid
    content = [t for t in tw if isinstance(t, str) and t.strip()
               and t.strip() not in WDIV and t != "\n"]
    for i, t in enumerate(content):
        if norm_sub(t).strip() == "TE":
            te_recs.add(name)
            if i > 0:
                te_left[norm_sub(content[i - 1]).strip()] += 1
            if i + 1 < len(content):
                te_right[norm_sub(content[i + 1]).strip()] += 1

print(f"\n### 'TE' token: appears in {len(te_recs)} records")
print("   left-neighbours (top):", dict(te_left.most_common(12)))
print("   right-neighbours (top):", dict(te_right.most_common(12)))

# VIN followed by quantity vs VIN in header (VIN TE / VIN word-divider)?
vin_then_num = 0
vin_then_te = 0
vin_then_div = 0
vin_then_other = collections.Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    for i, t in enumerate(tw):
        if isinstance(t, str) and norm_sub(t).split("+")[0].split("-")[0] == "VIN" \
                and norm_sub(t).strip().startswith("VIN"):
            nxt = next_content(tw, i)
            nn = norm_sub(nxt).strip() if isinstance(nxt, str) else ""
            if nxt is None:
                continue
            if is_numeral(nxt):
                vin_then_num += 1
            elif nn == "TE":
                vin_then_te += 1
            elif DAMAGE in (nxt or ""):
                vin_then_div += 1
            else:
                vin_then_other[nn] += 1

print(f"\n### VIN-token followers: numeral={vin_then_num}, TE={vin_then_te}, "
      f"damage={vin_then_div}")
print("   other VIN followers:", dict(vin_then_other.most_common(12)))
