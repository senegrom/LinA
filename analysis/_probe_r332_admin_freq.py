"""Probe top admin-tablet tokens of length >= 5 sign-positions
   that could plausibly be PNs (Younger style)."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path


DATA = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")


def is_admin(name: str, support: str) -> bool:
    if not (name.startswith("HT") or name.startswith("ZA") or name.startswith("GO")):
        return False
    if support != "Tablet":
        return False
    if "Z" in name[2:]:
        return False
    return True


def is_content_token(w: str) -> bool:
    if not w or len(w) < 3:
        return False
    if "-" not in w:
        return False
    if "*" in w or "+" in w:
        return False
    if "/" in w or "⁄" in w:
        return False
    if w in ("None", "double mina"):
        return False
    if "AROM" in w:
        return False
    parts = w.split("-")
    for p in parts:
        if not p:
            return False
        ok = all((c.isalpha() and c.isupper())
                 or c.isdigit()
                 or ('₀' <= c <= '₉')
                 for c in p)
        if not ok:
            return False
    return True


def main() -> None:
    d = json.loads(DATA.read_text(encoding="utf-8"))
    admin_counts: Counter = Counter()
    for k, e in d.items():
        name = e.get("name", k) or k
        support = e.get("support", "") or ""
        if not is_admin(name, support):
            continue
        for w in (e.get("transliteratedWords") or []):
            if isinstance(w, str):
                w = w.strip()
                if is_content_token(w):
                    admin_counts[w] += 1
    # Print top 120 tokens (likely admin + PN mix)
    top = admin_counts.most_common(120)
    out_lines = [f"top admin tokens (n={len(admin_counts)}):"]
    for w, c in top:
        syll = len(w.split("-"))
        marker = "**" if syll >= 3 else ""
        out_lines.append(f"  {c:>4d}  {w:<24s} ({syll}syl) {marker}")
    out_path = Path("E:/OneDrive/Coding/LinA/analysis/_probe_r332_admin_freq_out.txt")
    out_path.write_text("\n".join(out_lines), encoding="utf-8")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
