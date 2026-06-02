"""Probe: characterise the ANONYMOUS-census tablets (VIR counts, NO PN heads)
to set up the census-vs-ration contrast. Also tally how the named-allocation
entries split: PN-carries-numeral-directly vs PN->COMM->numeral (KH7a type)."""
import collections
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

SITE_SHORT = {
    "Haghia Triada": "HT", "Khania": "KH", "Phaistos": "PH", "Knossos": "KN",
    "Zakros": "ZA", "Palaikastro": "PK", "Malia": "MA", "Thera": "TH",
}
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
DAMAGE = "\U0001076b"
WS = {"", "\n", "𐄁", "—", "–", "\U00010101", "\U00010100", "\U00010102",
      "·", "・", "[", "]"}
NUM_RE = re.compile(r"^\d+$")
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
AB_SYLL = {
    "A", "E", "I", "O", "U", "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU",
    "JO", "JI", "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU", "QA", "QE",
    "QI", "QO", "RA", "RE", "RI", "RO", "RU", "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU", "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO",
    "ZU", "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "A2", "AI", "AU",
}
CHANCERY = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-RO-TU"}


def norm_sub(t):
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_numeral(s):
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈") or re.match(r"^\.\d+$", s):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


def is_vir_token(tok):
    t = norm_sub(tok)
    return "VIR" in re.split(r"[\-\+]", t) or t.startswith("VIR")


def is_pn_like(tok):
    t = norm_sub(tok).strip()
    if not t or t in CHANCERY or "+" in t:
        return False
    units = t.split("-")
    return all(u in AB_SYLL for u in units) and len(units) >= 2


# Find all tablets carrying a VIR token; classify each as:
#  named (>=1 PN adjacent to a VIR/comm) vs anonymous (VIR counts, no PN heads).
vir_tablets = []
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
    if not any(is_vir_token(t) for t in tw if t):
        continue
    seq = [t for t in tw if t and t != DAMAGE]
    pns = [t for t in seq if is_pn_like(t)]
    vir_count = sum(1 for t in seq if is_vir_token(t))
    site = (rec.get("site") or "").strip()
    vir_tablets.append((tid, SITE_SHORT.get(site, site[:4]),
                        rec.get("scribe") or "", len(pns), vir_count, pns[:6]))

print(f"Total tablets with a VIR token: {len(vir_tablets)}")
print()
print("VIR tablets WITH PN heads (potential named-ration):")
for tid, site, sc, npn, nvir, pns in sorted(vir_tablets, key=lambda x: -x[3]):
    if npn >= 1:
        print(f"  {tid:10s} @{site:4s} [{sc:14s}] #PN={npn} #VIR={nvir}  {pns}")
print()
print("VIR tablets with NO PN heads (anonymous census):")
anon = [v for v in vir_tablets if v[3] == 0]
print(f"  count={len(anon)}")
for tid, site, sc, npn, nvir, pns in sorted(anon, key=lambda x: x[1]):
    print(f"  {tid:10s} @{site:4s} [{sc:14s}] #VIR={nvir}")
print()
by_site_named = collections.Counter(v[1] for v in vir_tablets if v[3] >= 1)
by_site_anon = collections.Counter(v[1] for v in vir_tablets if v[3] == 0)
print("VIR-tablet named-vs-anon by site:")
for s in sorted(set(list(by_site_named) + list(by_site_anon))):
    print(f"  {s:4s}: named={by_site_named.get(s,0):3d}  anon={by_site_anon.get(s,0):3d}")
