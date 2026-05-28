"""Probe: numeral-run extension after a commodity, livestock/textile families, KU/KA disambiguation."""
import json
import collections
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
with open(CORPUS, encoding='utf-8') as f:
    d = json.load(f)

NUM_RE = re.compile(r"^\d+$")
FRAC = {
    '¹⁄₂': 0.5, '¹⁄₃': 1/3, '¹⁄₄': 0.25, '¹⁄₅': 0.2, '¹⁄₆': 1/6,
    '¹⁄₇': 1/7, '¹⁄₈': 0.125, '¹⁄₁₆': 1/16, '²⁄₃': 2/3, '²⁄₅': 0.4,
    '³⁄₄': 0.75, '³⁄₈': 0.375, '³⁄₅': 0.6, '⁴⁄₅': 0.8, '⁵⁄₈': 0.625,
    '≈ ¹⁄₄': 0.25, '≈ ¹⁄₆': 1/6, '.3': 0.3,
}

def is_int(s):
    return bool(NUM_RE.match(s))

def is_fracish(s):
    return s in FRAC or ('⁄' in s)

# Check: after a commodity+int, how often is the NEXT token a fraction (so run = int+frac)?
print("=== Examples of GRA/OLE/VIN/OLIV/NI/VIR/CYP commodity -> numeral run ===")
COMMS = ('GRA','OLE','OLIV','VIN','NI','VIR','CYP','*304','*305','HIDE','*22F','AROM')
examples = []
multi_frac = 0
for k, v in d.items():
    tw = v.get('transliteratedWords') or []
    for i, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        base = t.strip().split('+')[0]
        if base not in COMMS:
            continue
        # gather following run
        run = []
        j = i+1
        seen_int = False
        while j < len(tw):
            tj = tw[j].strip() if isinstance(tw[j], str) else ''
            if tj in ('𐄁',):  # word divider - skip but continue
                j += 1
                continue
            if tj == '\n':
                break
            if is_int(tj):
                run.append(tj); seen_int = True; j += 1; continue
            if is_fracish(tj):
                run.append(tj); j += 1; continue
            break
        if run and len(examples) < 25:
            examples.append((k, t.strip(), run))
        if sum(1 for r in run if is_fracish(r)) >= 1 and seen_int:
            multi_frac += 1

for k, tok, run in examples:
    print(f"  {k:8} {tok:14} -> {run}")
print(f"\n(commodity int+frac combos seen: {multi_frac})")

# Livestock / animal logograms inventory
print("\n=== Animal/livestock-family bases present ===")
animal_re = re.compile(r'^(BOS|OVIS|CAP|SUS|EQU|MUL|\*2[0-9][FM]?|\*1?0?0$)')
animal = collections.Counter()
for k, v in d.items():
    for t in v.get('transliteratedWords') or []:
        if not isinstance(t, str):
            continue
        base = t.strip().split('+')[0]
        if base.startswith(('BOS','OVIS','CAP','SUS','EQU','MUL')) or re.match(r'^\*2[0-9][FM]?$', base) or base in ('*21F','*21M','*22F','*22M','*23M','*23F','*24','*25'):
            animal[base] += 1
print(sorted(animal.items(), key=lambda x:-x[1]))

# Textile family
print("\n=== Textile/wool family bases ===")
tex = collections.Counter()
for k, v in d.items():
    for t in v.get('transliteratedWords') or []:
        if not isinstance(t, str):
            continue
        base = t.strip().split('+')[0]
        if base in ('TELA','TEL','*164','LANA','MA-RU','*54','*146','*166'):
            tex[base] += 1
print(sorted(tex.items(), key=lambda x:-x[1]))

# KU and KA tokens: what full tokens do they come from?
print("\n=== Full tokens whose base is KU / KA ===")
ku = collections.Counter(); ka = collections.Counter()
for k, v in d.items():
    for t in v.get('transliteratedWords') or []:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        b = ts.split('+')[0]
        if b == 'KU':
            ku[ts] += 1
        if b == 'KA':
            ka[ts] += 1
print("KU bases:", ku.most_common(10))
print("KA bases:", ka.most_common(10))
