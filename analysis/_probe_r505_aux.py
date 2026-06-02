#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Auxiliary probes for R505 denotation tests:
(1) O-homophony: does 'O' / 'o' appear as a syllabogram segment inside multi-sign words?
(2) site/support null baseline: Khania-roundel share of ALL content tokens.
(3) check which *4NN signs have a distinct Unicode vessel-pictograph glyph vs none.
(4) *164/*322 segment appearances inside words (id-confusion check).
(5) GAL=helmet: any numeral/quantity ever? any non-roundel attestation?
(6) co-text PN test for the roundel-bound singles."""
import sys, json, re, collections, unicodedata
from pathlib import Path
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
raw = json.load(open(DATA, encoding="utf-8"))
SUBMAP = {"₀":"0","₁":"1","₂":"2","₃":"3","₄":"4","₅":"5","₆":"6","₇":"7","₈":"8","₉":"9"}
DAMAGE = "\U0001076b"
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102", "—", "–",
       "?", "𐄁", "[", "]", "・", "·", " ", "≈", "[ ]"}
def norm(s): return "".join(SUBMAP.get(c, c) for c in s)
def clean(rec):
    return [norm(t.strip()) for t in (rec.get("transliteratedWords") or [])
            if isinstance(t, str) and t.strip() and t.strip() not in SEP]
def segs(tok): return [p for p in re.split(r"[-+]", tok) if p]

# (1) O-homophony
print("="*80)
print("(1) 'O' as a SEGMENT inside multi-sign words (homophony with syllabogram o)")
print("="*80)
o_word_hits = collections.Counter()
o_solo = 0
for rid, rec in raw.items():
    if not isinstance(rec, dict): continue
    for t in clean(rec):
        sg = segs(t)
        if "O" in sg:
            if t == "O":
                o_solo += 1
            else:
                o_word_hits[t] += 1
print(f"  'O' standalone token: {o_solo}")
print(f"  'O' as a segment inside a larger token: {sum(o_word_hits.values())} occ, "
      f"{len(o_word_hits)} types")
for t, c in o_word_hits.most_common(30):
    print(f"      {t}: {c}")

# (2) Khania-roundel baseline
print("\n" + "="*80)
print("(2) NULL baseline: Khania-roundel share of ALL content tokens")
print("="*80)
n_all = 0; n_kh_roundel = 0; n_roundel = 0; n_khania = 0
for rid, rec in raw.items():
    if not isinstance(rec, dict): continue
    sup = rec.get("support"); site = rec.get("site")
    toks = clean(rec)
    for t in toks:
        n_all += 1
        if sup == "Roundel": n_roundel += 1
        if site == "Khania": n_khania += 1
        if sup == "Roundel" and site == "Khania": n_kh_roundel += 1
print(f"  all content tokens: {n_all}")
print(f"  on a Roundel: {n_roundel} ({100*n_roundel/n_all:.1f}%)")
print(f"  at Khania: {n_khania} ({100*n_khania/n_all:.1f}%)")
print(f"  Khania-roundel: {n_kh_roundel} ({100*n_kh_roundel/n_all:.1f}%)  <-- baseline rate")

# (3) which *4NN-VS signs have a distinct vessel glyph
print("\n" + "="*80)
print("(3) *4NN-VS Unicode vessel-pictograph coverage")
print("="*80)
IDE = ROOT / "data" / "lineara.xyz" / "ideograms.js"
text = IDE.read_text(encoding="utf-8")
pairs = re.findall(r'\["([^"]*)","([^"]*)"\]', text)
a2g = {}
for glyph, a in pairs:
    a2g.setdefault(a, glyph)
for n in range(400, 419):
    key = f"*{n}-VS"
    g = a2g.get(key, "")
    cp = f"U+{ord(g):05X}" if g else "(none)"
    print(f"  *{n}-VS -> {g!r}  {cp}")

# (4) *164 / *322 as segments inside words
print("\n" + "="*80)
print("(4) *164 / *322 as a SEGMENT inside larger word-tokens (id-confusion check)")
print("="*80)
for tgt in ("*164", "*322"):
    hits = collections.Counter()
    solo = 0
    for rid, rec in raw.items():
        if not isinstance(rec, dict): continue
        for t in clean(rec):
            if tgt in segs(t):
                if t == tgt: solo += 1
                else: hits[t] += 1
    print(f"  {tgt}: standalone={solo}  in-word={sum(hits.values())} ({len(hits)} types) {dict(hits.most_common(10))}")

# (5) GAL homophony / quantity
print("\n" + "="*80)
print("(5) GAL (=helmet per sign-inventory): all attestations + any numeral/in-word")
print("="*80)
gal_solo=0; gal_word=collections.Counter()
for rid, rec in raw.items():
    if not isinstance(rec, dict): continue
    for t in clean(rec):
        if "GAL" in segs(t):
            if t=="GAL": gal_solo+=1
            else: gal_word[t]+=1
print(f"  GAL standalone={gal_solo}  in-word={sum(gal_word.values())} {dict(gal_word)}")

# (6) Are the Khania-roundel singles EVER attested with a PN in the same inscription?
print("\n" + "="*80)
print("(6) roundel-single co-text: do *411-VS/*164/*322/*408-VS/*417-VS roundels ever carry anything else?")
print("="*80)
TARGETS = {"*411-VS","*164","*322","*408-VS","*417-VS","*409-VS","GAL","O"}
for tgt in sorted(TARGETS):
    multi = []
    for rid, rec in raw.items():
        if not isinstance(rec, dict): continue
        toks = clean(rec)
        if tgt in toks and len(toks) > 1:
            multi.append((rec.get("name",rid), rec.get("support"), toks))
    print(f"  {tgt}: appears in a MULTI-token inscription {len(multi)} times")
    for nm, sup, toks in multi[:6]:
        print(f"      {nm} [{sup}] {toks}")
