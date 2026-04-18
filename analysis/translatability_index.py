"""
Translatability index — how much of each inscription can we now translate?

For each inscription, compute:
- Fraction of tokens that are numbers (fully understood)
- Fraction that are recognized logograms (understood)
- Fraction that are Tier 1-3 vocabulary (meaning assigned)
- Fraction that are morphological markers (grammatical function known)
- Fraction that are unknown

This produces a RANKED LIST of inscriptions from most-to-least translatable,
and identifies the BEST CANDIDATES for future detailed translation work.
"""
import json
import re
from collections import Counter, defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/translatability_index_results.txt"

# Established vocabulary by tier
TIER1_CONFIRMED = {
    "KU-RO": "TOTAL", "PO-TO-KU-RO": "GRAND-TOTAL", "KI-RO": "DEFICIT",
    "PA-I-TO": "Phaistos", "KU-DO-NI": "Kydonia", "KU-NI-SU": "Knossos(?)",
    "SU-KI-RI-TA": "Sybrita", "SE-TO-I-JA": "Seteia",
    "I-DA-MA-TE": "Mother-Ida", "DA-MA-TE": "Mother-Goddess",
    "I-DA": "Ida-Mountain", "DI-KI-TE": "Dikte-Mountain",
}

TIER2_MORPHEMES = {
    "A-TA": "DEM", "TA-NA": "DEM", "JA-": "ART", "A-": "ART", "I-": "PREP",
    "-SI": "PERT", "-TI": "LOC", "-NA": "PERT2", "-TE": "ALL",
    "-ME": "PRON.3SG", "-MA": "PRON", "-JA": "CASE.A", "-E": "CASE.B",
    "-I": "LOC2",
}

TIER3_TYRSENIAN = {
    "SI-KA": "inscribed", "MU-RU": "dedicated", "MA-RU": "priest-magistrate",
    "A-I": "god", "KA-PA": "container", "A-TA-RE": "building",
    "PA-RE": "offering(?)", "KA-NA": "divine-name",
    "JA-SA-SA-RA-ME": "Lady-she", "A-SA-SA-RA-ME": "Lady-she",
    "SA-SA-RA": "Lady-title",
}

TIER4_SUBSTRATE = {
    "A-TA-NA": "Athena(?)", "KU-RU-KU": "crocus",
    "SA-SA-ME": "sesame", "SI-KI-RA": "squill", "PA-TA-NE": "patane-dish",
    "PU-KO": "tower(?)", "KO-RU": "helmet(?)",
}

LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "HIDE", "AROM", "GAL", "VAS",
}

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def classify_token(tok):
    """Return the category of a single token."""
    if not tok:
        return "EMPTY"
    if tok in ("\n", "—", "𐄁", "𐝫", "\u10101", "\u1076B"):
        return "SEP"
    if re.match(r'^\d+(\s*[¹²³⁄₁₂₃₄₅₆₇₈₉₀]*)?$', tok.strip()):
        return "NUM"
    if tok.strip() in ("¹⁄₂", "¹⁄₃", "¹⁄₄", "¹⁄₅", "¹⁄₆", "¹⁄₈", "¹⁄₁₆",
                       "³⁄₄", "³⁄₈", "²⁄₃", "²⁄₅", "⅝"):
        return "NUM"
    # Strip trailing subscripts
    t = tok.strip()
    # Logogram or logogram compound
    base = t.split("+")[0].split("-")[0]
    if base in LOGOGRAMS or t in LOGOGRAMS:
        return "LOG"
    # Try vocabulary
    t_norm = t.replace("₂", "2").replace("₃", "3")
    if t_norm in TIER1_CONFIRMED or t in TIER1_CONFIRMED:
        return "T1"
    if t_norm in TIER3_TYRSENIAN or t in TIER3_TYRSENIAN:
        return "T3"
    if t_norm in TIER4_SUBSTRATE or t in TIER4_SUBSTRATE:
        return "T4"
    # Check if contains any recognizable morpheme
    for suf in ["-SI", "-TI", "-NA", "-TE", "-ME", "-MA", "-JA", "-E"]:
        if t.endswith(suf):
            return "T2-morph"
    for pfx in ["A-TA-", "TA-NA-", "JA-", "A-", "I-"]:
        if t.startswith(pfx):
            return "T2-morph"
    return "UNKNOWN"

def classify_inscription(insc):
    """Return counts by category."""
    tokens = insc.get("transliteratedWords", [])
    counts = Counter()
    for tok in tokens:
        cat = classify_token(tok)
        counts[cat] += 1
    return counts

def main():
    data = load_corpus()

    per_inscription = {}
    overall = Counter()
    for name, insc in data.items():
        counts = classify_inscription(insc)
        total = sum(counts.values()) - counts.get("SEP", 0)
        if total == 0:
            continue
        classified = total - counts.get("UNKNOWN", 0)
        score = classified / total if total else 0
        per_inscription[name] = {
            "counts": counts,
            "total": total,
            "classified": classified,
            "score": score,
            "site": insc.get("site", ""),
            "support": insc.get("support", ""),
        }
        for cat, c in counts.items():
            overall[cat] += c

    # Rank inscriptions by translatability score
    ranked = sorted(per_inscription.items(),
                    key=lambda x: (-x[1]["score"], -x[1]["total"]))

    out = []
    out.append("=" * 80)
    out.append("TRANSLATABILITY INDEX — PER-INSCRIPTION COVERAGE")
    out.append("=" * 80)
    out.append(f"\nInscriptions analysed: {len(per_inscription)}")
    total_tokens = sum(overall.values())
    out.append(f"\nOVERALL CORPUS COVERAGE:")
    for cat in ["NUM", "LOG", "T1", "T2-morph", "T3", "T4", "UNKNOWN", "SEP"]:
        c = overall.get(cat, 0)
        pct = c / total_tokens * 100 if total_tokens else 0
        desc = {
            "NUM": "Numbers (fully understood)",
            "LOG": "Logograms (commodity ideograms)",
            "T1": "Tier 1 vocab (confirmed)",
            "T2-morph": "Tier 2 (morphologically marked)",
            "T3": "Tier 3 vocab (Tyrsenian cognates)",
            "T4": "Tier 4 vocab (substrate)",
            "UNKNOWN": "Unknown tokens",
            "SEP": "Word separators",
        }[cat]
        out.append(f"  {cat:<12} {c:>6} ({pct:>5.1f}%)  {desc}")

    # Top 30 most-translatable inscriptions
    out.append("\n" + "=" * 80)
    out.append("TOP 30 MOST-TRANSLATABLE INSCRIPTIONS (score = classified/total)")
    out.append("=" * 80)
    out.append(f"{'Rank':<5} {'ID':<18} {'Score':>6} {'Total':>6} {'Site':<20} {'Support':<18}")
    out.append("-" * 80)
    for i, (name, info) in enumerate(ranked[:30], 1):
        out.append(f"{i:<5} {name:<18} {info['score']:>6.2f} {info['total']:>6} {info['site'][:18]:<20} {info['support'][:18]:<18}")

    # Fully-translatable inscriptions (score == 1.0)
    fully = [(n, info) for n, info in ranked if info["score"] == 1.0 and info["total"] >= 3]
    out.append("\n" + "=" * 80)
    out.append(f"FULLY-TRANSLATABLE INSCRIPTIONS: {len(fully)}")
    out.append("=" * 80)
    out.append("  (score = 1.00, at least 3 tokens)\n")
    for name, info in fully[:40]:
        out.append(f"  {name:<18}  total={info['total']}  site={info['site']}  support={info['support']}")

    # Token distribution histogram
    out.append("\n" + "=" * 80)
    out.append("SCORE DISTRIBUTION HISTOGRAM")
    out.append("=" * 80)
    buckets = [0] * 11
    for _, info in per_inscription.items():
        b = min(10, int(info["score"] * 10))
        buckets[b] += 1
    for i in range(11):
        low = i / 10
        high = (i + 1) / 10
        bar = "█" * (buckets[i] // 5) if buckets[i] > 0 else ""
        out.append(f"  [{low:.1f}-{high:.1f}]  {buckets[i]:>4}  {bar}")

    # Partial-but-promising inscriptions (score >= 0.5, token count >= 8)
    promising = [(n, info) for n, info in ranked
                 if 0.5 <= info["score"] < 1.0 and info["total"] >= 8]
    out.append("\n" + "=" * 80)
    out.append(f"PROMISING CANDIDATES FOR DETAILED TRANSLATION")
    out.append(f"  (score >= 0.5, tokens >= 8)")
    out.append("=" * 80)
    out.append(f"  Count: {len(promising)} inscriptions\n")
    for name, info in promising[:25]:
        out.append(f"  {name:<18}  score={info['score']:.2f}  total={info['total']}  site={info['site']}")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Done. Results in {OUT}")
    print(f"  {len(per_inscription)} inscriptions ranked")
    print(f"  {len(fully)} fully translatable (score=1.0)")

if __name__ == "__main__":
    main()
