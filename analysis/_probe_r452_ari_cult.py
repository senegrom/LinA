"""Probe: why did A-RI flag cult? Dump full token lists of its inscriptions
and check which tokens intersect the cult/za-libation sets."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
d = json.loads(DATA.read_text(encoding="utf-8"))

SUB = {"₂": "2", "₃": "3"}


def norm(t):
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


CULT_FORMULA = {
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "I-DA-SA-SA-RA-ME",
    "A-TA-I-*301-WA-JA", "TA-NA-I-*301-U-TI-NU", "JA-DI-KI-TU", "DI-KI-TE",
    "U-NA-KA-NA-SI", "I-PI-NA-MA", "I-DA-MA-TE", "DA-MA-TE", "SI-RU-TE",
    "DU-PU2-RE", "DI-DI-KA-SE", "PI-TE-RI", "*28B-NU-MA-RE",
    "SA-RA-ME", "SA-RA", "JA-SA-MU", "A-TA-I-*301-DE-KA",
}
ZA_LIBATION = {"*28B-NU-MA-RE", "A-TA-I-*301-WA-JA", "JA-SA-MU",
               "DA-DU-MA-TA", "I-NA-WA"}

for k, e in d.items():
    if not isinstance(e, dict):
        continue
    tw = e.get("transliteratedWords") or []
    nrm = [norm(t) for t in tw if isinstance(t, str)]
    if "A-RI" in nrm:
        name = e.get("name") or k
        hits_cf = set(nrm) & CULT_FORMULA
        hits_za = set(nrm) & ZA_LIBATION
        print(f"=== {name} ({e.get('site')}) ===")
        print("  tokens:", [t for t in tw if isinstance(t, str)])
        print("  CULT_FORMULA hits:", hits_cf)
        print("  ZA_LIBATION  hits:", hits_za)
        print()
