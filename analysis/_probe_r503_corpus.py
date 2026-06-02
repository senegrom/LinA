"""R503 probe: verify corpus access, re-derive the opaque recurring set fresh,
and inspect the distributional features each meaning-hypothesis will need:
genre mix, slot, numeral-adjacency, register (admin/cult/seal), site spread,
co-text neighbours.  STDLIB only; reuse R476/R478 loaders."""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
sys.path.insert(0, str(ROOT / "analysis"))
import r476_document_genre_typology as R476  # noqa: E402
import r478_admin_entry_template as R478      # noqa: E402

SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5", "₆": "6",
       "₇": "7", "₈": "8", "₉": "9"}
NEWLINE = "\n"
DAMAGE = "\U0001076b"
DIVIDERS = {"\U00010101", "\U00010100", "\U00010102"}
SEP = {"", "—", "–", "·", "・", "[", "]", "?", ":", "|", "≈", " ", "\n"} | DIVIDERS


def norm(t: str) -> str:
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


def is_structural(t: str) -> bool:
    s = (t or "").strip()
    return (not s) or s in SEP or (bool(s) and all(c == DAMAGE for c in s))


def signs(t: str):
    return [p for p in norm(t).split("-") if p]


def is_candidate_multisign(t: str) -> bool:
    """Recurring multi-sign syllabic-ish lexical token (R483 derivation rule)."""
    if is_structural(t):
        return False
    s = norm(t).strip()
    if not s or "*" in s.split("-")[0]:  # leading-star logograms excluded, but
        pass
    if "+" in s or "-" not in s:
        return False
    return len(signs(t)) >= 2


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    vals = {k: v for k, v in data.items() if isinstance(v, dict)}
    print(f"records (dict): {len(vals)}")

    # sample a record
    rid0 = next(iter(vals))
    print(f"sample id: {rid0}")
    print("keys:", sorted(vals[rid0].keys()))

    # re-derive doc-freq of every candidate multi-sign type
    doc_freq = Counter()
    occ_freq = Counter()
    for v in vals.values():
        tw = [t for t in (v.get("transliteratedWords") or []) if isinstance(t, str)]
        seen = set()
        for t in tw:
            if is_candidate_multisign(t):
                nt = norm(t)
                occ_freq[nt] += 1
                seen.add(nt)
        for nt in seen:
            doc_freq[nt] += 1

    # The R483-named opaque set
    named = ["A-SE", "A-RA", "RE-ZA", "TE-RI", "DU-RE-ZA-SE", "PA3-NI-NA",
             "U-*34-SI", "A-RI", "A-MA", "JA-SA", "SI-KA"]
    print("\n== R483-named opaque set doc/occ freq ==")
    for t in named:
        print(f"  {t:<14} docs={doc_freq.get(norm(t),0):>3} occ={occ_freq.get(norm(t),0):>3}")

    # What are the most frequent multi-sign tokens overall (to find the freq band)?
    print("\n== top-40 recurring multi-sign tokens (doc-freq) ==")
    for t, c in doc_freq.most_common(40):
        print(f"  {t:<16} docs={c:>3} occ={occ_freq.get(t,0):>3}")

    # frequency band of our targets (2-6 docs): list ALL types in 2-6 doc band
    band = sorted([(t, c) for t, c in doc_freq.items() if 2 <= c <= 6],
                  key=lambda x: -x[1])
    print(f"\n== types in 2-6 doc band: {len(band)} types ==")


if __name__ == "__main__":
    main()
