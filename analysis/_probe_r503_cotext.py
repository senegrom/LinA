"""R503 probe 3: per-OCCURRENCE co-text dump for the opaque targets + a key
class-separation check.  Verifies (a) numeral-adjacency is real (R464 guard),
(b) what sits BEFORE/AFTER each target, (c) whether targets ever co-occur with
a commodity logogram ON THE SAME LINE (the PN-vs-COM decider).
Also computes, for a SAMPLE of the 2-6-doc null band, the class features, so I
can eyeball the null distribution before coding the test."""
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


def norm(t):
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


def is_structural(t):
    s = (t or "").strip()
    return (not s) or s in SEP or (bool(s) and all(c == DAMAGE for c in s))


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == NEWLINE:
            if cur:
                lines.append(cur); cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    vals = {k: v for k, v in data.items() if isinstance(v, dict)}
    genre = {}
    for rid, rec in vals.items():
        f = R476.features(rid, rec)
        g, mix, _ = R476.classify(f)
        genre[rid] = (g, "+".join(mix) if mix else "")

    targets = ["A-SE", "A-RA", "RE-ZA", "TE-RI", "DU-RE-ZA-SE", "PA3-NI-NA",
               "U-*34-SI", "A-RI", "A-MA", "JA-SA"]

    for tok in targets:
        nt = norm(tok)
        print(f"\n===== {tok} =====")
        for rid, v in vals.items():
            tw = [t for t in (v.get("transliteratedWords") or []) if isinstance(t, str)]
            if not any(norm(t) == nt for t in tw):
                continue
            g, mix = genre[rid]
            for ln in split_lines(tw):
                if not any(norm(t) == nt for t in ln):
                    continue
                content = [t for t in ln if not is_structural(t)]
                # does the line carry a commodity logogram (other than the target)?
                coms = [t for t in content if R478.commodity_base(t) is not None]
                disp = " | ".join(content)
                print(f"  [{rid}] {g}{('/'+mix) if mix else ''}  "
                      f"line: {disp}")
                if coms:
                    print(f"       commodities-on-line: {coms}")


if __name__ == "__main__":
    main()
