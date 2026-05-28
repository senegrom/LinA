"""Cross-reference *301 nodules with HT tablets that show *301 + qty."""
import json
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS_PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

with open(CORPUS_PATH, encoding="utf-8") as f:
    data = json.load(f)

# Step 1: find every record where *301 appears alongside a numeric quantity
def parse_qty(tokens, idx):
    """Look at tokens immediately after position idx for a numeric quantity. Return float or None."""
    FRAC = {
        '¹⁄₂': 0.5, '¹⁄₃': 1.0/3, '¹⁄₄': 0.25, '¹⁄₅': 0.2, '¹⁄₆': 1.0/6,
        '¹⁄₈': 0.125, '¹⁄₁₆': 1.0/16, '²⁄₃': 2.0/3, '³⁄₄': 0.75,
        '³⁄₈': 0.375, '⁵⁄₈': 0.625,
    }
    # find first non-divider token AFTER idx
    for j in range(idx+1, min(idx+4, len(tokens))):
        t = tokens[j]
        if t == "\n" or t in ("𐄁",):
            continue
        if t in FRAC:
            return FRAC[t]
        try:
            return float(t)
        except (TypeError, ValueError):
            return None
    return None

# Find all *301 + quantity instances across corpus
print("===== ALL *301 INSTANCES IN CORPUS WITH ADJACENT QUANTITY =====")
all_301 = []
for k, v in data.items():
    tw = v.get("transliteratedWords", []) or []
    for i, t in enumerate(tw):
        if t == "*301":
            qty = parse_qty(tw, i)
            all_301.append({
                "rec": k,
                "support": v.get("support", ""),
                "site": v.get("site", ""),
                "qty": qty,
                "context": tw[max(0,i-3):i+5],
            })

print(f"Total *301 occurrences across corpus: {len(all_301)}")
# Tablets (non-nodule) with quantities
tablet_301 = [r for r in all_301 if r["support"] != "Nodule" and r["qty"] is not None]
print(f"\n*301 on TABLETS with adjacent qty: {len(tablet_301)}")
for r in tablet_301:
    print(f"  {r['rec']:<14} site={r['site']:<18} qty={r['qty']}  ctx={r['context']}")

# What's the distribution of quantities?
print("\n===== TABLET *301 QUANTITIES =====")
qty_counter = Counter()
for r in tablet_301:
    qty_counter[r["qty"]] += 1
for q, c in sorted(qty_counter.items()):
    print(f"  qty={q}: {c}")

# Nodules with qty?
nodule_301_with_qty = [r for r in all_301 if r["support"] == "Nodule" and r["qty"] is not None]
print(f"\n*301 NODULES with adjacent qty: {len(nodule_301_with_qty)}")
for r in nodule_301_with_qty:
    print(f"  {r['rec']:<14}  qty={r['qty']}  ctx={r['context']}")

# Also examine all noduli with *301 across sites
print("\n===== ALL *301 NODULE SUPPORTS BY SITE =====")
nodule_301 = [r for r in all_301 if r["support"] == "Nodule"]
sites = Counter(r["site"] for r in nodule_301)
for s, c in sites.most_common():
    print(f"  {s}: {c}")

# KU-RO totals across HT tablets for cross-reference
print("\n===== KU-RO TABLETS AT HAGHIA TRIADA =====")
ht_tablets = [(k, v) for k, v in data.items() if k.startswith("HT") and not k.startswith("HTWa") and v.get("support") == "Tablet"]
kuro_tablets = []
for k, v in ht_tablets:
    tw = v.get("transliteratedWords", []) or []
    if "KU-RO" in tw:
        # collect all KU-RO quantities
        for i, t in enumerate(tw):
            if t == "KU-RO":
                q = parse_qty(tw, i)
                if q is not None:
                    kuro_tablets.append((k, q))
print(f"HT KU-RO totals collected: {len(kuro_tablets)}")
# Histogram of KU-RO totals
qhist = Counter()
for k, q in kuro_tablets:
    qhist[q] += 1
print("Top 30 KU-RO total values:")
for q, c in sorted(qhist.items(), key=lambda kv: -kv[1])[:30]:
    print(f"  KU-RO={q}: {c} tablets")

# What about KU-RO totals near 225 (which is the count of *301 nodules)?
print("\n===== KU-RO TOTALS NEAR 225 =====")
for k, q in sorted(kuro_tablets, key=lambda x: abs(x[1] - 225)):
    if abs(q - 225) <= 100:
        print(f"  {k}: KU-RO={q}  (diff from 225 = {q-225:+.0f})")

# KU-RO totals near 230 (225 + 5 compounds)
print("\nKU-RO totals near 230 (225 + 5 compounds):")
for k, q in sorted(kuro_tablets, key=lambda x: abs(x[1] - 230)):
    if abs(q - 230) <= 50:
        print(f"  {k}: KU-RO={q}")

# Total count of *301 mentions on HTWa (counting the *301-*301 as 2 each)
htwa_count = 0
for k, v in data.items():
    if not k.startswith("HTWa"):
        continue
    tw = v.get("transliteratedWords", []) or []
    for t in tw:
        if t == "*301":
            htwa_count += 1
        elif t == "*301-*301":
            htwa_count += 2
        elif "*301" in t:
            htwa_count += 1
print(f"\n===== HTWa *301 TOTAL COUNT (counting compounds) =====\nTotal: {htwa_count}")
