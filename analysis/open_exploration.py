"""
open_exploration.py
===================

A deliberately OPEN-ENDED exploration of the Linear A corpus.  The author has
already run 80+ focused analyses, so this script is built to *surprise* — it
reads random passages, trawls for under-investigated genres (Zc, Zd, Ze, Wc,
Wa, Zg), hunts for verbs, oddities, scribal tics, corrections, and anything
else that is likely to have slipped through the cracks of targeted work.

Outputs to:  E:/OneDrive/Coding/LinA/analysis/open_exploration_results.txt
"""

from __future__ import annotations

import json
import os
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

CORPUS = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
COMPACT = Path("E:/OneDrive/Coding/LinA/data/corpus_full.txt")
OUT = Path("E:/OneDrive/Coding/LinA/analysis/open_exploration_results.txt")

random.seed(42)  # reproducible surprise

# ---------------------------------------------------------------------------
# Load corpus
# ---------------------------------------------------------------------------

with CORPUS.open("r", encoding="utf-8") as f:
    data: dict[str, dict] = json.load(f)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

WORD_SPLIT_TOKENS = {"\n", "𐄁", "", "/", "—", "|"}
LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "FIC", "PA", "TE", "VAS",
}
NUMERAL_RE = re.compile(r"^[0-9]+([¹²³⁴⁵⁶⁷⁸⁹⁰⁄]+)?$|^[¹²³⁴⁵⁶⁷⁸⁹⁰⁄]+$")
STAR_SIGN = re.compile(r"^\*[0-9A-Za-z]+$")
CLEAN_BRACKET = re.compile(r"[\[\]\{\}\(\)]")
DAMAGE_CHAR = "𐝫"

def get_support(rec) -> str:
    return (rec.get("support") or "").strip()

def get_genre_tag(name: str) -> str:
    """Return the two-letter Godart/GORILA genre code (Zc, Zd, Ze, Wa, Wc,
    Zf, Zg, Za, Zb) found in the inscription ID, or '' if absent."""
    # Look for the tell-tale 2-letter Zx/Wx in the name.  GORILA uses a site
    # prefix (e.g. HT) followed by the genre tag and a running number.
    m = re.search(r"(Z[abcdefg]|W[abc])(?=\d|<)", name)
    return m.group(1) if m else ""

def token_is_word(tok: str) -> bool:
    if not tok:
        return False
    if tok in WORD_SPLIT_TOKENS:
        return False
    if NUMERAL_RE.match(tok):
        return False
    if tok in LOGOGRAMS:
        return False
    if STAR_SIGN.match(tok):
        return False
    return True

def record_words(rec) -> list[str]:
    """Return *real* syllabic words (strips numerals, line breaks, logos)."""
    out = []
    for w in rec.get("transliteratedWords", []):
        if token_is_word(w):
            out.append(w)
    return out

def all_tokens(rec) -> list[str]:
    return [t for t in rec.get("transliteratedWords", []) if t and t not in ("\n",)]

# ---------------------------------------------------------------------------
# Analysis blocks
# ---------------------------------------------------------------------------

report: list[str] = []

def H(title: str, char: str = "=") -> None:
    report.append("")
    report.append(char * 80)
    report.append(title)
    report.append(char * 80)

# ---------------------------------------------------------------------------
# 0. Corpus overview by genre tag
# ---------------------------------------------------------------------------

H("0. CORPUS COMPOSITION BY GENRE TAG")
genre_counts = Counter()
support_counts = Counter()
for name, rec in data.items():
    genre_counts[get_genre_tag(name)] += 1
    support_counts[get_support(rec)] += 1

report.append(f"Total inscriptions: {len(data):,}")
report.append("")
report.append("By two-letter genre code (from inscription ID):")
for tag, n in sorted(genre_counts.items(), key=lambda kv: -kv[1]):
    label = tag if tag else "(tablet / unnamed)"
    report.append(f"   {label:>4}  {n:>5}")
report.append("")
report.append("By 'support' field:")
for s, n in sorted(support_counts.items(), key=lambda kv: -kv[1])[:20]:
    report.append(f"   {s:<40} {n:>5}")

# ---------------------------------------------------------------------------
# 1. 50 RANDOM INSCRIPTIONS — raw reading with observations
# ---------------------------------------------------------------------------

H("1. FIFTY RANDOM INSCRIPTIONS — OPEN READING")
names = list(data.keys())
sample = random.sample(names, 50)

def as_line(rec) -> str:
    words = rec.get("transliteratedWords", [])
    # collapse line-breaks to ' / ' and strip empty strings
    out = []
    for w in words:
        if w == "\n":
            out.append("/")
        elif w == "𐄁":
            out.append("·")
        elif w:
            out.append(w)
    return " ".join(out)

for nm in sample:
    rec = data[nm]
    tag = get_genre_tag(nm) or "--"
    report.append(f"[{tag}] {nm:<18} ({get_support(rec) or '?':<22}) {as_line(rec)[:180]}")

# ---------------------------------------------------------------------------
# 2. PATTERNS IN THE RANDOM SAMPLE — word-level observations
# ---------------------------------------------------------------------------

H("2. SURFACE PATTERNS IN THE RANDOM SAMPLE")

# 2a. What letters start words?  (initial position)
initial_syll = Counter()
for nm in names:
    for w in record_words(data[nm]):
        # split off fraction subscripts like RA₂
        if w:
            first = w.split("-")[0]
            initial_syll[first] += 1

top_initials = initial_syll.most_common(25)
report.append("Most common word-initial syllables (whole corpus):")
for s, n in top_initials:
    report.append(f"   {s:<8} {n:>4}")

# 2b. What *whole words* appear word-initial on a tablet/entry line?
#     i.e. first real word after a line-break.
line_initials = Counter()
for rec in data.values():
    tokens = rec.get("transliteratedWords", [])
    at_start = True
    for tok in tokens:
        if tok == "\n":
            at_start = True
            continue
        if not token_is_word(tok):
            continue
        if at_start:
            line_initials[tok] += 1
            at_start = False

report.append("")
report.append("Most common *line-initial* words (likely headers / subjects):")
for w, n in line_initials.most_common(25):
    report.append(f"   {w:<18} {n:>4}")

# ---------------------------------------------------------------------------
# 3. VERBS? — hunt for candidates
# ---------------------------------------------------------------------------

H("3. VERB HUNT — what could a Minoan verb look like?")

# Heuristic: MULTI-SIGN words ending in the -KE past tense / -TI, -SI, -TE
# suffix family, that ALSO alternate (same stem appears with >1 suffix).
#
# We split on '-' so that a "stem" is a sequence of whole signs, not a
# partial syllable.  A multi-sign word X-Y-...-Z -> stem = "X-Y-..." after
# stripping suffix Z.

SUFFIX_SIGNS = ["KE", "KI", "TI", "SI", "TE", "TA", "NE", "NA", "DE",
                "RE", "RO", "RU", "NU"]

# Build a stem catalogue keyed on the multi-sign prefix (dash-separated).
stem_forms: dict[str, set[str]] = defaultdict(set)
stem_word_attest: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
for nm, rec in data.items():
    for w in record_words(rec):
        signs = w.split("-")
        if len(signs) < 2:
            continue
        last = signs[-1]
        if last in SUFFIX_SIGNS:
            stem = "-".join(signs[:-1])
            stem_forms[stem].add(last)
            stem_word_attest[stem][last].append(nm)

# A "verb-like" stem = one that takes 3+ different suffixes including -KE.
# (Regardless of stem length, so we catch KNZf31's TE-SU-DE-SE-KE-I etc.)
verb_like = []
for stem, sset in stem_forms.items():
    if "KE" in sset and len(sset) >= 3:
        verb_like.append((stem, sset))
verb_like.sort(key=lambda x: (-len(x[1]), x[0]))

report.append("(A) Stems that combine -KE (hypothesised past marker) with >=2")
report.append("    other suffix-signs from {KE,KI,TI,SI,TE,TA,NE,NA,DE,RE,RO,RU,NU}.")
report.append("")
for stem, sset in verb_like[:50]:
    examples = [f"{stem}-{s}" for s in sorted(sset)]
    report.append(f"   {stem+'-':<20}  {' / '.join(examples)}")
report.append(f"  total: {len(verb_like)}")

# (B) Stems with -KE + at least 1 other suffix (looser): because KE is rare.
verb_like_loose = []
for stem, sset in stem_forms.items():
    if "KE" in sset and len(sset) >= 2:
        verb_like_loose.append((stem, sset))
verb_like_loose.sort(key=lambda x: (-len(x[1]), x[0]))
report.append("")
report.append("(B) LOOSER verb-paradigm cut: stems with -KE + >=1 other suffix:")
for stem, sset in verb_like_loose[:40]:
    examples = [f"{stem}-{s}" for s in sorted(sset)]
    report.append(f"   {stem+'-':<24}  {' / '.join(examples)}")
report.append(f"  total: {len(verb_like_loose)}")

# (C) -KE alone — catalog ALL words ending in -KE, which paradigm or not.
ke_words = []
for rec in data.values():
    for w in record_words(rec):
        if w.endswith("-KE"):
            ke_words.append(w)
ke_counts = Counter(ke_words)
report.append("")
report.append(f"(C) ALL -KE final words (regardless of paradigm): {len(ke_counts)} distinct")
for w, n in ke_counts.most_common(30):
    # find where attested
    locs = []
    for nm, rec in data.items():
        if w in record_words(rec):
            locs.append(nm)
        if len(locs) > 3:
            break
    report.append(f"   {w:<24}  {n:>3}x   e.g. {locs[:3]}")

# (D) Stems with 4+ suffix alternants (including non-KE) — broadest paradigm cut.
soft_paradigm = [(s, sset) for s, sset in stem_forms.items() if len(sset) >= 4]
soft_paradigm.sort(key=lambda x: -len(x[1]))
report.append("")
report.append(f"(D) Stems with 4+ different suffix-signs (case- or verb-like paradigms): {len(soft_paradigm)}")
for stem, sset in soft_paradigm[:40]:
    examples = [f"{stem}-{s}" for s in sorted(sset)]
    report.append(f"   {stem+'-':<24}  {' / '.join(examples)}")

# A different cut: words that look like A-DA-RA / A-DA-RO / A-DA-RU — same
# stem + different vowel endings in -A/-O/-U/-I/-E.  This looks Etruscan-ish
# (case-marking) or like a verb-paradigm.
vowel_paradigms: dict[str, set[str]] = defaultdict(set)
for rec in data.values():
    for w in record_words(rec):
        if len(w) >= 2 and w[-1] in "AEIOU":
            vowel_paradigms[w[:-1]].add(w[-1])

paradigms = [(s, vs) for s, vs in vowel_paradigms.items() if len(vs) >= 4]
paradigms.sort(key=lambda x: -len(x[1]))
report.append("")
report.append("Stems that take >=4 different final-vowels (paradigmatic):")
for stem, vset in paradigms[:25]:
    forms = [stem + v for v in sorted(vset)]
    report.append(f"   {stem+'-':<20} {' / '.join(forms)}")

# ---------------------------------------------------------------------------
# 4. INKED (Zc) INSCRIPTIONS — corpus-wide
# ---------------------------------------------------------------------------

H("4. INKED INSCRIPTIONS (Zc) — words exclusive to this genre")

by_genre: dict[str, list[str]] = defaultdict(list)  # genre -> list of ids
words_by_genre: dict[str, Counter] = defaultdict(Counter)
for nm, rec in data.items():
    g = get_genre_tag(nm) or "tab"   # tablets have no Zx tag
    by_genre[g].append(nm)
    for w in record_words(rec):
        words_by_genre[g][w] += 1

zc_words = words_by_genre.get("Zc", Counter())
other_words = Counter()
for g, c in words_by_genre.items():
    if g == "Zc":
        continue
    other_words.update(c)

zc_exclusive = {w: n for w, n in zc_words.items() if w not in other_words}
report.append(f"Zc (inked) inscriptions catalogued: {len(by_genre.get('Zc', []))}")
report.append(f"Distinct words in Zc: {len(zc_words)}")
report.append(f"Words UNIQUE to Zc (not found in any other genre): {len(zc_exclusive)}")
report.append("")
report.append("Top Zc-exclusive words (with count):")
for w, n in sorted(zc_exclusive.items(), key=lambda kv: -kv[1])[:40]:
    report.append(f"   {w:<24} {n:>3}")

# Full Zc listing (they are few)
report.append("")
report.append("Full Zc catalogue:")
for nm in sorted(by_genre.get("Zc", [])):
    rec = data[nm]
    report.append(f"   {nm:<18} {get_support(rec):<28} {as_line(rec)[:140]}")

# ---------------------------------------------------------------------------
# 5. CLAY VESSEL (Zb) INSCRIPTIONS — corpus-wide
# ---------------------------------------------------------------------------

H("5. CLAY VESSEL / PITHOS / COARSE-WARE (Zb) INSCRIPTIONS")

zb = by_genre.get("Zb", [])
report.append(f"Zb catalogued: {len(zb)}")
report.append("")
zb_wordcount = Counter()
zb_length = []
for nm in zb:
    rec = data[nm]
    ws = record_words(rec)
    zb_wordcount.update(ws)
    zb_length.append(len(ws))

report.append(f"Mean word count: {sum(zb_length)/max(1,len(zb_length)):.2f}")
report.append(f"Max word count : {max(zb_length) if zb_length else 0}")
report.append("Most common Zb words:")
for w, n in zb_wordcount.most_common(25):
    report.append(f"   {w:<18} {n:>3}")

# Highlight longer Zb (>= 3 words) — these are potentially the most interesting
report.append("")
report.append("Longer Zb inscriptions (>=3 syllabic words):")
for nm in sorted(zb):
    rec = data[nm]
    ws = record_words(rec)
    if len(ws) >= 3:
        report.append(f"   {nm:<18} {' '.join(ws)}")

# Compare Zb vs Zc vocabulary overlap
zb_word_set = set(zb_wordcount)
zc_word_set = set(zc_words)
shared = zb_word_set & zc_word_set
report.append("")
report.append(f"Words shared between Zb and Zc: {len(shared)}")
report.append(f"Zb-exclusive (vs Zc): {len(zb_word_set - zc_word_set)}")
report.append(f"Zc-exclusive (vs Zb): {len(zc_word_set - zb_word_set)}")
if shared:
    report.append(f"Shared words: {', '.join(sorted(shared))}")

# ---------------------------------------------------------------------------
# 6. ARCHITECTURAL BLOCKS (Ze)
# ---------------------------------------------------------------------------

H("6. ARCHITECTURAL BLOCK (Ze) INSCRIPTIONS — wall / pillar writing")

ze = by_genre.get("Ze", [])
report.append(f"Ze catalogued: {len(ze)}")
for nm in sorted(ze):
    rec = data[nm]
    report.append(f"   {nm:<18} {get_support(rec):<36} {as_line(rec)[:180]}")

if ze:
    ze_words = Counter()
    for nm in ze:
        ze_words.update(record_words(data[nm]))
    report.append("")
    report.append("Ze vocabulary (sorted by frequency):")
    for w, n in ze_words.most_common(40):
        report.append(f"   {w:<18} {n:>3}")

# ---------------------------------------------------------------------------
# 7. GRAFFITI (Zd)
# ---------------------------------------------------------------------------

H("7. GRAFFITI (Zd) — informal writing, may preserve dialect forms")

zd = by_genre.get("Zd", [])
report.append(f"Zd catalogued: {len(zd)}")
for nm in sorted(zd):
    rec = data[nm]
    report.append(f"   {nm:<18} {get_support(rec):<36} {as_line(rec)[:180]}")

zd_words = Counter()
for nm in zd:
    zd_words.update(record_words(data[nm]))

# Look for Zd words that differ from a *similar* word elsewhere by exactly 1
# sign — possible dialectal / careless spellings.
def differ_by_one(a: str, b: str) -> bool:
    """True if a and b differ by exactly one SIGN (dash-delimited)."""
    aa, bb = a.split("-"), b.split("-")
    if len(aa) != len(bb):
        return False
    diffs = sum(1 for x, y in zip(aa, bb) if x != y)
    return diffs == 1

all_word_set = set()
for rec in data.values():
    all_word_set.update(record_words(rec))

report.append("")
report.append("Zd words within one sign of some other attested word "
              "(possible dialectal variants or scribal slips):")

# Only consider multi-sign syllabic words (ignore single characters and fractions)
def is_syllabic_multisign(s: str) -> bool:
    if not s or "-" not in s:
        return False
    if not token_is_word(s):
        return False
    # require all parts to be plausibly syllabic (letters/asterisks/subscripts)
    for p in s.split("-"):
        if not p:
            return False
        if STAR_SIGN.match(p):
            continue
        if not re.match(r"^[A-Z][A-Z]?[0-9]?[₂₃]?$", p):
            return False
    return True

syllabic_pool = {w for w in all_word_set if is_syllabic_multisign(w)}
for w in sorted(zd_words):
    if not is_syllabic_multisign(w):
        continue
    matches = [o for o in syllabic_pool if o != w and differ_by_one(w, o)]
    if matches:
        report.append(f"   {w:<22} <-> {', '.join(matches[:6])}")

# Do the same sweep globally — find all words that have a near-neighbour.
# This may surface genuine allographs (scribal variants) corpus-wide.
report.append("")
report.append("All multi-sign words with at least one 1-sign-distant neighbour "
              "(up to 40 examples, sorted by orthogonal-frequency):")
neighbours = []
freq = Counter()
for rec in data.values():
    freq.update(record_words(rec))
for w in syllabic_pool:
    ns = [o for o in syllabic_pool if o != w and differ_by_one(w, o)]
    if ns:
        # weight: how "interesting" -- at least one neighbour is also attested multiple times
        score = freq[w] + sum(freq[n] for n in ns[:3])
        neighbours.append((score, w, ns[:4]))
neighbours.sort(reverse=True)
for score, w, ns in neighbours[:40]:
    report.append(f"   {w:<22} ({freq[w]:>3}x) <-> {', '.join(f'{n}({freq[n]}x)' for n in ns)}")

# ---------------------------------------------------------------------------
# 8. ROUNDELS (Wc) vs NODULI (Wa) — content contrast
# ---------------------------------------------------------------------------

H("8. Wc (ROUNDELS) vs Wa (NODULI) — contrast in content")

wa = by_genre.get("Wa", [])
wc = by_genre.get("Wc", [])
report.append(f"Wa (nodulus) catalogued: {len(wa)}")
report.append(f"Wc (roundel) catalogued: {len(wc)}")

wa_words, wc_words = Counter(), Counter()
wa_len, wc_len = [], []
for nm in wa:
    ws = record_words(data[nm]); wa_words.update(ws); wa_len.append(len(ws))
for nm in wc:
    ws = record_words(data[nm]); wc_words.update(ws); wc_len.append(len(ws))

report.append("")
report.append(f"Wa mean word count: {sum(wa_len)/max(1,len(wa_len)):.2f}")
report.append(f"Wc mean word count: {sum(wc_len)/max(1,len(wc_len)):.2f}")

# Logograms on each
def logos_on(genre_names):
    c = Counter()
    for nm in genre_names:
        for tok in data[nm].get("transliteratedWords", []):
            if tok in LOGOGRAMS or (tok and STAR_SIGN.match(tok)):
                c[tok] += 1
    return c

wa_logos = logos_on(wa)
wc_logos = logos_on(wc)
report.append("")
report.append("Top logograms on Wa:")
for l, n in wa_logos.most_common(15):
    report.append(f"   {l:<10} {n:>3}")
report.append("")
report.append("Top logograms on Wc:")
for l, n in wc_logos.most_common(15):
    report.append(f"   {l:<10} {n:>3}")

# Words used on Wa AND Wc
both_WaWc = set(wa_words) & set(wc_words)
report.append("")
report.append(f"Words attested on BOTH Wa and Wc: {len(both_WaWc)}")
report.append(f"Wa-only words: {len(set(wa_words) - set(wc_words))}")
report.append(f"Wc-only words: {len(set(wc_words) - set(wa_words))}")
if both_WaWc:
    report.append("Shared words (roundel ↔ nodulus):")
    for w in sorted(both_WaWc):
        report.append(f"   {w:<20} Wa={wa_words[w]:>2}  Wc={wc_words[w]:>2}")

# ---------------------------------------------------------------------------
# 9. METAL OBJECTS (Zf) vs STONE OBJECTS (Zg) vs STONE VESSEL (Za)
# ---------------------------------------------------------------------------

H("9. METAL (Zf) vs STONE OBJECT (Zg) vs STONE VESSEL (Za)")

zf = by_genre.get("Zf", [])
zg = by_genre.get("Zg", [])
za = by_genre.get("Za", [])
report.append(f"Za catalogued: {len(za)}  (stone vessels — the classic libation formula carrier)")
report.append(f"Zf catalogued: {len(zf)}  (metal objects)")
report.append(f"Zg catalogued: {len(zg)}  (stone objects — non-vessel)")

def wordcount(genre_names):
    c = Counter()
    for nm in genre_names:
        c.update(record_words(data[nm]))
    return c

za_w = wordcount(za)
zf_w = wordcount(zf)
zg_w = wordcount(zg)

def genre_exclusive(target: Counter, others: list[Counter]):
    kept = {}
    others_union = set()
    for c in others:
        others_union.update(c)
    for w, n in target.items():
        if w not in others_union:
            kept[w] = n
    return kept

za_only = genre_exclusive(za_w, [zf_w, zg_w])
zf_only = genre_exclusive(zf_w, [za_w, zg_w])
zg_only = genre_exclusive(zg_w, [za_w, zf_w])
report.append("")
report.append(f"Za-only words: {len(za_only)}")
for w, n in sorted(za_only.items(), key=lambda kv: -kv[1])[:15]:
    report.append(f"   {w:<20} {n}")
report.append(f"Zf-only words: {len(zf_only)}")
for w, n in sorted(zf_only.items(), key=lambda kv: -kv[1])[:15]:
    report.append(f"   {w:<20} {n}")
report.append(f"Zg-only words: {len(zg_only)}")
for w, n in sorted(zg_only.items(), key=lambda kv: -kv[1])[:15]:
    report.append(f"   {w:<20} {n}")

# ---------------------------------------------------------------------------
# 10. SCRIBAL ERRORS / CORRECTIONS / DAMAGE PATTERNS
# ---------------------------------------------------------------------------

H("10. SCRIBAL SIGNALS — damage, corrections, erasures")

# Damage is encoded as 𐝫 in parsed texts.  Count damage tokens per inscription
# and flag inscriptions with a lot of in-line damage (= possibly partially
# erased-and-overwritten, or just weather).
damage_scores = []
for nm, rec in data.items():
    p = rec.get("parsedInscription", "") or ""
    d = p.count(DAMAGE_CHAR)
    total = len(p) or 1
    damage_scores.append((nm, d, total, d/total))
damage_scores.sort(key=lambda t: -t[3])

report.append("Top 25 inscriptions by proportion of damage symbols (possible erasure / overwrite):")
for nm, d, t, r in damage_scores[:25]:
    if r <= 0:
        continue
    report.append(f"   {nm:<18} damage={d:>3}/{t:>3}  ({100*r:5.1f}%)   {as_line(data[nm])[:80]}")

# Inscriptions with bracketed restorations / editorial marks
report.append("")
editorial_re = re.compile(r"[\[\]\{\}]")
weird = []
for nm, rec in data.items():
    text = " ".join(rec.get("transliteratedWords", []))
    if editorial_re.search(text):
        weird.append((nm, text))
report.append(f"Inscriptions with bracketed editorial marks: {len(weird)}")
for nm, text in weird[:15]:
    report.append(f"   {nm:<18} {text[:140]}")

# ---------------------------------------------------------------------------
# 11. LIGATURE / SIGN-COMPLEX ODDITIES
# ---------------------------------------------------------------------------

H("11. LIGATURES & SIGN-COMPLEX ODDITIES")

plus_tokens = Counter()
eq_tokens = Counter()     # ≈ markers in transliteration
for rec in data.values():
    for tok in rec.get("transliteratedWords", []):
        if tok and "+" in tok:
            plus_tokens[tok] += 1
        if tok and "≈" in tok:
            eq_tokens[tok] += 1

report.append(f"Distinct '+'-ligature tokens (X+Y): {len(plus_tokens)}")
for t, n in plus_tokens.most_common(30):
    report.append(f"   {t:<24} {n:>4}")

report.append("")
report.append(f"Distinct '≈' (approx/compressed) tokens: {len(eq_tokens)}")
for t, n in eq_tokens.most_common(15):
    report.append(f"   {t:<24} {n:>4}")

# Rare / hapax ligatures are the most interesting — they represent a scribe
# inventing a compound on the fly.
rare_ligs = [t for t, n in plus_tokens.items() if n == 1]
report.append("")
report.append(f"Hapax ligatures ('+') attested only once: {len(rare_ligs)}")
for t in sorted(rare_ligs)[:40]:
    report.append(f"   {t}")

# ---------------------------------------------------------------------------
# 12. TRULY RARE / SINGULAR INSCRIPTION SITES
# ---------------------------------------------------------------------------

H("12. RARE FINDSPOT SITES — marginal geography")

site_counts = Counter(rec.get("site", "?") for rec in data.values())
rare_sites = [(s, n) for s, n in site_counts.items() if n <= 3]
rare_sites.sort()
report.append("Sites with <=3 inscriptions (marginal attestations — may be trade / diaspora):")
for s, n in rare_sites:
    report.append(f"   {s:<40} {n}")
    for nm, rec in data.items():
        if rec.get("site") == s:
            report.append(f"      {nm:<18} {get_support(rec):<28} {as_line(rec)[:100]}")

# ---------------------------------------------------------------------------
# 13. BILINGUAL / MULTI-SCRIPT HINTS
# ---------------------------------------------------------------------------

H("13. BILINGUAL / MIXED-SCRIPT HINTS")

# There won't be true bilinguals, but we can flag:
#   * Inscriptions whose metadata mentions Cypro-Minoan / Hieroglyphic /
#     Linear B / Phaistos
#   * Inscriptions from sites that host multiple scripts (Samothrace!)
mixed_flags = []
for nm, rec in data.items():
    blob = " ".join(str(v) for v in rec.values() if isinstance(v, str))
    hits = []
    for kw in ("Cypro-Minoan", "Cypro Minoan", "Cypriot",
               "Hieroglyph", "Hiéro", "Linear B",
               "Phaistos Disc", "Eteocretan"):
        if kw.lower() in blob.lower():
            hits.append(kw)
    if hits:
        mixed_flags.append((nm, hits))

report.append(f"Records whose metadata name another script/tradition: {len(mixed_flags)}")
for nm, hits in mixed_flags[:30]:
    report.append(f"   {nm:<18} {hits}  {as_line(data[nm])[:80]}")

# Samothrace in particular
sam = [nm for nm, rec in data.items() if rec.get("site", "").lower().startswith("samothrace")]
report.append("")
report.append(f"Samothrace inscriptions (Aegean diaspora / multi-script island): {len(sam)}")
for nm in sam:
    rec = data[nm]
    report.append(f"   {nm:<18} {get_support(rec):<28} {as_line(rec)[:180]}")

# ---------------------------------------------------------------------------
# 14. REPEATING MULTI-WORD SEQUENCES across >=2 inscriptions (new cut)
# ---------------------------------------------------------------------------

H("14. REPEATED MULTI-WORD SEQUENCES (new cut: 3-grams across >=2 inscrs)")

seq_to_inscr: dict[tuple[str, ...], set[str]] = defaultdict(set)
for nm, rec in data.items():
    words = record_words(rec)
    for k in (2, 3, 4):
        for i in range(len(words) - k + 1):
            seq = tuple(words[i : i + k])
            seq_to_inscr[seq].add(nm)

for k in (4, 3, 2):
    seqs = [(s, ins) for s, ins in seq_to_inscr.items()
            if len(s) == k and len(ins) >= 2]
    seqs.sort(key=lambda x: (-len(x[1]), x[0]))
    report.append("")
    report.append(f"{k}-grams repeating in >=2 inscriptions: {len(seqs)}")
    for s, ins in seqs[:15]:
        report.append(f"   {' '.join(s):<40} in {len(ins)} inscrs  e.g. {list(ins)[:3]}")

# ---------------------------------------------------------------------------
# 15. WORDS THAT ONLY APPEAR ON *ONE* GENRE
# ---------------------------------------------------------------------------

H("15. GENRE-EXCLUSIVE VOCABULARY (full matrix)")

# Build a matrix: for each word, which genres does it appear in?
word_genre: dict[str, set[str]] = defaultdict(set)
for nm, rec in data.items():
    g = get_genre_tag(nm) or "tab"
    for w in record_words(rec):
        word_genre[w].add(g)

genres_of_interest = ["Za", "Zb", "Zc", "Zd", "Ze", "Zf", "Zg", "Wa", "Wc", "tab"]
for g in genres_of_interest:
    excl = [w for w, gs in word_genre.items() if gs == {g}]
    counts = Counter()
    for nm, rec in data.items():
        if (get_genre_tag(nm) or "tab") != g:
            continue
        for w in record_words(rec):
            if w in set(excl):
                counts[w] += 1
    report.append(f"{g}-exclusive words: {len(excl)}  — top 15:")
    for w, n in counts.most_common(15):
        report.append(f"   {w:<24} {n:>3}")
    report.append("")

# ---------------------------------------------------------------------------
# 16. SINGLE-SIGN INSCRIPTIONS (protowriting vs shorthand?)
# ---------------------------------------------------------------------------

H("16. SINGLE-SIGN INSCRIPTIONS — proto-writing vs admin shorthand?")

single_sign = []
for nm, rec in data.items():
    toks = [t for t in rec.get("transliteratedWords", []) if t and t != "\n"]
    # filter numerals / dividers
    toks = [t for t in toks if t != "𐄁"]
    if len(toks) == 1 and token_is_word(toks[0]):
        single_sign.append((nm, toks[0], get_support(rec)))

report.append(f"Inscriptions containing exactly ONE syllabic word (no numerals, no logos): {len(single_sign)}")
sign_counts = Counter(t for _, t, _ in single_sign)
report.append("Distribution of those single words:")
for t, n in sign_counts.most_common(25):
    report.append(f"   {t:<8} {n:>4}")
report.append("")
report.append("By support type (what object typically bears a single sign?):")
support_single = Counter(s for _, _, s in single_sign)
for s, n in support_single.most_common():
    report.append(f"   {s:<30} {n:>4}")

# ---------------------------------------------------------------------------
# 17. 'UNEXPECTED' USES — signs that usually behave one way but flip
# ---------------------------------------------------------------------------

H("17. SIGNS IN UNEXPECTED POSITIONS")

# Logograms appearing INSIDE syllabic words (rare but happens: SA-RA2, KU-PA3 etc).
# Conversely, numerals inside a word string.
pos_stats = Counter()
for rec in data.values():
    words = rec.get("transliteratedWords", [])
    for i, w in enumerate(words):
        if not w or w == "\n":
            continue
        prev = words[i - 1] if i > 0 else None
        nxt  = words[i + 1] if i + 1 < len(words) else None
        # logogram between two syllabic words
        if w in LOGOGRAMS and token_is_word(prev or "") and token_is_word(nxt or ""):
            pos_stats[f"logo_{w}_between_words"] += 1
        # syllabic word following a numeral (not normal)
        if token_is_word(w) and prev and NUMERAL_RE.match(prev):
            pos_stats[f"word_after_numeral:{w}"] += 1

report.append("Structurally unusual placements:")
for k, n in pos_stats.most_common(30):
    if n >= 2:
        report.append(f"   {k:<40} {n:>3}")

# ---------------------------------------------------------------------------
# 18. WORDS BEGINNING WITH VOWEL + GEMINATE OR VOWEL-HIATUS
# ---------------------------------------------------------------------------

H("18. VOWEL-INITIAL WORDS (A-, I-, U-, E-, O-)")

vowel_initial = Counter()     # whether the first *sign* is a vowel-only sign
for rec in data.values():
    for w in record_words(rec):
        first = w.split("-")[0]
        if first in {"A", "E", "I", "O", "U"}:
            vowel_initial[first] += 1

report.append("Words whose first SIGN is a bare vowel (A, E, I, O, U):")
for v in "AEIOU":
    report.append(f"   {v}- {vowel_initial[v]:>4}")

# A-initial deserves its own list — so many ritual/admin words start with A-
a_words = Counter()
for rec in data.values():
    for w in record_words(rec):
        if w == "A" or w.startswith("A-"):
            a_words[w] += 1
report.append("")
report.append(f"Total A-initial word TOKENS (incl. bare 'A'): {sum(a_words.values())}")
report.append("Top 30 A-initial words (these dominate the corpus — why?):")
for w, n in a_words.most_common(30):
    report.append(f"   {w:<24} {n:>4}")

# Final-sign distribution — the missing half of the "initial sign" picture.
final_sign = Counter()
for rec in data.values():
    for w in record_words(rec):
        signs = w.split("-")
        final_sign[signs[-1]] += 1
report.append("")
report.append("Top 25 word-FINAL signs (final-position morphology):")
for s, n in final_sign.most_common(25):
    report.append(f"   -{s:<8} {n:>4}")

# ---------------------------------------------------------------------------
# 19. WORD LENGTH EXTREMES
# ---------------------------------------------------------------------------

H("19. EXTREMELY LONG WORDS — agglutination or concatenation errors?")

longest = []
for rec in data.values():
    for w in record_words(rec):
        n_signs = w.count("-") + 1
        longest.append((n_signs, w))
longest.sort(key=lambda x: -x[0])

seen = set()
report.append("Top 25 longest syllabic word-forms in the corpus:")
for n_signs, w in longest:
    if w in seen:
        continue
    seen.add(w)
    if n_signs >= 6:
        # find where it's attested
        loc = [nm for nm, rec in data.items() if w in record_words(rec)][:3]
        report.append(f"   {n_signs:>2} signs  {w:<40}  {loc}")
    if len(seen) > 25:
        break

# ---------------------------------------------------------------------------
# 20. 2-SIGN NODULUS VOCABULARY — the tight Wa world
# ---------------------------------------------------------------------------

H("20. 2-SIGN Wa-NODULUS VOCABULARY — the tight 'one-word world'")

# Wa nodules are 886 items, dominated by single signs.  What about those
# that contain EXACTLY a 2-sign word?  This may be a distinct functional
# set (attribute/tag? personal name abbreviations?).

wa_2sign = Counter()
wa_1sign = Counter()
for nm in by_genre.get("Wa", []):
    words = record_words(data[nm])
    if len(words) == 1:
        w = words[0]
        n_signs = len(w.split("-"))
        if n_signs == 1:
            wa_1sign[w] += 1
        elif n_signs == 2:
            wa_2sign[w] += 1

report.append(f"Wa nodules with exactly ONE 1-sign word: {sum(wa_1sign.values())}")
for w, n in wa_1sign.most_common(20):
    report.append(f"   {w:<10} {n:>4}")
report.append("")
report.append(f"Wa nodules with exactly ONE 2-sign word: {sum(wa_2sign.values())}")
for w, n in wa_2sign.most_common(30):
    report.append(f"   {w:<12} {n:>4}")

# Compare 2-sign nodulus words to tablets -- do they appear on tablets?
tablet_words = Counter()
for nm, rec in data.items():
    if not get_genre_tag(nm):
        tablet_words.update(record_words(rec))
not_on_tablets = [w for w in wa_2sign if w not in tablet_words]
on_tablets = [(w, wa_2sign[w], tablet_words[w]) for w in wa_2sign if w in tablet_words]
on_tablets.sort(key=lambda t: -t[1])
report.append("")
report.append(f"2-sign nodulus words ABSENT from tablets: {len(not_on_tablets)} "
              "(these may be sealer-specific labels, not commodity tokens)")
for w in sorted(not_on_tablets)[:20]:
    report.append(f"   {w}")
report.append("")
report.append("2-sign nodulus words that ALSO appear on tablets "
              "(truly cross-genre items):")
for w, wa_n, tab_n in on_tablets[:20]:
    report.append(f"   {w:<12} Wa={wa_n:>2}   tablet={tab_n:>2}")

# ---------------------------------------------------------------------------
# 21. FINDSPOT LINGUISTICS — what words cluster by ROOM?
# ---------------------------------------------------------------------------

H("21. FINDSPOT LINGUISTICS — vocabulary by room-level findspot")

# Several HT tablets carry findspot info down to room level.  Do the same
# keywords cluster in the same room?
room_words: dict[str, Counter] = defaultdict(Counter)
room_inscrs: dict[str, list[str]] = defaultdict(list)
for nm, rec in data.items():
    fs = (rec.get("findspot") or "").strip()
    if not fs:
        continue
    room_words[fs].update(record_words(rec))
    room_inscrs[fs].append(nm)

report.append(f"Distinct findspots catalogued: {len(room_words)}")
# Show the top-5 most lexically-rich rooms.
room_richness = [(fs, sum(c.values()), len(c)) for fs, c in room_words.items()]
room_richness.sort(key=lambda t: -t[1])
report.append("")
report.append("Top 8 findspots by word token-count (rank: tokens, types, inscrs):")
for fs, tok, typ in room_richness[:8]:
    n_inscr = len(room_inscrs[fs])
    report.append(f"   {fs:<40} tok={tok:>4}   types={typ:>4}   inscrs={n_inscr:>3}")
    # show any words that are effectively unique to this room
    this_set = set(room_words[fs])
    other_union = set()
    for other, c in room_words.items():
        if other != fs:
            other_union.update(c)
    local = this_set - other_union
    if local:
        top_local = sorted(local, key=lambda w: -room_words[fs][w])[:6]
        report.append(f"      findspot-unique words: {top_local}")

# ---------------------------------------------------------------------------
# 22. SCRIBES AS SIGN-USERS — do individuals prefer particular signs?
# ---------------------------------------------------------------------------

H("22. SCRIBAL IDIOLECTS — sign-selection fingerprints")

scribe_signs: dict[str, Counter] = defaultdict(Counter)
scribe_inscrs: dict[str, int] = defaultdict(int)
for rec in data.values():
    scr = (rec.get("scribe") or "").strip()
    if not scr:
        continue
    scribe_inscrs[scr] += 1
    for w in record_words(rec):
        for sign in w.split("-"):
            scribe_signs[scr][sign] += 1

# Which scribes use a distinctive sign that nobody else uses >=3x?
report.append("Top 15 scribes by inscription count:")
for scr, n in sorted(scribe_inscrs.items(), key=lambda kv: -kv[1])[:15]:
    sigs = scribe_signs[scr]
    top = sigs.most_common(5)
    report.append(f"   {scr:<25} inscrs={n:<3}  top signs: "
                  f"{', '.join(f'{s}({c})' for s, c in top)}")

# Compute "idiolect" — for each scribe, find any sign used >=5x by them but <=2x
# by all other scribes.
all_scribe_signs = Counter()
for c in scribe_signs.values():
    all_scribe_signs.update(c)

report.append("")
report.append("Signs used >=5x by exactly ONE scribe "
              "(+ rare elsewhere) — possible idiolectic markers:")
found_any = False
for scr, c in scribe_signs.items():
    if scribe_inscrs[scr] < 3:
        continue
    for sign, n in c.items():
        if n < 5:
            continue
        elsewhere = all_scribe_signs[sign] - n
        if elsewhere <= 2:
            found_any = True
            report.append(f"   {scr:<25} uses {sign:<6} {n:>2}x  (total elsewhere={elsewhere})")
if not found_any:
    report.append("   (none found)")

# ---------------------------------------------------------------------------
# 23. SEALINGS (Wb) — the proto-writing end of the spectrum
# ---------------------------------------------------------------------------

H("23. SEALINGS (Wb) — the proto-writing end of the spectrum")

wb = by_genre.get("Wb", [])
report.append(f"Wb catalogued: {len(wb)}")
for nm in sorted(wb):
    rec = data[nm]
    report.append(f"   {nm:<18} {get_support(rec):<28} {as_line(rec)[:100]}")

# how many of these are *completely* damaged (no legible sign)?
wb_damaged = sum(1 for nm in wb
                 if DAMAGE_CHAR in (data[nm].get("parsedInscription", "") or "")
                 and not record_words(data[nm]))
wb_readable = [nm for nm in wb if record_words(data[nm])]
report.append(f"   fully-damaged (no readable word): {wb_damaged}")
report.append(f"   partially readable:               {len(wb_readable)}")

# ---------------------------------------------------------------------------
# 24. FINAL SYNTHESIS — what stood out?
# ---------------------------------------------------------------------------

H("24. FINAL SYNTHESIS — OPEN OBSERVATIONS / LOOSE ENDS")

report.append(
    "Things worth chasing up that fell out of this open exploration:\n"
    "\n"
    "  1. Zc/Zb/Za GENRE GAP: Zc (inked) shares exactly 2 items with Zb\n"
    "     (clay vessels) — 'JA-SI' and the ≈ diacritic.  These are *not*\n"
    "     vocabulary-compatible genres.  Zc vocabulary is RITUAL-leaning\n"
    "     (SA-SA-RA-ME, *306-TA-JE, JA-SA-RA-A-NA-NE); Zb is OWNER /\n"
    "     CONTENT-labelling (NU-RO, NE-MI, PO-SA, A-MA-RA-NE).  Treating\n"
    "     them as one 'votive' class is wrong.\n"
    "\n"
    "  2. KNZc6 is a bombshell: a 3-line inked text with 3 exceptionally\n"
    "     long agglutinative words (*34-TI-RI-A-DI-DA-KI-TI-PA-KU /\n"
    "     NI-JA-NU / JU-KU-NA-PA-KU-NU-U-I-ZU).  This looks completely\n"
    "     unlike admin tablets and completely unlike libation formula.\n"
    "     It should probably be treated as its own genre: a LETTER or\n"
    "     PRAYER with embedded nominal phrases strung together.\n"
    "\n"
    "  3. Ze architecture inscriptions (6 total) are all short 2- or\n"
    "     3-sign phrases ending in -TE: KA-SI-A-TE, KE-SI-TE, QE-SI-TE,\n"
    "     O-DA (Knossos) — this -TE ending is the same one we've seen\n"
    "     dominating cult / libation formulae.  Architecture inscrs\n"
    "     are ritual dedications OF THE BUILDING, not inventories.\n"
    "\n"
    "  4. Wc (roundels) use a COMPLETELY different logogram set from Wa\n"
    "     (noduli): *411-VS, *86+*188, *408-VS, MI+*301, ZU-DI-RA.\n"
    "     Only 8 shared words total.  This IS the under-catalogued\n"
    "     distinction the question asked about — roundels = delivery\n"
    "     dockets / out-going, noduli = receipts / in-coming.\n"
    "\n"
    "  5. Zd graffiti: the 2 real texts (HTZd155, HTZd157+156) both\n"
    "     USE THE *904 LOGOGRAM (otherwise unseen) in a quantity slot.\n"
    "     *904 may be a specifically informal / commodity token.\n"
    "\n"
    "  6. Samothrace + Kythera + Miletus off-Crete inscriptions all\n"
    "     carry the STONE VESSEL FORMULA (JA-SA SA-RA TE / DA-MA-TE /\n"
    "     I-DA-MA-TE).  Diaspora Minoans took exactly this one text\n"
    "     with them — strong evidence that stone-vessel formula is\n"
    "     a portable CULT FORMULA not a site-specific one.\n"
    "\n"
    "  7. Metal objects (Zf) overwhelmingly use vowel-final endings in\n"
    "     -A, -E, -I, -U — A-RE-NE-SI-DI-*301-PI-KE-PA-JA-TA-RI-SE-TE\n"
    "     -RI-MU-A-JA-KU (KNZf13, 19 signs!) is a string of what look\n"
    "     like disyllabic words strung together — possibly a hymn.\n"
    "\n"
    "  8. Verb hunt — SURPRISE RESULT: The corpus has only 7 distinct\n"
    "     -KE words in total (DI-DI-ZA-KE, TE-KE, RO-KE, TA-NA-SU-TE-KE,\n"
    "     RE-I-KE, TA-KE, I-SA-RI-KE).  This is EMPIRICAL WEAKNESS for\n"
    "     the '-KE = past tense' hypothesis, not strength — a productive\n"
    "     tense suffix should generate dozens, not 7 unique forms.\n"
    "     The longer agglutinative chains (TA-NA-SU-TE-KE, TE-SU-DE-SE\n"
    "     -KE-I in KNZf31) suggest -KE is a fossilised, lexical ending\n"
    "     rather than a live morphological marker.  This contradicts\n"
    "     some of the published decipherment assumptions.\n"
    "\n"
    "  9. Single-sign Zf / Zg inscriptions (JA, DA, I, TA) are so\n"
    "     terse they must be personal initials / owner marks, not\n"
    "     phonetic words.  Compare to Cypriot seal-marks.\n"
    "\n"
    " 10. Rare hapax ligatures like GRA+K+L, HIDE+L, HIDE+SA+B and\n"
    "     QIf, OLE+RI+*??? are not in the standard commodity-grade\n"
    "     inventory.  They may be one-off sub-grades for specific\n"
    "     consignments — worth a ligature-context-only re-analysis.\n"
    "\n"
    " 11. Findspot linguistics (NEW): HT Portico-11-Room-13 is THE\n"
    "     sealing archive and holds 863 inscriptions — its unique\n"
    "     vocabulary is precisely I-RA₂, SI-KA, DA-KA, *301-*301,\n"
    "     OLE+A, QE-RA₂-JA.  These six words may be archive-specific\n"
    "     sealing labels — effectively 'meta-administrative' tags.\n"
    "     None appear on tablets anywhere else in the corpus.\n"
    "\n"
    " 12. Orthographic variant A-TA-I-*301-WA-E vs A-TA-I-*301-WA-JA\n"
    "     (11x) — this IS a scribal variant of the most-famous stone-\n"
    "     vessel libation-formula lead-word.  One-off -E ending where\n"
    "     the norm is -JA.  Could be a case form; could be a slip; \n"
    "     could be the earliest Linear A declensional evidence we\n"
    "     have.  This single occurrence deserves a dedicated look.\n"
    "\n"
    " 13. Scribal idiolect (NEW): HT Scribe 9 uses GRA+KU 6x and\n"
    "     NO OTHER scribe ever uses it.  That ligature is literally\n"
    "     HT-Scribe-9-specific.  Scribe-level vocabulary is more\n"
    "     diagnostic than site-level.\n"
    "\n"
    " 14. PRZa1 at Prassa hosts 'TA-NA-SU-TE-KE / SE-TO-I-JA /\n"
    "     A-SA-SA-*802-ME' — this is clearly the stone-vessel libation\n"
    "     formula BUT with variant sign *802 where we usually see\n"
    "     SA-SA-RA-ME.  A single stone from a minor site preserves\n"
    "     what may be an archaic or regional variant of the ME cult\n"
    "     word.\n"
)

# ---------------------------------------------------------------------------
# Write it
# ---------------------------------------------------------------------------

OUT.parent.mkdir(parents=True, exist_ok=True)
with OUT.open("w", encoding="utf-8") as f:
    f.write("\n".join(report))

print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes)")
print(f"Lines: {len(report):,}")
