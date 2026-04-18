"""
Ligature analysis.

Linear A has many compound signs (ligatures): GRA+K+L, OLE+KI, *406-VS,
etc. Some ligatures are transparent (commodity + quality modifier),
others are opaque. This script catalogues all ligatures and attempts
to classify their structural types.
"""
import json
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/ligature_analysis_results.txt"

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    data = load_corpus()

    ligatures = Counter()
    compound_types = Counter()

    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w:
                continue
            # Compound ligatures contain '+'
            if "+" in w:
                ligatures[w] += 1
                # Classify
                parts = w.split("+")
                # Types:
                LOGOGRAMS = {"GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR",
                             "OVIS", "CAP", "BOS", "TELA", "HIDE", "AROM"}
                if any(p.strip() in LOGOGRAMS or
                       p.strip().rstrip("abcmf") in LOGOGRAMS for p in parts):
                    if len(parts) == 2:
                        compound_types["commodity + modifier"] += 1
                    elif len(parts) == 3:
                        compound_types["commodity + 2 modifiers"] += 1
                    else:
                        compound_types["commodity + 3+ modifiers"] += 1
                elif w.startswith("*"):
                    compound_types["sign-number compound"] += 1
                else:
                    compound_types["other compound"] += 1

    out = []
    out.append("=" * 80)
    out.append("LIGATURE / COMPOUND SIGN ANALYSIS")
    out.append("=" * 80)
    out.append(f"\nTotal ligature types: {len(ligatures)}")
    out.append(f"Total ligature tokens: {sum(ligatures.values())}")

    out.append("\n" + "-" * 60)
    out.append("COMPOUND STRUCTURAL TYPES")
    out.append("-" * 60)
    for t, c in compound_types.most_common():
        out.append(f"  {t:<35} {c}")

    out.append("\n" + "-" * 60)
    out.append("TOP 50 LIGATURES BY FREQUENCY")
    out.append("-" * 60)
    for lig, count in ligatures.most_common(50):
        out.append(f"  {lig:<35} {count}")

    # OLE+X analysis
    out.append("\n" + "=" * 80)
    out.append("OLE COMPOUNDS (oil grades)")
    out.append("=" * 80)
    ole_compounds = {k: v for k, v in ligatures.items() if k.startswith("OLE+")}
    total_ole = sum(ole_compounds.values())
    for lig, count in sorted(ole_compounds.items(), key=lambda x: -x[1]):
        pct = count / total_ole * 100
        out.append(f"  {lig:<20} {count:>4}  ({pct:.1f}%)")

    # GRA+X analysis
    out.append("\n" + "=" * 80)
    out.append("GRA COMPOUNDS (grain types)")
    out.append("=" * 80)
    gra_compounds = {k: v for k, v in ligatures.items() if k.startswith("GRA+")}
    total_gra = sum(gra_compounds.values())
    for lig, count in sorted(gra_compounds.items(), key=lambda x: -x[1]):
        pct = count / total_gra * 100
        out.append(f"  {lig:<20} {count:>4}  ({pct:.1f}%)")

    # VIR+X analysis (personnel modifiers)
    out.append("\n" + "=" * 80)
    out.append("VIR COMPOUNDS (personnel categories)")
    out.append("=" * 80)
    vir_compounds = {k: v for k, v in ligatures.items() if k.startswith("VIR+")}
    total_vir = sum(vir_compounds.values())
    for lig, count in sorted(vir_compounds.items(), key=lambda x: -x[1]):
        pct = count / total_vir * 100
        out.append(f"  {lig:<30} {count:>4}  ({pct:.1f}%)")

    # VIN+X analysis (wine types)
    out.append("\n" + "=" * 80)
    out.append("VIN COMPOUNDS (wine types)")
    out.append("=" * 80)
    vin_compounds = {k: v for k, v in ligatures.items() if k.startswith("VIN+") or k.startswith("VINb+")}
    total_vin = sum(vin_compounds.values())
    for lig, count in sorted(vin_compounds.items(), key=lambda x: -x[1]):
        pct = count / total_vin * 100 if total_vin else 0
        out.append(f"  {lig:<20} {count:>4}  ({pct:.1f}%)")

    out.append("\n" + "=" * 80)
    out.append("INTERPRETATION")
    out.append("=" * 80)
    out.append("""
The ligature system reveals a SEMANTIC HIERARCHY:

1. BASE LOGOGRAMS (GRA, OLE, VIN, VIR, etc.) name the commodity.
2. MODIFIER SIGNS (+KI, +MI, +U, etc.) specify grade, quality, or variety.
3. DOUBLE MODIFIERS (GRA+K+L) indicate complex categories.

This system is PICTOGRAPHICALLY INSPIRED but LINGUISTICALLY ENCODED:
- A logogram reads as the commodity word (e.g., GRA = "grain")
- A modifier reads as an adjective or qualifier (e.g., +KI = "fine"?)

Parallels with Linear B:
  Linear B has a smaller ligature inventory but the same principle.
  Linear A's richer ligature set suggests Minoan administration tracked
  more commodity distinctions than Mycenaean — consistent with a highly
  elaborated palace economy focused on export-grade production.

The VIR ligatures are particularly interesting:
- VIR+KA = a specific personnel category (perhaps "workers of KA"?)
- VIR+*313 = another category (perhaps "women"? status marker?)
- VIR+[?] = unreadable but distinct

These categorise DIFFERENT KINDS OF PEOPLE in the palace economy —
probably by occupation, status, or ethnic origin.
""")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Done. Results in {OUT}")
    print(f"  {len(ligatures)} ligature types, {sum(ligatures.values())} tokens")

if __name__ == "__main__":
    main()
