"""Probe: site-code distribution. Compare 'site' field vs the ID-prefix on 'name'.
Determine the per-site syllabic-sign-token counts to know which sites qualify (>=30)."""
import io
import json
import re
import sys
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

INSCR_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

# --- token classification (R411/R418 logic) ---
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

# 1. site-field distribution
site_field = Counter()
# 2. ID-prefix distribution (letters before first digit in 'name')
prefix_re = re.compile(r"^([A-Za-z]+)")
prefix_cnt = Counter()
# cross-tab: prefix -> site field
prefix_to_site = defaultdict(Counter)

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    site = str(rec.get("site") or "")
    site_field[site] += 1
    name = str(rec.get("name") or tid)
    m = prefix_re.match(name)
    pref = m.group(1).upper() if m else "?"
    prefix_cnt[pref] += 1
    prefix_to_site[pref][site] += 1

print("=== 'site' FIELD distribution (record counts) ===")
for s, c in site_field.most_common():
    print(f"  {c:>5d}  {s}")
print()

print("=== ID-PREFIX distribution (record counts) ===")
for p, c in prefix_cnt.most_common():
    print(f"  {c:>5d}  {p}")
print()

print("=== PREFIX -> site field cross-tab (top mapping) ===")
for p, c in prefix_cnt.most_common(20):
    sites = prefix_to_site[p]
    top = sites.most_common(3)
    print(f"  {p:<6s} (n={c}): {top}")
print()

# Now: per-prefix syllabic-sign-TOKEN counts (sign occurrences in syllabic stream)
sign_tokens_by_prefix = Counter()       # count of sign occurrences
word_tokens_by_prefix = Counter()       # count of TOKEN words
for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    name = str(rec.get("name") or tid)
    m = prefix_re.match(name)
    pref = m.group(1).upper() if m else "?"
    tw = rec.get("transliteratedWords") or []
    for word in tw:
        s = str(word).strip()
        if not s:
            continue
        if classify_entry(s) == "TOKEN":
            signs = s.split("-")
            word_tokens_by_prefix[pref] += 1
            sign_tokens_by_prefix[pref] += len(signs)

print("=== PER-PREFIX syllabic SIGN-token counts (sign occurrences) ===")
print(f"  {'prefix':<8s}{'word-tokens':>12s}{'sign-tokens':>12s}")
for p, c in sign_tokens_by_prefix.most_common():
    print(f"  {p:<8s}{word_tokens_by_prefix[p]:>12d}{c:>12d}")
print()
qualifying = [p for p, c in sign_tokens_by_prefix.items() if c >= 30]
print("Prefixes with >=30 sign-tokens:", sorted(qualifying, key=lambda p: -sign_tokens_by_prefix[p]))
