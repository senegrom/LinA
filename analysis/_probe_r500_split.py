"""R500 probe: verify the ADMIN/CULT support partition and gauge corpus sizes.

Builds the support split exactly as R425 (support_class), then reports:
  - how each raw support string maps to admin/cult/other
  - inscription counts & token counts per register
  - the CULT corpus inventory (it is small -> small-N hedge)
  - sanity check on the R464 numeral pitfall (RA2 etc. must survive cleaning)
"""
from __future__ import annotations
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

# --- support classification (VERBATIM semantics from R423/R425) -----------
ADMIN_SUPPORTS = {
    "tablet", "nodule", "roundel", "sealing", "noduli", "label",
    "lames (short thin tablet)", "3-sided bar", "4-sided bar",
    "medallion", "crescent", "dome", "flat-based",
}
CULT_SUPPORTS = {
    "stone vessel", "clay vessel", "stone object", "metal object",
    "inked inscription", "architecture", "graffito", "ivory object",
    "loom weight", "triton", "stone table", "ladle", "altar", "pithos",
    "stone cup", "stone bowl", "stone ladle", "votive",
}


def support_class(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if sup in ADMIN_SUPPORTS:
        return "admin"
    if sup in CULT_SUPPORTS:
        return "cult"
    if any(k in sup for k in ("tablet", "nodule", "roundel", "seal", "label", "bar")):
        return "admin"
    if any(k in sup for k in ("vessel", "vase", "stone", "metal", "vask",
                              "inked", "graffit", "ivory", "loom", "triton",
                              "object", "cup", "bowl", "ladle", "altar",
                              "pithos", "archit")):
        return "cult"
    return "other"


# --- numeral / token helpers (R464-safe) ----------------------------------
SEP_CHARS = {"", "\n", "\U0001076b", "\U00010101", "\U00010100", "\U00010102",
             "—", "–", "?", "𐄁", "[", "]", "・", "·", "𐄂", "|", ":"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
AEGEAN_SEP_CODEPOINTS = {0x10100, 0x10101, 0x10102}


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if all(ord(c) in AEGEAN_SEP_CODEPOINTS for c in s):
        return False
    if s.isdigit():
        return True
    if re.match(r"^\d+([/⁄.]\d+)?$", s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F and ord(c) not in AEGEAN_SEP_CODEPOINTS
           for c in s):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈") or s.startswith("."):
        return True
    if "mina" in s.lower():
        return True
    return False


# --- 1. support-string -> class map ---------------------------------------
raw_map = defaultdict(lambda: [Counter(), 0])  # support -> (class counter, total)
cls_counts = Counter()
for rec in INSCR.values():
    if not isinstance(rec, dict):
        continue
    sup = (rec.get("support") or "").strip()
    cls = support_class(rec)
    raw_map[sup][0][cls] += 1
    raw_map[sup][1] += 1
    cls_counts[cls] += 1

print("=" * 70)
print("SUPPORT STRING -> REGISTER CLASS")
print("=" * 70)
for sup, (cc, tot) in sorted(raw_map.items(), key=lambda kv: -kv[1][1]):
    cls = cc.most_common(1)[0][0]
    print(f"  {sup or '(empty)':30s} -> {cls:6s}  n={tot}")
print(f"\nINSCRIPTION COUNTS by class: {dict(cls_counts)}")

# --- 2. per-register token type / token counts -----------------------------
reg_types = defaultdict(set)
reg_tokens = Counter()
reg_inscr = Counter()
for rec in INSCR.values():
    if not isinstance(rec, dict):
        continue
    cls = support_class(rec)
    if cls == "other":
        continue
    reg_inscr[cls] += 1
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s or s in SEP_CHARS or is_numeral(s):
            continue
        reg_types[cls].add(s)
        reg_tokens[cls] += 1

print("\n" + "=" * 70)
print("CONTENT TOKENS (numerals/separators stripped, R464-safe)")
print("=" * 70)
for cls in ("admin", "cult"):
    print(f"  {cls:6s}: {reg_inscr[cls]:5d} inscriptions, "
          f"{reg_tokens[cls]:6d} content tokens, "
          f"{len(reg_types[cls]):5d} distinct types")

shared = reg_types["admin"] & reg_types["cult"]
print(f"\n  SHARED types (raw, pre-cleaning of variants): {len(shared)}")
print(f"  ADMIN-only: {len(reg_types['admin'] - reg_types['cult'])}")
print(f"  CULT-only : {len(reg_types['cult'] - reg_types['admin'])}")

# --- 3. CULT corpus inventory (small-N hedge) ------------------------------
print("\n" + "=" * 70)
print("CULT CORPUS INVENTORY (by support, by site)")
print("=" * 70)
cult_sup = Counter()
cult_site = Counter()
for rec in INSCR.values():
    if not isinstance(rec, dict):
        continue
    if support_class(rec) == "cult":
        cult_sup[(rec.get("support") or "").strip()] += 1
        cult_site[(rec.get("site") or "").strip()] += 1
print("  by support:", cult_sup.most_common())
print("  by site   :", cult_site.most_common())

# --- 4. R464 sanity: syllabic subscript tokens must NOT be stripped --------
print("\n" + "=" * 70)
print("R464 SANITY: these must be is_numeral()==False (kept as types)")
print("=" * 70)
for s in ["RA2", "RA₂", "SA-RA₂", "PA3", "*301", "*23M", "KU-RO", "197", "₂", "²", "¹⁄₂"]:
    print(f"  {s:10s} is_numeral={is_numeral(s)}")
