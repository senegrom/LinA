"""
_probe_r483 -- ground the verdicts: reuse R476's document-genre classifier and
R478's INDEPENDENT slot tagger to report, for each residue attestation:
  - the R476 document GENRE of the host inscription,
  - the R478 within-line slot SEQUENCE of the line, and the residue token's own
    R478 token-type (PN/COM/CLF/NUM/TOTAL/SARA2/OTH),
  - whether the token is numeral-adjacent (heads a counted entry).
"""
from __future__ import annotations

import json
import sys
from collections import Counter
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


def norm(t):
    return "".join(SUB.get(c, c) for c in (t or "")).strip()


RESIDUE = ["A-SE", "JA-SA", "U-*34-SI", "PA3-NI-NA", "TE-RI", "RE-ZA", "A-RA",
           "A-RI", "A-MA", "DU-RE-ZA-SE", "SI-KA"]


def split_lines(tw):
    lines, cur = [], []
    for t in tw:
        if t == "\n":
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    vals = {k: v for k, v in data.items() if isinstance(v, dict)}

    # precompute R476 genre for every doc
    genre = {}
    for rid, rec in vals.items():
        f = R476.features(rid, rec)
        g, mix, reason = R476.classify(f)
        genre[rid] = (g, "+".join(mix) if mix else "", reason)

    for tok in RESIDUE:
        nt = norm(tok)
        print("=" * 78)
        print(f"TOKEN: {tok}")
        print("=" * 78)
        for rid, v in vals.items():
            tw = [t for t in (v.get("transliteratedWords") or []) if isinstance(t, str)]
            if not any(norm(t) == nt for t in tw):
                continue
            g, mix, _ = genre[rid]
            site = (v.get("site") or "").strip()
            sup = (v.get("support") or "").strip()
            # R478 token-type of the residue token itself (find a raw form)
            raw = next((t for t in tw if norm(t) == nt), tok)
            ttype = R478.tok_type(raw)
            print(f"  [{rid}] {site}/{sup}  R476-genre={g}{('/'+mix) if mix else ''}  "
                  f"R478-toktype={ttype}")
            # per line: slot sequence + numeral adjacency
            for ln in split_lines(tw):
                if not any(norm(t) == nt for t in ln):
                    continue
                types = [R478.tok_type(t) for t in ln]
                content = [(R478.tok_type(t), t) for t in ln
                           if R478.tok_type(t) not in ("PUNCT", "RULE")]
                seq = [c for c, _ in content]
                # numeral immediately after the residue token (allow punct)?
                idxs = [i for i, t in enumerate(ln) if norm(t) == nt]
                quant = False
                for i in idxs:
                    j = i + 1
                    while j < len(ln) and R478.tok_type(ln[j]) in ("PUNCT", "RULE"):
                        j += 1
                    if j < len(ln) and R478.tok_type(ln[j]) == "NUM":
                        quant = True
                disp = " ".join(f"{t}:{c}" for c, t in content)
                print(f"        slots={'-'.join(seq)}  quant={quant}")
                print(f"        line: {disp}")
        print()


if __name__ == "__main__":
    main()
