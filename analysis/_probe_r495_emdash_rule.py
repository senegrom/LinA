"""R495 probe 3: confirm EM-DASH = lacuna marker, and locate U+1076B in the
raw transcription stream relative to physical line starts (is it a ruling at
line edges?). Also characterise parsedInscription vs transcription vs token-NL
so we know which 'line break' is physical and which is editorial."""
import io
import json
import sys
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(DATA, encoding="utf-8") as f:
    raw = json.load(f)

WD = "\U00010101"
RULE = "\U0001076b"
EM = "—"

# 1. EM-DASH: print the full token stream of a few records that contain it,
#    to confirm it marks a lacuna / illegible stretch (often a whole side).
print("=== EM-DASH context (full translit token streams) ===")
shown = 0
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    tws = rec.get("transliteratedWords")
    if not isinstance(tws, list) or EM not in [str(x) for x in tws]:
        continue
    toks = [str(x) for x in tws]
    print(f"  {iid} support={rec.get('support')!r}: {toks}")
    shown += 1
    if shown >= 12:
        break
print()

# How many records are ENTIRELY just an em-dash (i.e. lost text)?
only_em = 0
em_records = 0
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    tws = rec.get("transliteratedWords")
    if not isinstance(tws, list):
        continue
    toks = [str(x) for x in tws if str(x) != "\n"]
    if EM in toks:
        em_records += 1
        if all(t == EM for t in toks) and toks:
            only_em += 1
print(f"records containing EM-DASH: {em_records}  (entirely em-dash: {only_em})")
print()

# 2. U+1076B vs physical line starts in transcription.
#    For records whose transcription has RULE, check if RULE sits at the start
#    of a physical line (right after \n or at string start) more than chance.
print("=== U+1076B placement in raw transcription ===")
line_start = 0
line_end = 0
mid = 0
total = 0
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    tr = rec.get("transcription")
    if not isinstance(tr, str) or RULE not in tr:
        continue
    for li in tr.split("\n"):
        for j, c in enumerate(li):
            if c != RULE:
                continue
            total += 1
            if j == 0:
                line_start += 1
            elif j == len(li) - 1:
                line_end += 1
            else:
                mid += 1
print(f"  RULE occurrences in transcription lines: {total}")
print(f"    at line START: {line_start}  at line END: {line_end}  mid-line: {mid}")
print()

# 3. line-break inventory: token-list \n vs transcription \n vs parsedInscription \n
#    per record, to see which is 'physical' lines vs editorial 1-entry-per-line.
print("=== line-break source comparison (per-record totals, first 10 multi-line tablets) ===")
shown = 0
print(f"  {'id':<10} {'tok_NL':>6} {'transcr_NL':>10} {'parsed_NL':>9} {'WDtok':>5}")
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    if "tablet" not in (rec.get("support") or "").lower():
        continue
    tws = rec.get("transliteratedWords") or []
    tok_nl = sum(1 for x in tws if str(x) == "\n")
    tr = rec.get("transcription") or ""
    pi = rec.get("parsedInscription") or ""
    tr_nl = tr.count("\n")
    pi_nl = pi.count("\n")
    wdtok = sum(1 for x in tws if str(x) == WD)
    if tok_nl >= 3:
        print(f"  {iid:<10} {tok_nl:>6} {tr_nl:>10} {pi_nl:>9} {wdtok:>5}")
        shown += 1
    if shown >= 12:
        break
print()

# corpus totals
tok_nl = tr_nl = pi_nl = 0
for iid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    tws = rec.get("transliteratedWords") or []
    tok_nl += sum(1 for x in tws if str(x) == "\n")
    tr_nl += (rec.get("transcription") or "").count("\n")
    pi_nl += (rec.get("parsedInscription") or "").count("\n")
print(f"CORPUS line-break totals: token-list \\n={tok_nl}  transcription \\n={tr_nl}  parsedInscription \\n={pi_nl}")
print("  (token-list \\n and parsedInscription \\n should match if the token list is")
print("   derived from parsedInscription; transcription \\n = true physical lines.)")
