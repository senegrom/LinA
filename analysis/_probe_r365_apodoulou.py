"""Probe Apodoulou content and ID naming."""
import json
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

with open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json',
          encoding='utf-8') as fh:
    d = json.load(fh)

for site_key in ['Apodoulou', 'Iouktas', 'Palaikastro', 'Syme', 'Psykhro',
                 'Troullos', 'Kophinas', 'Vrysinas', 'Zominthos',
                 'Skoteino Cave', 'Traostalos']:
    print(f'\n--- {site_key} ---')
    names = [k for k, v in d.items() if (v.get('site') or '').strip() == site_key]
    for n in names:
        rec = d[n]
        sup = (rec.get('support') or '').strip()
        toks = [t for t in (rec.get('transliteratedWords') or [])
                if t and t.strip() and t not in {'\n', ' '}]
        print(f"  {n}  [{sup}]  ({len(toks)} toks): {toks}")
