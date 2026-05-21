"""R271 probe: where do the 'CONFIRMED' LinA toponyms appear in the
corpus?  HT/ZA/GO admin tablets vs other supports?

Confirms or refutes the caveat that only KU-NI-SU, PA-I-TO, KU-PA3-NU
surface on admin tablets, and the other CONFIRMED toponyms (Sybrita,
Inatos, Ida, Daos, Setoia, Dikte) appear on libation / sealing / non-
admin supports.
"""
import json
from collections import Counter
from pathlib import Path

d = json.loads(Path(
    "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
).read_text(encoding="utf-8"))

confirmed = ['SU-KI-RI-TA', 'WI-NA-DU', 'I-DA', 'DA-WA',
             'SE-TO-I-JA', 'DI-KI-TE', 'KU-NI-SU', 'PA-I-TO',
             'KU-PA₃-NU']

for tn in confirmed:
    series_support = Counter()
    for k, e in d.items():
        name = e.get('name', k) or k
        sup = e.get('support', '') or ''
        words = e.get('transliteratedWords') or []
        if any(tn == w for w in words if isinstance(w, str)):
            pfx = name[:2]
            is_admin = (pfx in ('HT', 'ZA', 'GO')
                        and sup == 'Tablet'
                        and 'Z' not in name[2:])
            series_support[(pfx, sup, is_admin)] += 1
    print(f"\n{tn:18s} -> count={sum(series_support.values())}")
    for (pfx, sup, is_admin), n in series_support.most_common():
        flag = 'ADMIN' if is_admin else 'non-admin'
        print(f"    {pfx} / {sup:<20s} -> {n:>3d}  [{flag}]")
