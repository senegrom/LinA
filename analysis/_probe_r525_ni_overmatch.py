"""How often does commodity_base() over-match a hyphenated syllabic NAME because
a unit collides with a commodity head (NI, NE, etc.)? List the offending tokens."""
import json, re, sys
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r525_entry_ordering_conventions as R
from collections import Counter
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

data = json.loads(R.DATA.read_text(encoding="utf-8"))
# tokens where commodity_base matched ONLY via the split-fallback (not base/whole)
offenders = Counter()
clean = Counter()
for tid, rec in data.items():
    if not isinstance(rec, dict) or not R.is_admin(tid, rec):
        continue
    for tok in (rec.get("transliteratedWords") or []):
        if not isinstance(tok, str):
            continue
        cb = R.commodity_base(tok)
        if cb is None:
            continue
        t = R.norm(tok).strip()
        base = re.split(r"[\-+]", t)[0]
        whole_or_base = (base in R.COMMODITY_HEADS or t in R.COMMODITY_HEADS
                         or (t.startswith("*") and base.lstrip("*") in R.COMMODITY_HEADS))
        if whole_or_base:
            clean[t] += 1
        else:
            # matched only via the "any segment" fallback
            offenders[(t, cb)] += 1

print("Tokens tagged as commodity ONLY via the split-fallback (potential over-match):")
for (t, cb), n in offenders.most_common(40):
    # is it a plausible name (>=2 syllabic units, no +/*) ?
    name_like = ("+" not in t and "*" not in t and "-" in t)
    print(f"  {t:22s} -> {cb:5s}  x{n}   {'<-- NAME-LIKE' if name_like else ''}")
print(f"\ntotal distinct over-match tokens: {len(offenders)}; total occurrences: {sum(offenders.values())}")
print(f"clean commodity tokens (distinct): {len(clean)}")
