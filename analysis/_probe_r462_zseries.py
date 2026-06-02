"""R462 probe: GORILA Z-series classification. Inscription IDs with an infix
Za/Zb/Zc/Ze/Zf/Zg are the religious/votive 'Z' series. Check that the formula
bearers are Z-series and that the 3 HT 'leakage' tablets are NOT, and quantify
admin-structure (presence of numerals/commodity logograms) per formula bearer."""
import json
import re
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.load(open(DATA, encoding="utf-8"))

# Z-series infix: letters after the site prefix, e.g. IOZa2, PKZb..., KHZc106, PLZf1
Z_RE = re.compile(r"Z[a-g]")

FORMULA_MARKERS = [
    "A-TA-I-*301", "TA-NA-I-*301", "JA-TA-I-*301", "A-NA-TI-*301",
    "JA-SA-SA-RA", "A-SA-SA-RA", "SA-SA-RA", "U-NA-KA-NA", "U-NA-RU-KA",
    "I-PI-NA-MA", "I-PI-NA-MI", "I-PI-NA", "SI-RU-TE", "SI-RU",
    "JA-DI-KI-TE", "A-DI-KI-TE", "JA-DI-KI-TU", "*301-WA", "*301-U",
]
markers = [m.replace("₂", "2").replace("₃", "3") for m in FORMULA_MARKERS]

COMMODITY = {"GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
             "TELA", "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM",
             "CROC", "NI", "KU-RO", "KI-RO"}


def has_admin_struct(words):
    """True if the inscription has numeral tokens or commodity logograms or
    a KU-RO/KI-RO ledger marker (admin signature)."""
    for w in words:
        if not isinstance(w, str):
            continue
        s = w.strip()
        if not s or s == "\n":
            continue
        if re.fullmatch(r"\d+", s):
            return True
        if any(0x10740 <= ord(c) <= 0x1077F for c in s):  # Aegean numerals
            return True
        base = s.split("+")[0]
        if base in COMMODITY or s in COMMODITY:
            return True
    return False


rows = []
for name, e in data.items():
    words = e.get("transliteratedWords", []) or []
    text = " ".join(w for w in words if isinstance(w, str) and w != "\n").replace("₂", "2").replace("₃", "3")
    if any(m in text for m in markers):
        zser = bool(Z_RE.search(name))
        admin = has_admin_struct(words)
        rows.append((name, zser, admin, (e.get("support") or "?").strip(), text[:80]))

rows.sort()
print(f"FORMULA-MARKER bearers: {len(rows)}")
print(f"{'id':<10s} {'Zser':<5s} {'admin':<6s} {'support':<14s} text")
for name, zser, admin, sup, text in rows:
    flag = ""
    if not zser:
        flag = "  <-- NOT Z-series"
    if admin:
        flag += "  <-- ADMIN-STRUCT"
    print(f"{name:<10s} {str(zser):<5s} {str(admin):<6s} {sup:<14s} {text}{flag}")

print()
print("Z-series formula bearers WITHOUT admin structure (candidate libation):",
      sum(1 for _, z, a, _, _ in rows if z and not a))
print("NON-Z-series OR admin-structure (quarantine):",
      sum(1 for _, z, a, _, _ in rows if not z or a))
