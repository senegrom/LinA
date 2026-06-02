"""Probe: using the R431 read-run model, how many fraction-bearing quantities
attach DIRECTLY to each commodity ideogram? And what raw fraction glyphs?

Two attachment models:
 (A) DIRECT: commodity ideogram immediately followed by numeral run (R431).
 (B) SECTION-HEAD: commodity heads a section; fractions on subsequent
     name+number lines belong to that commodity (LinA list structure).
We report both, with the RAW fraction glyph (from words stream) per commodity.
"""
import json
import re
import sys
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
FRAC_LO = 0x10740
FRAC_HI = 0x10755
WORD_DIV = "\U00010101"
DAMAGE = "\U0001076b"
NUM_RE = re.compile(r"^\d+$")

BASE_CLASS = {
    "GRA": "GRA", "OLE": "OLE", "OLIV": "OLIV", "VIN": "VIN",
    "NI": "FIG", "FIC": "FIG", "VIR": "VIR", "MUL": "VIR",
    "CYP": "CYP", "AROM": "AROM", "CROC": "AROM",
    "HIDE": "HIDE", "TELA": "TELA", "TEL": "TELA", "*164": "TELA",
    "LANA": "TELA", "MA-RU": "TELA",
    "*21F": "LIVESTOCK", "*21M": "LIVESTOCK", "*22F": "LIVESTOCK",
    "*22M": "LIVESTOCK", "*23M": "LIVESTOCK", "*23F": "LIVESTOCK",
    "BOS": "LIVESTOCK", "BOSm": "LIVESTOCK", "BOSf": "LIVESTOCK",
    "OVIS": "LIVESTOCK", "OVISm": "LIVESTOCK", "OVISf": "LIVESTOCK",
    "CAP": "LIVESTOCK", "CAPm": "LIVESTOCK", "CAPf": "LIVESTOCK",
    "SUS": "LIVESTOCK", "SUSm": "LIVESTOCK", "SUSf": "LIVESTOCK",
    "EQU": "LIVESTOCK",
    "*304": "*30x", "*305": "*30x", "*306": "*30x",
    "*307": "*30x", "*308": "*30x",
}


def base_of(tok):
    return tok.split("+")[0]


def is_int_token(s):
    return bool(NUM_RE.match(s.strip()))


def is_frac_glyph(t):
    return isinstance(t, str) and t != "" and all(FRAC_LO <= ord(c) <= FRAC_HI for c in t)


data = json.load(open(CORPUS, encoding="utf-8"))

# DIRECT attachment: commodity ideogram immediately followed by numeral run.
# Track the RAW fraction glyph from the words stream aligned to the dec stream.
direct_comm_frac = defaultdict(Counter)   # class -> Counter(raw_frac_glyph_token)
direct_comm_total = Counter()             # class -> number of quantities
direct_comm_frac_count = Counter()        # class -> number that have a fraction

n_aligned = 0
for kk, vv in data.items():
    tlw = vv.get("transliteratedWords", [])
    wds = vv.get("words", [])
    aligned = (len(tlw) == len(wds))
    if aligned:
        n_aligned += 1
    n = len(tlw)
    for i, tok in enumerate(tlw):
        if not isinstance(tok, str):
            continue
        klass = BASE_CLASS.get(base_of(tok.strip()))
        if klass is None:
            continue
        # read run from i+1
        j = i + 1
        intpart = 0
        has_int = False
        raw_fracs = []
        # skip leading dividers
        while j < n:
            t = tlw[j].strip() if isinstance(tlw[j], str) else ""
            if t == WORD_DIV:
                j += 1
                continue
            break
        while j < n:
            t = tlw[j].strip() if isinstance(tlw[j], str) else ""
            if t == WORD_DIV:
                j += 1
                continue
            if t == "\n" or DAMAGE in t:
                break
            if is_int_token(t):
                intpart += int(t)
                has_int = True
                j += 1
                continue
            # check raw glyph for fraction
            raw = wds[j] if aligned and j < len(wds) else None
            if is_frac_glyph(raw):
                raw_fracs.append(raw)
                j += 1
                continue
            # also: dec stream could be an editorial fraction string with no raw
            break
        if not has_int and not raw_fracs:
            continue
        direct_comm_total[klass] += 1
        if raw_fracs:
            direct_comm_frac_count[klass] += 1
            for rf in raw_fracs:
                direct_comm_frac[klass][rf] += 1

print("aligned inscriptions:", n_aligned, "/", len(data))
print("\nDIRECT attachment (commodity -> numeral run, raw fraction glyphs):")
print("class        N   w/frac  frac%")
for c in sorted(direct_comm_total, key=lambda k: -direct_comm_total[k]):
    tot = direct_comm_total[c]
    wf = direct_comm_frac_count[c]
    print("  {:<11}{:>4}{:>7}{:>8.1f}%".format(c, tot, wf, 100.0 * wf / tot if tot else 0))
    if direct_comm_frac[c]:
        for rf, cc in direct_comm_frac[c].most_common():
            label = "+".join("U+{:05X}".format(ord(ch)) for ch in rf)
            print("        {:30} x{}".format(label, cc))
