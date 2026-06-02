"""R504 probe 2: LINE-LEVEL structure of *304/*308/*306 count-unit lines.

Question: when *NNN stands bare+numeral, is it (a) the SOLE quantified item on
its line introduced after a personal-name/commodity (a fresh commodity-like
column), or (b) a SECONDARY quantity appended after a bulk-staple quantity on the
SAME line (a sub-unit / different-measure of the same good)?  And does it ever
co-occur on a line WITH a recognised bulk staple (GRA/OLE/VIN/CYP/NI)?

Dump each target sign's full host LINE (the tokens between newlines) so the
arithmetic role can be read directly.

Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/_probe_r504_line_structure.py
"""
from __future__ import annotations
import json, re, sys
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/_probe_r504_line_structure_out.txt"

TARGETS = ["*304", "*306", "*307", "*308", "*301"]
COMMODITY_LOGOS = {"GRA","VIN","VINb","OLE","CYP","OLIV","OLIVb","VIR","FIC","VAS",
 "VS","TEL","TELA","BOS","BOSm","BOSf","OVIS","OVISm","OVISf","SUS","CAP","CAPm",
 "CAPf","EQU","FAR","LANA","AROM","CROC","HIDE","AES","AUR","ARG","MUL","HORD",
 "OLEA","GAL","NI","FIG"}
STAPLES = {"GRA","OLE","OLIV","VIN","CYP","NI","FIC","FIG","AROM","CROC","FAR"}
TOTAL_WORDS = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}


def base(t):
    return (t or "").split("+")[0].split("-")[0]


def is_commod(s):
    n = base(s)
    if n in COMMODITY_LOGOS:
        return True
    if re.fullmatch(r"[A-Z][A-Z0-9]*", n) and len(n) >= 3:
        return True
    return False


def split_lines(tw):
    lines = []; cur = []
    for t in tw:
        if t == "\n":
            if cur:
                lines.append(cur); cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    L = []; w = L.append
    for sign in TARGETS:
        w("=" * 78)
        w("SIGN %s -- host lines where it stands BARE" % sign)
        w("=" * 78)
        n_lines = 0
        co_staple = Counter()       # which staples share a line with bare *NNN
        n_with_staple = 0
        n_sole_item = 0
        shown = 0
        for tid, rec in data.items():
            if not isinstance(rec, dict):
                continue
            tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
            if sign not in tw:
                continue
            for line in split_lines(tw):
                if sign not in line:
                    continue
                # only count lines where the sign is a BARE token
                if not any(t == sign for t in line):
                    continue
                n_lines += 1
                staples = [t for t in line if base(t) in STAPLES]
                if staples:
                    n_with_staple += 1
                    for s in staples:
                        co_staple[base(s)] += 1
                # is *NNN the only commodity-class token on the line?
                commods = [t for t in line if is_commod(t)]
                star_commods = [t for t in line if t.startswith("*")]
                if not staples and len([t for t in line if is_commod(t)]) == 0:
                    n_sole_item += 1
                if shown < 26:
                    head = line[0]
                    w("  %-11s %s%s" % (tid, " ".join(line)[:64],
                                        "  [TOTAL-line]" if head in TOTAL_WORDS else ""))
                    shown += 1
        w("  ---")
        w("  host lines with bare %s ......... %d" % (sign, n_lines))
        w("  lines also bearing a STAPLE ...... %d   %s"
          % (n_with_staple, dict(co_staple.most_common())))
        w("  lines with NO other commodity-logo %d  (=> %s is itself the counted item)"
          % (n_sole_item, sign))
        w("")
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    print("\nWROTE", OUT)


if __name__ == "__main__":
    main()
