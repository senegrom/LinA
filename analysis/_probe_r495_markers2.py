"""R495 probe 2: nail down the SECONDARY marker codepoints discovered in probe 1:
  U+1076B  (appears fused at word edges and inside number tokens -- a ruling?),
  U+02014  EM DASH, U+0007C VERTICAL LINE, U+02248 ALMOST EQUAL, U+10102 CHECK MARK,
  the literal 'None' string, the stray PUA/LinB glyphs.
For each: how is it encoded (standalone token vs fused), where does it occur
(in transcription vs token list vs transliteration), and what is the translit
shown alongside. We need to decide which are PUNCTUATION/LAYOUT markers vs OCR junk
vs number-internal artifacts vs fraction glyphs."""
import io
import json
import sys
import unicodedata
from collections import Counter, defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    raw = json.load(f)

RULE = "\U0001076b"  # the mystery glyph
TARGETS = {
    "\U0001076b": "U+1076B",
    "—": "EM DASH",
    "|": "VERTICAL LINE",
    "≈": "ALMOST EQUAL",
    "\U00010102": "CHECK MARK U+10102",
}


def cpname(ch):
    try:
        return unicodedata.name(ch)
    except ValueError:
        return "<no name>"

print("U+1076B name:", cpname(RULE))
print()

# For each target codepoint: standalone-token vs fused-in-token, and what
# translit it carries; print examples.
for ch, label in TARGETS.items():
    standalone_translit = Counter()   # translit value when token == this char alone
    fused = 0
    standalone = 0
    examples = []
    for iid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        wds = rec.get("words")
        tws = rec.get("transliteratedWords")
        if not isinstance(wds, list):
            continue
        for i, g in enumerate(wds):
            gs = str(g)
            if ch not in gs:
                continue
            tv = str(tws[i]) if isinstance(tws, list) and i < len(tws) else "?"
            if gs == ch:
                standalone += 1
                standalone_translit[tv] += 1
            else:
                fused += 1
            if len(examples) < 8:
                examples.append((iid, gs, tv))
    print(f"=== {label} ({ch!r}) : standalone-token={standalone}  fused-in-token={fused}")
    print(f"    translit when standalone: {dict(standalone_translit)}")
    for iid, gs, tv in examples:
        print(f"      {iid}: glyph={gs!r} translit={tv!r}")
    print()

# ---------------------------------------------------------------------------
# U+1076B deeper: when fused, WHERE in the token does it sit (leading/trailing/
# internal) and is the token a NUMBER, a WORD, or a separator? This decides
# whether 1076B is a layout-ruling or a number-component / scribal stroke.
# ---------------------------------------------------------------------------
print("=== U+1076B position analysis (fused tokens) ===")
pos = Counter()
tok_kind = Counter()
samples = defaultdict(list)
NUM = set("0123456789")
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    wds = rec.get("words")
    tws = rec.get("transliteratedWords")
    if not isinstance(wds, list):
        continue
    for i, g in enumerate(wds):
        gs = str(g)
        if RULE not in gs or gs == RULE:
            continue
        tv = str(tws[i]) if isinstance(tws, list) and i < len(tws) else "?"
        # position(s) of RULE in glyph string
        idx = [j for j, c in enumerate(gs) if c == RULE]
        if all(j == 0 for j in idx):
            pos["leading-only"] += 1
        elif all(j == len(gs) - 1 for j in idx):
            pos["trailing-only"] += 1
        elif 0 in idx and (len(gs) - 1) in idx:
            pos["both-ends"] += 1
        else:
            pos["internal"] += 1
        # classify the translit kind
        tstrip = tv.strip()
        if tstrip and all(c in NUM for c in tstrip):
            tok_kind["NUMBER"] += 1
            samples["NUMBER"].append((iid, gs, tv))
        elif "⁄" in tv or "¹" in tv or "≈" in tv:
            tok_kind["FRACTION"] += 1
            samples["FRACTION"].append((iid, gs, tv))
        elif tstrip == RULE:
            tok_kind["RULE-only-translit"] += 1
        else:
            tok_kind["WORD/LOGO"] += 1
            samples["WORD/LOGO"].append((iid, gs, tv))
print("  position of U+1076B in fused token:", dict(pos))
print("  kind of fused token (by translit):", dict(tok_kind))
for k in ("NUMBER", "FRACTION", "WORD/LOGO"):
    print(f"  examples [{k}]:")
    for iid, gs, tv in samples[k][:6]:
        print(f"     {iid}: glyph={gs!r} translit={tv!r}")
print()

# ---------------------------------------------------------------------------
# The literal 'None' / stray-glyph junk: find which records produce them.
# ---------------------------------------------------------------------------
print("=== records whose words/transliteratedWords contain the literal 'None' ===")
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    for fld in ("words", "transliteratedWords"):
        v = rec.get(fld)
        if isinstance(v, list) and any(str(x) == "None" for x in v):
            print(f"   {iid} [{fld}]: {[str(x) for x in v]}")
            break
print()

# ---------------------------------------------------------------------------
# Does transcription ever use a SPACE (U+0020) as a separator?
# ---------------------------------------------------------------------------
sp = 0
for iid, rec in raw.items():
    if isinstance(rec, dict):
        tr = rec.get("transcription")
        if isinstance(tr, str):
            sp += tr.count(" ")
print("total SPACE chars in transcription field:", sp)
