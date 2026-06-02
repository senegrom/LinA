"""Verify H4 literal P/C sequences for a few tablets against the raw lines."""
import json, sys
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r525_entry_ordering_conventions as R
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

data = json.loads(R.DATA.read_text(encoding="utf-8"))
for tid in ("HT100", "PE1", "KH7a", "HT85a", "HT27a"):
    rec = data[tid]
    ents = R.build_entries(tid, rec.get("transliteratedWords") or [])
    print(f"\n=== {tid} ===")
    for e in ents:
        tag = []
        if e.is_rule: tag.append("RULE")
        if e.is_total: tag.append("TOTAL")
        if e.is_sara2: tag.append("SARA2")
        if e.damaged: tag.append("DMG")
        coms = e.commodities
        print(f"  {str(e.content):55s} coms={coms} num={e.has_num} {tag}")
    lit = R.literal_commodity_sequence(ents)
    pc = R.entry_personnel_commodity_sequence(ents, hoist=False)
    print(f"  -> literal commodity seq: {lit}")
    print(f"  -> P/C seq: {''.join(pc)}  G={R.grouping_index(pc)}")
