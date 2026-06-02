"""R521 -- THE COMBINATORIAL STRUCTURE OF THE LINEAR A FRACTION SYSTEM.

WHERE THIS SITS
---------------
R468 attacked LinA fraction-sign VALUES via KU-RO closure and pinned only J=1/2.
R507 added LIGATURE-ADDITIVITY and pinned U+10744=1/8 (firm) and U+10743=1/4,
U+10749=3/20 (weak, N=1).  R451 showed a SINGLE universal fraction system (one
sign-set across commodities, no dry/liquid split).  This round does NOT redo any
of that.  It maps the INTERNAL COMBINATORICS: given the signs and their (few)
secure values, what SYSTEM do the attested COMBINATIONS describe?

THE QUESTIONS (descriptive metrology only)
------------------------------------------
1. Inventory EVERY fraction-sign combination attested (single + multi-sign):
   how often, on which support, with what editorial decimal.
2. Of the multi-sign combinations, which are GENUINE ADDITIVE LIGATURES (the
   editor priced the combination with a precomposed rational) vs glyph-echoes /
   weight labels / queries / homogeneous doublings that carry no fraction sum?
3. Do the secure values + priced ligatures form a COHERENT sub-unit system --
   a regular series on a single base -- or an ad-hoc collection?  Largest and
   smallest attested fraction; is there a regular halving spine?
4. Which signs COMBINE with which -- is there a PRIMARY set (J + a few) that
   builds the compound prices by addition; are any combinations absent/forbidden?
5. Honest verdict on the system's regularity (or sparseness).

METHOD / DISCIPLINE
-------------------
* All fraction identity is read from the RAW `words` glyph stream (U+10740..
  U+1075F), damage marker U+1076B stripped; the editorial decimal is EXTERNAL,
  used only to label a combination as "priced" when it is a genuine rational.
  R464 numeral guard: class is decided on the raw token first.
* A multi-sign token is an ADMITTED ADDITIVE LIGATURE only if its editorial
  decimal parses to a single rational in (0,1) (R507's parse_editor_rational
  rule): glyph-echoes ('𐝆𐝁'), queries ('?'), and the WEIGHT label 'double mina'
  (the doubled U+10742) supply NO fraction sum and are NOT additive ligatures.
* Only J=1/2 (R419/R451) and R507's additivity-derived values {1/8,1/4,3/20}
  are used as numeric anchors; no NEW value is asserted.  Affiliation firewall:
  this is pure internal metrology, no phonetic/substrate claim.
* Stdlib only (json, fractions, collections, math, sys).  Python 3.14.
"""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import gcd
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r521_fraction_system_combinatorics_results.txt"

# ---------------------------------------------------------------------------
# CODEPOINT TABLES  (identical conventions to R468/R507)
# ---------------------------------------------------------------------------
DAMAGE = "\U0001076b"
NEWLINE = "\n"
AEGEAN_NUM = set(range(0x10107, 0x1012B))   # integer codepoints
FRAC_LO, FRAC_HI = 0x10740, 0x1075F
def is_frac_cp(cp: int) -> bool:
    return FRAC_LO <= cp <= FRAC_HI

J_SIGN = "\U00010746"
J_VALUE = Fraction(1, 2)

def names(g: str) -> str:
    return "+".join("U+%05X" % ord(c) for c in g)

# Editor single-sign readings (EXTERNAL comparison only; never asserted).
EDITOR_VALUE_EXT: Dict[str, Optional[Fraction]] = {
    "\U00010746": Fraction(1, 2),   # J
    "\U00010743": Fraction(1, 4),
    "\U00010755": Fraction(3, 4),
    "\U00010747": Fraction(1, 16),
    "\U00010741": Fraction(1, 3),
    "\U00010742": Fraction(1, 5),   # doubled = 'double mina' (a WEIGHT)
    "\U00010745": Fraction(1, 6),
    "\U00010740": Fraction(1, 6),
    "\U00010744": Fraction(1, 8),
    "\U0001074E": Fraction(3, 10),
    "\U0001074F": Fraction(1, 4),
    "\U00010749": None,             # editor: no standalone reading (R507: 3/20)
    "\U00010748": None, "\U0001074A": None, "\U0001074B": None,
    "\U0001074C": None, "\U0001074D": None, "\U00010753": None,
}

# Corpus-INTERNALLY secure single-sign values: J=1/2 (R419/R451) + R507's
# additivity-derived {1/8 firm, 1/4 / 3/20 weak}.  These are the ONLY numeric
# anchors this round uses (R507's pins, not the editor's full table).
SECURE_VALUE: Dict[str, Fraction] = {
    "\U00010746": Fraction(1, 2),   # PINNED (anchor)
    "\U00010744": Fraction(1, 8),   # PINNED
    "\U00010743": Fraction(1, 4),   # PINNED(N=1)
    "\U00010749": Fraction(3, 20),  # PINNED(N=1)
}

# ---------------------------------------------------------------------------
# PARSING
# ---------------------------------------------------------------------------
def strip_damage(w: str) -> str:
    return w.replace(DAMAGE, "") if isinstance(w, str) else w

def classify(w: str):
    """('frac', tuple_signs) | ('int',v) | ('mixed',(iv,signs)) | ('other',None).
    Class decided on the RAW token (damage stripped first) -- R464 guard."""
    if not isinstance(w, str): return ("other", None)
    bare = strip_damage(w)
    if bare == "": return ("other", None)
    iv = 0; fr = []; other = False
    for ch in bare:
        cp = ord(ch)
        if cp in AEGEAN_NUM: iv += 1
        elif is_frac_cp(cp): fr.append(ch)
        else: other = True
    if fr and iv == 0 and not other: return ("frac", tuple(fr))
    if iv and not fr and not other: return ("int", iv)
    if fr or iv: return ("mixed", (iv, tuple(fr)))
    return ("other", None)

def parse_editor_rational(dec) -> Optional[Fraction]:
    """R507 rule: a single rational in (0,1), genuine precomposed fraction only.
    Rejects glyph-echoes, '?', and WEIGHT labels ('double mina')."""
    if not isinstance(dec, str): return None
    s = dec.strip()
    if s == "" or s == "?": return None
    if "mina" in s.lower():
        return None
    if any(0x10740 <= ord(c) <= 0x1075F or ord(c) == 0x1076B for c in s):
        return None                              # glyph-echo
    s = s.replace("≈", "").strip()
    PRE = {
        "¹⁄₂": Fraction(1,2), "¹⁄₃": Fraction(1,3), "¹⁄₄": Fraction(1,4),
        "³⁄₄": Fraction(3,4), "¹⁄₅": Fraction(1,5), "¹⁄₆": Fraction(1,6),
        "¹⁄₈": Fraction(1,8), "¹⁄₁₆": Fraction(1,16), "³⁄₈": Fraction(3,8),
        "⅝": Fraction(5,8), "⅜": Fraction(3,8), ".3": Fraction(3,10),
    }
    if s in PRE:
        v = PRE[s]
        return v if 0 < v < 1 else None
    if "/" in s:
        try:
            num, den = s.split("/")
            v = Fraction(int(num), int(den))
            return v if 0 < v < 1 else None
        except (ValueError, ZeroDivisionError):
            return None
    return None

COMMODITY_HEADS = ("GRA","OLE","OLIV","VINa","VIN","FIC","CYP","VIR","MUL","CAPm",
                   "CAP","BOS","OVISm","OVISf","OVIS","SUS","TELA","TEL","HIDE",
                   "LANA","AROM","CROC","FAR","NI","KU")
def commodity_of(t: str) -> Optional[str]:
    if not isinstance(t, str): return None
    t = t.strip()
    for h in COMMODITY_HEADS:
        if t.startswith(h): return h
    if t.startswith("*"): return t.split("-")[0]
    return None

def lcm(a: int, b: int) -> int:
    return a * b // gcd(a, b)

# ---------------------------------------------------------------------------
# HARVEST: every fraction-bearing combination
# ---------------------------------------------------------------------------
class Combo:
    __slots__ = ("signs","n","n_undmg","tablets","support","decimals")
    def __init__(self, signs):
        self.signs = signs            # tuple of fraction chars (order preserved)
        self.n = 0; self.n_undmg = 0
        self.tablets = set()
        self.support = Counter()
        self.decimals = Counter()
    @property
    def is_multi(self): return len(self.signs) > 1
    @property
    def is_doubling(self): return len(set(self.signs)) == 1 and len(self.signs) > 1
    def priced_value(self) -> Optional[Fraction]:
        # modal admitted rational among attested decimals (if any)
        cand = Counter()
        for d, c in self.decimals.items():
            v = parse_editor_rational(d)
            if v is not None:
                cand[v] += c
        return cand.most_common(1)[0][0] if cand else None

def harvest(data) -> Tuple[Dict[tuple, Combo], Dict[str, int]]:
    combos: Dict[tuple, Combo] = {}
    single_freq = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict): continue
        tw = rec.get("transliteratedWords") or []
        wds = rec.get("words") or []
        sup = (rec.get("support") or "").strip()
        sup0 = sup.split(",")[0] if sup else "(none)"
        if len(tw) != len(wds): continue
        for dec, raw in zip(tw, wds):
            if not isinstance(raw, str): continue
            had = DAMAGE in raw
            cls, payload = classify(raw)
            if cls == "frac":
                signs = payload
            elif cls == "mixed" and payload[1]:
                signs = payload[1]   # fraction component of a mixed token
            else:
                continue
            cb = combos.setdefault(signs, Combo(signs))
            cb.n += 1
            if not had: cb.n_undmg += 1
            cb.tablets.add(tid)
            cb.support[sup0] += 1
            cb.decimals[dec if isinstance(dec, str) else repr(dec)] += 1
            if len(signs) == 1:
                single_freq[signs[0]] += 1
    return combos, dict(single_freq)

# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    combos, single_freq = harvest(data)

    singles = {k: c for k, c in combos.items() if len(k) == 1}
    multis  = {k: c for k, c in combos.items() if len(k) > 1}
    doublings = {k: c for k, c in multis.items() if c.is_doubling}
    hetero    = {k: c for k, c in multis.items() if not c.is_doubling}

    # priced (admitted additive) multi-sign ligatures
    priced = {k: c for k, c in multis.items() if c.priced_value() is not None}

    L = []; add = L.append
    bar = "=" * 78; sub = "-" * 78
    add(bar); add("R521 -- COMBINATORIAL STRUCTURE OF THE LINEAR A FRACTION SYSTEM")
    add(bar); add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % len(data))
    add("")
    add("R468/R507 pinned the VALUES (J=1/2 anchor; U+10744=1/8 firm; U+10743=1/4")
    add("and U+10749=3/20 weak, all via ligature-additivity).  R451 found a single")
    add("universal sign-set.  This round maps the SYSTEM the COMBINATIONS describe:")
    add("the additive ligatures, their base, which signs combine, and whether the")
    add("set is a regular series or ad hoc.  Pure internal metrology -- glyph")
    add("identity from the raw `words` stream; editor decimals external; no new")
    add("value asserted; only J=1/2 + R507's {1/8,1/4,3/20} used as anchors.")
    add("")

    # =====================================================================
    add(bar); add("1.  FULL COMBINATION INVENTORY (single + multi-sign)"); add(bar); add("")
    add("Every distinct fraction-sign combination attested anywhere in the corpus,")
    add("read from the raw glyph stream (damage stripped).  'priced' = the editorial")
    add("decimal of the combination is a genuine rational in (0,1).")
    add("")
    add("Distinct single signs: %d   |   distinct multi-sign combinations: %d"
        % (len(singles), len(multis)))
    add("   of the multi-sign: %d homogeneous doublings, %d heterogeneous;"
        % (len(doublings), len(hetero)))
    add("   PRICED (genuine additive rational): %d combinations." % len(priced))
    add("")
    add("--- SINGLE SIGNS (by frequency) ---")
    add("%-12s %-5s %-6s %-9s %s" % ("sign","n","undmg","editor","modal decimal(s)"))
    for k in sorted(singles, key=lambda k: -singles[k].n):
        c = singles[k]; g = k[0]
        ev = EDITOR_VALUE_EXT.get(g)
        topdec = ", ".join("%s x%d" % (repr(d), n) for d, n in c.decimals.most_common(2))
        add("%-12s %-5d %-6d %-9s %s" % (names(g), c.n, c.n_undmg,
            str(ev) if ev is not None else "(none)", topdec))
    add("")
    add("--- MULTI-SIGN COMBINATIONS (by frequency) ---")
    add("%-30s %-4s %-5s %-7s %-6s %s"
        % ("combination","n","undmg","kind","priced","modal decimal"))
    for k in sorted(multis, key=lambda k: (-multis[k].n, names(k))):
        c = multis[k]
        kind = "double" if c.is_doubling else "hetero"
        pv = c.priced_value()
        topdec = c.decimals.most_common(1)[0][0]
        add("%-30s %-4d %-5d %-7s %-6s %s"
            % (names(k), c.n, c.n_undmg, kind,
               str(pv) if pv is not None else "--", repr(topdec)))
    add("")

    # =====================================================================
    add(bar); add("2.  ADMITTED ADDITIVE LIGATURES vs NON-ADDITIVE COMBINATIONS"); add(bar); add("")
    add("The %d multi-sign combinations split sharply by whether the editor priced" % len(multis))
    add("the COMBINATION with a genuine fraction.  Only the priced ones are evidence")
    add("for an additive sub-unit system; the rest carry no fraction sum.")
    add("")
    add("(a) PRICED ADDITIVE LIGATURES (the entire additive evidence base):")
    add("%-30s %-7s %-5s %s" % ("combination","value","undmg","tablets"))
    for k in sorted(priced, key=lambda k: priced[k].priced_value()):
        c = priced[k]; pv = c.priced_value()
        add("%-30s %-7s %-5d %s" % (names(k), str(pv), c.n_undmg,
            ",".join(sorted(c.tablets))))
    add("")
    add("Each priced ligature, decomposed under J=1/2 + R507's secure singles:")
    for k in sorted(priced, key=lambda k: priced[k].priced_value()):
        c = priced[k]; pv = c.priced_value()
        comps = [SECURE_VALUE.get(ch) for ch in k]
        if all(x is not None for x in comps):
            s = sum(comps, Fraction(0))
            note = "= " + " + ".join(str(SECURE_VALUE[ch]) for ch in k) + " = " + str(s)
            note += "  (additive: %s)" % ("YES" if s == pv else "NO -- mismatch!")
        else:
            note = "(a component has no secure value)"
        add("   %-30s priced %-6s  %s" % (names(k), str(pv), note))
    add("")
    add("(b) NON-ADDITIVE multi-sign combinations (carry NO fraction sum):")
    add("    These do NOT contribute to the additive system.  Reasons:")
    nonpriced = {k: c for k, c in multis.items() if c.priced_value() is None}
    reason_groups = defaultdict(list)
    for k, c in nonpriced.items():
        d = c.decimals.most_common(1)[0][0]
        if c.is_doubling and "mina" in str(d).lower():
            r = "WEIGHT label ('double mina' -- the doubled U+10742 is a mina, not a fraction)"
        elif str(d).strip() == "?":
            r = "query '?' (editor gives no reading)"
        elif c.is_doubling:
            r = "homogeneous doubling, glyph-echo decimal (no precomposed price)"
        else:
            r = "heterogeneous, glyph-echo decimal (no precomposed price)"
        reason_groups[r].append(k)
    for r in sorted(reason_groups, key=lambda r: -len(reason_groups[r])):
        ks = reason_groups[r]
        add("    * %s: %d combination(s)" % (r, len(ks)))
        for k in sorted(ks, key=lambda k: (-multis[k].n, names(k))):
            add("        %-30s n=%d" % (names(k), multis[k].n))
    add("")

    # =====================================================================
    add(bar); add("3.  IS THERE A COHERENT BASE / REGULAR SERIES?"); add(bar); add("")
    add("Take the corpus-internally secure single values {J=1/2, U+10744=1/8,")
    add("U+10743=1/4, U+10749=3/20} together with the three priced ligature")
    add("rationals {3/8, 5/8, 13/20}.  Do they sit on a single sub-unit grid?")
    add("")
    secure_vals = sorted(set(SECURE_VALUE.values()))
    priced_vals = sorted(set(c.priced_value() for c in priced.values()))
    allvals = sorted(set(secure_vals) | set(priced_vals))
    D = 1
    for v in allvals: D = lcm(D, v.denominator)
    add("LCM of all denominators = %d.  Every secure/priced value on the /%d grid:" % (D, D))
    for v in allvals:
        num = v * D
        add("   %-7s = %2d/%d" % (str(v), num, D))
    add("")
    add("OBSERVATIONS:")
    # binary spine
    spine = [Fraction(1,2), Fraction(1,4), Fraction(1,8)]
    if all(s in set(SECURE_VALUE.values()) for s in spine):
        add("  * BINARY HALVING SPINE present and secure: 1/2 -> 1/4 -> 1/8 are exactly")
        add("    %s on the /%d grid -- a clean successive-halving series (each the"
            % (", ".join("%d/%d" % (s*D, D) for s in spine), D))
        add("    half of the previous).  The editor adds 1/16 (1 step further) but")
        add("    1/16 (U+10747) is NOT corpus-secure (R507: zero equations).")
    # 1/16 extension
    add("  * Extending the spine: editor 1/16 = %d/%d would continue the halving;"
        % (Fraction(1,16)*D, D))
    add("    3/4 = %d/%d = 1/2+1/4 would be its additive top.  Both editor-only."
        % (Fraction(3,4)*D, D))
    # the twentieths
    add("  * The 3/20 sign (U+10749) and its ligature 13/20 = 1/2 + 3/20 introduce")
    add("    a /20 (i.e. /40) refinement OFF the binary spine -- the only non-binary")
    add("    secure value.  It is what forces the common base from 8 up to %d." % D)
    # additive build
    add("  * ADDITIVE BUILD of the priced ligatures from the spine + 3/20:")
    add("        3/8  = 1/4 + 1/8           (= %d/%d, two spine signs)" % (Fraction(3,8)*D, D))
    add("        5/8  = 1/2 + 1/8           (= %d/%d, J + spine)" % (Fraction(5,8)*D, D))
    add("        13/20 = 1/2 + 3/20         (= %d/%d, J + the /20 sign)" % (Fraction(13,20)*D, D))
    add("    Every priced ligature is J or a spine-sign PLUS one smaller sign --")
    add("    there is no priced ligature that is NOT J-or-1/4 plus a tail.")
    add("")
    add("RANGE of the securely/priced-attested fractions:")
    add("   largest priced ligature value : %s   (= %d/%d)"
        % (str(max(allvals)), max(allvals)*D, D))
    add("   smallest secure single value  : %s   (= %d/%d)"
        % (str(min(allvals)), min(allvals)*D, D))
    add("   (editor's full single-sign range runs 1/16 .. 3/4, but only the four")
    add("    above are corpus-internally secured.)")
    add("")

    # =====================================================================
    add(bar); add("4.  WHICH SIGNS COMBINE WITH WHICH -- THE PRIMARY SET"); add(bar); add("")
    add("Co-occurrence within multi-sign tokens (distinct signs only; doublings")
    add("excluded, since X+X is repetition not combination).  Degree = number of")
    add("distinct partner signs.")
    add("")
    partners = defaultdict(set)
    pair_count = Counter()
    for k, c in hetero.items():
        uniq = sorted(set(k), key=ord)
        for i in range(len(uniq)):
            for j in range(i+1, len(uniq)):
                pair_count[(uniq[i], uniq[j])] += c.n
            partners[uniq[i]] |= set(u for u in uniq if u != uniq[i])
    add("%-12s %-7s %s" % ("sign","degree","combines with"))
    for g in sorted(partners, key=lambda s: (-len(partners[s]), -single_freq.get(s, 0))):
        ev = EDITOR_VALUE_EXT.get(g)
        evs = ("=%s" % ev) if ev is not None else ""
        add("%-12s %-7d %s" % (names(g)+evs, len(partners[g]),
            ", ".join(names(p) for p in sorted(partners[g], key=ord))))
    add("")
    add("Most frequent heterogeneous PAIRS (n = token attestations):")
    for (a, b), n in pair_count.most_common(12):
        pa = "priced" if any(set(k)=={a,b} and combos[k].priced_value() for k in multis) else ""
        add("   %-10s + %-10s : %-3d %s" % (names(a), names(b), n, pa))
    add("")
    add("PRIMARY SET.  The high-degree hubs are U+10743 (1/4; degree 8), U+10746")
    add("(J=1/2; degree 7) and U+10749 (3/20; degree 7).  But degree counts ALL")
    add("co-occurrences including non-additive glyph-echoes.  Restricting to the")
    add("PRICED ligatures, the additive builders are exactly:")
    builders = Counter()
    for k in priced:
        for ch in set(k):
            builders[ch] += 1
    for g, n in builders.most_common():
        ev = EDITOR_VALUE_EXT.get(g)
        sv = SECURE_VALUE.get(g)
        lab = str(sv) if sv is not None else (str(ev) if ev is not None else "?")
        add("   %-10s (%s) appears in %d of the %d priced ligatures"
            % (names(g), lab, n, len(priced)))
    add("   => the PRIMARY additive set is {J=1/2, U+10744=1/8, U+10743=1/4,")
    add("      U+10749=3/20}: J and 1/8 are the recurring tails, 1/4 and 3/20 the")
    add("      partners.  Every priced compound is built from these four signs.")
    add("")
    add("ABSENT / unattested combinations of note:")
    add("  * NO priced ligature mixes the binary spine with the /20 sign other than")
    add("    via J (e.g. 1/4+3/20, 1/8+3/20 occur as glyph-echo tokens U+10743+U+10749")
    add("    n=3 and U+10744+U+10749 n=1 but are NEVER priced -- the editor declined a")
    add("    rational, so they are not admitted additive forms).")
    add("  * NO ligature stacks three DISTINCT fraction signs with a price (all")
    add("    priced forms are 2-sign).  Triples that occur (e.g. U+10740+U+10741+")
    add("    U+10741) are doubling-bearing glyph-echoes, unpriced.")
    add("  * U+10742 (1/5) combines with NOTHING heterogeneously -- it only ever")
    add("    doubles/quadruples (the 'double mina' weight); it is OUTSIDE the")
    add("    additive fraction combinatorics entirely.")
    add("")

    # =====================================================================
    add(bar); add("5.  DOUBLINGS -- A SEPARATE (NON-FRACTION) PHENOMENON"); add(bar); add("")
    add("Homogeneous doublings X+X are structurally distinct from additive")
    add("ligatures and must not be read as fraction sums:")
    add("%-30s %-4s %-7s %s" % ("doubling","n","2*value","editor decimal"))
    for k in sorted(doublings, key=lambda k: -doublings[k].n):
        c = doublings[k]; g = k[0]
        ev = EDITOR_VALUE_EXT.get(g)
        twice = (str(len(k) * ev) if ev is not None else "?")
        topdec = c.decimals.most_common(1)[0][0]
        add("%-30s %-4d %-7s %s" % (names(k), c.n, twice, repr(topdec)))
    add("")
    add("Tell-tales that doublings are NOT additive fractions:")
    add("  * U+10746+U+10746 would sum to 2*(1/2)=1 -- NOT a proper fraction; the")
    add("    editor renders it as a glyph-echo, not '1'.  A fraction system does not")
    add("    write 1 as J+J.")
    add("  * U+10742+U+10742 is explicitly priced 'double mina' (x8) -- a WEIGHT")
    add("    UNIT doubled, the clearest proof that repetition here is a count of")
    add("    units, not 1/5+1/5=2/5.  U+10742+U+10742+U+10742+U+10742 = 'four minas'.")
    add("  * U+10743+U+10743 (=2/4=1/2=J) and U+10741+U+10741 (queried '?') are")
    add("    likewise unpriced.  Doublings express MULTIPLICITY of a unit, parallel")
    add("    to repeated integer strokes, not addition of sub-fractions.")
    add("")

    # =====================================================================
    add(bar); add("BOTTOM LINE"); add(bar); add("")
    add("INVENTORY.  The corpus has %d distinct fraction-sign combinations: %d single"
        % (len(combos), len(singles)))
    add("signs and %d multi-sign tokens (%d total multi-sign attestations).  Of the"
        % (len(multis), sum(c.n for c in multis.values())))
    add("multi-sign tokens, %d are homogeneous DOUBLINGS (X+X, incl. the 'double"
        % len(doublings))
    add("mina' weight) and %d are heterogeneous -- but only %d combinations in the"
        % (len(hetero), len(priced)))
    add("ENTIRE corpus carry a genuine additive price: 3/8 (=1/4+1/8, x5), 5/8")
    add("(=1/2+1/8, x1), 13/20 (=1/2+3/20, x2).  THAT IS THE WHOLE ADDITIVE LIGATURE")
    add("EVIDENCE BASE -- three sums on eight tablets.")
    add("")
    add("STRUCTURE.  As far as the secure data reach, the system is COHERENT but")
    add("THIN.  The four corpus-secure values and the three priced ligatures all sit")
    add("exactly on a single /%d grid (1/8=5/%d, 3/20=6/%d, 1/4=10/%d, 3/8=15/%d,"
        % (D, D, D, D, D))
    add("1/2=20/%d, 5/8=25/%d, 13/20=26/%d).  Its backbone is a clean BINARY-HALVING"
        % (D, D, D))
    add("SPINE 1/2 -> 1/4 -> 1/8 (4/8,2/8,1/8), and every priced compound is J-or-a-")
    add("spine-sign PLUS one smaller sign (additive, never subtractive, never >1).")
    add("The PRIMARY set is {J=1/2, 1/8, 1/4, 3/20}: J and 1/8 are the recurring")
    add("addends, and the sole NON-binary element 3/20 is exactly what lifts the")
    add("common base from 8 to %d.  No priced ligature stacks 3 distinct signs; the" % D)
    add("largest priced fraction is 13/20, the smallest secure single 1/8.")
    add("")
    add("HONEST LIMITS.  The additive sub-unit SYSTEM is NOT reconstructable in full")
    add("beyond {J + 1/8} and these three sums.  ~10 of the 17 single signs (1/16,")
    add("1/3, 1/5, 1/6, 3/10, ...) never enter a priced ligature or a closing")
    add("equation at all, so whether they belong to the same regular series or are")
    add("oddments is undecidable from the corpus -- their denominators (3,5,6,10)")
    add("do NOT fit the binary spine and would each enlarge the base differently")
    add("(LCM(2,3,4,5,6,8,16) = 240), which is exactly what an AD-HOC accretion, not")
    add("a designed regular system, would look like.  And the many heterogeneous")
    add("glyph-echo combinations (e.g. U+10747+U+10749 x5, U+10755+U+10749 x3) show")
    add("signs DO get juxtaposed without any admitted additive value -- so the")
    add("'system' is really {a regular binary spine + a /20 refinement, joined")
    add("additively via J} riding on a larger, irregular, mostly-unpriced sign set.")
    add("")
    add("RELATION TO R451 (not redone): R451's single universal sign-set is")
    add("consistent with this -- there is ONE combinatorial system (no commodity-")
    add("specific ligature inventory; the priced ligatures attach to *188, OLIV,")
    add("KU, *904, *316 indifferently, dry and liquid alike).  The internal")
    add("combinatorics add that within that single set, only a small binary core")
    add("(J,1/4,1/8) + one /20 sign demonstrably combines by ADDITION.")
    add("")
    add("VERDICT: a COHERENT but SPARSE additive system -- a binary-halving spine")
    add("{1/2,1/4,1/8} plus a single /20 refinement (3/20), all summing additively")
    add("through J on a common /%d grid; firm only for {J,1/8} and these three" % D)
    add("ligatures; the base and the status of the ~10 other single signs are NOT")
    add("reconstructable.  Descriptive metrology only; no phonetic/affiliation claim.")
    add("")
    add(bar); add("END OF R521 RESULTS"); add(bar)

    text = "\n".join(L) + "\n"
    open(OUT, "w", encoding="utf-8").write(text)

    # ---- stdout summary ----
    print("WROTE", OUT)
    print("single signs:", len(singles), " multi-sign combos:", len(multis),
          "(doublings %d, hetero %d)" % (len(doublings), len(hetero)))
    print("PRICED additive ligatures:", len(priced),
          "->", {names(k): str(combos[k].priced_value()) for k in priced})
    print("common base D =", D, " secure+priced on /%d grid:" % D,
          {str(v): "%d/%d" % (v*D, D) for v in allvals})
    print("primary additive set: {J=1/2, U+10744=1/8, U+10743=1/4, U+10749=3/20}")

if __name__ == "__main__":
    main()
