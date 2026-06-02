"""R504 probe 3: get the QUANTITY-SLOT detection right.

A quantity after a bare *NNN can span MULTIPLE tokens: an integer token then a
separate fraction token (e.g. '*304 7 3/4' = tokens '7','3/4'), or a bare
fraction ('*304 1/4'), or integer-only ('*304 12').  The earlier R504 pass only
inspected the SINGLE next token, undercounting fractions that trail an integer.

This probe walks the full numeral RUN after each bare target sign (consecutive
quantity tokens: integers + fractions, skipping separators) and reports, per
sign, how many quantity slots contain >=1 fraction glyph.  This is the correct
divisibility measurement.

Run: D:/PyEnv/p14/Scripts/python.exe E:/OneDrive/Coding/LinA/analysis/_probe_r504_quantslot.py
"""
from __future__ import annotations
import json, re, sys, unicodedata
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/_probe_r504_quantslot_out.txt"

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
TARGETS = ["*301", "*304", "*306", "*307", "*308"]


def is_aegean_num_char(c):
    if not (0x10740 <= ord(c) <= 0x1077F):
        return False
    try:
        unicodedata.numeric(c); return True
    except (ValueError, TypeError):
        return False


def is_int_tok(s, gl=""):
    s = (s or "").strip()
    if not s or s in SEP or LATIN.search(s) or "*" in s:
        return False
    if NUM_RE.match(s):
        return True
    bare = (gl or "").replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return True
    return False


def frac_cps(gl):
    if not isinstance(gl, str):
        return []
    bare = gl.replace(DAMAGE, "")
    if bare and all(FRAC_LO <= ord(c) <= FRAC_HI for c in bare):
        return [ord(c) for c in bare]
    return []


def is_frac_tok(s, gl=""):
    if frac_cps(gl):
        return True
    s = (s or "").strip()
    return bool(re.fullmatch(r"\d+/\d+", s)) or ("⁄" in s) or bool(re.fullmatch(r"[¹²³⁴⁵⁶⁷⁸⁹⁰⁄½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞]+", s))


def glyph_int(gl):
    bare = (gl or "").replace(DAMAGE, "")
    if bare and all(ord(c) in AEGEAN_NUM for c in bare):
        return sum(AEGEAN_NUM[ord(c)] for c in bare)
    return None


def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    L = []; w = L.append
    for sign in TARGETS:
        w("=" * 78)
        w("SIGN %s -- full quantity-slot run after each bare token" % sign)
        w("=" * 78)
        n_bare = 0
        n_with_quant = 0
        n_quant_with_frac = 0
        n_quant_intonly = 0
        cases = []
        for tid, rec in data.items():
            if not isinstance(rec, dict):
                continue
            tw = [str(t).strip() for t in (rec.get("transliteratedWords") or [])]
            wd = list(rec.get("words") or [])
            if len(tw) != len(wd) or sign not in tw:
                continue
            for i, t in enumerate(tw):
                if t != sign:
                    continue
                n_bare += 1
                # walk the quantity run immediately after (skip separators)
                j = i + 1
                run_ints = []
                run_fracs = []
                saw_quant = False
                steps = 0
                while j < len(tw) and steps < 6:
                    tok = tw[j]; gl = wd[j]
                    if tok in SEP and not frac_cps(gl):
                        j += 1
                        continue
                    if is_int_tok(tok, gl):
                        gi = glyph_int(gl)
                        run_ints.append(gi if gi is not None else tok)
                        saw_quant = True
                        j += 1
                        steps += 1
                        continue
                    if is_frac_tok(tok, gl):
                        run_fracs.extend(frac_cps(gl) or [tok])
                        saw_quant = True
                        j += 1
                        steps += 1
                        continue
                    break  # non-quantity token ends the run
                if saw_quant:
                    n_with_quant += 1
                    if run_fracs:
                        n_quant_with_frac += 1
                    else:
                        n_quant_intonly += 1
                    if len(cases) < 30:
                        cases.append((tid, run_ints, run_fracs))
        w("  bare tokens .................... %d" % n_bare)
        w("  with a quantity slot ........... %d" % n_with_quant)
        w("    quantity contains a FRACTION . %d" % n_quant_with_frac)
        w("    integer-only quantity ........ %d" % n_quant_intonly)
        if n_with_quant:
            w("    => own-quantity FRACTION incidence = %d/%d = %.0f%%"
              % (n_quant_with_frac, n_with_quant, 100 * n_quant_with_frac / n_with_quant))
        w("  sample quantity slots (tid | ints | frac-cps):")
        for tid, ri, rf in cases:
            w("    %-11s ints=%-18s fracs=%s" % (tid, ri, [hex(c) if isinstance(c, int) else c for c in rf]))
        w("")
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    print("\nWROTE", OUT)


if __name__ == "__main__":
    main()
