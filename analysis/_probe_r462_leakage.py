"""R462 probe: inspect (a) the 3 Tablet 'formula' hits + admin/inked/metal
bearers (register-leakage candidates), (b) a sample of stone vessels that do
NOT bear the formula (Zakros etc.), to inform the selection criterion and the
admin-separation test."""
import json
import sys

sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.load(open(DATA, encoding="utf-8"))


def show(name):
    e = data.get(name)
    if e is None:
        print(f"  !! {name} not found")
        return
    words = e.get("transliteratedWords", []) or []
    text = " ".join(w if w != "\n" else "/" for w in words if isinstance(w, str))
    print(f"  {name:<10s} [{(e.get('support') or '?').strip()}] "
          f"site={(e.get('site') or '?').strip()} ctx={(e.get('context') or '').strip()!r}")
    print(f"       {text}")


print("=== LEAKAGE CANDIDATES (formula markers on non-stone supports) ===")
for n in ["HT55a", "HT90", "HT115a", "KHZc106", "POZc1", "PLZf1", "IOZb10"]:
    show(n)
print()

print("=== Sample STONE VESSELS that do NOT carry the formula (Zakros-heavy) ===")
# enumerate stone vessels lacking formula markers
FORMULA_MARKERS = [
    "A-TA-I-*301", "TA-NA-I-*301", "JA-TA-I-*301", "A-NA-TI-*301",
    "JA-SA-SA-RA", "A-SA-SA-RA", "SA-SA-RA", "U-NA-KA-NA", "U-NA-RU-KA",
    "I-PI-NA-MA", "I-PI-NA-MI", "I-PI-NA", "SI-RU-TE", "SI-RU",
    "JA-DI-KI-TE", "A-DI-KI-TE", "JA-DI-KI-TU", "*301-WA", "*301-U",
]
markers = [m.replace("₂", "2").replace("₃", "3") for m in FORMULA_MARKERS]
nonform_sv = []
for name, e in data.items():
    if (e.get("support") or "").strip() != "Stone vessel":
        continue
    words = e.get("transliteratedWords", []) or []
    text = " ".join(w for w in words if isinstance(w, str) and w != "\n").replace("₂", "2").replace("₃", "3")
    if not any(m in text for m in markers):
        nonform_sv.append((name, (e.get("site") or "?").strip(), text))
print(f"  N stone vessels WITHOUT formula markers: {len(nonform_sv)}")
for name, site, text in sorted(nonform_sv)[:40]:
    print(f"    {name:<10s} {site:<14s} {text[:90]}")
