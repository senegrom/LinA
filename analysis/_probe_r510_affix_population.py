"""Probe for R510: locate the named affixes, count carriers, inspect slots.

Named affixes (R461):
  PREFIXES : A-, U-NA-, JA-SA-, A-TA-
  SUFFIXES : -NA-SI, -E / -(J)E, -NE, -RE   (+ re-verify -TE allative R338)

Goal: (a) confirm corpus access; (b) count multi-sign syllabic NAME-pool
carriers of each affix; (c) inspect entry-slot/line-position context so the
main script can test slot/role correlation; (d) sanity-check the numeral +
subscript guard (R464).

Stdlib only.  Python 3.14.  Windows E:/ paths.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
raw = json.loads(open(DATA, encoding="utf-8").read())
print("records:", len(raw))

# --- token classification (R461/R377 idiom) ---
re_syl = re.compile(r"^[A-Z]{1,3}[₀-₉]{0,2}$")
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3",
       "₄": "4", "₅": "5", "₆": "6", "₇": "7",
       "₈": "8", "₉": "9"}
NEWLINE = "\n"
DAMAGE = "\U0001076b"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102", "\U0001076c"}
SEP = {"", "—", "–", "·", "[", "]", "?", ":", "|",
       "\U0001076b"} | DIVIDERS
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹"
                 "⁰⁄₀₁₂₃₄₅₆"
                 "₇₈₉⅛⅙⅔⅚⅜⅝"
                 "⅞½⅓⅖⅕⅗¼¾")
NUM_RE = re.compile(r"^\d+$")


def signs(tok):
    return [p for p in tok.split("-") if p]


def is_pure_syllabic(tok):
    sg = signs(tok)
    return bool(sg) and all(re_syl.fullmatch(p) for p in sg)


def is_numeral(s):
    s = (s or "").strip()
    if not s or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F and c != DAMAGE for c in s):
        return True
    if any(0x10100 <= ord(c) <= 0x1013F for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(c in FRAC_CHARS for c in s) and not any(c.isalpha() for c in s):
        return True
    return False


# Build the NAME pool (multi-sign pure-syllabic) freq over types.
freq = Counter()
tok_recs = defaultdict(set)
for tid, e in raw.items():
    if not isinstance(e, dict):
        continue
    for w in (e.get("transliteratedWords") or []):
        s = str(w).strip()
        if is_pure_syllabic(s) and len(signs(s)) >= 2:
            freq[s] += 1
            tok_recs[s].add(tid)

print("multi-sign pure-syllabic TYPES:", len(freq))
print("total occ:", sum(freq.values()))


def first(tok, k):
    sg = signs(tok)
    return tuple(sg[:k]) if len(sg) >= k + 1 else ()  # need >=1 stem sign left


def last(tok, k):
    sg = signs(tok)
    return tuple(sg[-k:]) if len(sg) >= k + 1 else ()


# --- named prefixes ---
PREFIXES = {"A-": ("A",), "U-NA-": ("U", "NA"), "JA-SA-": ("JA", "SA"),
            "A-TA-": ("A", "TA")}
SUFFIXES = {"-NA-SI": ("NA", "SI"), "-NE": ("NE",), "-RE": ("RE",),
            "-TE": ("TE",), "-JE": ("JE",), "-E": ("E",)}

print("\n=== PREFIX carrier TYPE counts (multi-sign pool) ===")
for lab, seq in PREFIXES.items():
    k = len(seq)
    carriers = [t for t in freq if first(t, k) == seq]
    n_occ = sum(freq[t] for t in carriers)
    print(f"  {lab:<8} types={len(carriers):4d}  occ={n_occ:5d}  "
          f"e.g. {sorted(carriers, key=lambda t:-freq[t])[:6]}")

print("\n=== SUFFIX carrier TYPE counts (multi-sign pool) ===")
for lab, seq in SUFFIXES.items():
    k = len(seq)
    carriers = [t for t in freq if last(t, k) == seq]
    n_occ = sum(freq[t] for t in carriers)
    print(f"  {lab:<8} types={len(carriers):4d}  occ={n_occ:5d}  "
          f"e.g. {sorted(carriers, key=lambda t:-freq[t])[:6]}")

# --- prefixed/unprefixed stem co-occurrence quick check for A- ---
print("\n=== A- prefix: does bare stem also exist? (first 25) ===")
n_hit = 0
for t in sorted(freq):
    sg = signs(t)
    if sg[0] == "A" and len(sg) >= 3:
        stem = "-".join(sg[1:])
        if stem in freq:
            n_hit += 1
            if n_hit <= 25:
                print(f"    A-{stem}={freq[t]:<3} || {stem}={freq[stem]}")
print("  total A-stem with attested bare stem:", n_hit)

# --- -NA-SI / -NA / -SI / -TI alternation seed (paradigm) ---
print("\n=== stems seen with -NA-SI and also -NA/-SI/-TI/-NA-TI ===")
SUF_SET = {("NA", "SI"), ("NA",), ("SI",), ("TI",), ("NA", "TI")}
stem_suf = defaultdict(set)
for t in freq:
    sg = signs(t)
    for L in (1, 2):
        if len(sg) > L:
            suf = tuple(sg[-L:])
            if suf in SUF_SET:
                stem_suf[tuple(sg[:-L])].add(suf)
multi = {s: v for s, v in stem_suf.items() if len(v) >= 2}
print("  stems with >=2 of {NA-SI,NA,SI,TI,NA-TI}:", len(multi))
for s, v in sorted(multi.items(), key=lambda kv: -len(kv[1]))[:20]:
    print(f"    {'-'.join(s):<18} {sorted('-'.join(x) for x in v)}")

# --- entry slot probe for a couple of suffix carriers (line position) ---
print("\n=== sample line-position for -NE / -RE carriers (admin tablets) ===")


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == NEWLINE:
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def content(line):
    return [t for t in line if str(t).strip() not in SEP and str(t).strip()]


def show_suffix_slots(seq, lab, maxn=12):
    k = len(seq)
    rows = []
    for tid, e in raw.items():
        if not isinstance(e, dict):
            continue
        tw = e.get("transliteratedWords") or []
        clines = [content(ln) for ln in split_lines(tw) if content(ln)]
        for li, cl in enumerate(clines):
            for ci, tok in enumerate(cl):
                if is_pure_syllabic(str(tok)) and last(str(tok), k) == seq \
                        and len(signs(str(tok))) >= 2:
                    nxt = cl[ci + 1] if ci + 1 < len(cl) else "$"
                    prv = cl[ci - 1] if ci > 0 else "^"
                    pos = ("INIT" if ci == 0 else
                           ("FINAL" if ci + 1 == len(cl) else "MED"))
                    num_after = is_numeral(str(nxt))
                    rows.append((tid, tok, pos, prv, nxt, num_after))
    posc = Counter(r[2] for r in rows)
    numc = sum(1 for r in rows if r[5])
    print(f"  {lab}: N_occ={len(rows)}  pos={dict(posc)}  "
          f"followed-by-numeral={numc}/{len(rows)}")
    for r in rows[:maxn]:
        print(f"      {r[0]:<10} {str(r[3])[:8]:>8} > {r[1]:<14} > "
              f"{str(r[4])[:10]:<10}  {r[2]}  num_after={r[5]}")


show_suffix_slots(("NE",), "-NE")
show_suffix_slots(("RE",), "-RE")
show_suffix_slots(("TE",), "-TE")
show_suffix_slots(("NA", "SI"), "-NA-SI")
