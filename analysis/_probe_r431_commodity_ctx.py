"""Probe: for each integer quantity, find the governing commodity (preceding
commodity ideogram on the same line / immediately before the numeral run).
Report commodity -> integer-quantity distribution & fraction presence."""
import json
import sys
import collections
import re

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    inscr = json.load(f)

NUM_RE = re.compile(r"^\d+$")
WORD_DIV = "\U00010101"
DAMAGE = "\U0001076b"

FRAC = {
    "¹⁄₂", "¹⁄₃", "¹⁄₄", "¹⁄₅", "¹⁄₆", "¹⁄₇", "¹⁄₈", "¹⁄₁₆",
    "²⁄₃", "²⁄₅", "³⁄₄", "³⁄₈", "³⁄₅", "⁴⁄₅", "⁵⁄₈",
    "≈ ¹⁄₄", "≈ ¹⁄₆", ".3",
}

# commodity bases (from R422 BASE_CLASS) -> class label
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

# For each commodity ideogram occurrence, read the numeral run after it.
# Record: integer part, whether a fraction was present.
comm_int = collections.defaultdict(list)   # class -> list of integer parts
comm_hasfrac = collections.defaultdict(lambda: [0, 0])  # class -> [with_frac, total]
all_ints = []
n_with_frac = 0
n_pairs = 0

for tablet, rec in inscr.items():
    if not isinstance(rec, dict):
        continue
    tw = rec.get("transliteratedWords") or []
    n = len(tw)
    for i, tok in enumerate(tw):
        if not isinstance(tok, str):
            continue
        ts = tok.strip()
        base = base_of(ts)
        klass = BASE_CLASS.get(base)
        if klass is None:
            continue
        # read numeral run after position i
        j = i + 1
        intpart = 0
        fracpart = 0.0
        hasint = False
        hasfrac = False
        while j < n:
            u = tw[j].strip() if isinstance(tw[j], str) else ""
            if u == WORD_DIV:
                j += 1
                continue
            if u == "\n" or DAMAGE in u:
                break
            if NUM_RE.match(u):
                intpart += int(u)
                hasint = True
                j += 1
                continue
            if u in FRAC:
                hasfrac = True
                j += 1
                continue
            break
        if hasint:
            comm_int[klass].append(intpart)
            all_ints.append(intpart)
            comm_hasfrac[klass][1] += 1
            if hasfrac:
                comm_hasfrac[klass][0] += 1
                n_with_frac += 1
            n_pairs += 1

print("commodity-attached integer quantities (pairs):", n_pairs)
print("of which carry a fraction:", n_with_frac)
print()
print(f"{'class':<12}{'n':>5}{'min':>5}{'max':>6}{'mean':>8}{'%frac':>8}")
for c in sorted(comm_int, key=lambda k: -len(comm_int[k])):
    vals = comm_int[c]
    wf, tot = comm_hasfrac[c]
    pf = 100.0 * wf / tot if tot else 0
    print(f"{c:<12}{len(vals):>5}{min(vals):>5}{max(vals):>6}{sum(vals)/len(vals):>8.1f}{pf:>7.1f}%")

# round-number rate per class (multiples of 10, >=10)
print("\nRound (mult of 10, value>=10) rate per class:")
for c in sorted(comm_int, key=lambda k: -len(comm_int[k])):
    vals = [v for v in comm_int[c] if v > 0]
    if not vals:
        continue
    rnd = sum(1 for v in vals if v % 10 == 0)
    print(f"  {c:<12} {rnd}/{len(vals)} = {100.0*rnd/len(vals):.1f}%")
