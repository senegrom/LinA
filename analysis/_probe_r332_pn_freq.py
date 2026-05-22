"""Probe attestation frequency of candidate LinA PNs in admin tablets."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")

CANDIDATES = [
    # From R332 prompt
    "MA-RU", "SI-WA", "JA-MI", "TA-TE", "A-PA-RU", "KU-PA3-NA-TU",
    "SI-DA-RE", "KI-TA-NA-SI", "DA-NA-NU", "I-DA-MA-TE", "WA-DU-NA",
    "ME-KI-DI", "A-MI-DA-WO", "KA-PA", "A-DU-WA-WO", "SI-RU-TE",
    "PA-JA-RE", "KI-RE-TA", "KU-RI-PA", "WI-DI-NA-TI",
    # extra likely PN candidates from Younger inventory
    "QA-QA-RU", "TI-TI-KU", "QE-SI-PE-E", "JA-DI", "DA-KU-NA",
    "KU-PA3-NU", "I-DU-NE-SI", "WA-NA-KA", "I-JA-PA", "QA-TI-DA-TE",
    "JA-KU-NA", "U-PA", "U-KA-RE", "I-TA-JA", "PI-TA-KE-SI",
    "TU-RU-SA", "KU-RU-MA", "DA-WE-DA", "RA-TI-SE", "TA-SI-SE",
    "NI-SU-DI-NE", "DI-KI-SE", "RA-MA-NU-RE", "KU-PA3", "DI-RE-NA",
    "I-NA-TA-I-ZU-DI-SI", "KU-RO",   # control
]


def is_admin(name: str, support: str) -> bool:
    if not (name.startswith("HT") or name.startswith("ZA") or name.startswith("GO")):
        return False
    if support != "Tablet":
        return False
    if "Z" in name[2:]:
        return False
    return True


def main() -> None:
    d = json.loads(DATA.read_text(encoding="utf-8"))
    admin_counts: Counter = Counter()
    all_counts: Counter = Counter()
    admin_tablets = 0
    all_tablets = 0
    for k, e in d.items():
        name = e.get("name", k) or k
        support = e.get("support", "") or ""
        all_tablets += 1
        admin = is_admin(name, support)
        if admin:
            admin_tablets += 1
        for w in (e.get("transliteratedWords") or []):
            if isinstance(w, str):
                w = w.strip()
                all_counts[w] += 1
                if admin:
                    admin_counts[w] += 1
    print(f"admin tablets: {admin_tablets} / all docs: {all_tablets}")
    print(f"{'token':<20s} {'admin':>5s} {'all':>5s}")
    for t in CANDIDATES:
        print(f"{t:<20s} {admin_counts.get(t,0):>5d} {all_counts.get(t,0):>5d}")


if __name__ == "__main__":
    main()
