"""Probe scale: how many inscriptions have >= 3 distinct tokens?"""
import json
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾")
SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL", "TELA",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC",
    "RICE", "GRA-S", "HIDE", "NI",
    "BOSm", "OVISm", "OVISf", "CAPm", "CAPf",
}
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")

WL = {
    "A-TA-I-*301-WA-JA",
    "TA-NA-I-*301-U-TI-NU",
    "A-NA-TI-*301-WA-JA",
    "*301-WA",
    "*28B-NU-MA-RE",
}


def is_linA_number_char(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s):
    if s in COMMODITY_LOGOS:
        return True
    if s in WL:
        return False
    if s.startswith("*"):
        return True
    if "+" in s:
        return True
    if re.search(r"\*\d", s):
        return True
    return False


def looks_like_token(s):
    if s in WL:
        return True
    if is_logogram(s):
        return False
    if "-" in s:
        parts = s.split("-")
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))


def cls(s):
    if s in SEP_CHARS:
        return "SEP"
    if not s.strip() or s == "None":
        return "SEP"
    if re_int.fullmatch(s):
        return "INT"
    if re_frac_only.fullmatch(s):
        return "FRAC"
    if s.startswith("≈"):
        return "FRAC"
    if is_linA_number_char(s):
        return "INT"
    if is_logogram(s):
        return "LOGO"
    if looks_like_token(s):
        return "TOKEN"
    return "OTHER"


bins = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, "7+": 0}
total = 0
kept = 0
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    if not tw:
        continue
    total += 1
    tokset = set()
    for w in tw:
        s = str(w).strip()
        c = cls(s)
        if c in ("TOKEN", "LOGO"):
            tokset.add(s)
    n = len(tokset)
    if n == 0:
        continue
    if n >= 3:
        kept += 1
    if n in (1, 2, 3, 4, 5, 6):
        bins[n] += 1
    elif n >= 7:
        bins["7+"] += 1
print(f"Total non-empty: {total}")
print(f"Kept (>=3 tokens): {kept}")
print(f"Distinct-token counts: {bins}")
