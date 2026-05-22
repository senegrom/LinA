"""Probe what's on HT-Wa series tablets (these are noduli / sealings
   with single PN-like tokens, ideal for PN candidate harvest)."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")


def main() -> None:
    d = json.loads(DATA.read_text(encoding="utf-8"))
    series_counts: Counter = Counter()
    series_tokens: dict[str, Counter] = {}
    for k, e in d.items():
        name = e.get("name", k) or k
        support = e.get("support", "") or ""
        if not (name.startswith("HT") or name.startswith("ZA") or name.startswith("GO")):
            continue
        # parse "HT Wa 1003" => series "HT-Wa" or "HT-tablet"
        # In LinA naming: HT followed by series letters then digits
        rest = name[2:].strip()
        # extract letters before digit
        series_letter = ""
        for ch in rest:
            if ch.isalpha():
                series_letter += ch
            else:
                break
        sid = f"{name[:2]}-{series_letter or '?'}/{support}"
        series_counts[sid] += 1
        for w in (e.get("transliteratedWords") or []):
            if isinstance(w, str):
                w = w.strip()
                if w and "-" in w and not any(c in w for c in "*+/⁄"):
                    series_tokens.setdefault(sid, Counter())[w] += 1
    out_lines = ["series counts:"]
    for s, c in series_counts.most_common():
        out_lines.append(f"  {c:>5d}  {s}")
    out_lines.append("")
    # Show HT-Wa tokens
    for sid in series_tokens:
        if "Wa" in sid:
            out_lines.append(f"=== {sid} ===")
            for w, c in series_tokens[sid].most_common(30):
                out_lines.append(f"  {c:>3d}  {w}")
            out_lines.append("")
    out_path = Path("E:/OneDrive/Coding/LinA/analysis/_probe_r332_ht_wa_out.txt")
    out_path.write_text("\n".join(out_lines), encoding="utf-8")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
