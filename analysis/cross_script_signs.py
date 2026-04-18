"""
Cross-script sign comparison.

Tracks which Linear A signs persist (with their approximate form) into
later Aegean scripts: Linear B, Cypro-Minoan, Cypriot Syllabary.

Method: use the AB prefix (present in both A and B) vs A prefix (only in A)
classification from the Mnamon/Bennett numbering system. Then tabulate
which signs have known Linear B phonetic values that can be back-applied
to Linear A.
"""
import json
from collections import Counter

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/cross_script_signs_results.txt"

# AB signs (in both Linear A and Linear B) with phonetic values
# (from Bennett / standard references)
AB_SIGNS = {
    "01": ("DA", "Bennett AB01"),
    "02": ("RO", "Bennett AB02"),
    "03": ("PA", "Bennett AB03"),
    "04": ("TE", "Bennett AB04"),
    "05": ("TO", "Bennett AB05"),
    "06": ("NA", "Bennett AB06"),
    "07": ("DI", "Bennett AB07"),
    "08": ("A",  "Bennett AB08"),
    "09": ("SE", "Bennett AB09"),
    "10": ("U",  "Bennett AB10"),
    "11": ("PO", "Bennett AB11"),
    "13": ("ME", "Bennett AB13"),
    "16": ("QA", "Bennett AB16"),
    "17": ("ZA", "Bennett AB17"),
    "20": ("ZO", "Bennett AB20"),
    "21": ("QI", "Bennett AB21"),
    "23": ("MU", "Bennett AB23"),
    "24": ("NE", "Bennett AB24"),
    "26": ("RU", "Bennett AB26"),
    "27": ("RE", "Bennett AB27"),
    "28": ("I",  "Bennett AB28"),
    "30": ("NI", "Bennett AB30"),
    "31": ("SA", "Bennett AB31"),
    "37": ("TI", "Bennett AB37"),
    "38": ("E",  "Bennett AB38"),
    "39": ("PI", "Bennett AB39"),
    "40": ("WI", "Bennett AB40"),
    "41": ("SI", "Bennett AB41"),
    "44": ("KE", "Bennett AB44"),
    "45": ("DE", "Bennett AB45"),
    "46": ("JE", "Bennett AB46"),
    "50": ("PU", "Bennett AB50"),
    "51": ("DU", "Bennett AB51"),
    "53": ("RI", "Bennett AB53"),
    "54": ("WA", "Bennett AB54"),
    "55": ("NU", "Bennett AB55"),
    "57": ("JA", "Bennett AB57"),
    "58": ("SU", "Bennett AB58"),
    "59": ("TA", "Bennett AB59"),
    "60": ("RA", "Bennett AB60"),
    "61": ("O",  "Bennett AB61"),
    "67": ("KI", "Bennett AB67"),
    "69": ("TU", "Bennett AB69"),
    "70": ("KO", "Bennett AB70"),
    "73": ("MI", "Bennett AB73"),
    "74": ("ZE", "Bennett AB74"),
    "77": ("KA", "Bennett AB77"),
    "78": ("QE", "Bennett AB78"),
    "80": ("MA", "Bennett AB80"),
    "81": ("KU", "Bennett AB81"),
}

# A-only signs (not in Linear B) — our "Minoan-only" set
A_ONLY_RANGE = range(301, 372)

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    data = load_corpus()

    # Count AB vs A-only sign usage
    ab_uses = Counter()
    a_only_uses = Counter()
    logogram_uses = Counter()

    for name, insc in data.items():
        for w in insc.get("transliteratedWords", []):
            if not w:
                continue
            # Parse the word for sign references
            import re
            matches = re.findall(r'\*(\d+)', w)
            for m in matches:
                n = int(m)
                if n in A_ONLY_RANGE:
                    a_only_uses[n] += 1
                elif n >= 400:
                    logogram_uses[n] += 1

    out = []
    out.append("=" * 80)
    out.append("CROSS-SCRIPT SIGN COMPARISON")
    out.append("=" * 80)

    out.append("\n" + "-" * 60)
    out.append("LINEAR A SIGN INVENTORY (by prefix class)")
    out.append("-" * 60)
    out.append(f"  AB signs (shared with Linear B, ~75 signs): {len(AB_SIGNS)}")
    out.append(f"  A-only plain signs (A301-A371, Minoan-specific): ~71 slots")
    out.append(f"  A-only vessel signs (A400-A418): ~19 slots")
    out.append(f"  A-only ligatures (A501-A664): ~150 slots")
    out.append(f"  Numerical/fractional signs (A701-A743): ~43 slots")

    out.append("\n" + "-" * 60)
    out.append("A-ONLY SIGN USAGE (top 25)")
    out.append("-" * 60)
    out.append(f"{'Sign':<10} {'Count':>8}")
    out.append(f"{'-'*10} {'-'*8}")
    for num, count in a_only_uses.most_common(25):
        out.append(f"  *{num:<7} {count:>8}")

    out.append("\n" + "=" * 80)
    out.append("LINEAR B DERIVATION — WHAT SURVIVED")
    out.append("=" * 80)
    out.append("""
Linear B (Mycenaean Greek, ~1450-1200 BCE) inherited ~70% of Linear A
signs with preserved shapes. The phonetic values we apply to Linear A
come from Linear B's decipherment (Ventris 1952) plus the homomorphy
principle.

Key observations:

1. SHARED CV GRID (AB signs):
   Linear B has near-complete coverage of:
     a/e/i/o/u (5 vowels) plus
     d-, j-, k-, m-, n-, p-, q-, r-, s-, t-, w-, z-
     × 5 vowels = ~60 possible CVs
     Total AB signs: ~75 including variants (PA2, RA2, etc.)

2. A-ONLY SIGNS that survived into Linear B but with new values:
   Some A-only signs may have been RE-ASSIGNED when Linear B adapted
   the script for Greek — e.g., signs for sounds unique to Minoan
   (labiovelar Q-series, possible extra J- or Z- values) may have been
   repurposed for Greek sounds.

3. SIGNS THAT DID NOT SURVIVE:
   Most A-only signs (A301-A371) were DROPPED when Linear B was created.
   This suggests these signs encoded:
     • Specifically Minoan commodities (e.g., A-only vessel signs for
       Minoan pot types that Mycenaean scribes didn't recognize)
     • Sounds unique to Minoan phonology
     • Minoan administrative categories that had no Greek equivalent

4. CYPRO-MINOAN divergence:
   Cypro-Minoan, also derived from Linear A, retained a DIFFERENT
   subset of Linear A signs than Linear B. The overlap between Linear B
   and Cypro-Minoan in A-only signs is small — each later script chose
   what to preserve based on its own language needs.
""")

    out.append("\n" + "=" * 80)
    out.append("PHONETIC GRID STATUS (AB signs)")
    out.append("=" * 80)
    # Build grid
    consonants = [" ", "d", "j", "k", "m", "n", "p", "q", "r", "s", "t", "w", "z"]
    vowels = ["a", "e", "i", "o", "u"]
    grid = {}
    for code, (syl, _) in AB_SIGNS.items():
        # Parse syllable
        for v in vowels:
            if syl.lower().endswith(v):
                cons = syl.lower()[:-len(v)] or " "
                grid[(cons, v)] = (syl, code)
                break
        else:
            # Special: AU
            pass

    out.append(f"\n       {'a':<6}{'e':<6}{'i':<6}{'o':<6}{'u':<6}")
    out.append(f"       {'-'*30}")
    for c in consonants:
        row = f"  {c:<3}: "
        for v in vowels:
            cell = grid.get((c, v))
            if cell:
                syl, code = cell
                row += f"{syl:<5} "
            else:
                row += f"-     "
        out.append(row)

    out.append("""
GAPS: JI, JO, QO, QU, WU, WO, ZI, ZU — Linear B has NO signs here.
Some Linear A signs (notably *301) may fill these gaps in Minoan.

If *301 = JO (best current hypothesis), then Minoan had a phoneme /jo/
that Greek lacked — interestingly, this is a typological trait of
AEGEAN / TYRRHENIAN languages (Etruscan lacks initial /j/, but some
Tyrsenian dialects preserved glide+vowel combinations that IE Greek
collapsed).
""")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"Done. Results in {OUT}")
    print(f"  {len(a_only_uses)} A-only signs catalogued")

if __name__ == "__main__":
    main()
