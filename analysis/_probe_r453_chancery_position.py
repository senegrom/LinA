"""Probe 3: position-in-ledger analysis. Is *324-DI-RA in the total/footer slot
(chancery) or the line-item slot (commodity/recipient)? Compare to KU-RO/KI-RO/SA-RA2."""
from __future__ import annotations
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
INSCR = json.loads(DATA.read_text(encoding="utf-8"))

SUBSCRIPT_MAP = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
def norm_sign(s): return "".join(SUBSCRIPT_MAP.get(c, c) for c in s)
DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈"}

def clean_with_breaks(rec):
    """Keep line-break markers so we can see structure; return list with '\\n' kept."""
    out = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s == "\n":
            out.append("\n"); continue
        ns = norm_sign(s)
        if not ns or ns in SEP:
            continue
        out.append(ns)
    return out

def clean(rec):
    return [t for t in clean_with_breaks(rec) if t != "\n"]

def is_num(s):
    s = (s or "").strip()
    if not s or s in SEP: return False
    if re.search(r"[A-Za-z]", s): return False
    if re.match(r"^\d+$", s): return True
    for c in s:
        if 0x10740 <= ord(c) <= 0x1077F and c != DAMAGE:
            try: unicodedata.numeric(c); return True
            except (ValueError, TypeError): pass
    if any(c in "¹²³⁴⁵⁶⁷⁸⁹⁰⁄⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾" for c in s): return True
    return False

def position_profile(target):
    """For each non-numeral target token, record where it sits among the
    non-numeral 'word' slots of its inscription: first / last / medial,
    and whether KU-RO appears in the same inscription and at what relative pos."""
    rows = []
    for k, e in INSCR.items():
        toks = clean(e)
        # word slots = non-numeral tokens
        words = [(i, t) for i, t in enumerate(toks) if not is_num(t)]
        wtoks = [t for _, t in words]
        if target not in wtoks:
            continue
        # index among word slots
        widx = [i for i, t in enumerate(wtoks) if t == target]
        nwords = len(wtoks)
        has_kuro = "KU-RO" in wtoks
        has_kiro = "KI-RO" in wtoks
        kuro_idx = [i for i, t in enumerate(wtoks) if t == "KU-RO"]
        for wi in widx:
            pos = ("FIRST" if wi == 0 else "LAST" if wi == nwords - 1 else "MEDIAL")
            # adjacency to KU-RO at the *token* level
            rows.append({
                "id": k, "word_pos": wi, "n_words": nwords, "pos": pos,
                "has_kuro": has_kuro, "has_kiro": has_kiro,
                "kuro_word_idx": kuro_idx,
            })
    return rows

def adjacency_to(target, others):
    """Count how often `target` token is immediately adjacent (prev or next, at
    token level ignoring numerals between? no -- raw token level) to any of `others`."""
    adj = Counter()
    same_tablet = Counter()
    for k, e in INSCR.items():
        toks = clean(e)
        # raw adjacency
        for j, t in enumerate(toks):
            if t != target: continue
            prv = toks[j-1] if j-1 >= 0 else None
            nxt = toks[j+1] if j+1 < len(toks) else None
            for o in others:
                if prv == o: adj[o] += 1
                if nxt == o: adj[o] += 1
        # same-tablet co-occurrence
        S = set(toks)
        if target in S:
            for o in others:
                if o in S: same_tablet[o] += 1
    return adj, same_tablet

CHANCERY_REF = ["KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "A-DU"]

print("=" * 72)
print("POSITION PROFILE: where does the token sit in the ledger word-sequence?")
print("(FIRST=opening/header slot, LAST=footer/total slot, MEDIAL=line-item)")
print("=" * 72)
for tgt in ["*324-DI-RA", "KU-RO", "KI-RO", "SA-RA2", "A-DU", "PA-DE",
            "DI-NA-U", "*306-TU", "QE-PU", "TA-I-AROM", "DA-QE-RA"]:
    rows = position_profile(tgt)
    if not rows:
        print(f"\n{tgt}: (no attestations)"); continue
    posc = Counter(r["pos"] for r in rows)
    n = len(rows)
    nkuro = sum(1 for r in rows if r["has_kuro"])
    print(f"\n{tgt}  (n={n} attest)")
    print(f"   position: FIRST={posc['FIRST']} MEDIAL={posc['MEDIAL']} LAST={posc['LAST']}")
    print(f"   in same inscription as KU-RO: {nkuro}/{n}")
    for r in rows:
        print(f"      {r['id']:8} wordpos {r['word_pos']+1}/{r['n_words']} -> {r['pos']:6} "
              f"(KU-RO@words {[i+1 for i in r['kuro_word_idx']]})")

print("\n" + "=" * 72)
print("ADJACENCY of *324-DI-RA to chancery terms + neighbours")
print("=" * 72)
adj, same = adjacency_to("*324-DI-RA", CHANCERY_REF + ["PA-DE", "DI-NA-U", "*306-TU",
                                                        "QE-PU", "TA-I-AROM", "SI-DA-RE", "A-RU"])
print("immediate token-adjacency counts:", dict(adj) or "(none)")
print("same-tablet co-occurrence counts:", dict(same))

# Where is KU-RO relative to *324-DI-RA? Always after (footer)?
print("\n" + "=" * 72)
print("KU-RO RELATIVE POSITION to *324-DI-RA within each tablet")
print("=" * 72)
for k, e in INSCR.items():
    toks = clean(e)
    if "*324-DI-RA" not in toks: continue
    words = [t for t in toks if not is_num(t)]
    di = words.index("*324-DI-RA") if "*324-DI-RA" in words else -1
    ki = words.index("KU-RO") if "KU-RO" in words else -1
    rel = "KU-RO AFTER (footer)" if ki > di else ("KU-RO BEFORE" if 0 <= ki < di else "no KU-RO")
    print(f"   {k}: *324-DI-RA at word {di+1}, KU-RO at word {ki+1}  -> {rel}")
