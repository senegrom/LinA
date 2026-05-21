"""Quick probe of inscriptions.json structure for R315."""
import json
import collections
import sys
sys.stdout.reconfigure(encoding='utf-8')

data = json.loads(open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', encoding='utf-8').read())
print('Total records:', len(data))

sites = collections.Counter()
supports = collections.Counter()
prefixes = collections.Counter()
for k, e in data.items():
    name = e.get('name', k) or k
    if len(name) >= 2:
        prefixes[name[:2]] += 1
    sup = e.get('support', '') or ''
    supports[sup] += 1
print('Top prefixes:', prefixes.most_common(30))
print('Supports:', supports.most_common())
print()

# Look at THE = Thera (coastal/maritime),
# KH = Khania (port),
# ZA = Zakros (coastal palace),
# PK = Palaikastro (coastal),
# IO = Iouktas (mountain shrine - non-maritime cult)
def is_content_token(w: str) -> bool:
    if not w or len(w) < 3:
        return False
    if "-" not in w:
        return False
    if "*" in w or "+" in w:
        return False
    if any(c in w for c in "⁄"):
        return False
    if w in ("None", "double mina"):
        return False
    if "AROM" in w:
        return False
    parts = w.split("-")
    for p in parts:
        if not p:
            return False
        ok = all((c.isalpha() and c.isupper())
                 or ('₀' <= c <= '₉')
                 for c in p)
        if not ok:
            return False
    return True

# Per-site content-token frequencies, all supports
site_tokens = collections.defaultdict(collections.Counter)
for k, e in data.items():
    name = e.get('name', k) or k
    if len(name) < 2:
        continue
    # Get the prefix (alpha portion)
    pre = ""
    for c in name:
        if c.isalpha():
            pre += c
        else:
            break
    pre = pre[:3]  # First 3 letters
    words = e.get('transliteratedWords') or []
    for w in words:
        if isinstance(w, str):
            w = w.strip()
            if is_content_token(w):
                site_tokens[pre][w] += 1

# Show top tokens at the maritime sites and inland sites
maritime_prefixes = ['THE', 'KH', 'ZA', 'PK', 'MA', 'PH']
inland_prefixes = ['HT', 'KN', 'IO', 'AR', 'PE']

print('\nMARITIME (coastal port) SITES:')
for pre in maritime_prefixes:
    if pre in site_tokens:
        print(f' {pre}: {len(site_tokens[pre])} unique content tokens, total {sum(site_tokens[pre].values())}')
        print('   Top 8:', [t for t, c in site_tokens[pre].most_common(8)])

print('\nINLAND/MIXED SITES:')
for pre in inland_prefixes:
    if pre in site_tokens:
        print(f' {pre}: {len(site_tokens[pre])} unique content tokens, total {sum(site_tokens[pre].values())}')
        print('   Top 8:', [t for t, c in site_tokens[pre].most_common(8)])
