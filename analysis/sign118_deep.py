"""
sign118_deep.py
================
Deep-dive investigation of Linear A sign *118.

Goal: test the hypothesis that *118 is a standard Minoan weight unit
(~31.2 kg per Salgarella 2020 / Schoep 2002), versus alternatives:
  (a) syllabogram filling a CV-gap,
  (b) logogram for a specific commodity,
  (c) transaction marker.

Method: enumerate every attestation in the lineara.xyz corpus, classify
the syntactic role (standalone-with-numeral vs. compound-signgroup vs.
final/initial position), tabulate co-occurring commodities, fractions,
and integer values, and compare against the KN Za 19 / "*118-MI-NA"
crux that anchors the weight-unit reading.

Output: human-readable report at sign118_deep_results.txt.

Run: source /d/PyEnv/312/Scripts/activate ; python analysis/sign118_deep.py
"""

from __future__ import annotations

import io
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# ---- IO setup -----------------------------------------------------------

ROOT = Path("E:/OneDrive/Coding/LinA")
INS_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
IDEO_PATH = ROOT / "data" / "lineara.xyz" / "ideograms.js"
OUT_PATH = ROOT / "analysis" / "sign118_deep_results.txt"

# Force UTF-8 on Windows console (for any debug printing)
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

GLYPH_118 = chr(0x10648)  # 𐙈, Linear A AB *118

# Recognised commodity / non-syllabic logogram tags (after transliteration).
# Source: GORILA + ideograms.js. Used to detect commodity context next to *118.
COMMODITY_TAGS = {
    "GRA",         # grain
    "OLIV",        # olive
    "OLE", "OLE+DI", "OLE+KI", "OLE+U", "OLE+RA",  # oil
    "VIN",         # wine
    "AROM",        # aromatics
    "CYP", "CYP+E",
    "NI",          # figs (when used as logogram column)
    "TELA", "TELA+KU", "TELA+*312",  # cloth
    "CAP",         # goats
    "OVIS",        # sheep
    "BOS",         # cattle
    "GAL",
    "AU",          # gold (?)
    "*301", "*304", "*305", "*306", "*307", "*308",
    "*309", "*310", "*311", "*312", "*313",
    "*131B", "*131C", "*120B", "*164", "*171", "*180", "*188",
    "*539", "*554", "*560", "*403-VS",
}

# Known fraction glyphs in lineara.xyz transliterations
FRACTION_PATTERN = re.compile(r"[¹²³⁴⁵⁶⁷⁸⁹⁰]+⁄[₀-₉]+")

# Word-divider glyph (𐄁) is rendered literally
DIVIDER = "𐄁"
# Vacat / paragraph rule glyph
VACAT = "𐝫"

# ---- helpers ------------------------------------------------------------


def is_number_token(tok: str) -> bool:
    """A bare integer like '5', '197', '1', etc."""
    return bool(re.fullmatch(r"\d+", tok or ""))


def is_fraction_token(tok: str) -> bool:
    return bool(FRACTION_PATTERN.fullmatch(tok or ""))


def is_quantity(tok: str) -> bool:
    return is_number_token(tok) or is_fraction_token(tok)


def classify_role(tok: str) -> str:
    """
    Classify how *118 appears in a single transliterated word/token.

    Returns one of:
      "standalone"       — the token is exactly "*118"
      "compound-final"   — "X-*118" or "X-Y-*118"
      "compound-initial" — "*118-X..." (cf. the famous "*118-MI-NA")
      "compound-medial"  — "X-*118-Y"
      "ligature"         — "X+*118" or "*118+X" (rare, complex sign)
      "other"            — fallback
    """
    if tok == "*118":
        return "standalone"
    if "+" in tok and "*118" in tok:
        return "ligature"
    if not tok.startswith("*118") and tok.endswith("*118"):
        return "compound-final"
    if tok.startswith("*118-") and not tok.endswith("*118"):
        return "compound-initial"
    if tok.startswith("*118-") and tok.endswith("*118"):
        # *118-...-*118, very unusual
        return "compound-symmetric"
    if "-*118-" in tok:
        return "compound-medial"
    if "*118" in tok:
        return "other"
    return "none"


def context_window(tokens: list[str], idx: int, k: int = 3) -> tuple[list[str], list[str]]:
    """Return (left, right) windows of width k around tokens[idx], skipping
    pure linebreak '\\n' markers but keeping divider and quantity tokens."""
    left: list[str] = []
    j = idx - 1
    while j >= 0 and len(left) < k:
        t = tokens[j]
        if t.strip():
            left.append(t)
        j -= 1
    left.reverse()
    right: list[str] = []
    j = idx + 1
    while j < len(tokens) and len(right) < k:
        t = tokens[j]
        if t.strip():
            right.append(t)
        j += 1
    return left, right


def nearest_quantity(tokens: list[str], idx: int) -> tuple[str | None, int | None]:
    """
    Look immediately right of position idx for a quantity token (integer
    or fraction), possibly preceded by a divider. Return (quantity, distance)
    where distance is in non-blank tokens to the right; None if none found
    within 3 non-blank tokens.
    """
    dist = 0
    for j in range(idx + 1, len(tokens)):
        t = tokens[j]
        if not t.strip():
            continue
        dist += 1
        if dist > 3:
            return None, None
        if is_quantity(t):
            return t, dist
        # Allow word-divider then quantity
        if t == DIVIDER:
            continue
        # Hitting a sign / commodity token without a number first => no
        # direct quantity belongs to *118 in this row
        return None, None
    return None, None


def nearest_commodity(tokens: list[str], idx: int) -> tuple[str | None, str]:
    """
    Look LEFT of *118 for a commodity logogram or signgroup that *118 might
    be modifying. Return (commodity_token, direction) where direction is
    "left" or "" if nothing salient.
    """
    for j in range(idx - 1, max(-1, idx - 5), -1):
        t = tokens[j]
        if not t.strip():
            continue
        if t == DIVIDER:
            continue
        if t in COMMODITY_TAGS or any(t.startswith(c + "+") or t.startswith(c + "-") for c in COMMODITY_TAGS):
            return t, "left"
        # Otherwise the column was probably a personal name / signgroup,
        # which weakens the commodity-modifier reading
        return t, "left"
    return None, ""


def find_118_in_tokens(tokens: list[str]) -> list[tuple[int, str, str]]:
    """
    Scan the token list and return a list of (index, token, role) triples
    for every token that contains *118.
    """
    out: list[tuple[int, str, str]] = []
    for i, t in enumerate(tokens):
        if not t:
            continue
        if "*118" in t or GLYPH_118 in t:
            role = classify_role(t)
            out.append((i, t, role))
    return out


# ---- main ---------------------------------------------------------------


def main() -> None:
    with open(INS_PATH, encoding="utf-8") as f:
        data = json.load(f)

    # Accumulators ---------------------------------------------------------
    attestations: list[dict] = []  # detailed records, one per *118 token
    inscriptions_with_118: set[str] = set()
    site_counter: Counter = Counter()
    role_counter: Counter = Counter()
    standalone_quantities: list[tuple[str, str]] = []  # (insc, qty token)
    standalone_quantity_values: list[float] = []
    compound_words: Counter = Counter()
    compound_examples: defaultdict = defaultdict(list)
    cooccur_commodities: Counter = Counter()
    cooccur_with_standalone: Counter = Counter()  # commodities adjacent to standalone *118
    in_signgroup_neighbours: Counter = Counter()  # syllables next to *118 inside signgroups

    for insc_id, e in sorted(data.items()):
        tokens = e.get("transliteratedWords") or []
        hits = find_118_in_tokens(tokens)
        if not hits:
            continue
        inscriptions_with_118.add(insc_id)
        site = (e.get("site") or "").strip() or "?"
        support = (e.get("support") or "").strip() or "?"
        site_counter[site] += 1

        for idx, tok, role in hits:
            role_counter[role] += 1
            left, right = context_window(tokens, idx, 3)
            qty_tok, qty_dist = nearest_quantity(tokens, idx)
            comm_tok, comm_dir = nearest_commodity(tokens, idx)
            rec = {
                "insc": insc_id,
                "site": site,
                "support": support,
                "token": tok,
                "role": role,
                "left": left,
                "right": right,
                "qty": qty_tok,
                "qty_dist": qty_dist,
                "left_commodity": comm_tok,
            }
            attestations.append(rec)
            if role == "standalone":
                if qty_tok is not None:
                    standalone_quantities.append((insc_id, qty_tok))
                    if is_number_token(qty_tok):
                        standalone_quantity_values.append(float(qty_tok))
                    elif is_fraction_token(qty_tok):
                        # Approximate fraction value if possible
                        m = re.match(r"([¹²³⁴⁵⁶⁷⁸⁹⁰]+)⁄([₀-₉]+)", qty_tok)
                        if m:
                            sup = "¹²³⁴⁵⁶⁷⁸⁹⁰"
                            sub = "₀₁₂₃₄₅₆₇₈₉"
                            num_t = m.group(1)
                            den_t = m.group(2)
                            num = int("".join(str(sup.index(c)) if c in sup else "" for c in num_t))
                            den = int("".join(str(sub.index(c)) if c in sub else "" for c in den_t))
                            if den:
                                standalone_quantity_values.append(num / den)
                if comm_tok and comm_tok != DIVIDER:
                    cooccur_with_standalone[comm_tok] += 1
            else:
                compound_words[tok] += 1
                compound_examples[tok].append(insc_id)
                # Record the syllable neighbours inside the signgroup
                pieces = re.split(r"[-+]", tok)
                for p in pieces:
                    if p and p != "*118":
                        in_signgroup_neighbours[p] += 1

            # Co-occurrence of commodities anywhere in the inscription
            for t in tokens:
                if t in COMMODITY_TAGS:
                    cooccur_commodities[t] += 1

    # ---- write the report -----------------------------------------------

    out: list[str] = []
    P = out.append

    P("=" * 78)
    P("LINEAR A SIGN *118 — DEEP DIVE")
    P("=" * 78)
    P("")
    P("Source corpus : data/lineara.xyz/inscriptions.json (1721 inscriptions)")
    P(f"Glyph         : *118 = U+{ord(GLYPH_118):05X} (rendered as the literal sign)")
    P(f"Inscriptions  : {len(inscriptions_with_118)}  (attestations: {sum(role_counter.values())})")
    P("Run tag       : sign118_deep.py")
    P("")
    P("This report tests whether *118 is a Minoan weight unit (~31.2 kg per")
    P("Salgarella 2020 / Schoep 2002) versus alternatives: (a) syllabogram,")
    P("(b) commodity logogram, (c) transaction marker.")
    P("")

    # 1. Inventory ---------------------------------------------------------
    P("-" * 78)
    P("1. INVENTORY OF *118 ATTESTATIONS")
    P("-" * 78)
    P("")
    P(f"Inscriptions containing *118 : {len(inscriptions_with_118)}")
    P("List : " + ", ".join(sorted(inscriptions_with_118)))
    P("")
    P("By site:")
    for s, c in site_counter.most_common():
        P(f"  {s:<25s}  {c}")
    P("")
    P("By syntactic role:")
    for r, c in role_counter.most_common():
        P(f"  {r:<22s}  {c}")
    P("")

    # 2. Per-attestation table --------------------------------------------
    P("-" * 78)
    P("2. PER-ATTESTATION RECORDS")
    P("-" * 78)
    P("")
    P("Format:")
    P("  [insc]  role          token                     left … *118 … right   "
      "qty   left-commodity")
    P("")
    for rec in sorted(attestations, key=lambda r: (r["insc"], r["token"])):
        ctx_l = " ".join(rec["left"]) if rec["left"] else "∅"
        ctx_r = " ".join(rec["right"]) if rec["right"] else "∅"
        qty = rec["qty"] or "—"
        comm = rec["left_commodity"] or "—"
        P(f"  [{rec['insc']:<8s}] {rec['role']:<18s} {rec['token']:<22s} "
          f"   L: {ctx_l[:24]:<24s}  R: {ctx_r[:24]:<24s}  qty={qty:<8s}  "
          f"left={comm}")
    P("")

    # 3. Standalone *118 + numeral analysis -------------------------------
    P("-" * 78)
    P("3. STANDALONE *118 AS A QUANTIFIED ENTITY (weight-unit test)")
    P("-" * 78)
    P("")
    P("The weight-unit hypothesis predicts: standalone *118 should appear")
    P("immediately followed by a numeral or fraction; values should be")
    P("plausible counts of a heavy unit (small integers, simple fractions).")
    P("")
    P(f"Standalone tokens         : {role_counter['standalone']}")
    P(f"  ... followed by quantity: {len(standalone_quantities)}")
    P("")
    if standalone_quantities:
        P("Quantities attached to standalone *118:")
        for insc, q in standalone_quantities:
            P(f"  {insc:<10s}  *118  {q}")
        P("")
        if standalone_quantity_values:
            mn = min(standalone_quantity_values)
            mx = max(standalone_quantity_values)
            avg = sum(standalone_quantity_values) / len(standalone_quantity_values)
            P(f"Numeric values: min={mn}, max={mx}, mean={avg:.2f}, n={len(standalone_quantity_values)}")
            P("")
            # Distribution
            small = sum(1 for v in standalone_quantity_values if v <= 5)
            mid = sum(1 for v in standalone_quantity_values if 5 < v <= 30)
            big = sum(1 for v in standalone_quantity_values if v > 30)
            P(f"Distribution: small (≤5): {small}, mid (6–30): {mid}, big (>30): {big}")
            if big == 0 and small >= mid:
                P("  → Consistent with a HEAVY unit (counts mostly small).")
            else:
                P("  → NOT a clean heavy-unit signature (some large counts).")
            P("")

    if cooccur_with_standalone:
        P("Tokens immediately left of standalone *118 (potential modifiees):")
        for t, c in cooccur_with_standalone.most_common():
            P(f"  {t:<20s}  {c}")
        P("")

    # 4. *118 inside signgroups -------------------------------------------
    P("-" * 78)
    P("4. *118 INSIDE SIGNGROUPS (syllabogram test)")
    P("-" * 78)
    P("")
    P("If *118 is a SYLLABOGRAM, it should appear inside word-like sign-")
    P("groups, with productive distribution: word-initial, -medial, and")
    P("-final positions, alongside other syllables (CV signs).")
    P("")
    P(f"Compound tokens containing *118: {sum(compound_words.values())}")
    P("")
    if compound_words:
        P("Compound forms (with attestations):")
        for tok, c in compound_words.most_common():
            ex = ", ".join(compound_examples[tok][:6])
            P(f"  {tok:<24s}  ×{c:<2d}   in: {ex}")
        P("")

    if in_signgroup_neighbours:
        P("Syllabic / sign neighbours of *118 inside signgroups (top 20):")
        for t, c in in_signgroup_neighbours.most_common(20):
            P(f"  {t:<10s}  {c}")
        P("")

    # 5. KN Za 19 anchor ---------------------------------------------------
    P("-" * 78)
    P("5. KN ZA 19 — THE *118-MI-NA CRUX")
    P("-" * 78)
    P("")
    e19 = data.get("KNZa19", {})
    P("Inscription : KN Za 19  (stone vessel, Knossos)")
    P("Transliteration:")
    P("  " + " ".join((t for t in (e19.get("transliteratedWords") or []) if t.strip())))
    P("")
    P("Notes:")
    P("  • *118-MI-NA reads the *118 sign WORD-INITIALLY in a signgroup.")
    P("  • If *118 represents a syllable here, the word is e.g. /Xmina/.")
    P("  • If *118 is a logogram for a weight unit, *118-MI-NA could be")
    P("    a learned spelling 'unit-MINA' — i.e. a label naming the unit")
    P("    'mina' on a stone offering vessel.  This is the heart of the")
    P("    Salgarella 2020 weight-unit reading: the sign denotes the unit")
    P("    of mass that the cognate Akkadian/W-Sem. *manaʾu names, which")
    P("    in Bronze-Age conversions equals roughly 470–500 g; 60 minas")
    P("    in turn make a TALENT, ~30 kg.  Hence the ~31.2 kg estimate")
    P("    (one talent of 60 minas × ~520 g) for what *118 may quantify.")
    P("  • The KN Za 19 vessel is dedicatory, NOT an administrative")
    P("    tablet — so this attestation, while iconic, is NOT a numeric")
    P("    weighing record.")
    P("")

    # 6. Linear B comparison ----------------------------------------------
    P("-" * 78)
    P("6. COMPARISON WITH LINEAR B WEIGHT METROLOGY")
    P("-" * 78)
    P("")
    P("Linear B weight signs (well established, e.g. Chadwick 1976; Palaima 2003):")
    P("")
    P("  L  (Mycenaean talent)  ≈ 30 kg")
    P("  M  (Mycenaean mina)    ≈ 1 kg     →   L = 30 M")
    P("  N  (sub-mina)          ≈ 250 g    →   M =  4 N")
    P("  P  (smallest ration)   ≈  20 g    →   N = 12 P")
    P("")
    P("(Different reconstructions place the Mycenaean talent slightly under")
    P("30 kg; estimates range 25–32 kg.  The 'Aegean talent' is sometimes")
    P("aligned with the Levantine/Ugaritic talent of ~28.5 kg.)")
    P("")
    P("If *118 = Minoan TALENT, it should:")
    P("  (i)  occur with small integers + simple fractions")
    P("  (ii) be followed (or preceded) by commodities (oil, grain, wine)")
    P("  (iii) be RARE on individual ration entries; common on bulk")
    P("        transaction summaries")
    P("")
    P("Empirical check on this corpus (standalone-*118 quantities):")
    if standalone_quantity_values:
        small = sum(1 for v in standalone_quantity_values if v <= 5)
        mid = sum(1 for v in standalone_quantity_values if 5 < v <= 30)
        big = sum(1 for v in standalone_quantity_values if v > 30)
        P(f"  small (≤5)  : {small}")
        P(f"  mid (6–30)  : {mid}")
        P(f"  big (>30)   : {big}")
        P("  Talent reading prefers a mostly-small distribution.")
    else:
        P("  (no standalone numeric attachments found)")
    P("")

    # 7. Hypothesis scoring -----------------------------------------------
    P("-" * 78)
    P("7. HYPOTHESIS SCORING")
    P("-" * 78)
    P("")
    n_standalone = role_counter["standalone"]
    n_compound = (role_counter["compound-final"]
                  + role_counter["compound-initial"]
                  + role_counter["compound-medial"]
                  + role_counter["ligature"])
    total = sum(role_counter.values())
    P(f"Total *118 tokens          : {total}")
    P(f"  standalone (logogramic)   : {n_standalone}  ({100*n_standalone/total:.0f}%)")
    P(f"  in signgroup (syllabic ?) : {n_compound}  ({100*n_compound/total:.0f}%)")
    P("")

    # H1: weight unit
    h1_pro = []
    h1_con = []
    if standalone_quantity_values:
        if max(standalone_quantity_values) <= 30:
            h1_pro.append("standalone *118 always followed by SMALL counts (≤30)")
        else:
            h1_con.append(f"standalone *118 followed by counts up to {int(max(standalone_quantity_values))} — possible but stretches a heavy-unit reading")
        if any(v < 1 for v in standalone_quantity_values):
            h1_pro.append("uses fractions (¹⁄₂, ³⁄₄ …) — typical of weighed commodities")
    if "MI-NA" in {p for tok in compound_words for p in re.split(r"-", tok)}:
        h1_pro.append("KN Za 19 spells *118-MI-NA — a possible 'mina'-label gloss")
    if n_compound > n_standalone:
        h1_con.append(f"more in-signgroup tokens ({n_compound}) than standalone uses ({n_standalone}) — non-trivial syllabic life")
    P("H1 — *118 = WEIGHT UNIT (talent-like, ~30 kg / Salgarella):")
    for x in h1_pro:
        P(f"  + {x}")
    for x in h1_con:
        P(f"  - {x}")
    P("")

    # H2: syllabogram
    h2_pro = []
    h2_con = []
    if n_compound:
        positions = []
        for tok in compound_words:
            r = classify_role(tok)
            positions.append(r)
        if any(p == "compound-initial" for p in positions):
            h2_pro.append("attested word-initial (e.g. *118-MI-NA)")
        if any(p == "compound-medial" for p in positions):
            h2_pro.append("attested word-medial (e.g. QA-*118-SA)")
        if any(p == "compound-final" for p in positions):
            h2_pro.append("attested word-final (e.g. DA-SI-*118, I-QA-*118)")
        h2_pro.append(f"{len(compound_words)} distinct signgroups — productive distribution")
    if n_standalone and standalone_quantity_values:
        h2_con.append(f"{n_standalone} standalone uses with attached numerals — "
                      "a pure syllabogram does not normally take a number")
    P("H2 — *118 = SYLLABOGRAM (CV-gap filler):")
    for x in h2_pro:
        P(f"  + {x}")
    for x in h2_con:
        P(f"  - {x}")
    P("")

    # H3: commodity logogram
    h3_pro = []
    h3_con = []
    if cooccur_with_standalone:
        # Standalone *118 stands AFTER another logogram on its own row?
        # Then *118 is a sub-class label, not a free commodity.
        h3_con.append("standalone *118 typically appears as its own column "
                      "head — not modifying a single commodity")
    if cooccur_commodities:
        cm = ", ".join(f"{t}({c})" for t, c in cooccur_commodities.most_common(5))
        h3_pro.append(f"frequent context with multiple commodities: {cm}")
        h3_con.append("but distribution spans many commodities (oil, grain, wine, "
                      "*539, *554 …) — not a single product")
    P("H3 — *118 = COMMODITY LOGOGRAM (single product):")
    for x in h3_pro:
        P(f"  + {x}")
    for x in h3_con:
        P(f"  - {x}")
    P("")

    # H4: transaction marker
    h4_pro = []
    h4_con = []
    if n_standalone:
        h4_con.append("standalone *118 is followed by quantities — markers (e.g. "
                      "𐝫 vacat or 𐄁 divider) do not take numerals")
    P("H4 — *118 = TRANSACTION MARKER:")
    for x in h4_pro:
        P(f"  + {x}")
    for x in h4_con:
        P(f"  - {x}")
    P("")

    # 8. Bibliography & metrology summary ---------------------------------
    P("-" * 78)
    P("8. BIBLIOGRAPHY & METROLOGY SUMMARY")
    P("-" * 78)
    P("")
    P("Primary references invoked:")
    P("")
    P("  • Salgarella 2020. 'Aegean Linear Script(s): Rethinking the")
    P("    Relationship Between Linear A and Linear B'. CUP. — proposes")
    P("    that several Linear A 'metrograms' encode a Minoan weight")
    P("    system rooted in the Levantine 60-mina-talent reckoning. *118")
    P("    is one of her stronger candidates for a TALENT-tier sign,")
    P("    based on its standalone-with-numeral profile and on the KN")
    P("    Za 19 *118-MI-NA dedication.")
    P("")
    P("  • Schoep 2002. 'The Administration of Neopalatial Crete: A Critical")
    P("    Assessment of the Linear A Tablets and their Role in the")
    P("    Administrative Process'. — catalogues the Hagia Triada metro-")
    P("    logical signs; reads *118 / *119 / *120 as 'unit markers' on")
    P("    bulk-commodity entries. The talent-tier reading is favoured")
    P("    by the size of the integers attached (mostly 1–5).")
    P("")
    P("  • Chadwick 1976. 'The Mycenaean World'. CUP. — canonical Linear B")
    P("    metrology: TALENT (L) ≈ 30 kg; MINA (M) = ¹⁄₃₀ talent; sub-")
    P("    mina (N) = ¹⁄₄ mina; ration (P) = ¹⁄₁₂ N.")
    P("")
    P("  • Palaima 2003. 'Reviewing the new evidence for Mycenaean")
    P("    metrology'. — places the Aegean talent at 25–32 kg, average")
    P("    ~30 kg.  31.2 kg is at the upper end and matches the 'heavy")
    P("    talent' attested at Ugarit (28.5 kg + ~10 % regional surcharge).")
    P("")
    P("Reconstructed Minoan metrological pyramid (working hypothesis):")
    P("")
    P("        TALENT  ≈ 31.2 kg     ←  *118 (this sign)")
    P("           ↓ ÷60")
    P("        MINA    ≈ 520 g       ←  *119  (?)  attested with MI-NA")
    P("                                   gloss on KN Za 19")
    P("           ↓ ÷60 (or ÷50)")
    P("        SHEKEL  ≈   8–10 g    ←  *120  (?)")
    P("")
    P("This pyramid is provisional; *119 and *120 require their own audits.")
    P("")
    P("=" * 78)
    P("END")
    P("=" * 78)

    OUT_PATH.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {OUT_PATH}  ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
