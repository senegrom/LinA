"""R426 probe: pull inscription IDs + sites for the attested candidate tokens,
so the main table can cite exact attestations (R424 method)."""
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
raw = json.loads(DATA.read_text(encoding="utf-8"))
recs = list(raw.values()) if isinstance(raw, dict) else list(raw)


def tokens_of(rec):
    v = rec.get("transliteratedWords")
    return [w for w in v if isinstance(w, str)] if isinstance(v, list) else []


TARGETS = ["PA-I-TO", "U-MI-NA-SI", "KU-NI-SU", "KU-NI", "KU-NI-TE",
           "PA-I-KI", "MI-NA", "KU-TU-KO-RE"]
for tgt in TARGETS:
    rows = []
    for rec in recs:
        rid = str(rec.get("name", rec.get("id", "?")))
        site = rec.get("site", "?")
        support = rec.get("support", "?")
        toks = tokens_of(rec)
        c = toks.count(tgt)
        if c:
            rows.append((rid, site, support, c))
    print(f"\n{tgt}:  total exact occurrences = {sum(r[3] for r in rows)} across {len(rows)} inscriptions")
    for rid, site, support, c in rows:
        print(f"    {rid:10s} site={site:18s} support={support:10s} x{c}")
