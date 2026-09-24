"""SigLA sign_code -> label mapping in the index.json (lineara.xyz) label convention, plus doc-name helpers.

Label rule, in order:
  1. sign_code UNIDENTIFIED -> 'UNIDENTIFIED' (SigLA shows '[?]'); ERASURE / role 'Erasure*' -> excluded (None).
  2. SigLA code -> Unicode Linear A sign name (AB08 -> AB008, AB131a -> AB131A, AB28b -> A028B, AB302 -> A302,
     AB100 -> A100-102, A7092 -> A709-2 L2, A411b -> A411-VAS, A309a -> A309A ...). If the lineara.xyz corpus uses that
     Unicode sign, take lineara.xyz's own transliteration of it (derived by zipping `words` with
     `transliteratedWords` in the corpus JSON; see la_unicode_map.py), normalised exactly as build_dataset.py
     normalised index.json labels (subscript 2/3 -> plain digit).
  3. Otherwise: syllabic reading upper-cased ('nwa' -> 'NWA'); fractions -> their letter name (L, L3, L6, X, ...);
     everything else -> starred GORILA number ('AB72' -> '*72', 'A718' -> '*718', 'A5xx' -> '*5xx', VAS -> '*4xx-VS').
"""
import json
import re
import unicodedata
from config import CORPUS, LB_CACHE, LINEARB_DIR, SIGLA_CSV, WORK, work  # noqa: E402,F401

SUB = str.maketrans({"₂": "2", "₃": "3"})
LA_CODE_LABELS = json.loads(open(WORK / "la_code_labels.json", encoding="utf-8").read())

# Unicode Linear A names (suffix after 'LINEAR A SIGN '), for lookups by GORILA number
UNI = {}
for cp in range(0x10600, 0x10780):
    n = unicodedata.name(chr(cp), None)
    if n:
        UNI[n.replace("LINEAR A SIGN ", "")] = chr(cp)

# Checked with sigla_align.py / sigla_oddcodes.py: lineara.xyz names Unicode A319 '*904', A402-VAS '*815' and
# A559 '*560'; SigLA's A319/A402/A559 (and SigLA's A560 on HT 24a) sit at exactly those corpus positions, so
# lineara.xyz's names are kept (they are index.json class names). No overrides needed.
OVERRIDE = {}
# SigLA codes without a Unicode counterpart but with an obvious lineara.xyz label
CODE_OVERRIDE = {"AB131": "VIN",  # 'AB131/VIN' (no variant letter) = VIN, as AB131a
                 "A652": "*401+RU"}  # lineara.xyz tie (*401+RU / *652); SigLA A652 aligns 3/3 with *401+RU

FRACTION_LETTER = {"OMEGA": "Ω"}


def norm_lineara_label(lab: str) -> str:
    """Normalise a lineara.xyz transliteration token to the index.json label convention."""
    lab = lab.translate(SUB).replace(" ", "")
    if len(lab) == 1 and 0x10600 <= ord(lab) < 0x10780:  # raw Linear A character used as its own label
        n = unicodedata.name(lab, "").replace("LINEAR A SIGN ", "")
        parts = n.split(" ")
        lab = parts[1] if len(parts) > 1 else "*" + parts[0].lstrip("AB")
        lab = FRACTION_LETTER.get(lab, lab)
    return lab


def unicode_key(code: str):
    """SigLA sign_code -> Unicode Linear A sign-name suffix (or None)."""
    m = re.fullmatch(r"AB(\d+)([a-z]?)", code)
    if m:
        num, suf = int(m.group(1)), m.group(2).upper()
        for k in (f"AB{num:03d}{suf}", f"A{num:03d}{suf}", f"A{num}{suf}", f"AB{num:03d}", f"A{num:03d}",
                  f"A{num}"):
            if k in UNI:
                return k
        if num == 100:
            return "A100-102"
        return None
    m = re.fullmatch(r"A(\d+)([a-z]?)", code)
    if m:
        digits, suf = m.group(1), m.group(2).upper()
        if digits.startswith("709") and len(digits) == 4:  # A7092 -> A709-2 L2
            pref = f"A709-{digits[3]} "
            return next((k for k in UNI if k.startswith(pref)), None)
        num = int(digits)
        if 700 <= num < 800:
            return next((k for k in UNI if k.startswith(f"A{num} ")), None)
        if 400 <= num < 500:
            k = f"A{num}-VAS"
            return k if k in UNI else None
        for k in (f"A{num}{suf}", f"A{num}"):
            if k in UNI:
                return k
    return None


def fallback_label(code: str, reading: str) -> str:
    rd = reading.strip()
    if re.fullmatch(r"[a-z]{1,3}\d?", rd) and not re.fullmatch(r"ib|qif", rd):
        return rd.upper()
    m = re.fullmatch(r"A(\d+)([a-z]?)", code)
    if m:
        digits = m.group(1)
        if digits.startswith("709") and len(digits) == 4:
            return "L" + digits[3]
        num = int(digits)
        if 700 <= num < 800:
            k = unicode_key(code)
            if k:
                letter = k.split(" ", 1)[1]
                return FRACTION_LETTER.get(letter, letter)
            return f"*{num}"
        if 400 <= num < 500:
            return f"*{num}-VS"
        return f"*{num}"
    m = re.fullmatch(r"AB(\d+)([a-z]?)", code)
    if m:
        return f"*{int(m.group(1))}{m.group(2).upper()}"
    m = re.fullmatch(r"N(\d+)", code)
    if m:
        return f"*{m.group(1)}"
    return code


def label_for(code: str, reading: str, role: str):
    """Return (label, how) or (None, reason) for excluded rows."""
    if role.startswith("Erasure") or code == "ERASURE":
        return None, "erasure"
    if code == "UNIDENTIFIED":
        return "UNIDENTIFIED", "unidentified"
    if code in CODE_OVERRIDE:
        return CODE_OVERRIDE[code], "code-override"
    # SigLA reading with an explicit ligature spelled out (A1000/SUS+SI+RE) -> the spelled form
    m = re.fullmatch(r"A\d+/([A-Z]+(\+[A-Z]+)+)", reading)
    if m:
        return m.group(1), "reading-ligature"
    k = unicode_key(code)
    if k is not None:
        if k in OVERRIDE:
            return OVERRIDE[k], "override"
        if k in LA_CODE_LABELS:
            labs = LA_CODE_LABELS[k]
            best = max(labs.items(), key=lambda kv: kv[1])
            ties = [l for l, n in labs.items() if n == best[1]]
            # 'VS'/'VAS' are split artefacts of '*412-VS'-style labels inside hyphenated words -> fallback
            if len(ties) == 1 and best[0] not in ("VS", "VAS"):
                return norm_lineara_label(best[0]), "lineara"
    return fallback_label(code, reading), "fallback"


def clean_doc(doc_id: str) -> str:
    return doc_id.replace(" ", "").replace("`", "")


def stem(doc: str) -> str:
    """Same rule as build_dataset.py (strip a trailing face letter after a digit)."""
    return doc[:-1] if re.fullmatch(r".*\d[a-z]", doc) else doc


def stem_ext(doc: str) -> str:
    """Grouping stem for SigLA names: also strips <>, -latus, Greek face letters and HT154Ja-style faces."""
    d = doc.replace("<", "").replace(">", "")
    d = re.sub(r"-latus$", "", d)
    d = re.sub(r"(?<=\d)[αβγ]$", "", d)
    d = re.sub(r"(?<=[0-9A-Z])[a-z]$", "", d) if not d.endswith("bis") else d
    return d


def join_components(doc: str):
    """'HT123+124a' -> ['HT123+124a', 'HT123', 'HT124a']; plain names -> [doc]."""
    out = [doc]
    m = re.fullmatch(r"([A-Za-z]+)(\d+[a-z]?)((?:\+\d+[a-z]?)+)", doc)
    if m:
        pre = m.group(1)
        out.append(pre + m.group(2))
        out += [pre + x for x in m.group(3).split("+") if x]
    return out


def split_face(name):
    m = re.fullmatch(r"(.*\d)([a-z]|[αβγ]|-latus)", name)
    return (m.group(1), m.group(2)) if m else (name, "")


def _join_parts(base):
    m = re.fullmatch(r"([A-Za-z]+)(\d+)((?:\+\d+)+)", base)
    if not m:
        return [base]
    return [m.group(1) + m.group(2)] + [m.group(1) + x for x in m.group(3).split("+") if x]


class CorpusResolver:
    """Resolve a cleaned SigLA doc name to a key of the lineara.xyz corpus JSON."""

    def __init__(self, corpus_path=str(CORPUS)):
        corpus = json.loads(open(corpus_path, encoding="utf-8").read())
        self.keys = set(corpus)
        self.alt = {n: k for k, v in corpus.items() for n in v.get("names", []) if n != k}
        self.lower = {k.lower(): k for k in self.keys}
        self.nobr = {k.replace("<", "").replace(">", ""): k for k in self.keys}
        self.nodot = {k.rstrip("."): k for k in self.keys if k.endswith(".")}
        self.joins = {}
        for k in sorted(self.keys):
            if "+" in k:
                kb, kf = split_face(k)
                for c in _join_parts(kb):
                    self.joins.setdefault((c, kf), k)

    def resolve(self, doc):
        if doc in self.keys:
            return doc, "exact"
        if doc in self.alt:
            return self.alt[doc], "alt-name"
        if doc.lower() in self.lower:
            return self.lower[doc.lower()], "case"
        d2 = doc.replace("<", "").replace(">", "")
        if d2 in self.nobr:
            return self.nobr[d2], "brackets"
        if doc in self.nodot:
            return self.nodot[doc], "trailing-dot"
        base, face = split_face(d2)
        if (base, face) in self.joins:
            return self.joins[(base, face)], "join"
        if face in ("a", "b") and base + {"a": "r", "b": "v"}[face] in self.keys:
            return base + {"a": "r", "b": "v"}[face], "face a/b->r/v"
        if face and base in self.keys:
            return base, "face-dropped"
        if face and base in self.nobr:
            return self.nobr[base], "face-dropped+brackets"
        if face and (base, "") in self.joins:
            return self.joins[(base, "")], "face-dropped+join"
        return None, "unresolved"
