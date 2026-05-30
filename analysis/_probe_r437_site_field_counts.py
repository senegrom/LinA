"""Probe: per-SITE-FIELD syllabic sign-token counts (the clean grouping).
Site field unifies HT+HTWA -> Haghia Triada, KH+KHWC -> Khania, etc.
Also show the support-type breakdown within HT (tablet vs Wa nodule) since
the Wa roundels are a distinct genre (R398) that could skew the within-site split."""
import io
import json
import re
import sys
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾")
COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC",
    "RICE", "GRA-S",
}
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
re_int = re.compile(r"^\d+$")
re_frac_only = re.compile(r"^[" + re.escape("".join(FRAC_CHARS)) + r"\s]+$")
TOKEN_WHITELIST_WITH_ASTERISK = {
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "A-NA-TI-*301-WA-JA",
    "*301-WA", "*28B-NU-MA-RE",
}


def is_linA_number_char(s):
    return any(0x10740 <= ord(ch) <= 0x1077F for ch in s)


def is_logogram(s):
    if s in COMMODITY_LOGOS:
        return True
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return False
    if s.startswith("*"):
        return True
    if "+" in s:
        return True
    if re.search(r"\*\d", s):
        return True
    if "AROM" in s and "-" in s:
        return True
    return False


def looks_like_token(s):
    if s in TOKEN_WHITELIST_WITH_ASTERISK:
        return True
    if is_logogram(s):
        return False
    if "-" in s:
        parts = s.split("-")
        return all(re_syl.fullmatch(p) for p in parts)
    return bool(re_syl.fullmatch(s))


def classify_entry(s):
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


with open(INSCR_PATH, "r", encoding="utf-8") as f:
    data = json.load(f)

sign_by_site = Counter()
word_by_site = Counter()
support_by_site = defaultdict(Counter)
# within-HT: support-type sign-token counts
prefix_re = re.compile(r"^([A-Za-z]+)")

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = str(rec.get("site") or "").strip() or "(blank)"
    support = str(rec.get("support") or "").strip() or "(none)"
    tw = rec.get("transliteratedWords") or []
    n_sign = 0
    n_word = 0
    for word in tw:
        s = str(word).strip()
        if not s:
            continue
        if classify_entry(s) == "TOKEN":
            n_word += 1
            n_sign += len(s.split("-"))
    sign_by_site[site] += n_sign
    word_by_site[site] += n_word
    support_by_site[site][support] += n_sign

print("=== PER-SITE (site field) syllabic sign-token counts ===")
print(f"  {'site':<22s}{'word-tok':>10s}{'sign-tok':>10s}")
for site, c in sign_by_site.most_common():
    print(f"  {site:<22s}{word_by_site[site]:>10d}{c:>10d}")
print()
qual = [s for s, c in sign_by_site.items() if c >= 30 and s != "(blank)"]
print("Sites with >=30 sign-tokens:", sorted(qual, key=lambda s: -sign_by_site[s]))
print()
print("=== SUPPORT-type sign-tokens within Haghia Triada ===")
for sup, c in support_by_site["Haghia Triada"].most_common():
    print(f"  {sup:<24s}{c:>8d}")
print()
print("=== SUPPORT-type sign-tokens within Khania ===")
for sup, c in support_by_site["Khania"].most_common():
    print(f"  {sup:<24s}{c:>8d}")
