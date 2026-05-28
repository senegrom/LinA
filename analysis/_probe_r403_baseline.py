"""Probe Theran + Cretan peak corpus sizes for R403."""
import json
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")

with open(DATA, encoding="utf-8") as f:
    corpus = json.load(f)

# Peak sanctuary sites (Cretan)
CRETAN_PEAK = {
    "Iouktas", "Palaikastro", "Syme", "Arkhalkhori", "Psykhro",
    "Apodoulou", "Vrysinas", "Kophinas", "Troullos", "Traostalos",
    "Skoteino Cave", "Zominthos", "Prophitis Ilias"
}
THERAN = {"Thera"}

# Per-site counts of inscriptions and supports
the_recs = []
crp_recs = []
for k, e in corpus.items():
    s = (e.get("site") or "").strip()
    sup = (e.get("support") or "").strip()
    tw = e.get("transliteratedWords") or []
    if not isinstance(tw, list):
        tw = []
    if s in THERAN:
        the_recs.append((k, sup, tw))
    elif s in CRETAN_PEAK:
        crp_recs.append((k, s, sup, tw))

print("THERAN INSCRIPTIONS:", len(the_recs))
print("CRETAN-PEAK INSCRIPTIONS:", len(crp_recs))

# Support breakdown
the_sup = Counter()
crp_sup = Counter()
for _, sup, _ in the_recs:
    the_sup[sup] += 1
for _, _, sup, _ in crp_recs:
    crp_sup[sup] += 1
print()
print("THERAN SUPPORTS:")
for s, n in the_sup.most_common():
    print(f"  {n:3d}  {s!r}")
print()
print("CRETAN-PEAK SUPPORTS:")
for s, n in crp_sup.most_common():
    print(f"  {n:3d}  {s!r}")

# Sample inscriptions
print()
print("== THERA SAMPLES ==")
for k, sup, tw in the_recs[:5]:
    print(f"  {k} [{sup}] {tw}")
print()
print("== CRETAN PEAK SAMPLES ==")
for k, s, sup, tw in crp_recs[:5]:
    print(f"  {k} [{s}, {sup}] {tw}")
