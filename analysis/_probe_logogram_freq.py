"""Probe LinA logogram frequencies for R337."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

# Build ideogram -> ascii map by parsing ideograms.js (best-effort).
JS = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/ideograms.js").read_text(encoding="utf-8")
MAP_PAT = re.compile(r'\["([^"]*)",\s*"([^"]+)"\]')
ideo_to_ascii: dict[str, str] = {}
for m in MAP_PAT.finditer(JS):
    glyph, ascii_name = m.group(1), m.group(2)
    if glyph and ascii_name:
        ideo_to_ascii[glyph] = ascii_name

print(f"Parsed {len(ideo_to_ascii)} ideogram->ascii mappings")

# Load inscriptions.json and find logogram-style tokens.
INS = json.loads(Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json").read_text(encoding="utf-8"))
print(f"Inscriptions: {len(INS) if isinstance(INS, list) else type(INS)}")

# Logogram candidate ascii names (from ideograms.js)
LOGOGRAM_NAMES = {
    name for name in ideo_to_ascii.values()
    if name.startswith("*") or name in {
        "GRA","VIN","OLE","OLIV","AROM","CYP","BOS","SUS","CAP","TELA","HIDE","GAL","VIR",
    } or name.startswith("OLE+") or name.startswith("VIN+") or name.startswith("GRA+")
       or name.startswith("OLIV+") or name.startswith("CYP+") or name.startswith("HIDE+")
       or name.startswith("VIR+") or name.startswith("TELA+")
}
print(f"Logogram-style names in mapping: {len(LOGOGRAM_NAMES)}")

# Search inscriptions for token strings; the JSON likely has a 'words' or 'lines' structure.
def walk(obj, out: Counter):
    if isinstance(obj, dict):
        for k, v in obj.items():
            walk(v, out)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, out)
    elif isinstance(obj, str):
        # tokenize: split on hyphen-separated words OR Unicode LinA glyphs
        for ch in obj:
            if ch in ideo_to_ascii:
                out[ideo_to_ascii[ch]] += 1
        # also catch ASCII tokens with logograms in them
        for tok in re.split(r'\s+', obj):
            for name in LOGOGRAM_NAMES:
                if name in tok:
                    out["TOK:" + name] += 1

ctr: Counter = Counter()
walk(INS, ctr)

out_lines = []
out_lines.append("Top 80 logogram occurrences (Unicode glyph counts):")
glyph_counts = [(k,v) for k,v in ctr.items() if not k.startswith("TOK:")]
glyph_counts.sort(key=lambda x: -x[1])
for name, n in glyph_counts[:80]:
    out_lines.append(f"  {name:>14s}  {n:>6d}")

out_lines.append("")
out_lines.append("Top 30 token-level matches (logogram in ASCII transliteration):")
tok_counts = [(k,v) for k,v in ctr.items() if k.startswith("TOK:")]
tok_counts.sort(key=lambda x: -x[1])
for name, n in tok_counts[:30]:
    out_lines.append(f"  {name:>20s}  {n:>6d}")

Path("E:/OneDrive/Coding/LinA/analysis/_probe_logogram_freq_out.txt").write_text(
    "\n".join(out_lines) + "\n", encoding="utf-8"
)
print(f"Wrote {len(out_lines)} lines.")
