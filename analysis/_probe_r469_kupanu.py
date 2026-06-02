"""R469 self-correction probe:
(1) Where does KU-PA3-NU actually appear? Is it on a GRA tablet (contributor)?
(2) Confirm HT15 'KI-RO 400' should be STANDALONE not HEADER-INLINE.
(3) List the actual debtor/contributor overlap and the GRA tablets each
    overlapping name appears on."""
import json, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json",
                     encoding="utf-8"))

def tw(v): return v.get("transliteratedWords") or []

# (1) KU-PA3-NU everywhere
print("=== KU-PA3-NU attestations ===")
for tid, v in raw.items():
    if not isinstance(v, dict): continue
    toks = tw(v)
    if "KU-PA₃-NU" in toks:
        has_gra = any(isinstance(t, str) and t.startswith("GRA") for t in toks)
        comms = sorted({t for t in toks if isinstance(t, str) and
                        (t.startswith("GRA") or t.startswith("OLE") or
                         t.startswith("VIN") or t.startswith("OLIV") or
                         t.startswith("CYP") or t.startswith("NI") or
                         t.startswith("FIC") or t.startswith("VIR"))})
        print("  %-12s site=%-14s GRA=%s commodities=%s"
              % (tid, v.get("site"), has_gra, comms))

# (2) HT15 line with KI-RO
print("\n=== HT15 (KI-RO 400) raw ===")
for t in tw(raw["HT15"]):
    print("   ", repr(t))

# (3) overlap names and which GRA tablets they're on
overlap = ["QE-RA₂-U", "SA-RU", "U-MI-NA-SI", "KU-PA₃-NU"]
print("\n=== overlap-name attestations on GRA tablets ===")
for nm in overlap:
    gra_tabs = []
    for tid, v in raw.items():
        if not isinstance(v, dict): continue
        toks = tw(v)
        if nm in toks and any(isinstance(t, str) and t.startswith("GRA") for t in toks):
            gra_tabs.append(tid)
    print("  %-12s on GRA tablets: %s" % (nm, gra_tabs))
