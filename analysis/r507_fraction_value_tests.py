"""R507 -- PER-SIGN FRACTION-VALUE HYPOTHESES FOR LINEAR A (beyond J=1/2).

PROBLEM
-------
R468 attacked the LinA fraction-sign values as a constraint-satisfaction problem
using ONLY the KU-RO closure equations and found that, with J=1/2 the sole
anchor, NO other sign is pinned by closure (the corpus yields just 5 fraction-
bearing KU-RO sections, 2 undamaged, and the non-J signs are either non-closing
(HT9a) or trapped together in one damaged 6-coefficient equation (HT123+124b)).

R507 goes PER-SIGN and adds a SECOND, independent class of constraint that R468
under-used: LIGATURE-ADDITIVITY relations.  A multi-sign fraction token whose
COMBINATION the editor priced with a precomposed rational decimal supplies the
internal equation   Σ val(component sign) = (that rational).   Combined with the
KU-RO equations and the J=1/2 anchor, these can isolate signs that closure alone
cannot.  For every unpinned U+1074x sign we PROPOSE specific rational values and
TEST each against the FULL combined system, declaring a sign PINNED only when one
value closes strictly MORE relations than its nearest competitor by a stated
margin.

THE TWO CONSTRAINT CLASSES (both built from the RAW `words` glyph stream)
-------------------------------------------------------------------------
(K) KU-RO closure equations  (R468 harvest, reproduced):
      Σ_sign (entry_count - kuro_count)*val(sign) = (KU-RO_int - Σ entry_int) = R.
(L) Ligature-additivity equations:
      Σ_sign count(sign in token)*val(sign) = V,
    for every multi-sign fraction token whose aligned editorial decimal V parses
    to a single rational in (0,1).  CRUCIAL DISCIPLINE: V is admitted ONLY when
    the editor decimal is a genuine precomposed RATIONAL fraction.  Tokens whose
    decimal is a glyph-echo ('𐝆𐝁'), a query ('?'), or a WEIGHT label
    ('double mina', for U+10742+U+10742) supply NO value and are DROPPED -- the
    "double mina" doubling is a weight unit, not a fraction sum, and must not be
    allowed to vote.  Damaged ligature tokens are flagged.

After surveying the corpus (probe _probe_r507_frac_align.py) exactly THREE
ligature types carry an admissible precomposed rational, all otherwise
undamaged:
      U+10743 + U+10744 = 3/8     (x5: HT8b HT16 HT50a HT123+124b HTZd157+156)
      U+10746 + U+10744 = 5/8     (x1: HT51b;  the precomposed glyph U+215D)
      U+10746 + U+10749 = 13/20   (x2: HT123+124b KH91)
These are the ONLY corpus-internal additive prices beyond the bare signs.

PROPOSED VALUES PER SIGN  (the hypotheses to test)
--------------------------------------------------
For each sign we form a candidate set = {its editor reading} U {values implied by
the additive relations once J=1/2 is fixed} U {a dense rational grid in (0,1)}.
We do NOT assume the editor value; it is just one candidate that must win the
margin test like any other.

PINNING RULE  (margin test -- the crux)
---------------------------------------
For sign s, with J=1/2 fixed, we score every candidate value v by how many of
the relations CONTAINING s it closes EXACTLY when the OTHER signs in each shared
relation are themselves set to their own best-supported value (a small fixed
point reached by iterating from the J anchor + the additive relations -- see
solve()).  s is:
    PINNED        : a unique best value closes >=2 relations AND beats the
                    runner-up value by margin >= MARGIN_MIN (default 1 relation),
                    with at least one UNDAMAGED relation among those closed.
    PINNED(N=1)   : a unique best value closes exactly 1 (undamaged) relation and
                    strictly beats every other candidate -- determined but
                    uncorroborated.
    UNDETERMINED  : no value beats the field by the margin, OR the sign occurs
                    only in damaged / mutually-degenerate relations / non-closing
                    sections.  We say WHY (too few eqs / degenerate / non-closing).

J=1/2 is asserted a priori (R419/R451); every other value must be EARNED here.
Descriptive metrology only; no phonetic / affiliation claim.  Stdlib only
(json, fractions, collections, sys); Python 3.14.
"""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r507_fraction_value_tests_results.txt"

# ---------------------------------------------------------------------------
# CODEPOINT TABLES
# ---------------------------------------------------------------------------
DAMAGE = "\U0001076b"
NEWLINE = "\n"
AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}
FRAC_LO, FRAC_HI = 0x10740, 0x1075F
def is_frac_cp(cp: int) -> bool:
    return FRAC_LO <= cp <= FRAC_HI

J_SIGN = "\U00010746"
J_VALUE = Fraction(1, 2)

# Editor's published single-sign reading (EXTERNAL -- a candidate, never asserted).
# Values harvested from the corpus alignment (probe _probe_r507_frac_align.py):
# every codepoint that the editor renders with a consistent decimal fraction.
EDITOR_VALUE_EXT: Dict[str, Optional[Fraction]] = {
    "\U00010746": Fraction(1, 2),   # J   '¹⁄₂'
    "\U00010743": Fraction(1, 4),   #     '¹⁄₄'
    "\U00010755": Fraction(3, 4),   #     '³⁄₄'
    "\U00010747": Fraction(1, 16),  #     '¹⁄₁₆'
    "\U00010741": Fraction(1, 3),   #     '¹⁄₃'
    "\U00010742": Fraction(1, 5),   #     '¹⁄₅'  (but doubled = 'double mina', a weight)
    "\U00010745": Fraction(1, 6),   #     '≈ ¹⁄₆'
    "\U00010740": Fraction(1, 6),   #     '≈ ¹⁄₆'
    "\U00010744": Fraction(1, 8),   #     '¹⁄₈'
    "\U0001074E": Fraction(3, 10),  #     '.3'
    "\U0001074F": Fraction(1, 4),   #     '≈ ¹⁄₄'
    "\U00010749": None,             #     no standalone decimal (only in 13/20 ligature)
    "\U00010748": None,             #     'L'
    "\U0001074A": None,             #     glyph-echo only
    "\U0001074B": None,             #     glyph-echo only
    "\U0001074C": None,             #     compounds only
    "\U0001074D": None,             #     glyph-echo only
    "\U00010753": None,             #     glyph-echo only
}

def names(g: str) -> str:
    return "+".join("U+%05X" % ord(c) for c in g)

KURO="KU-RO"; POTOKURO="PO-TO-KU-RO"; KIRO="KI-RO"
TOTAL_WORDS={KURO,POTOKURO,KIRO}
ADMIN_PREFIXES=("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")
COMMODITY_HEADS=("GRA","OLE","OLIV","VIN","FIC","CYP","VIR","MUL","CAPm","CAP","BOS",
                 "OVIS","SUS","TELA","TEL","HIDE","LANA","AROM","CROC","FAR")

# ---------------------------------------------------------------------------
# PARSING  (RAW `words` glyph stream -> glyph identity preserved; R464 guard:
# numeral/fraction class is decided on the RAW token, damage stripped first)
# ---------------------------------------------------------------------------
def is_admin(tid: str, rec: dict) -> bool:
    sup = (rec.get("support") or "")
    if not ("Tablet" in sup or "Roundel" in sup or "bar" in sup.lower()
            or "Nodul" in sup or "Sealing" in sup or "label" in sup.lower()):
        return False
    return any(tid.upper().startswith(p) for p in ADMIN_PREFIXES)

def commodity_of(tok: str) -> Optional[str]:
    if not isinstance(tok, str): return None
    t = tok.strip()
    if t in ("NI","KU"): return t
    for h in COMMODITY_HEADS:
        if t.startswith(h): return h
    if t.startswith("*"): return t.split("-")[0]
    return None

def first_commodity(line) -> Optional[str]:
    for w,t in line:
        c = commodity_of(t)
        if c: return c
    return None

def strip_damage(w: str) -> str:
    return w.replace(DAMAGE, "") if isinstance(w, str) else w

def classify(w: str):
    """Decide class on the RAW token (damage stripped). Returns
    ('int',v) | ('frac', tuple_of_single_signs) | ('mixed',(v,signs)) | ('other',None)."""
    if not isinstance(w, str): return ("other", None)
    bare = strip_damage(w)
    if bare == "": return ("other", None)
    iv = 0; fr = []; other = False
    for ch in bare:
        cp = ord(ch)
        if cp in AEGEAN_NUM: iv += AEGEAN_NUM[cp]
        elif is_frac_cp(cp): fr.append(ch)
        else: other = True
    if fr and iv == 0 and not other: return ("frac", tuple(fr))
    if iv and not fr and not other: return ("int", iv)
    if fr or iv: return ("mixed", (iv, tuple(fr)))
    return ("other", None)

def split_lines(words, tw):
    lines=[]; cur=[]
    for w,t in zip(words, tw):
        if t == NEWLINE:
            if cur: lines.append(cur); cur=[]
        else: cur.append((w,t))
    if cur: lines.append(cur)
    return lines

def line_quantity(line):
    iv = 0; signs = Counter()
    for w,t in line:
        k,p = classify(w)
        if k == "int": iv += p
        elif k == "frac":
            for ch in p: signs[ch] += 1
        elif k == "mixed":
            iv += p[0]
            for ch in p[1]: signs[ch] += 1
    return iv, signs

def line_has_damage(line):
    return any(isinstance(w, str) and DAMAGE in w for w,t in line)

# ---------------------------------------------------------------------------
# RELATION TYPES (a uniform linear-constraint object)
# ---------------------------------------------------------------------------
class Relation:
    __slots__ = ("kind","src","coeffs","R","damaged","note")
    def __init__(self, kind, src, coeffs, R, damaged, note=""):
        self.kind = kind        # 'KURO' or 'LIG'
        self.src = src          # tablet id(s)
        self.coeffs = coeffs    # dict sign -> int coeff
        self.R = Fraction(R)    # RHS constant
        self.damaged = damaged
        self.note = note
    def signs(self): return set(self.coeffs.keys())

# ---------------------------------------------------------------------------
# (K) KU-RO closure equation harvest  (faithful to R468)
# ---------------------------------------------------------------------------
def harvest_kuro(data) -> List[Relation]:
    rels = []
    for tid, rec in data.items():
        if not isinstance(rec, dict) or not is_admin(tid, rec): continue
        words = rec.get("words") or []; tw = rec.get("transliteratedWords") or []
        if len(words) != len(tw) or KURO not in tw: continue
        lines = split_lines(words, tw)
        boundary = [bi for bi,ln in enumerate(lines)
                    if (ln and ln[0][1] in TOTAL_WORDS) or any(t=="—" for w,t in ln)]
        prev = -1
        for bi in boundary:
            line = lines[bi]
            head = line[0][1] if line else None
            if head == KURO:
                kint, ksigns = line_quantity(line[1:])
                kcomm = first_commodity(line[1:])
                block = lines[prev+1:bi]
                lint=0; lsigns=Counter(); ldmg=False; n_ent=0
                for el in block:
                    iv,sg = line_quantity(el)
                    if iv or sg:
                        lint+=iv; lsigns+=sg; n_ent+=1
                    if line_has_damage(el): ldmg=True
                cint=0; csigns=Counter(); cdmg=False; used_col=False
                if kcomm:
                    for el in lines[:bi]:
                        if not el or el[0][1] in TOTAL_WORDS: continue
                        if first_commodity(el)==kcomm:
                            iv,sg = line_quantity(el)
                            if iv or sg:
                                cint+=iv; csigns+=sg; used_col=True
                            if line_has_damage(el): cdmg=True
                cands = []
                if (lsigns or ksigns) and n_ent>0 and bi>0:
                    cands.append(("local", lint, lsigns, ldmg or line_has_damage(line)))
                if used_col and (csigns or ksigns) and bi>0:
                    cands.append(("column", cint, csigns, cdmg or line_has_damage(line)))
                if not cands:
                    prev = bi; continue
                if kcomm and any(c[0]=="column" for c in cands):
                    chosen = next(c for c in cands if c[0]=="column")
                else:
                    chosen = next(c for c in cands if c[0]=="local")
                mode, eint, esigns, dmg = chosen
                net = Counter(esigns); net.subtract(ksigns)
                net = Counter({g:c for g,c in net.items() if c != 0})
                if not net:
                    prev = bi; continue
                R = kint - eint
                rels.append(Relation("KURO", tid, dict(net), R, dmg, note=mode))
            prev = bi
    return rels

# ---------------------------------------------------------------------------
# (L) Ligature-additivity relation harvest
# ---------------------------------------------------------------------------
def parse_editor_rational(dec) -> Optional[Fraction]:
    """Parse an editorial decimal token to a single rational in (0,1), else None.

    Admits ONLY genuine precomposed fractions.  Rejects: glyph-echoes (tokens
    made of fraction codepoints), the query '?', weight labels ('double mina'),
    and the approximate marker prefixed forms (those are single-sign anyway)."""
    if not isinstance(dec, str): return None
    s = dec.strip()
    if s == "" or s == "?": return None
    if s.lower() == "double mina" or "mina" in s.lower():
        return None     # WEIGHT label, not a fraction sum -- must not vote
    # reject glyph-echo: any char in the LinA fraction block / damage marker
    if any(0x10740 <= ord(c) <= 0x1075F or ord(c) == 0x1076B for c in s):
        return None
    s = s.replace("≈", "").strip()
    # precomposed Unicode fraction glyphs seen in the corpus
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

def harvest_ligatures(data) -> List[Relation]:
    """One Relation per DISTINCT multi-sign fraction token that carries an
    admissible precomposed rational decimal.  We aggregate attestations: a token
    is undamaged if ANY attestation of it is undamaged, and we record the count
    and which tablets it appears on (for confidence reporting)."""
    # token -> {"value":Fraction, "n":int, "n_undmg":int, "tablets":set}
    agg: Dict[str, dict] = {}
    for tid, rec in data.items():
        if not isinstance(rec, dict): continue
        tw = rec.get("transliteratedWords") or []
        wds = rec.get("words") or []
        if len(tw) != len(wds): continue
        for dec, raw in zip(tw, wds):
            if not isinstance(raw, str): continue
            had_dmg = DAMAGE in raw
            bare = strip_damage(raw)
            cls, payload = classify(bare)
            # must be a pure multi-sign fraction token
            if cls != "frac" or len(payload) < 2:
                continue
            val = parse_editor_rational(dec)
            if val is None:
                continue
            rec_a = agg.setdefault(bare, {"value":val, "n":0, "n_undmg":0,
                                          "tablets":set(), "values":Counter()})
            rec_a["n"] += 1
            rec_a["values"][val] += 1
            if not had_dmg:
                rec_a["n_undmg"] += 1
            rec_a["tablets"].add(tid)
    rels = []
    for tok, info in agg.items():
        # use the modal admitted value (they are consistent in practice)
        val = info["values"].most_common(1)[0][0]
        coeffs = Counter(tok)               # sign -> multiplicity in the token
        damaged = (info["n_undmg"] == 0)    # damaged only if NO clean attestation
        note = "x%d (%s)" % (info["n"], ",".join(sorted(info["tablets"])))
        rels.append(Relation("LIG", "+".join(sorted(info["tablets"])),
                             dict(coeffs), val, damaged, note=note))
    return rels

# ---------------------------------------------------------------------------
# SOLVER -- fixed-point assignment from the additive relations + J anchor
# ---------------------------------------------------------------------------
def candidate_values() -> List[Fraction]:
    vals = set()
    for d in (2,3,4,5,6,7,8,9,10,12,16,20,24):
        for n in range(1, d):
            vals.add(Fraction(n, d))
    # a few non-unit ones implied by the ligatures
    for v in (Fraction(3,8), Fraction(5,8), Fraction(13,20), Fraction(3,20)):
        vals.add(v)
    return sorted(v for v in vals if 0 < v < 1)

CANDS = candidate_values()

def residual(rel: Relation, assign: Dict[str, Fraction]) -> Optional[Fraction]:
    s = Fraction(0)
    for g, c in rel.coeffs.items():
        if g not in assign: return None
        s += c * assign[g]
    return s - rel.R

def reduce_with_anchor(rel: Relation, fixed: Dict[str, Fraction]):
    """Substitute the currently FIXED signs; return (remaining_coeffs, rhs)."""
    rhs = Fraction(rel.R)
    rem = {}
    for g, c in rel.coeffs.items():
        if g in fixed:
            rhs -= c * fixed[g]
        else:
            rem[g] = c
    return rem, rhs

def propagate(rels: List[Relation]) -> Tuple[Dict[str, Fraction], List[Tuple[str,Fraction,Relation]]]:
    """Iteratively fix signs: start with J=1/2; whenever an UNDAMAGED relation
    reduces to a single unknown with non-zero coeff, solve it and fix that sign
    (if the value lands in (0,1) and is consistent with anything already fixed).
    Returns the fixed-point assignment and the provenance list."""
    fixed: Dict[str, Fraction] = {J_SIGN: J_VALUE}
    provenance: List[Tuple[str,Fraction,Relation]] = []
    changed = True
    while changed:
        changed = False
        for rel in rels:
            if rel.damaged:
                continue
            rem, rhs = reduce_with_anchor(rel, fixed)
            if len(rem) == 1:
                g, c = next(iter(rem.items()))
                if c == 0:
                    continue
                v = rhs / c
                if not (0 < v < 1):
                    continue
                if g in fixed:
                    continue   # already known (consistency checked separately)
                fixed[g] = v
                provenance.append((g, v, rel))
                changed = True
    return fixed, provenance

# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
MARGIN_MIN = 1   # a PINNED value must beat the runner-up by >=1 closed relation

def attested_single_signs(data) -> Dict[str, int]:
    """Corpus-wide frequency of every SINGLE fraction sign (damage stripped),
    so we can report how many attested signs appear in NO equation at all."""
    freq = Counter()
    for tid, rec in data.items():
        if not isinstance(rec, dict): continue
        for raw in (rec.get("words") or []):
            if not isinstance(raw, str): continue
            cls, payload = classify(strip_damage(raw))
            if cls == "frac" and len(payload) == 1:
                freq[payload[0]] += 1
            elif cls == "mixed" and len(payload[1]) == 1:
                freq[payload[1][0]] += 1
    return dict(freq)

def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    kuro = harvest_kuro(data)
    ligs = harvest_ligatures(data)
    rels = kuro + ligs
    single_freq = attested_single_signs(data)

    L=[]; add=L.append
    bar="="*78; sub="-"*78
    add(bar); add("R507 -- PER-SIGN FRACTION-VALUE HYPOTHESES (beyond J=1/2)")
    add(bar); add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % len(data))
    add("")
    add("R468 used only KU-RO closure equations and pinned NOTHING beyond J=1/2.")
    add("R507 adds LIGATURE-ADDITIVITY relations -- internal equations from multi-")
    add("sign fraction tokens whose COMBINATION the editor priced with a precomposed")
    add("rational -- and runs a per-sign value search on the COMBINED system with")
    add("J=1/2 the only prior anchor.  A sign is PINNED only when one rational value")
    add("closes strictly MORE relations than its nearest competitor by margin")
    add(">=%d, with at least one undamaged relation among those closed." % MARGIN_MIN)
    add("")
    add("DISCIPLINE: every value (class is read on the RAW `words` glyph, damage")
    add("stripped first); the editor reading is only ONE candidate and must win the")
    add("margin test.  A ligature's precomposed decimal is admitted ONLY when it is")
    add("a genuine rational fraction -- WEIGHT labels ('double mina' for the doubled")
    add("U+10742), glyph-echoes and '?' are DROPPED and cannot vote.")
    add("")

    # ---- the relations ----
    add(bar); add("CONSTRAINT INVENTORY"); add(bar); add("")
    def fmt_coeffs(c):
        return "{" + ", ".join("%s:%+d" % (names(g), v) for g,v in
                               sorted(c.items(), key=lambda kv:-abs(kv[1]))) + "}"
    add("(K) KU-RO closure equations  Σ(entry-kuro)*val = R  [R468 harvest]:")
    add("%-13s %-7s %-5s %s" % ("src","dmg","R","net sign coeffs (entry-KU-RO)"))
    for r in sorted([x for x in rels if x.kind=="KURO"], key=lambda e:e.src):
        add("%-13s %-7s %-5s %s" % (r.src, "DMG" if r.damaged else "ok",
                                    str(r.R), fmt_coeffs(r.coeffs)))
    add("")
    add("(L) Ligature-additivity equations  Σ count*val = editor_precomposed_value:")
    add("%-7s %-9s %s" % ("value","dmg","token coeffs   [attestations]"))
    for r in sorted([x for x in rels if x.kind=="LIG"], key=lambda e:(-len(e.coeffs), str(e.R))):
        add("%-7s %-9s %s   %s" % (str(r.R), "DMG" if r.damaged else "ok",
                                   fmt_coeffs(r.coeffs), r.note))
    add("")
    add("Note on rejected ligatures: U+10742+U+10742 occurs 8x but its decimal is")
    add("'double mina' (a WEIGHT, the mina, doubled) -- NOT an additive fraction --")
    add("so it is excluded; the many glyph-echo / '?' compounds likewise give no")
    add("price and are excluded (see probe _probe_r507_frac_align.py).")
    add("")

    # ---- propagation from anchor + undamaged additive relations ----
    fixed, prov = propagate(rels)
    add(bar); add("STEP 1 -- DETERMINISTIC PROPAGATION (J anchor + undamaged relations)")
    add(bar); add("")
    add("Starting from J=1/2, repeatedly solve any UNDAMAGED relation that reduces")
    add("to a single unknown.  Each newly fixed sign and the relation that fixed it:")
    add("")
    add("  %-10s %-8s %-6s %s" % ("sign","value","via","relation"))
    add("  %-10s %-8s %-6s %s" % (names(J_SIGN), str(J_VALUE), "prior", "R419/R451 anchor (asserted)"))
    for g, v, rel in prov:
        add("  %-10s %-8s %-6s %s %s = %s  %s"
            % (names(g), str(v), rel.kind, rel.src, fmt_coeffs(rel.coeffs),
               str(rel.R), "[DMG]" if rel.damaged else ""))
    add("")
    # consistency check of fixed point against ALL relations (incl. damaged)
    add("Consistency of the propagated assignment against every relation it can")
    add("evaluate (residual 0 = closes; non-zero = does not close that section):")
    add("  %-13s %-5s %-7s %s" % ("src","kind","resid","note"))
    for r in sorted(rels, key=lambda e:(e.kind, e.src)):
        res = residual(r, fixed)
        if res is None:
            tag = "(unassigned signs remain)"
        elif res == 0:
            tag = "CLOSES"
        else:
            tag = "resid=%s (does NOT close)" % res
        add("  %-13s %-5s %-7s %s" % (r.src, r.kind,
            ("--" if res is None else str(res)), tag))
    add("")

    # ---- per-sign value search over the combined system ----
    add(bar); add("STEP 2 -- PER-SIGN VALUE SEARCH (margin test on combined system)")
    add(bar); add("")
    add("For each sign s (J fixed) we set every OTHER sign to its propagated value")
    add("where known (else its editor value, flagged 'coupled'); then for each")
    add("candidate rational v we count the relations containing s that close")
    add("EXACTLY.  PINNED needs a unique best v beating the runner-up by margin")
    add(">=%d with an undamaged closed relation; PINNED(N=1) = one undamaged" % MARGIN_MIN)
    add("closing relation, unique best; else UNDETERMINED (with the reason).")
    add("")

    sign_rels: Dict[str, List[Relation]] = defaultdict(list)
    for r in rels:
        for g in r.coeffs:
            sign_rels[g].append(r)
    all_signs = sorted(sign_rels, key=lambda g: -len(sign_rels[g]))

    def base_assign(exclude: str, v: Fraction) -> Tuple[Dict[str,Fraction], set]:
        """Assignment for evaluating candidate v for `exclude`.  Other signs take
        their propagated value if known, else editor value; returns the set of
        signs that fell back to a (non-J, non-propagated) editor value."""
        a = {exclude: v}
        coupled = set()
        for g in all_signs:
            if g == exclude:
                continue
            if g in fixed:
                a[g] = fixed[g]
            elif EDITOR_VALUE_EXT.get(g) is not None:
                a[g] = EDITOR_VALUE_EXT[g]
                if g != J_SIGN:
                    coupled.add(g)
        return a, coupled

    results = {}
    for g in all_signs:
        my = sign_rels[g]
        score = {}     # v -> (n_closed, n_closed_undamaged)
        for v in CANDS:
            a, _ = base_assign(g, v)
            nc = ncu = 0
            for r in my:
                res = residual(r, a)
                if res is None:
                    continue
                if res == 0:
                    nc += 1
                    if not r.damaged:
                        ncu += 1
            score[v] = (nc, ncu)
        ranked = sorted(score.items(), key=lambda kv:(-kv[1][0], -kv[1][1], kv[0]))
        best_v, (best_c, best_cu) = ranked[0]
        # runner-up = best count among values strictly worse than best_v's count
        runner = 0
        for v,(c,cu) in ranked[1:]:
            if v != best_v:
                runner = c
                break
        margin = best_c - runner
        tied = [v for v,(c,_) in score.items() if c == best_c and best_c > 0]
        results[g] = dict(my=my, score=score, best_v=best_v, best_c=best_c,
                          best_cu=best_cu, margin=margin, tied=tied,
                          n_undmg=sum(1 for r in my if not r.damaged))

    def classify_sign(g):
        r = results[g]
        if g == J_SIGN:
            return "ANCHOR", J_VALUE, "fixed a priori (R419/R451)"
        best_v, best_c, best_cu, margin, tied = (r["best_v"], r["best_c"],
                                                 r["best_cu"], r["margin"], r["tied"])
        if best_c == 0:
            # never closes anything -> why?
            if r["n_undmg"] == 0:
                return "UNDETERMINED", None, "appears only in DAMAGED relations"
            # has undamaged relations but no value closes -> coupled or non-closing
            multi = [x for x in r["my"] if not x.damaged and
                     len([s for s in x.coeffs if s != J_SIGN]) > 1]
            if multi:
                return "UNDETERMINED", None, ("only in multi-unknown relations that "
                       "do not isolate it (degenerate)")
            return "UNDETERMINED", None, ("its undamaged section(s) do not close at "
                   "any value (scribal slop / non-closing)")
        if len(tied) > 1:
            return "UNDETERMINED", None, ("%d values tie at %d closed relations "
                   "(not unique): %s" % (len(tied), best_c,
                   ", ".join(str(t) for t in sorted(tied))))
        # unique best
        if best_cu == 0:
            return "UNDETERMINED", None, ("best value %s closes only DAMAGED "
                   "relations" % best_v)
        if margin < MARGIN_MIN:
            return "UNDETERMINED", None, ("best value %s closes %d but margin "
                   "%d < %d" % (best_v, best_c, margin, MARGIN_MIN))
        if best_c >= 2:
            return "PINNED", best_v, ("closes %d relations (>=1 undamaged), "
                   "beats runner-up by %d" % (best_c, margin))
        return "PINNED(N=1)", best_v, ("closes 1 undamaged relation, unique best "
               "(margin %d) -- determined, uncorroborated" % margin)

    classed = {g: classify_sign(g) for g in all_signs}

    order = {"ANCHOR":0,"PINNED":1,"PINNED(N=1)":2,"UNDETERMINED":3}
    add("%-12s %-5s %-5s %-9s %-9s %-7s %s"
        % ("sign","#rel","#und","best-val","editor","margin","status"))
    for g in sorted(all_signs, key=lambda g:(order[classed[g][0]], -len(sign_rels[g]))):
        st, val, why = classed[g]
        r = results[g]
        ev = EDITOR_VALUE_EXT.get(g)
        add("%-12s %-5d %-5d %-9s %-9s %-7s %s"
            % (names(g), len(r["my"]), r["n_undmg"],
               str(val) if val is not None else "--",
               str(ev) if ev is not None else "(none)",
               str(r["margin"]) if st!="ANCHOR" else "--", st))
    add("")
    add("Per-sign reasoning (relations the sign participates in, and the verdict):")
    for g in sorted(all_signs, key=lambda g:(order[classed[g][0]], -len(sign_rels[g]))):
        st, val, why = classed[g]
        ev = EDITOR_VALUE_EXT.get(g)
        agree = ""
        if val is not None and ev is not None:
            agree = "  [matches editor]" if val == ev else "  [DIFFERS from editor %s]" % ev
        add("  %-10s %-13s %s%s" % (names(g), st, why, agree))
        for r in results[g]["my"]:
            add("       %-5s %-13s %s = %s %s"
                % (r.kind, r.src, fmt_coeffs(r.coeffs), str(r.R),
                   "[DMG]" if r.damaged else ""))
    add("")

    # ---- the additive-derivation summary (the key new pins) ----
    add(bar); add("STEP 3 -- ADDITIVE DERIVATIONS (how the ligatures + J pin signs)")
    add(bar); add("")
    add("With J=1/2 fixed, the three admissible ligature equations form a small")
    add("solvable chain:")
    add("   (a) U+10746 + U+10744 = 5/8   ->  U+10744 = 5/8 - 1/2 = 1/8")
    add("   (b) U+10743 + U+10744 = 3/8   ->  U+10743 = 3/8 - 1/8 = 1/4   (uses a)")
    add("   (c) U+10746 + U+10749 = 13/20 ->  U+10749 = 13/20 - 1/2 = 3/20")
    add("Each derived value is then checked against EVERY other relation (Step 1")
    add("consistency table) and against the per-sign margin test (Step 2).")
    add("")
    for g in ("\U00010744","\U00010743","\U00010749"):
        if g in fixed:
            ev = EDITOR_VALUE_EXT.get(g)
            cmp = ("matches editor %s" % ev if ev == fixed[g]
                   else "editor gives %s" % (ev if ev is not None else "no value"))
            add("  %-10s propagated value = %-6s  (%s)" % (names(g), str(fixed[g]), cmp))
    add("")

    # ---- BOTTOM LINE ----
    pinned = [g for g in all_signs if classed[g][0] in ("PINNED",)]
    pinned1 = [g for g in all_signs if classed[g][0] == "PINNED(N=1)"]
    undet = [g for g in all_signs if classed[g][0] == "UNDETERMINED"]
    add(bar); add("BOTTOM LINE"); add(bar); add("")
    add("Constraint supply: %d KU-RO closure equations (2 undamaged) + %d ligature-"
        % (len(kuro), len(ligs)))
    add("additivity equations (the only multi-sign tokens the editor priced with a")
    add("genuine rational).  Combined system, J=1/2 the sole prior anchor.")
    add("")
    add("PINNED beyond J (closed >=2 relations, undamaged support, margin>=%d):" % MARGIN_MIN)
    if pinned:
        for g in pinned:
            st,val,why = classed[g]
            add("   %-10s = %-6s  (editor %s; %s)"
                % (names(g), str(val),
                   str(EDITOR_VALUE_EXT.get(g)) if EDITOR_VALUE_EXT.get(g) is not None else "none",
                   why))
    else:
        add("   (none)")
    add("")
    add("PINNED(N=1) (one undamaged closing relation, unique best -- weak):")
    if pinned1:
        for g in pinned1:
            st,val,why = classed[g]
            add("   %-10s = %-6s  (editor %s)"
                % (names(g), str(val),
                   str(EDITOR_VALUE_EXT.get(g)) if EDITOR_VALUE_EXT.get(g) is not None else "none"))
    else:
        add("   (none)")
    add("")
    add("Per-sign equation counts (KU-RO + ligature, undamaged in parens):")
    for g in sorted(all_signs, key=lambda g:-len(sign_rels[g])):
        nk = sum(1 for r in sign_rels[g] if r.kind=="KURO")
        nl = sum(1 for r in sign_rels[g] if r.kind=="LIG")
        nu = results[g]["n_undmg"]
        add("   %-10s  KU-RO=%d  LIG=%d  total=%d (undamaged=%d)"
            % (names(g), nk, nl, len(sign_rels[g]), nu))
    add("")
    add("UNDETERMINED (and why), among signs appearing in >=1 relation: %d signs." % len(undet))
    for g in undet:
        add("   %-10s %s" % (names(g), classed[g][2]))
    add("")
    # signs attested in the corpus but appearing in NO relation at all
    in_rel = set(sign_rels.keys())
    no_eq = sorted([g for g in single_freq if g not in in_rel],
                   key=lambda g: -single_freq[g])
    add("Attested single fraction signs with ZERO equations (neither a KU-RO")
    add("closure nor a priced ligature ever constrains them): %d of the %d attested"
        % (len(no_eq), len(single_freq)))
    add("single signs.  These are UNDETERMINED by definition (no constraint):")
    for g in no_eq:
        ev = EDITOR_VALUE_EXT.get(g)
        add("   %-10s freq=%-3d editor=%s"
            % (names(g), single_freq[g],
               str(ev) if ev is not None else "(none)"))
    add("")
    add("VERDICT.  Adding the ligature-additivity layer to the KU-RO closure system")
    add("recovers, beyond J=1/2, the values on the small additive chain anchored by")
    add("J, but the three are NOT equally strong and the margin test separates them:")
    add("  * U+10744 = 1/8 is PINNED: it sits on TWO undamaged ligature families")
    add("    (3/8 = 1/4+1/8 on five tablets, 5/8 = 1/2+1/8 on HT51b) so its best")
    add("    value closes 2 relations and beats the field by margin 2.")
    add("  * U+10743 = 1/4 and U+10749 = 3/20 are only PINNED(N=1): each rests on a")
    add("    SINGLE ligature family (3/8, resp. 13/20) -- a unique best value but")
    add("    one closing relation, so determined-yet-uncorroborated.  U+10749=3/20")
    add("    is the genuinely new datum (the editor gives it no standalone reading);")
    add("    it follows ONLY if the editor's 13/20 compound price is accepted.")
    add("ALL THREE REST ON the additivity assumption + J=1/2; NONE is an independent")
    add("KU-RO closure -- pure closure still pins only J, exactly as R468 found")
    add("(the only undamaged closures are HT104 2J=1 and the non-closing HT9a).")
    add("")
    add("Everything else is UNDETERMINED from corpus arithmetic: U+10755 (3/4) and")
    add("U+10740 (~1/6) appear ONLY in the single damaged 6-sign HT123+124b closure")
    add("(degenerate, no value isolable); and 11 of the 17 attested single signs --")
    add("including the reasonably frequent U+10747 (1/16, x27), U+10741 (1/3, x24)")
    add("and U+10742 (1/5, x22) -- never enter ANY equation at all (they occur only")
    add("as stand-alone quantities on items without a checkable total or price).")
    add("Their editor readings rest on epigraphic/comparative argument, NOT on")
    add("recoverable LinA arithmetic.  NB U+10742's doubled form is the WEIGHT")
    add("'double mina', so even its '1/5' fraction reading is contextually fragile.")
    add("")
    add("Honest headline: the ADDITIVE LIGATURES extend the pinned set from {J=1/2}")
    add("to {J=1/2, U+10744=1/8} firmly and {U+10743=1/4, U+10749=3/20} weakly")
    add("(N=1, additivity-dependent); pure KU-RO closure still pins ONLY J.  Robust")
    add("descriptive metrology; no phonetic or affiliation claim.")
    add("")
    add(bar); add("END OF R507 RESULTS"); add(bar)

    text = "\n".join(L)+"\n"
    open(OUT,"w",encoding="utf-8").write(text)

    # stdout summary
    print("WROTE", OUT)
    print("KU-RO equations:", len(kuro), " ligature equations:", len(ligs))
    print("propagated (J + undamaged additive):",
          {names(g): str(v) for g,v in fixed.items()})
    print("PINNED beyond J:", [names(g)+"="+str(classed[g][1]) for g in pinned])
    print("PINNED(N=1):", [names(g)+"="+str(classed[g][1]) for g in pinned1])
    print("UNDETERMINED (in >=1 relation):", [names(g) for g in undet])
    in_rel = set(sign_rels.keys())
    no_eq = [g for g in single_freq if g not in in_rel]
    print("attested single signs with ZERO equations: %d/%d"
          % (len(no_eq), len(single_freq)))

if __name__ == "__main__":
    main()
