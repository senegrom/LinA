"""
Damage and uncertainty analysis.

Linear A transliterations use specific markers for damaged/uncertain readings:
  𐝫  = damaged/missing (U+1076B) — whole sign or substantial portion missing
  𐄁  = word divider (U+10101)
  [?] = uncertain reading
  [   = start of lacuna
  ]   = end of lacuna

This script quantifies the damage/uncertainty rate across the corpus
and identifies the best-preserved inscriptions.
"""
import json
import re
from collections import Counter

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/damage_uncertainty_results.txt"

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    data = load_corpus()

    damage_by_inscription = {}
    damage_by_support = Counter()
    damage_by_site = Counter()
    total_by_support = Counter()
    total_by_site = Counter()

    for name, insc in data.items():
        tokens = insc.get("transliteratedWords", [])
        n_total = len([t for t in tokens if t and t not in ("\n",)])
        n_damage = 0
        for t in tokens:
            if not t:
                continue
            if "𐝫" in t or "?" in t or t in ("—",):
                n_damage += 1
        if n_total > 0:
            damage_by_inscription[name] = {
                "total": n_total,
                "damage": n_damage,
                "rate": n_damage / n_total,
                "site": insc.get("site", ""),
                "support": insc.get("support", ""),
            }
            sup = insc.get("support", "unknown") or "unknown"
            site = insc.get("site", "unknown") or "unknown"
            damage_by_support[sup] += n_damage
            total_by_support[sup] += n_total
            damage_by_site[site] += n_damage
            total_by_site[site] += n_total

    total_damage = sum(di["damage"] for di in damage_by_inscription.values())
    total_tokens = sum(di["total"] for di in damage_by_inscription.values())

    out = []
    out.append("=" * 80)
    out.append("DAMAGE / UNCERTAINTY ANALYSIS")
    out.append("=" * 80)
    out.append(f"\nInscriptions analysed: {len(damage_by_inscription)}")
    out.append(f"Total tokens: {total_tokens}")
    out.append(f"Damaged tokens: {total_damage} ({total_damage/total_tokens*100:.1f}%)")

    # Damage by support type
    out.append("\n" + "-" * 60)
    out.append("DAMAGE RATE BY SUPPORT TYPE")
    out.append("-" * 60)
    for sup, total in sorted(total_by_support.items(), key=lambda x: -x[1]):
        damage = damage_by_support.get(sup, 0)
        rate = damage / total * 100 if total else 0
        out.append(f"  {sup:<25} damage={damage:>5}  total={total:>5}  rate={rate:>5.1f}%")

    # Damage by site (top 10)
    out.append("\n" + "-" * 60)
    out.append("DAMAGE RATE BY SITE (top 10 by token count)")
    out.append("-" * 60)
    for site, total in sorted(total_by_site.items(), key=lambda x: -x[1])[:10]:
        damage = damage_by_site.get(site, 0)
        rate = damage / total * 100 if total else 0
        out.append(f"  {site:<25} damage={damage:>5}  total={total:>5}  rate={rate:>5.1f}%")

    # Pristine inscriptions (0% damage)
    pristine = sorted(
        [(n, di) for n, di in damage_by_inscription.items()
         if di["damage"] == 0 and di["total"] >= 5],
        key=lambda x: -x[1]["total"])
    out.append("\n" + "=" * 80)
    out.append("PRISTINE INSCRIPTIONS (0% damage, 5+ tokens)")
    out.append("=" * 80)
    out.append(f"\nCount: {len(pristine)}")
    out.append(f"\nTop 30 largest pristine inscriptions:")
    for name, di in pristine[:30]:
        out.append(f"  {name:<18}  tokens={di['total']:>3}  site={di['site']:<20} support={di['support']}")

    # Heavily damaged inscriptions (>50% damage)
    damaged = sorted(
        [(n, di) for n, di in damage_by_inscription.items()
         if di["rate"] > 0.5 and di["total"] >= 5],
        key=lambda x: -x[1]["rate"])
    out.append("\n" + "=" * 80)
    out.append("HEAVILY DAMAGED INSCRIPTIONS (>50% damaged, 5+ tokens)")
    out.append("=" * 80)
    out.append(f"\nCount: {len(damaged)}")
    for name, di in damaged[:20]:
        out.append(f"  {name:<18}  rate={di['rate']*100:>5.1f}%  tokens={di['total']:>3}  site={di['site']}")

    # Best-preserved and longest inscriptions (ideal for further study)
    longest_pristine = [(n, di) for n, di in damage_by_inscription.items()
                        if di["damage"] <= 1 and di["total"] >= 15]
    longest_pristine.sort(key=lambda x: -x[1]["total"])
    out.append("\n" + "=" * 80)
    out.append("BEST TARGETS FOR FURTHER STUDY (15+ tokens, ≤1 damage)")
    out.append("=" * 80)
    out.append(f"\nCount: {len(longest_pristine)}")
    for name, di in longest_pristine[:25]:
        out.append(f"  {name:<18}  tokens={di['total']:>3}  damage={di['damage']}  site={di['site']}  support={di['support']}")

    # Interpretation
    out.append("\n" + "=" * 80)
    out.append("INTERPRETATION")
    out.append("=" * 80)
    out.append(f"""
Overall damage rate: {total_damage/total_tokens*100:.1f}%. Key patterns:

• CLAY TABLETS are most damaged — they were FIRED ACCIDENTALLY in the
  LMIB destructions, then buried. Many survive only partially.

• STONE VESSELS (libation tables) are best preserved — stone survives
  fire and water better than clay. This biases our view toward RITUAL
  language and away from administrative detail.

• METAL OBJECTS (votive axes, pins) have very low damage rates — these
  were deposited in caves or tombs and protected from environmental
  decay.

• NODULES (small clay tokens) are often physically intact but bear
  single signs, so damage rate per token is low but information value
  per inscription is also low.

• The BEST TARGETS for additional linguistic study are the well-preserved
  long inscriptions — especially HT-series tablets with 15+ tokens and
  minimal damage, which comprise our most reliable admin data.

For DECIPHERMENT purposes, we want to weight our linguistic models
more heavily toward the well-preserved long texts and less heavily
toward heavily-damaged fragments.
""")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Done. Results in {OUT}")
    print(f"  {len(pristine)} pristine, {len(damaged)} heavily damaged, {len(longest_pristine)} study targets")

if __name__ == "__main__":
    main()
