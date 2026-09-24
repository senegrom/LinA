"""Linear B (linearb.xyz) grapheme sequence and label mapping.

Grapheme sequence of an inscription = every character of `words` that is a Linear B syllabogram/ideogram
(U+10000-U+100FF), an Aegean number (U+10107-U+10133) or an Aegean weight/measure sign (U+10137-U+1013F),
in order; this is the sequence the imagemap areas follow (area i <-> grapheme i; 0x0 areas are placeholders).

Labels:
  syllabogram/symbol B-number N with a Linear A AB counterpart (Unicode Linear A 'AB0NN') -> lineara.xyz label of
      that AB sign (DA, RA2, PA3 (*56), ZU (*79), JU (*65), NWA, TWE, *34, *47, *86, CAP (*22) ...)
  syllabogram/symbol without an AB counterpart -> 'LB:' + upper-case value ('LB:JO', 'LB:RA3', 'LB:*18')
  numeral component -> its value as a digit string ('1', '90', '300'), as in index.json
  shared AB ideograms *120 GRA, *122 OLIV, *123 AROM, *131 VIN -> the Linear A label
  other ideograms -> 'LB:' + linearb.xyz transliteration of the ideogram ('LB:VIR', 'LB:OVIS:m', 'LB:*146')
  measure / weight signs -> 'LB:' + linearb.xyz letter ('LB:T', 'LB:V', 'LB:Z', 'LB:S', 'LB:M', 'LB:N', ...)
  any character of a word that mixes an ideogram with other signs (ligatures like TELA+KU, *212VAS+U) ->
      'LB:OTHER'
"""
import json
import re
import sys
import unicodedata
from collections import Counter

from sigla_labels import LA_CODE_LABELS, norm_lineara_label  # noqa: E402
from config import CORPUS, LB_CACHE, LINEARB_DIR, SIGLA_CSV, WORK, work  # noqa: E402,F401

SHARED_IDEOGRAMS = {"B120": "GRA", "B122": "OLIV", "B123": "AROM", "B131": "VIN"}
NUM_WORDS = {"ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5, "SIX": 6, "SEVEN": 7, "EIGHT": 8, "NINE": 9,
             "TEN": 10, "TWENTY": 20, "THIRTY": 30, "FORTY": 40, "FIFTY": 50, "SIXTY": 60, "SEVENTY": 70,
             "EIGHTY": 80, "NINETY": 90}


def is_lb(ch):
    return 0x10000 <= ord(ch) <= 0x100FF


def is_num(ch):
    return 0x10107 <= ord(ch) <= 0x10133


def is_meas(ch):
    return 0x10137 <= ord(ch) <= 0x1013F


def is_sign(ch):
    return is_lb(ch) or is_num(ch) or is_meas(ch)


def numeral_value(ch):
    """AEGEAN NUMBER <WORD> [HUNDRED|THOUSAND] -> int (e.g. 'NINETY THOUSAND' -> 90000)."""
    parts = unicodedata.name(ch).replace("AEGEAN NUMBER ", "").split(" ")
    val = NUM_WORDS[parts[0]]
    for p in parts[1:]:
        val *= {"HUNDRED": 100, "THOUSAND": 1000}[p]
    return val


def la_label_for_bnum(bnum: int):
    for k in (f"AB{bnum:03d}",):
        if k in LA_CODE_LABELS:
            labs = LA_CODE_LABELS[k]
            return norm_lineara_label(max(labs.items(), key=lambda kv: kv[1])[0])
    return None


def build_char_labels(ins):
    """Per-character label table from the Unicode names + the linearb.xyz transliterations of single-sign words."""
    translit_single = {}
    for v in ins.values():
        for w, t in zip(v["words"], v["transliteratedWords"]):
            cs = [c for c in w if is_sign(c)]
            if len(cs) == 1 and len(w.strip()) == 1:
                translit_single.setdefault(cs[0], Counter())[t.strip()] += 1
    table = {}
    for ch in {c for v in ins.values() for w in v["words"] for c in w if is_sign(c)}:
        name = unicodedata.name(ch, "")
        if is_num(ch):
            table[ch] = (str(numeral_value(ch)), "numeral")
            continue
        if is_meas(ch):
            t = translit_single.get(ch, Counter()).most_common(1)
            table[ch] = ("LB:" + (t[0][0] if t else name.replace("AEGEAN ", "")), "measure")
            continue
        m = re.match(r"LINEAR B (SYLLABLE|SYMBOL) B(\d+)\s*(\S*)", name)
        if m:
            bnum, val = int(m.group(2)), m.group(3)
            la = la_label_for_bnum(bnum)
            if la is not None:
                table[ch] = (la, "shared-AB")
            else:
                table[ch] = ("LB:" + (val.upper() if val else f"*{bnum}"), "LB-only")
            continue
        m = re.match(r"LINEAR B (?:IDEOGRAM|MONOGRAM) (?:VESSEL )?B(\d+)", name)
        if m:
            b = "B" + m.group(1)
            if b in SHARED_IDEOGRAMS:
                table[ch] = (SHARED_IDEOGRAMS[b], "shared-ideogram")
            else:
                t = translit_single.get(ch, Counter()).most_common(1)
                name_t = t[0][0] if t else "*" + m.group(1)
                mm = re.match(r"\*?[A-Za-z0-9]+(?::[a-z])?", name_t)  # 'TELA;1' -> 'TELA', keep 'OVIS:m'
                table[ch] = ("LB:" + (mm.group(0) if mm else name_t), "ideogram")
            continue
        table[ch] = ("LB:OTHER", "unknown-char")
    return table


def grapheme_labels(v, table):
    """[(label, kind, word_index, line_index, char)] for one inscription.

    Single-sign words whose transliteration is a logogram name different from the character's syllabic value
    (linearb.xyz writes unsexed OVIS with QI, BOS with MU, SUS with AU, CROC with RA3, FAR with JU) are labelled
    'LB:<name>', since the tablet shows the ideogram form, not the syllabogram."""
    out, line = [], 0
    tws = v.get("transliteratedWords", [])
    for wi, w in enumerate(v["words"]):
        if w == "\n":
            line += 1
            continue
        cs = [c for c in w if is_sign(c)]
        mixed = any(unicodedata.name(c, "").startswith(("LINEAR B IDEOGRAM", "LINEAR B MONOGRAM")) for c in cs) \
            and len(cs) > 1
        tok = tws[wi].strip() if wi < len(tws) else ""
        for c in cs:
            lab, kind = table[c]
            if mixed:
                lab, kind = "LB:OTHER", "ligature"
            elif (len(cs) == 1 and kind in ("shared-AB", "LB-only") and tok.isalpha() and tok.isupper()
                  and tok != lab.replace("LB:", "") and not (lab == "CAP" and tok == "CAP")):
                lab, kind = "LB:" + tok, "logogram-as-syllabogram"
            out.append((lab, kind, wi, line, c))
    return out


def is_placeholder(c):
    return c["width"] <= 2 or c["height"] <= 2
