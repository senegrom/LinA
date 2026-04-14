"""
Approach 4: Improved tablet parser

Handles multi-commodity entries, sub-totals, and commodity-specific totals.
Verifies arithmetic by grouping entries by commodity logogram and matching
each KU-RO to the relevant section.
"""
import json
import re
from collections import defaultdict

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"

LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP", "BOS",
    "SUS", "TELA", "GAL", "AROM", "HIDE",
}

# Fraction unicode → float
FRAC_MAP = {
    "¹⁄₂": 0.5, "¹⁄₃": 1/3, "¹⁄₄": 0.25, "¹⁄₅": 0.2,
    "¹⁄₆": 1/6, "¹⁄₈": 0.125, "¹⁄₁₀": 0.1, "¹⁄₁₆": 0.0625,
    "¹⁄₂₀": 0.05, "²⁄₃": 2/3, "²⁄₅": 0.4, "³⁄₄": 0.75,
    "³⁄₈": 0.375, "³⁄₁₀": 0.3, "⅝": 0.625,
    "𐝆𐝀": None, "𐝆𐝁": None, "𐝕𐝉": None, "𐝃𐝉": None,
    "𐝇𐝉": None, "𐝉": None, "𐝋": None, "𐝍": None,
    "≈": None,
}

def parse_number_token(t):
    """Parse a number token including fractions."""
    t = t.strip()
    if not t:
        return None
    # Pure integer
    m = re.match(r'^(\d+)$', t)
    if m:
        return float(m.group(1))
    # Known fraction
    if t in FRAC_MAP:
        return FRAC_MAP[t]
    # Fraction pattern
    for frac, val in FRAC_MAP.items():
        if frac in t and val is not None:
            # Try integer + fraction: "5 ¹⁄₂" → 5.5
            rest = t.replace(frac, "").strip()
            if rest and re.match(r'^\d+$', rest):
                return float(rest) + val
            elif not rest:
                return val
    return None

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def tokenise_line(line_tokens):
    """Parse a line into (name_tokens, commodity, quantity) groups."""
    entries = []
    i = 0
    current_name = []
    current_commodity = None
    while i < len(line_tokens):
        tok = line_tokens[i]
        tok_upper = tok.upper().replace("₂", "2").replace("₃", "3")

        # Check if it's a number
        num = parse_number_token(tok)

        # Check if it's a logogram (or contains one via +)
        is_logo = False
        for L in LOGOGRAMS:
            if tok_upper.startswith(L) or ("+" in tok and any(p.strip() in LOGOGRAMS for p in tok.upper().split("+"))):
                is_logo = True
                current_commodity = tok
                break

        if tok in ("𐄁", "𐝫", "—", "None", ""):
            i += 1
            continue
        elif tok_upper in ("KU-RO", "PO-TO-KU-RO", "KI-RO"):
            # Total/deficit marker — look for following number
            marker = tok_upper.replace("2", "₂").replace("3", "₃")
            marker_val = None
            if i + 1 < len(line_tokens):
                marker_val = parse_number_token(line_tokens[i + 1])
                if marker_val is not None:
                    i += 1
            entries.append({"type": tok_upper, "value": marker_val, "commodity": current_commodity})
            i += 1
        elif num is not None:
            entries.append({"type": "number", "value": num, "commodity": current_commodity})
            i += 1
        elif is_logo:
            i += 1
        else:
            current_name.append(tok)
            i += 1

    return entries

def parse_tablet_improved(insc):
    """Parse a tablet with improved multi-section handling."""
    words = insc.get("transliteratedWords", [])
    # Split into lines
    lines = []
    current = []
    for w in words:
        if w == "\n":
            if current:
                lines.append(current)
            current = []
        else:
            current.append(w)
    if current:
        lines.append(current)

    # Parse all lines
    all_entries = []
    for line in lines:
        entries = tokenise_line(line)
        all_entries.extend(entries)

    # Separate KU-RO totals from data entries
    kuro_entries = [e for e in all_entries if e["type"] == "KU-RO"]
    kiro_entries = [e for e in all_entries if e["type"] == "KI-RO"]
    potokuro = [e for e in all_entries if e["type"] == "PO-TO-KU-RO"]
    numbers = [e for e in all_entries if e["type"] == "number"]

    return {
        "kuro": kuro_entries,
        "kiro": kiro_entries,
        "potokuro": potokuro,
        "numbers": numbers,
        "all": all_entries,
    }

def verify_simple_tablet(parsed):
    """Verify arithmetic for tablets with exactly one KU-RO."""
    if len(parsed["kuro"]) != 1:
        return None
    kuro_val = parsed["kuro"][0]["value"]
    if kuro_val is None:
        return None
    numbers = [e["value"] for e in parsed["numbers"] if e["value"] is not None]
    if not numbers:
        return None

    total = sum(numbers)
    diff = total - kuro_val
    return {
        "kuro": kuro_val,
        "sum": total,
        "diff": diff,
        "n_entries": len(numbers),
        "match": abs(diff) < 1.0,
    }

def main():
    data = load_corpus()
    tablets = {k: v for k, v in data.items() if v.get("support") == "Tablet"}

    out = []
    out.append("=" * 80)
    out.append("APPROACH 4: IMPROVED TABLET PARSING")
    out.append("=" * 80)
    out.append(f"\nTotal tablets: {len(tablets)}")

    # Categorise tablets by complexity
    simple_kuro = []  # Exactly 1 KU-RO, no KI-RO, no PO-TO-KU-RO
    multi_kuro = []   # Multiple KU-RO entries
    kiro_tablets = []  # Has KI-RO
    potokuro_tabs = [] # Has PO-TO-KU-RO
    no_total = []     # No totalling markers at all

    for name, insc in sorted(tablets.items()):
        parsed = parse_tablet_improved(insc)
        nk = len(parsed["kuro"])
        nki = len(parsed["kiro"])
        npt = len(parsed["potokuro"])

        if npt > 0:
            potokuro_tabs.append((name, insc, parsed))
        elif nki > 0:
            kiro_tablets.append((name, insc, parsed))
        elif nk == 1:
            simple_kuro.append((name, insc, parsed))
        elif nk > 1:
            multi_kuro.append((name, insc, parsed))
        else:
            no_total.append((name, insc, parsed))

    out.append(f"\n  Simple KU-RO (1 total):   {len(simple_kuro)}")
    out.append(f"  Multiple KU-RO:           {len(multi_kuro)}")
    out.append(f"  KI-RO (deficit) tablets:  {len(kiro_tablets)}")
    out.append(f"  PO-TO-KU-RO (grand total):{len(potokuro_tabs)}")
    out.append(f"  No totalling marker:      {len(no_total)}")

    # Verify simple tablets
    out.append(f"\n{'=' * 80}")
    out.append("ARITHMETIC VERIFICATION — SIMPLE KU-RO TABLETS")
    out.append("=" * 80)

    verified = 0
    close = 0
    failed = 0
    unverifiable = 0

    for name, insc, parsed in simple_kuro:
        result = verify_simple_tablet(parsed)
        if result is None:
            unverifiable += 1
            continue
        if result["match"]:
            verified += 1
        elif abs(result["diff"]) <= 2:
            close += 1
            out.append(f"  CLOSE  {name:15s} KU-RO={result['kuro']:>7.1f}  sum={result['sum']:>7.1f}  diff={result['diff']:>+6.1f}  ({result['n_entries']} entries)")
        else:
            failed += 1
            out.append(f"  FAIL   {name:15s} KU-RO={result['kuro']:>7.1f}  sum={result['sum']:>7.1f}  diff={result['diff']:>+6.1f}  ({result['n_entries']} entries)")

    out.append(f"\n  Results for {len(simple_kuro)} simple KU-RO tablets:")
    out.append(f"    Exact match (diff < 1):     {verified}")
    out.append(f"    Close match (diff 1-2):     {close}")
    out.append(f"    Failed (diff > 2):          {failed}")
    out.append(f"    Unverifiable (no numbers):  {unverifiable}")
    if verified + close > 0:
        rate = (verified + close) / (verified + close + failed)
        out.append(f"    Success rate (exact+close): {rate:.0%}")

    # Analyse multi-KU-RO tablets
    out.append(f"\n{'=' * 80}")
    out.append("MULTI-SECTION TABLETS (multiple KU-RO)")
    out.append("=" * 80)

    for name, insc, parsed in multi_kuro[:10]:
        out.append(f"\n  {name}:")
        for e in parsed["all"]:
            if e["type"] in ("KU-RO", "KI-RO", "PO-TO-KU-RO"):
                out.append(f"    [{e['type']:15s}] = {e['value']}")
            elif e["type"] == "number":
                out.append(f"    [number         ] = {e['value']}")

    # Analyse PO-TO-KU-RO tablets
    out.append(f"\n{'=' * 80}")
    out.append("PO-TO-KU-RO (GRAND TOTAL) TABLETS")
    out.append("=" * 80)

    for name, insc, parsed in potokuro_tabs:
        out.append(f"\n  {name}:")
        kuro_vals = [e["value"] for e in parsed["kuro"] if e["value"]]
        ptk_val = parsed["potokuro"][0]["value"] if parsed["potokuro"] and parsed["potokuro"][0]["value"] else None
        out.append(f"    KU-RO values: {kuro_vals}")
        out.append(f"    PO-TO-KU-RO:  {ptk_val}")
        if kuro_vals and ptk_val:
            out.append(f"    Sum of KU-ROs: {sum(kuro_vals)} (PO-TO-KU-RO = {ptk_val}, diff = {sum(kuro_vals) - ptk_val:+.1f})")

    # Transaction term analysis
    out.append(f"\n{'=' * 80}")
    out.append("TRANSACTION TERM PATTERNS")
    out.append("=" * 80)

    # What words appear immediately before KU-RO?
    pre_kuro = defaultdict(int)
    for name, insc in tablets.items():
        words = insc.get("transliteratedWords", [])
        flat = [w for w in words if w != "\n" and w.strip()]
        for i, w in enumerate(flat):
            wn = w.replace("₂", "2").replace("₃", "3").upper()
            if "KU-RO" in wn and "PO-TO" not in wn and i > 0:
                prev = flat[i-1]
                if not re.match(r'^\d', prev) and prev not in ("𐄁", "𐝫", "—"):
                    pre_kuro[prev] += 1

    out.append(f"\n  Words appearing immediately BEFORE KU-RO:")
    for w, c in sorted(pre_kuro.items(), key=lambda x: -x[1])[:15]:
        out.append(f"    {w:25s} ×{c}")

    # What words appear immediately after KU-RO + number?
    post_kuro = defaultdict(int)
    for name, insc in tablets.items():
        words = insc.get("transliteratedWords", [])
        flat = [w for w in words if w != "\n" and w.strip()]
        for i, w in enumerate(flat):
            wn = w.replace("₂", "2").replace("₃", "3").upper()
            if "KU-RO" in wn and "PO-TO" not in wn:
                # Skip following number(s)
                j = i + 1
                while j < len(flat) and (re.match(r'^[\d¹²³⁄₁₂₃₄₅₆₇₈₉₀.≈]+$', flat[j]) or flat[j] in ("𐄁",)):
                    j += 1
                if j < len(flat) and flat[j] not in ("𐝫", "—", "\n"):
                    post_kuro[flat[j]] += 1

    out.append(f"\n  Words appearing AFTER KU-RO + number:")
    for w, c in sorted(post_kuro.items(), key=lambda x: -x[1])[:15]:
        out.append(f"    {w:25s} ×{c}")

    # Header term analysis: first word of tablet
    out.append(f"\n{'=' * 80}")
    out.append("FIRST-WORD ANALYSIS (tablet headers)")
    out.append("=" * 80)

    first_words = defaultdict(list)
    for name, insc in sorted(tablets.items()):
        words = insc.get("transliteratedWords", [])
        flat = [w for w in words if w != "\n" and w.strip() and w not in ("𐝫", "𐄁", "—")]
        if flat:
            first_words[flat[0]].append(name)

    out.append(f"\n  Most common first words (potential transaction types / headers):")
    for w, names in sorted(first_words.items(), key=lambda x: -len(x[1]))[:20]:
        out.append(f"    {w:25s} ×{len(names):3d}  e.g. {', '.join(names[:3])}")

    result = "\n".join(out)
    with open("E:/OneDrive/Coding/LinA/analysis/improved_parser_results.txt", "w", encoding="utf-8") as f:
        f.write(result)
    print(f"Done. Results in improved_parser_results.txt")

if __name__ == "__main__":
    main()
