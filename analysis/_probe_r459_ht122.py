import json, sys
sys.stdout.reconfigure(encoding="utf-8")

raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8"))

# Look at all HT122 and HT131 sides, plus HT123/124 (KI-RO tablet) for context
for tid in ["HT122a", "HT122b", "HT131a", "HT131b", "HT123+124a", "HT123+124b"]:
    v = raw.get(tid)
    if v is None:
        print(tid, "NOT PRESENT")
        continue
    print("="*72)
    print(tid, "site=", v.get("site"), "support=", v.get("support"))
    print("  context:", v.get("context"))
    print("  transliteratedWords:")
    tw = v.get("transliteratedWords")
    # print line by line
    line = []
    for t in tw:
        if t == "\n":
            print("     ", line)
            line = []
        else:
            line.append(t)
    if line:
        print("     ", line)
    print()

# Also check: are there other multi-section tablets with >= 2 KU-RO subtotals
# that could function as a nesting test even without PO-TO-KU-RO?
def split_lines(tw):
    lines=[]; cur=[]
    for t in tw:
        if t=="\n":
            if cur: lines.append(cur); cur=[]
        else: cur.append(t)
    if cur: lines.append(cur)
    return lines

print("#"*72)
print("Tablets with >=2 KU-RO lines (multi-subtotal, candidate nesting tests):")
for k, v in raw.items():
    tw = v.get("transliteratedWords", []) or []
    lines = split_lines(tw)
    nkuro = sum(1 for ln in lines if ln and ln[0]=="KU-RO")
    npoto = sum(1 for ln in lines if ln and ln[0]=="PO-TO-KU-RO")
    if nkuro >= 2 or (nkuro>=1 and npoto>=1):
        print(f"   {k:<14} KU-RO_lines={nkuro} POTO_lines={npoto}")
