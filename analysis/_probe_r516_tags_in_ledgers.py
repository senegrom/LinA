#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 2 for R516: for each SINGLE-SIGN Wa category tag, how does that exact
sign-token behave on the HT (and wider) TABLET LEDGERS?

Key distinctions to extract per tag-sign T:
  (A) does T appear as a STANDALONE token on a ledger, immediately FOLLOWED BY A
      NUMERAL? -> that is a COMMODITY/COUNT-UNIT context (R440) -- the tag would
      then plausibly denote a measured commodity class.
  (B) does T appear FUSED to a commodity logogram (T+GRA, GRA+T, OLE+T...)?
      -> commodity classifier context.
  (C) does T appear only as a CONSTITUENT of multi-sign WORDS (e.g. KU inside
      KU-PA3-NU, KU-RO)? -> that is phonetic word-building, NOT a denotation of
      the bare tag (a homophony accident).
  (D) is T a recognised TRANSACTION/HEADER term (KU-RO total, KI-RO deficit,
      PO-TO-KU-RO grand total, SA-RA2, etc.)?

This tells us whether a Wa bare tag (KU, SI, RO, ...) has any COMMODITY referent
elsewhere in the same admin system, vs being a pure index symbol.
"""
import sys, json, re, unicodedata
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.load(open(PATH, encoding="utf-8"))

# ---- numeral guard (R487/R501 convention) --------------------------------
DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈", "|", ":"}
FRAC = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
SUB = set("₀₁₂₃₄₅₆₇₈₉")
SUBMAP = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")

def _aeg_num(c):
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c); return True
    except (ValueError, TypeError):
        return False

def is_numeral(s):
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s) or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(_aeg_num(c) for c in s):
        return True
    if any(c in FRAC for c in s) or "⁄" in s:
        return True
    if re.match(r"^\.\d+$", s):
        return True
    if s and all(c in SUB for c in s):
        return True
    return False

def norm(s):
    return "".join(SUBMAP.get(c, c) for c in s)

def toks(rec):
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])]

def split_signs(tok):
    return [p.strip("[]()?'\" ") for p in re.split(r"[\-\+]", tok)
            if p.strip("[]()?'\" ")]

# The single-sign Wa category tags from R464 (the big ones + the smaller single-
# sign blocks). *301 handled by R487; included for completeness.
WA_TAGS = ["*301", "KU", "KA", "SI", "RO", "ZE", "TE", "I", "TA", "A", "O", "DA"]

# commodity logograms (R464 + R501 union)
COMMOD = {
    "GRA","VIN","VINb","OLE","CYP","OLIV","OLIVb","VIR","FIC","VAS","VS","TEL",
    "TELA","BOS","BOSm","BOSf","OVIS","OVISm","OVISf","SUS","SUSm","SUSf","CAP",
    "CAPm","CAPf","EQU","FAR","LANA","AROM","CROC","HIDE","AES","AUR","ARG","MUL",
    "HORD","OLEA","GAL","NI",
}
def is_commod(s):
    n = norm(s)
    if n in COMMOD:
        return True
    # OLE+X / GRA+X style fused-commodity
    if re.match(r"^(OLE|GRA|VIN|TELA|CYP|OLIV)\b", n):
        return True
    return False

# transaction/header terms
HEADERS = {"KU-RO","KI-RO","PO-TO-KU-RO","SA-RA2","SA-RA₂","KU-PA3-NU","KU-PA₃-NU"}

print("="*78)
print("Per-Wa-tag behaviour across the NON-Wa corpus (ledgers etc.)")
print("="*78)

# build per-sign tallies over the whole corpus EXCLUDING Wa nodules
for T in WA_TAGS:
    bare_total = 0          # token == T anywhere (non-Wa)
    bare_numadj = 0         # bare T followed by numeral
    bare_on_ledger = 0      # bare T on tablet/roundel support
    bare_ledger_numadj = 0
    fused_commod = Counter()# T fused to a commodity (token forms)
    word_member = Counter() # multi-sign words containing T as constituent
    header_member = 0
    docs_bare = set()
    docs_word = set()
    example_bare = []
    for tid, rec in raw.items():
        if not isinstance(rec, dict) or tid.startswith("HTWa"):
            continue
        tk = toks(rec)
        sup = (rec.get("support") or "").lower()
        is_ledger = ("tablet" in sup or "roundel" in sup or "lames" in sup
                     or "bar" in sup)
        for i, t in enumerate(tk):
            if t in SEP:
                continue
            # exact bare match (with subscript-normalisation safety)
            if t == T or norm(t) == T:
                bare_total += 1
                docs_bare.add(tid)
                # next non-sep token
                j = i + 1
                while j < len(tk) and (not tk[j] or tk[j] in SEP):
                    j += 1
                nxt = tk[j] if j < len(tk) else ""
                if is_numeral(nxt):
                    bare_numadj += 1
                if is_ledger:
                    bare_on_ledger += 1
                    if is_numeral(nxt):
                        bare_ledger_numadj += 1
                if len(example_bare) < 6:
                    example_bare.append((tid, sup[:12], nxt))
                continue
            # fused-commodity form: token contains T as a part AND a commodity
            parts = split_signs(t)
            if (T in parts or any(norm(p) == T for p in parts)):
                if "+" in t and any(is_commod(p) for p in parts):
                    fused_commod[t] += 1
                elif "-" in t or "+" in t:
                    # multi-sign word containing T as a constituent
                    word_member[t] += 1
                    docs_word.add(tid)
                    if norm(t) in {norm(h) for h in HEADERS}:
                        header_member += 1
    print(f"\n--- TAG  {T!r} ---")
    print(f"  BARE token == {T!r} (non-Wa corpus) : {bare_total}  in {len(docs_bare)} docs")
    print(f"     of which on a LEDGER support      : {bare_on_ledger}")
    print(f"     bare + immediately a NUMERAL      : {bare_numadj}  (on ledger: {bare_ledger_numadj})")
    if example_bare:
        print(f"     bare examples (tid, support, next): {example_bare}")
    print(f"  FUSED to a commodity logogram        : {sum(fused_commod.values())}  forms={dict(fused_commod.most_common(6))}")
    print(f"  CONSTITUENT of multi-sign WORDS      : {sum(word_member.values())} occ / {len(word_member)} word-types / {len(docs_word)} docs")
    if word_member:
        print(f"     top word-types                    : {dict(word_member.most_common(8))}")
    print(f"     of those, recognised HEADER terms  : {header_member}")
