"""Probe: WHY does the 'total is last line' rule only hit 27%?
Inspect total-line positions on the account tablets with totals."""
from __future__ import annotations
import json, sys, importlib.util
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
ROOT = "E:/OneDrive/Coding/LinA"
def load(p, n):
    s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
r485 = load(ROOT + "/analysis/r485_predictive_validation.py", "r485mod")

tablets, _ = r485.load_tablets()
pop = [t for t in tablets if t.has_total and t.n_lines >= 3]
print("tablets w/ total & >=3 lines:", len(pop))
# position of FIRST total + LAST total relative to n_lines
firstrel = Counter()
lines_after_total = Counter()
examples = []
for t in pop:
    ti = t.total_line_indices[0]
    last = t.total_line_indices[-1]
    nl = t.n_lines
    firstrel[round(ti/(nl-1),1)] += 1
    after = nl - 1 - last  # content lines after the LAST total
    lines_after_total[after] += 1
    if len(examples) < 25:
        # what are the lines AFTER the last total?
        tail = []
        for j in range(last+1, nl):
            toks = [x for x in t.entries[j].raw if not r485.is_punct(x)]
            tail.append("/".join(toks))
        examples.append((t.tid, nl, t.total_line_indices, tail))

print("\nfirst-total relative position (0=top,1=bottom):")
for k in sorted(firstrel): print(f"  {k}: {firstrel[k]}")
print("\ncontent lines AFTER the last total:")
for k in sorted(lines_after_total): print(f"  {k} lines after: {lines_after_total[k]} tablets")

print("\nexamples (tid, n_lines, total_idxs, lines-after-last-total):")
for tid, nl, idxs, tail in examples:
    print(f"  {tid:<10} nl={nl:<3} totals@{idxs}  tail={tail}")

# what is on the lines AFTER a total? token-type census
after_types = Counter()
for t in pop:
    last = t.total_line_indices[-1]
    for j in range(last+1, t.n_lines):
        for x in t.entries[j].raw:
            if r485.is_punct(x): continue
            after_types[r485.tok_type(x)] += 1
print("\ntoken-type census on lines AFTER the last total:", dict(after_types.most_common()))

# how many tablets: is the total LAST among NON-damaged lines?
last_among_clean = 0
for t in pop:
    clean = [i for i,e in enumerate(t.entries) if not e.damaged]
    if clean and t.total_line_indices[-1] == clean[-1]:
        last_among_clean += 1
print("\nlast total == last UNDAMAGED line:", last_among_clean, "/", len(pop))
# how many: total is within last 1 line (n-1 or n-2)?
near = sum(1 for t in pop if t.n_lines-1 - t.total_line_indices[-1] <= 1)
print("last total within 1 line of bottom:", near, "/", len(pop))
