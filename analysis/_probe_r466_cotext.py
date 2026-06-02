"""R466 probe 2: co-text of each anchor attestation + the libation S2 toponym
slot (Dikte/Ida) attestations across sites + ethnikon variants.

For each anchor inscription, print the full transliterated token stream with
the anchor highlighted, its line position, and neighbouring lexemes/commodities/
numerals. Also dump every record containing DI-KI-TE / I-DA / SU-KI-RI-TE-I-JA
to characterise the cult-string toponym slot and the Sybrita-ethnikon.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
raw = json.loads(DATA.read_text(encoding="utf-8"))
recs = list(raw.values())


def tokens_of(rec):
    v = rec.get("transliteratedWords")
    return [w for w in v if isinstance(w, str)] if isinstance(v, list) else []


def rid(rec):
    return str(rec.get("name", "?"))


by_id = {rid(r): r for r in recs}


def show(rec, anchor=None):
    toks = tokens_of(rec)
    out = []
    for t in toks:
        if t == "\n":
            out.append("/")
        elif anchor and t == anchor:
            out.append(f"<<{t}>>")
        else:
            out.append(t)
    print(f"    {rid(rec):10s} [{rec.get('support'):12s}] site={rec.get('site')}")
    print("       " + " ".join(out))


print("=" * 70)
print("ANCHOR CO-TEXT")
print("=" * 70)
ANCHORS = {
    "PA-I-TO": ["HT97a", "HT120"],
    "U-MI-NA-SI": ["HT28b", "HT117a"],
    "SE-TO-I-JA": ["PRZa1"],
    "SU-KI-RI-TA": ["PHWa32"],
}
for anc, ids in ANCHORS.items():
    print(f"\n--- {anc} ---")
    for i in ids:
        if i in by_id:
            show(by_id[i], anc)

# also longer/ethnikon variant of Sybrita
print("\n--- SU-KI-RI-TE-I-JA (ethnikon variant of Sybrita?) ---")
for r in recs:
    if "SU-KI-RI-TE-I-JA" in tokens_of(r):
        show(r, "SU-KI-RI-TE-I-JA")

# ---- libation S2 toponym slot: DI-KI-TE / I-DA family ----
print("\n" + "=" * 70)
print("LIBATION S2 TOPONYM-SLOT FAMILY (Dikte / Ida) -- attestations")
print("=" * 70)
DIKTE_FORMS = set()
IDA_FORMS = set()
allforms = Counter()
for r in recs:
    for t in tokens_of(r):
        allforms[t] += 1
        if "DI-KI-TE" in t:
            DIKTE_FORMS.add(t)
        if t.startswith("I-DA") or t == "I-DA":
            IDA_FORMS.add(t)

print("\nDI-KI-TE-bearing forms (Dikte mountain/sanctuary?):")
for f in sorted(DIKTE_FORMS):
    ids = [rid(r) for r in recs if f in tokens_of(r)]
    sites = sorted({by_id[i].get("site") for i in ids})
    print(f"   {f:32s} x{allforms[f]:<3d} ids={ids} sites={sites}")

print("\nI-DA*-bearing forms (Ida mountain?):")
for f in sorted(IDA_FORMS):
    ids = [rid(r) for r in recs if f in tokens_of(r)]
    sites = sorted({by_id[i].get("site") for i in ids})
    print(f"   {f:32s} x{allforms[f]:<3d} ids={ids} sites={sites}")

# show a couple of full libation strings with these
print("\n--- sample libation inscriptions carrying a DI-KI-TE/I-DA form ---")
seen = set()
for r in recs:
    toks = tokens_of(r)
    if any(("DI-KI-TE" in t or t.startswith("I-DA")) for t in toks):
        if rid(r) not in seen:
            seen.add(rid(r))
            show(r)
