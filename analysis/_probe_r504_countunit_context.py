"""R504 probe: characterise the COUNT-UNIT behaviour of *304/*306/*307/*308/*301.

For each target sign, when it stands BARE ('*NNN') as a token, look at:
  - what immediately PRECEDES it (a commodity logogram? another numeral? a name?)
  - what immediately FOLLOWS it (a numeral? a fraction-only glyph? a commodity?)
  - the integer value and fraction glyph (decoded from parallel `words`)
  - the support / site / register
Plus: every standalone occurrence dumped, so the denotation hypotheses can be
derived from REAL adjacency data, not assumption.

Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/_probe_r504_countunit_context.py
"""
from __future__ import annotations
import json, re, sys, unicodedata
from collections import Counter, defaultdict
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/_probe_r504_countunit_context_out.txt"

AEGEAN_NUM = {0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
 0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
 0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
 0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000}
DAMAGE = "\U0001076b"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F
SEP = {"", "\n", DAMAGE, "\U00010101", "\U00010100", "\U00010102",
       "—", "–", "?", "𐄁", "[", "]", "・", "·", " ", "≈", "|", ":"}
LATIN = re.compile(r"[A-Za-z]")
NUM_RE = re.compile(r"^\d+$")
STAR_RE = re.compile(r"\*\d+[A-Za-z]?")

TARGETS = ["*301", "*304", "*306", "*307", "*308"]

COMMODITY_LOGOS = {"GRA","VIN","VINb","OLE","CYP","OLIV","OLIVb","VIR","FIC","VAS",
 "VS","TEL","TELA","BOS","BOSm","BOSf","OVIS","OVISm","OVISf","SUS","CAP","CAPm",
 "CAPf","EQU","FAR","LANA","AROM","CROC","HIDE","AES","AUR","ARG","MUL","HORD",
 "OLEA","GAL","NI","FIG"}


def is_aegean_num_char(c):
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c); return True
    except (ValueError, TypeError):
        return False


def is_numeral(s):
    s = (s or "").strip()
    if not s or s in SEP:
        return False
    if LATIN.search(s) or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    if any(is_aegean_num_char(c) for c in s):
        return True
    return False


def glyph_int(gl):
    if not isinstance(gl, str):
        return None
    bare = gl.replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None


def frac_cps(gl):
    if not isinstance(gl, str):
        return []
    bare = gl.replace(DAMAGE, "")
    if bare and all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return [ord(c) for c in bare]
    return []


def is_commod(s):
    n = (s or "").split("+")[0].split("-")[0]
    if n in COMMODITY_LOGOS:
        return True
    if re.fullmatch(r"[A-Z][A-Z0-9]*", n) and len(n) >= 3:
        return True
    return False


def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    L = []; w = L.append

    for sign in TARGETS:
        w("=" * 78)
        w("SIGN %s -- bare-token (standalone) occurrences" % sign)
        w("=" * 78)
        bare_total = 0
        followed_by_num = 0
        followed_by_frac_only = 0   # next glyph is a bare fraction
        preceded_by_commod = 0
        preceded_by_num = 0
        int_vals = []
        frac_glyphs_seen = Counter()
        prev_tokens = Counter()
        next_tokens = Counter()
        examples = []
        for tid, rec in data.items():
            if not isinstance(rec, dict):
                continue
            tw = rec.get("transliteratedWords") or []
            wd = rec.get("words") or []
            if len(tw) != len(wd):
                continue
            sup = (rec.get("support") or "?").strip()
            site = (rec.get("site") or "?").strip()
            toks = [str(t).strip() for t in tw]
            for i, t in enumerate(toks):
                if t != sign:
                    continue
                bare_total += 1
                # previous non-sep
                p = i - 1
                while p >= 0 and (not toks[p] or toks[p] in SEP):
                    p -= 1
                prev = toks[p] if p >= 0 else ""
                # next non-sep
                j = i + 1
                while j < len(toks) and (not toks[j] or toks[j] in SEP):
                    j += 1
                nxt = toks[j] if j < len(toks) else ""
                nxt_glyph = wd[j] if j < len(toks) else ""
                prev_tokens[prev or "<START>"] += 1
                next_tokens[nxt or "<END>"] += 1
                if is_numeral(nxt):
                    followed_by_num += 1
                    gi = glyph_int(nxt_glyph)
                    if gi is not None:
                        int_vals.append(gi)
                fcps = frac_cps(nxt_glyph)
                if fcps and not is_numeral(nxt):
                    # next token's glyph is a pure fraction (no integer)
                    pass
                if fcps:
                    followed_by_frac_only += 1
                    for c in fcps:
                        frac_glyphs_seen[c] += 1
                if is_commod(prev):
                    preceded_by_commod += 1
                if is_numeral(prev):
                    preceded_by_num += 1
                if len(examples) < 22:
                    examples.append((tid, prev, sign, nxt,
                                     "INT=%s" % glyph_int(nxt_glyph) if glyph_int(nxt_glyph) is not None else "",
                                     "FR=%s" % ("+".join("U+%05X" % c for c in frac_cps(nxt_glyph))) if frac_cps(nxt_glyph) else "",
                                     sup[:18]))
        w("bare-token total .............. %d" % bare_total)
        w("  followed by a numeral ....... %d" % followed_by_num)
        w("  followed by a fraction glyph  %d" % followed_by_frac_only)
        w("  preceded by a commodity logo  %d" % preceded_by_commod)
        w("  preceded by a numeral ....... %d" % preceded_by_num)
        if int_vals:
            sv = sorted(int_vals)
            w("  integer values (when bare+num): n=%d min=%d median=%s max=%d"
              % (len(sv), sv[0], sv[len(sv)//2], sv[-1]))
            w("    values: %s" % sv)
        w("  fraction glyphs on following token: %s"
          % dict(frac_glyphs_seen.most_common()))
        w("  top PRECEDING tokens: %s" % dict(prev_tokens.most_common(8)))
        w("  top FOLLOWING tokens: %s" % dict(next_tokens.most_common(8)))
        w("  examples (tid | prev | SIGN | next | int | frac | support):")
        for ex in examples:
            w("    %-10s | %-10s | %-7s | %-8s | %-8s | %-14s | %s"
              % (ex[0], ex[1][:10], ex[2], ex[3][:8], ex[4], ex[5][:14], ex[6]))
        w("")

    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    print("\nWROTE", OUT)


if __name__ == "__main__":
    main()
