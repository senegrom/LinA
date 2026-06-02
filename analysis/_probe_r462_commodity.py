"""R462 probe: pin down commodity detection. Check SYZa2 (-OLIV/-OLE embedded),
PLZf1 (NI-NU-NI false positive), ZAZb3 (A-TA-I-*301-DE-KA head not in inventory),
and which primary records carry a genuine standalone commodity logogram."""
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.load(open(DATA, encoding="utf-8"))

for n in ["SYZa2", "PLZf1", "ZAZb3", "IOZa16"]:
    e = data[n]
    print(n, "support=", e.get("support"), "site=", e.get("site"))
    print("   transliteratedWords:", e.get("transliteratedWords"))
    print()

# Genuine standalone commodity logograms: token IS exactly the logogram, or
# token is logogram+modifier like OLE+DI, GRA+PA, OLIV 1. Embedded -OLE/-OLIV
# inside a syllabic word (U-NA-KA-NA-SI-OLE, JA-SU-MA-TU-OLIV) is a LIGATURED
# offering-substance suffix, NOT a free commodity tally token.
COMMOD = {"GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
          "TELA", "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM",
          "CROC", "NI"}

def standalone_commodity(tok):
    # exact, or logogram with + ligature/modifier as the FIRST element
    if tok in COMMOD:
        return tok
    head = tok.split("+")[0]
    if head in COMMOD and ("+" in tok):
        return tok
    return None

print("Standalone-commodity check on a few tokens:")
for t in ["AROM", "NI-NU-NI", "U-NA-KA-NA-SI-OLE", "JA-SU-MA-TU-OLIV",
          "OLE+DI", "GRA+PA", "VIN", "NI"]:
    print(f"   {t:<22s} -> {standalone_commodity(t)}")
