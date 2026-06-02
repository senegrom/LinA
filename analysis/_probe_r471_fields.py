"""R471 probe: learn the field structure, support-type vocab, and sanity-check
name detection on name-rich HT tablets. Throwaway."""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

print("total records:", len(raw))

# field keys present
keycount = collections.Counter()
for rec in raw.values():
    if isinstance(rec, dict):
        for k in rec.keys():
            keycount[k] += 1
print("\nFIELD KEYS (count of records having them):")
for k, n in keycount.most_common():
    print(f"  {k:30s} {n}")

# support-type vocab
sup = collections.Counter()
for rec in raw.values():
    if isinstance(rec, dict):
        sup[(rec.get("support") or "").strip()] += 1
print("\nSUPPORT TYPES:")
for s, n in sup.most_common():
    print(f"  {s!r:30s} {n}")

# site vocab
site = collections.Counter()
for rec in raw.values():
    if isinstance(rec, dict):
        site[(rec.get("site") or "").strip()] += 1
print("\nSITES (top 20):")
for s, n in site.most_common(20):
    print(f"  {s!r:30s} {n}")

# tablet-only by site
print("\nTABLET records by site:")
tab_site = collections.Counter()
for rec in raw.values():
    if isinstance(rec, dict) and (rec.get("support") or "").strip() == "Tablet":
        tab_site[(rec.get("site") or "").strip()] += 1
for s, n in tab_site.most_common():
    print(f"  {s!r:30s} {n}")

# sample a few HT tablets: print id, support, site, scribe, transliteratedWords
print("\n\nSAMPLE HT TABLETS (transliteratedWords):")
shown = 0
for rid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    if (rec.get("site") or "").strip() != "Haghia Triada":
        continue
    if (rec.get("support") or "").strip() != "Tablet":
        continue
    tw = rec.get("transliteratedWords") or []
    if len(tw) < 8:
        continue
    print(f"\n  id={rid}  name={rec.get('name')!r}  scribe={rec.get('scribe')!r}")
    print(f"     findspot={rec.get('findspot')!r}")
    print(f"     transliteratedWords ({len(tw)}): {tw}")
    shown += 1
    if shown >= 6:
        break

# what other word-bearing fields exist? check transliteration vs transliteratedWords
print("\n\nCHECK: does 'transliteration' field exist and differ?")
for rid, rec in raw.items():
    if not isinstance(rec, dict):
        continue
    if (rec.get("site") or "").strip() == "Haghia Triada" and (rec.get("support") or "").strip() == "Tablet":
        tw = rec.get("transliteratedWords")
        tr = rec.get("transliteration")
        print(f"  {rid}: transliteration={tr!r}")
        print(f"        transliteratedWords={tw!r}")
        break
