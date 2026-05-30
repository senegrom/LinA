"""Probe: confirm the claimed substrate-identification tokens exist in the corpus
and report their corpus frequency + sign-split.  Reuses the R432 loader."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"

STRUCTURAL_LITERAL = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "≈", "?", " "}


def is_syllabic_only(token: str) -> bool:
    if not token:
        return False
    for c in token:
        if c == "-":
            continue
        if c.isdigit():
            continue
        if "₀" <= c <= "₉":
            continue
        if c.isalpha() and c.isupper() and ord(c) < 128:
            continue
        return False
    return True


def is_syllabic_mixed(token: str) -> bool:
    if "*" not in token:
        return False
    parts = token.split("-")
    if len(parts) < 3:
        return False
    has_syl = False
    has_star = False
    for p in parts:
        if not p:
            continue
        if p.startswith("*"):
            has_star = True
            continue
        if is_syllabic_only(p):
            has_syl = True
    return has_syl and has_star


def harvest():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    freq = Counter()
    for e in data.values():
        for ww in (e.get("transliteratedWords") or []):
            if not isinstance(ww, str):
                continue
            ws = ww.strip()
            if not ws or ws in STRUCTURAL_LITERAL:
                continue
            if is_syllabic_only(ws) or is_syllabic_mixed(ws):
                freq[ws] += 1
    return freq, data


CLAIMS = [
    "JA-SA-SA-RA-ME", "I-PI-NA-MA", "SI-RU-TE", "MI-NU-TE", "I-DA-MA-TE",
    "JA-DI-KI-TU", "DI-KI-TE", "DI-KI-TU", "A-TA-NA-JE", "A-TA-NA",
    "PA-I-TO", "U-MI-NA-SI", "SE-TO-I-JA", "SU-KI-RI-TA", "I-DA",
    "KA-NA-KO", "PA-TA-NE", "KU-PA3-NU", "KU-PA₃-NU", "KI-RE-TA-NA",
    "MA-RU", "KU-NI-SU", "PA-RO-SU", "I-DU-NE-SI",
]


def main():
    freq, data = harvest()
    print(f"corpus syllabic types: {len(freq)}  total tokens: {sum(freq.values())}")
    print()
    for t in CLAIMS:
        c = freq.get(t, 0)
        # try subscript-normalised alt
        alt = t.replace("3", "₃").replace("2", "₂")
        ca = freq.get(alt, 0)
        print(f"  {t:<22s} freq={c:<4d}  altform({alt})={ca}")
    # also: any token containing PA3 / PA₃ patterns
    print()
    print("Tokens containing 'KU-PA':")
    for t in sorted(freq):
        if t.startswith("KU-PA"):
            print(f"    {t:<22s} {freq[t]}")
    print("Tokens containing 'A-TA-NA':")
    for t in sorted(freq):
        if "A-TA-NA" in t:
            print(f"    {t:<22s} {freq[t]}")
    print("Tokens containing 'DI-KI':")
    for t in sorted(freq):
        if "DI-KI" in t:
            print(f"    {t:<22s} {freq[t]}")
    print("Tokens containing 'KA-NA':")
    for t in sorted(freq):
        if "KA-NA" in t:
            print(f"    {t:<22s} {freq[t]}")
    # KA-NA-KO might be logographic / appear in raw (all-words) freq, not just syllabic
    rawf = Counter()
    for e in data.values():
        for ww in (e.get("transliteratedWords") or []):
            if isinstance(ww, str) and ww.strip():
                rawf[ww.strip()] += 1
    print("RAW (all-word) freq for tricky claims:")
    for t in ["KA-NA-KO", "DI-KI-TE", "DI-KI-TU", "KU-PA3-NU", "MA+RU", "MA-RU"]:
        print(f"    {t:<14s} raw={rawf.get(t,0)}")


if __name__ == "__main__":
    main()
