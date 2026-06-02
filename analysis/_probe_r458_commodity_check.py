"""R458 self-audit probe: is the 'commodity DRIFT' a real diachronic signal or
an artifact of (a) tiny EARLY N=16 with CAP/HIDE singletons, (b) Petras-specific
content, (c) place (HT vs KH) not time?
Also: where does the EARLY CAP/HIDE come from? print the actual tablets."""
import io
import json
import re
import sys
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    raw = json.load(f)

COMMODITY_BASES = ['GRA', 'OLE', 'OLIV', 'VIN', 'CYP', 'FIC', 'VIR', 'VAS',
                   'TELA', 'TEL', 'LANA', 'AROM', 'CROC', 'BOS', 'OVIS',
                   'SUS', 'CAP', 'EQU', 'FAR', 'HIDE', 'MUL', 'RICE']


def commodity_base(s):
    if s == 'NI':
        return 'FIC'
    for head in sorted(COMMODITY_BASES, key=len, reverse=True):
        if s == head:
            return head
        if s.startswith(head) and (len(s) == len(head) or s[len(head)] in '+-*123456789mfₘ['):
            return head
    return None


EARLY_SITES = {'Phaistos', 'Petras'}

# Find EARLY tablets carrying CAP or HIDE
print("=== EARLY (Phaistos/Petras) tablets carrying CAP or HIDE ===")
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get('site') or '').strip()
    if site not in EARLY_SITES:
        continue
    sup = (rec.get('support') or '').lower()
    if 'tablet' not in sup:
        continue
    tw = rec.get('transliteratedWords') or []
    bases = [commodity_base(str(t).strip()) for t in tw]
    bases = [b for b in bases if b]
    if 'CAP' in bases or 'HIDE' in bases:
        print(f"  {iid} site={site} support={rec.get('support')}")
        print(f"    commodities: {Counter(bases)}")
        print(f"    raw: {[str(t).strip() for t in tw if str(t).strip() not in ('', chr(10))]}")
print()

# Per-site EARLY commodity breakdown (Phaistos vs Petras separately)
print("=== EARLY commodity tokens, Phaistos vs Petras separately (ADMIN tablets) ===")
for target in ['Phaistos', 'Petras']:
    cc = Counter()
    ntab = 0
    for iid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        if (rec.get('site') or '').strip() != target:
            continue
        if 'tablet' not in (rec.get('support') or '').lower():
            continue
        ntab += 1
        for t in (rec.get('transliteratedWords') or []):
            b = commodity_base(str(t).strip())
            if b:
                cc[b] += 1
    print(f"  {target}: {ntab} tablets, commodities = {dict(cc.most_common())}")
print()

# How many DISTINCT early tablets carry ANY commodity at all?
print("=== EARLY commodity-bearing tablet count ===")
n_comm_tab = 0
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    if (rec.get('site') or '').strip() not in EARLY_SITES:
        continue
    if 'tablet' not in (rec.get('support') or '').lower():
        continue
    if any(commodity_base(str(t).strip()) for t in (rec.get('transliteratedWords') or [])):
        n_comm_tab += 1
print(f"  EARLY tablets with >=1 commodity: {n_comm_tab}")
print("  => the EARLY commodity sample is concentrated in very few tablets;")
print("     CAP/HIDE may be one or two Petras/Phaistos tablets each.")
