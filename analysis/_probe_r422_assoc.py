"""Probe: commodity->numeral association model + fraction inventory + livestock signs."""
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

def is_int_num(s):
    return bool(NUM_RE.match(s.strip()))

# Collect every token; find all that look fractional / numeric-but-not-plain-int
frac_like = collections.Counter()
all_tokens = collections.Counter()
for k, v in d.items():
    for t in v.get('transliteratedWords') or []:
        if not isinstance(t, str):
            continue
        ts = t.strip()
        all_tokens[ts] += 1
        if is_int_num(ts):
            continue
        # fraction unicode block superscript/subscript, or contains the fraction slash
        if '⁄' in ts or any(0x2070 <= ord(c) <= 0x209f for c in ts) or ts.startswith('≈') or re.match(r'^\.\d+$', ts):
            frac_like[ts] += 1
        # Aegean numbers block
        elif any(0x10740 <= ord(c) <= 0x1077F for c in ts):
            frac_like['<AEGEAN:%s>' % ts] += 1

print("=== Fraction-like / non-plain-int numeric tokens ===")
for t, c in frac_like.most_common(60):
    print(f"  {t!r:20} {c}")

# Commodity base inventory: all ALLCAPS-ish bases and *NNN bases adjacent to numerals
print("\n=== Bases starting with capital letters or '*', with how often immediately followed by a number ===")
base_total = collections.Counter()
base_num_follow = collections.Counter()
for k, v in d.items():
    tw = v.get('transliteratedWords') or []
    for i, t in enumerate(tw):
        if not isinstance(t, str):
            continue
        ts = t.strip()
        if not ts or ts == '\n' or ts == '𐄁':
            continue
        if is_int_num(ts):
            continue
        base = ts.split('+')[0]
        # is it a "logogram-ish" token? uppercase or asterisk
        is_logoish = base.startswith('*') or (base.isupper() and '-' not in base and len(base) <= 5) or base in ('GRA','OLE','OLIV','VIN','NI','FIC','VIR','CYP','AROM','HIDE','TELA','TEL','LANA','MA-RU')
        if not is_logoish:
            continue
        base_total[base] += 1
        # immediate next non-blank token numeric?
        nxt = None
        for j in range(i+1, len(tw)):
            tj = tw[j].strip() if isinstance(tw[j], str) else ''
            if tj in ('', '\n', '𐄁'):
                continue
            nxt = tj
            break
        if nxt is not None and (is_int_num(nxt) or nxt in frac_like or '⁄' in nxt):
            base_num_follow[base] += 1

print(f"{'base':<14}{'total':>7}{'numFollow':>10}{'pct':>6}")
for base, tot in base_total.most_common(60):
    nf = base_num_follow[base]
    pct = 100*nf/tot if tot else 0
    print(f"  {base:<12}{tot:>7}{nf:>10}{pct:>5.0f}%")
