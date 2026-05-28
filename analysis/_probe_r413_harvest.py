"""Probe: harvest ALL libation-formula inscriptions corpus-wide and
inspect ordered token sequences + which variant tokens actually appear."""
from __future__ import annotations
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

SEP = {"𐄁", "—", "≈", "", "\n", "·", "|", ":"}
NUM_RE = re.compile(r"^\d+$")


def is_num(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s):
        return True
    return False


def is_sep(s: str) -> bool:
    return s in SEP


def clean_seq(tw):
    out = []
    for t in tw:
        if not isinstance(t, str):
            continue
        s = t.strip()
        if is_sep(s) or is_num(s):
            continue
        out.append(s)
    return out


# Slot family membership by REGEX/prefix families (from R385/R387/R400)
# We want to discover which actual surface tokens are present, so first
# collect by loose family matching.
FAMILY_PATS = {
    "S1_HEAD": [r"^[AJ]?-?TA-I-\*301", r"^[AJ]?-?NA-TI-\*301", r"^TA-NA-I-\*301",
                r"\*301-WA", r"^A-TA-I-U-JA$", r"^JA-TA-I-U-JA$"],
    "S2_DEITY": [r"SA-SA-RA"],  # JA/A/I-DA-SA-SA-RA-ME etc
    "S3_UNAKA": [r"U-NA-KA", r"U-NA-RU-KA", r"KA-NA-SI"],
    "S4_IPINA": [r"^I-PI", r"PI-PI-TU-NA"],
    "S5_SIRUTE": [r"^SI-RU"],
    "S6_TANARATE": [r"TA-NA-RA-TE"],
    "TOPONYM": [r"DI-KI-T", r"^I-DA", r"RU-KI-TO", r"U-MI-NA-SI"],
}
fam_compiled = {k: [re.compile(p) for p in v] for k, v in FAMILY_PATS.items()}


def fam_of(tok):
    hits = []
    for fam, pats in fam_compiled.items():
        if any(p.search(tok) for p in pats):
            hits.append(fam)
    return hits


# Discover surface tokens per family across the WHOLE corpus
fam_tokens = defaultdict(Counter)
for k, e in INSCR.items():
    seq = clean_seq(e.get("transliteratedWords") or [])
    for t in seq:
        for fam in fam_of(t):
            fam_tokens[fam][t] += 1

print("=== SURFACE TOKENS PER FAMILY (whole corpus) ===")
for fam in ["S1_HEAD", "S2_DEITY", "S3_UNAKA", "S4_IPINA", "S5_SIRUTE",
            "S6_TANARATE", "TOPONYM"]:
    print(f"\n--- {fam} ---")
    for tok, c in fam_tokens[fam].most_common():
        print(f"   {tok:<30s} {c}")

# Now: which inscriptions contain >=2 of the 5 CORE families (S1..S5 + S6)?
CORE_FAMS = ["S1_HEAD", "S2_DEITY", "S3_UNAKA", "S4_IPINA", "S5_SIRUTE", "S6_TANARATE"]
print("\n\n=== LIBATION INSCRIPTIONS (>=2 core families) ===")
lib_ins = []
for k, e in INSCR.items():
    seq = clean_seq(e.get("transliteratedWords") or [])
    fams_present = set()
    for t in seq:
        for fam in fam_of(t):
            if fam in CORE_FAMS:
                fams_present.add(fam)
    if len(fams_present) >= 2:
        lib_ins.append((k, e.get("site"), e.get("support"), seq, fams_present))

print(f"N libation inscriptions (>=2 core families): {len(lib_ins)}")
for k, site, sup, seq, fams in sorted(lib_ins, key=lambda x: (x[1] or "", x[0])):
    print(f"\n{k}  [{site}/{sup}]  fams={sorted(fams)}")
    print(f"   seq: {seq}")
