"""Probe 2: pin down the M/F GLYPH encoding and logographic-vs-syllabic split.

Questions:
 (1) For *21M/*21F/*22M/*22F/*23M and CAPm/BOSm, what are the underlying
     codepoints in `words`?  Is M/F a distinct codepoint, a ligature, or a
     transliteration convention with NO separate glyph?
 (2) Which animal-tag tokens are LOGOGRAPHIC (standalone sign, numeral-adjacent,
     a counted commodity) vs SYLLABIC (the sign used phonetically inside a
     word/name)?  *21/*22 are ALSO syllabograms -- this is the R464 trap.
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

WORD_DIV = "\U00010101"
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")

# All animal-related tags (logogram bases + M/F variants).
ANIMAL_BASES = ["OVIS", "CAP", "SUS", "BOS", "EQU"]
STAR_ANIMAL = ["*21", "*22", "*23", "*24", "*25", "*26", "*27", "*28"]


def tw_of(r):
    return [str(t) for t in (r.get("transliteratedWords") or [])]


def words_of(r):
    return [str(t) for t in (r.get("words") or [])]


# Align transliteratedWords with words index-by-index where lengths match.
print("=" * 72)
print("GLYPH ALIGNMENT: M/F tokens -> their codepoints (where tw and words align)")
print("=" * 72)
glyph_for_token = collections.defaultdict(collections.Counter)
align_ok = 0
align_bad = 0
for tid, r in data.items():
    if not isinstance(r, dict):
        continue
    tw = tw_of(r)
    wd = words_of(r)
    if len(tw) != len(wd):
        align_bad += 1
        continue
    align_ok += 1
    for tok, gl in zip(tw, wd):
        ts = tok.strip()
        if re.search(r"(OVIS|CAP|SUS|BOS|EQU|\*2[1-8])", ts):
            glyph_for_token[ts][gl] += 1
print(f"records where len(tw)==len(words): {align_ok}; mismatched: {align_bad}")
print()
for tok in sorted(glyph_for_token):
    for gl, n in glyph_for_token[tok].most_common():
        cps = " ".join(f"U+{ord(c):04X}" for c in gl)
        print(f"  {tok!r:28s} -> {gl!r:12s} x{n}  [{cps}]")
print()

# Focus: the pure M/F logogram glyphs. Compare *21M vs *21F vs CAPm vs CAP.
print("=" * 72)
print("CORE M/F GLYPHS (isolate the male/female-bearing standalone logograms):")
print("=" * 72)
for tok in ("*21M", "*21F", "*22M", "*22F", "*23M", "CAP", "CAPm+KU",
            "GRA+BOSm", "OVISm", "OVISf"):
    if tok in glyph_for_token:
        for gl, n in glyph_for_token[tok].most_common():
            cps = " ".join(f"U+{ord(c):04X}" for c in gl)
            print(f"  {tok!r:14s} = {gl!r:10s} [{cps}] x{n}")
    else:
        print(f"  {tok!r:14s} = (not attested)")
print()

# LOGOGRAPHIC vs SYLLABIC classification.
# A token is LOGOGRAPHIC-animal if the animal tag is the WHOLE token (e.g. 'CAP',
# '*21M', '*22F') or an ideographic ligature ('CAPm+KU','GRA+BOSm'); it is
# SYLLABIC if the *21/*22 sign sits inside a hyphenated word (e.g. 'NA-*21F-NE').
print("=" * 72)
print("LOGOGRAPHIC vs SYLLABIC use of animal/sex tags:")
print("=" * 72)


def classify_use(ts):
    # strip damage / brackets
    core = ts.replace(DAMAGE, "").strip()
    # whole-token animal logogram?
    if re.fullmatch(r"\*2[1-8][MF]?", core):
        return "LOGO-standalone"
    if re.fullmatch(r"(OVIS|CAP|SUS|BOS|EQU)[mf]?", core):
        return "LOGO-standalone"
    # ligature with '+': ideographic ligature (CAPm+KU, GRA+BOSm)
    if "+" in core and re.search(r"(OVIS|CAP|SUS|BOS|EQU|\*2[1-8])", core.split("+")[0] + core.split("+")[1] if len(core.split("+"))>1 else core):
        return "LOGO-ligature"
    # hyphenated multi-sign word containing the tag -> syllabic
    if "-" in core:
        return "SYLLABIC-in-word"
    return "OTHER"


use_counter = collections.Counter()
examples = collections.defaultdict(list)
for tid, r in data.items():
    if not isinstance(r, dict):
        continue
    for tok in tw_of(r):
        ts = tok.strip()
        if not re.search(r"(OVIS|CAP|SUS|BOS|EQU|\*2[1-8])", ts):
            continue
        u = classify_use(ts)
        use_counter[u] += 1
        if len(examples[u]) < 14:
            examples[u].append((ts, tid))

for u, n in use_counter.most_common():
    print(f"  {u:20s} {n}")
    for ts, tid in examples[u]:
        print(f"        {ts!r:32s} @{tid}")
print()
print("DONE PROBE 2")
