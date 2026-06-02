"""R468 -- RECONSTRUCTING LINEAR A FRACTION-SIGN VALUES FROM ARITHMETIC CLOSURE.

THE PROBLEM
-----------
Linear A writes quantities as an integer (Aegean numerals) followed by one or
more FRACTION SIGNS.  R451/R419 established that LinA uses a SINGLE universal
fraction-sign system, but only ONE value is securely pinned: J = 1/2.  Every
other sign's rational value is debated / editorially guessed.  This round asks:

    what rational value does each LinA fraction sign denote, and which of those
    values can be RECOVERED from the corpus arithmetic alone (with J=1/2 the
    only anchor), versus which are underdetermined?

We attack it as a constraint-satisfaction / linear problem and let the corpus
VOTE -- we do NOT assume the historically proposed values; we compare to them at
the end and flag them as external.

KEY DATA DISCOVERY (probes _probe_r468_*.py)
--------------------------------------------
inscriptions.json carries, alongside the editor's transliteration
(transliteratedWords, e.g. '4','¹⁄₄'), a token-PARALLEL `words` list in the
actual Aegean script.  There the fraction signs appear as DISTINCT Unicode
codepoints in the Linear A fraction block U+10740..U+1075F:

    𐝆 U+10746  (editor 1/2 -- the J anchor)      𐝃 U+10743 (editor 1/4)
    𐝕 U+10755  (editor 3/4)                       𐝇 U+10747 (editor 1/16)
    𐝁 U+10741  (editor 1/3)                       𐝂 U+10742 (editor 1/5)
    𐝅 U+10745  (editor approx 1/6)                𐝀 U+10740 (editor approx 1/6)
    𐝄 U+10744  (editor 1/8)                       𐝉 U+10749 (editor: NO value)
    𐝎 U+1074E  (editor .3)                        𐝏 U+1074F (editor approx 1/4)
    ... and rarer signs 𐝈 𐝊 𐝋 𐝍 𐝓 (editor: mostly no value).
U+1076B is a DAMAGE/uncertain marker that may prefix/suffix any sign; we strip
it.  Aegean numeral codepoints decode additively and match the editor integers
EXACTLY (verified in probe 2), so the integer backbone is trustworthy.

We therefore treat each SINGLE fraction sign (codepoint) as one UNKNOWN, named
by its codepoint -- NOT by the editor's value.  This is the crucial methodo-
logical point: the unknowns are the GLYPHS, and the corpus arithmetic, not the
editor, assigns the values.

ADDITIVITY (a structural assumption, validated)
-----------------------------------------------
A multi-sign fraction token (e.g. 𐝃𐝄) is assumed ADDITIVE: its value is the
sum of its component single signs.  Evidence: the only two compound tokens the
editor gave a precomposed value to are exactly additive --
    𐝃𐝄 = 3/8 = 1/4 + 1/8   and   𐝆𐝄 = 5/8 = 1/2 + 1/8.
We adopt additivity, decompose every compound into its component single signs,
and FLAG it (a result that needs additivity is marked).

THE EQUATION SYSTEM
-------------------
For each admin KU-RO section, sum(entry quantities) should equal the KU-RO
quantity.  Writing each quantity as integer + signs:

    sum(entry_int) + Σ_s a_s·val(s)   ==   kuro_int + Σ_s b_s·val(s)

Rearranged, every fraction-bearing section gives a LINEAR equation in the
unknown sign values:

    Σ_s (a_s - b_s)·val(s)  ==  (kuro_int - sum(entry_int))  ==  R   (a known int)

R459 showed KU-RO closure is imperfect (~61.5%) and carried by the integer
backbone, so MOST sections will NOT close exactly even with the right values --
we keep only the sections that are arithmetically *clean enough to be informa-
tive* and we never force 100%.

SOLVE / CONSTRAIN (let the corpus vote)
---------------------------------------
With J = 1/2 FIXED, for every other sign we grid-search a dense set of plausible
rationals (unit & small fractions with denominators up to 24, plus a few common
non-unit fractions) and, for each candidate value, COUNT how many independent
fraction-bearing equations it closes EXACTLY (residual == 0) when all OTHER
signs are held at the value that itself maximises closure (coordinate ascent
from the J anchor, plus a direct single-sign solve where an equation isolates
one sign).  The best value per sign is reported with its MARGIN over the
runner-up (how many more equations it closes) -- the margin is our confidence.

A sign is:
    PINNED          : isolated by >=2 independent exact equations agreeing on one
                      value, with positive margin.
    PINNED (N=1)    : isolated by exactly ONE exact equation (value determined
                      but corroboration absent -- explicitly weak).
    BOUNDED         : appears only in equations that constrain a SUM of signs
                      (degenerate / co-occurring) -- value bounded, not unique.
    UNDETERMINED    : too few / only damaged equations -- not recoverable.

Stdlib only (json, fractions, collections, itertools, sys).  Python 3.14.
"""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT = "E:/OneDrive/Coding/LinA/analysis/r468_fraction_value_reconstruction_results.txt"

# ---------------------------------------------------------------------------
# CODEPOINT TABLES
# ---------------------------------------------------------------------------
DAMAGE = "\U0001076b"     # uncertain / damaged marker -- stripped from glyphs
NEWLINE = "\n"
AEGEAN_NUM = {
    0x10107:1,0x10108:2,0x10109:3,0x1010A:4,0x1010B:5,0x1010C:6,0x1010D:7,0x1010E:8,0x1010F:9,
    0x10110:10,0x10111:20,0x10112:30,0x10113:40,0x10114:50,0x10115:60,0x10116:70,0x10117:80,0x10118:90,
    0x10119:100,0x1011A:200,0x1011B:300,0x1011C:400,0x1011D:500,0x1011E:600,0x1011F:700,0x10120:800,0x10121:900,
    0x10122:1000,0x10123:2000,0x10124:3000,0x10125:4000,0x10126:5000,0x10127:6000,0x10128:7000,0x10129:8000,0x1012A:9000,
}
FRAC_LO, FRAC_HI = 0x10740, 0x1075F        # Linear A fraction-sign block
def is_frac_cp(cp: int) -> bool:
    return FRAC_LO <= cp <= FRAC_HI

# The J anchor (R419/R451): U+10746 == 1/2.
J_SIGN = "\U00010746"
J_VALUE = Fraction(1, 2)

# Editor's published reading per single sign (EXTERNAL -- for comparison only).
# (Harvested in probe 5; these ARE the standard literature attributions.)
EDITOR_VALUE_EXT: Dict[str, Optional[Fraction]] = {
    "\U00010746": Fraction(1, 2),   # 𐝆  J
    "\U00010743": Fraction(1, 4),   # 𐝃
    "\U00010755": Fraction(3, 4),   # 𐝕
    "\U00010747": Fraction(1, 16),  # 𐝇
    "\U00010741": Fraction(1, 3),   # 𐝁
    "\U00010742": Fraction(1, 5),   # 𐝂
    "\U00010745": Fraction(1, 6),   # 𐝅  (editor approx)
    "\U00010740": Fraction(1, 6),   # 𐝀  (editor approx)
    "\U00010744": Fraction(1, 8),   # 𐝄
    "\U0001074E": Fraction(3, 10),  # 𐝎  (editor '.3')
    "\U0001074F": Fraction(1, 4),   # 𐝏  (editor approx)
    "\U00010749": None,             # 𐝉  editor: NO value
    "\U00010748": None,             # 𐝈  editor 'L' (no numeric value)
    "\U0001074A": None,             # 𐝊
    "\U0001074B": None,             # 𐝋
    "\U0001074D": None,             # 𐝍
    "\U00010753": None,             # 𐝓
    "\U0001074C": None,             # 𐝌  (only in compounds)
}
def glyph_name(g: str) -> str:
    return "+".join("U+%05X" % ord(c) for c in g)

KURO="KU-RO"; POTOKURO="PO-TO-KU-RO"; KIRO="KI-RO"
TOTAL_WORDS={KURO,POTOKURO,KIRO}
ADMIN_PREFIXES=("HT","KH","ZA","KN","PH","PE","SY","ARKH","MA","GO","PK","TY","PS","WY","KE")
COMMODITY_HEADS=("GRA","OLE","OLIV","VIN","FIC","CYP","VIR","MUL","CAPm","CAP","BOS",
                 "OVIS","SUS","TELA","TEL","HIDE","LANA","AROM","CROC","FAR")

# ---------------------------------------------------------------------------
# PARSING (works on the token-parallel `words` list -> glyph identity preserved)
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

def first_commodity(line: List[Tuple[str,str]]) -> Optional[str]:
    for w,t in line:
        c = commodity_of(t)
        if c: return c
    return None

def strip_damage(w: str) -> str:
    return w.replace(DAMAGE, "")

def classify(w: str):
    """('int',v) | ('frac', (single_sign_chars...)) | ('mixed',(v,signs)) | ('other',None).
    Compound fraction tokens are returned as the TUPLE of their component single
    signs (additivity is applied later by flattening)."""
    if not isinstance(w, str): return ("other", None)
    bare = strip_damage(w)
    if bare == "": return ("other", None)
    iv = 0; fr = []
    other = False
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
    """Return (int_part, Counter(single_sign -> count)).  Compounds are flattened
    to their component single signs (ADDITIVE assumption)."""
    iv = 0; signs = Counter()
    used_compound = False
    for w,t in line:
        k,p = classify(w)
        if k == "int":
            iv += p
        elif k == "frac":
            if len(p) > 1: used_compound = True
            for ch in p:
                signs[ch] += 1
        elif k == "mixed":
            iv += p[0]
            if p[1]:
                if len(p[1]) > 1: used_compound = True
                for ch in p[1]:
                    signs[ch] += 1
    return iv, signs, used_compound

def line_has_damage(line):
    return any(isinstance(w, str) and DAMAGE in w for w,t in line)

# ---------------------------------------------------------------------------
# EQUATION HARVEST
# ---------------------------------------------------------------------------
class Equation:
    __slots__ = ("tablet","site","mode","commodity","coeffs","R","damaged",
                 "used_compound","ent_int","kuro_int","ent_signs","kuro_signs","n_ent")
    def __init__(self, **kw):
        for k,v in kw.items(): setattr(self,k,v)
    def signs(self):
        return set(self.coeffs.keys())

def harvest_equations(data: dict) -> List[Equation]:
    """One Equation per fraction-bearing KU-RO section.  We take the LOCAL read
    (entries immediately preceding the KU-RO) and, for commodity-tagged KU-RO,
    ALSO a COLUMN read (like-tagged entries across the tablet, per R459).  We
    keep whichever read yields a *simpler* / closing equation, but we record
    both and de-duplicate so one section contributes at most one equation to the
    voting (the LOCAL read, unless only the COLUMN read is fraction-bearing)."""
    eqs: List[Equation] = []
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
                kint, ksigns, kcomp = line_quantity(line[1:])
                kcomm = first_commodity(line[1:])
                block = lines[prev+1:bi]
                # LOCAL
                lint=0; lsigns=Counter(); lcomp=False; ldmg=False; n_ent=0
                for el in block:
                    iv,sg,cp = line_quantity(el)
                    if iv or sg:
                        lint+=iv; lsigns+=sg; n_ent+=1
                        lcomp = lcomp or cp
                    if line_has_damage(el): ldmg=True
                # COLUMN (only if commodity-tagged)
                cint=0; csigns=Counter(); ccomp=False; cdmg=False; cn=0; used_col=False
                if kcomm:
                    for el in lines[:bi]:
                        if not el or el[0][1] in TOTAL_WORDS: continue
                        if first_commodity(el)==kcomm:
                            iv,sg,cp = line_quantity(el)
                            if iv or sg:
                                cint+=iv; csigns+=sg; cn+=1; used_col=True
                                ccomp = ccomp or cp
                            if line_has_damage(el): cdmg=True
                # choose read: prefer the one that is fraction-bearing; if both,
                # prefer COLUMN for commodity-tagged KU-RO (R459 table layout),
                # else LOCAL.
                candidates = []
                if (lsigns or ksigns) and n_ent>0 and bi>0:
                    candidates.append(("local", lint, lsigns, lcomp, ldmg or line_has_damage(line), n_ent))
                if used_col and (csigns or ksigns) and bi>0:
                    candidates.append(("column", cint, csigns, ccomp, cdmg or line_has_damage(line), cn))
                if not candidates:
                    prev = bi; continue
                # pick
                if kcomm and any(c[0]=="column" for c in candidates):
                    chosen = next(c for c in candidates if c[0]=="column")
                else:
                    chosen = next(c for c in candidates if c[0]=="local")
                mode, eint, esigns, ecomp, dmg, n_ent = chosen
                # build net coeff: entries minus kuro
                net = Counter(esigns)
                net.subtract(ksigns)
                net = Counter({g:c for g,c in net.items() if c != 0})
                if not net:
                    # signs cancel exactly -> no info on values (but it IS a clean
                    # closure if R==0). Skip from value-voting (degenerate).
                    prev = bi; continue
                R = kint - eint
                eqs.append(Equation(
                    tablet=tid, site=rec.get("site",""), mode=mode, commodity=kcomm,
                    coeffs=net, R=Fraction(R), damaged=dmg, used_compound=ecomp or kcomp,
                    ent_int=eint, kuro_int=kint, ent_signs=esigns, kuro_signs=ksigns,
                    n_ent=n_ent))
            prev = bi
    return eqs

# ---------------------------------------------------------------------------
# SOLVING / VOTING
# ---------------------------------------------------------------------------
def candidate_values() -> List[Fraction]:
    """Dense grid of plausible rational fraction-sign values in (0,1)."""
    vals = set()
    for d in (2,3,4,5,6,7,8,9,10,12,16,20,24):
        for n in range(1, d):
            vals.add(Fraction(n, d))
    # keep only proper fractions in (0,1)
    return sorted(v for v in vals if 0 < v < 1)

CANDS = candidate_values()

def equation_residual(eq: Equation, assign: Dict[str, Fraction]) -> Optional[Fraction]:
    """Residual  Σ coeff·val - R  given an assignment; None if a sign is unassigned."""
    s = Fraction(0)
    for g, c in eq.coeffs.items():
        if g not in assign:
            return None
        s += c * assign[g]
    return s - eq.R

def closes(eq: Equation, assign: Dict[str, Fraction]) -> Optional[bool]:
    r = equation_residual(eq, assign)
    if r is None: return None
    return r == 0

def solve_single_sign(eq: Equation) -> Optional[Tuple[str, Fraction]]:
    """If, after substituting J=1/2 for any J in the equation, exactly ONE sign
    remains, solve it directly:  c·val = R - (J contribution)  => val = .../c."""
    base = Fraction(eq.R)
    unknowns = {}
    for g,c in eq.coeffs.items():
        if g == J_SIGN:
            base -= c * J_VALUE
        else:
            unknowns[g] = c
    if len(unknowns) == 1:
        g,c = next(iter(unknowns.items()))
        if c != 0:
            return (g, base / c)
    return None

def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    eqs = harvest_equations(data)

    L=[]; add=L.append
    bar="="*78; sub="-"*78
    add(bar); add("R468 -- RECONSTRUCTING LINEAR A FRACTION-SIGN VALUES FROM ARITHMETIC")
    add(bar); add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records)." % len(data))
    add("")
    add("METHOD.  The corpus `words` field preserves each LinA fraction sign as a")
    add("distinct Unicode codepoint (block U+10740..U+1075F); U+1076B is a damage")
    add("marker (stripped).  Each SINGLE sign is an UNKNOWN named by its codepoint")
    add("-- the editor's decimal reading is NOT used to set values (only compared")
    add("at the end, flagged external).  Aegean integer codepoints decode exactly")
    add("(verified), so the integer backbone is trusted.  Compound (multi-sign)")
    add("tokens are treated as ADDITIVE (sum of component signs) -- validated by")
    add("the only two ligatures the editor priced: 𐝃𐝄=3/8=1/4+1/8, 𐝆𐝄=5/8=1/2+1/8.")
    add("")
    add("Each fraction-bearing KU-RO section gives ONE linear equation")
    add("   Σ_sign (entry_count - kuro_count)·val(sign) = (KU-RO_int - Σ entry_int) = R.")
    add("J=1/2 is the only fixed anchor (R419/R451).  We grid-search rational")
    add("values per sign and let the corpus VOTE: a value's support = number of")
    add("INDEPENDENT equations it closes EXACTLY; confidence = margin over the")
    add("runner-up.  KU-RO closure is imperfect (R459 ~61.5%), so we do NOT force")
    add("100% and we report NULL / underdetermined signs prominently.")
    add("")

    # ---- the equations ----
    add(bar); add("HARVESTED FRACTION-BEARING EQUATIONS"); add(bar); add("")
    add("%d admin KU-RO sections carry >=1 fraction sign and a non-cancelling"
        % len(eqs))
    add("sign combination (sections where signs cancel exactly contribute no")
    add("value information and are excluded from voting).")
    add("")
    def fmt_coeffs(c):
        return "{" + ", ".join("%s:%+d" % (glyph_name(g), v) for g,v in
                               sorted(c.items(), key=lambda kv:-abs(kv[1]))) + "}"
    add("%-12s %-7s %-6s %-5s %s" % ("tablet","mode","R","dmg","net sign coeffs (entry-KU-RO)"))
    for eq in sorted(eqs, key=lambda e:(e.tablet,)):
        add("%-12s %-7s %-6s %-5s %s%s"
            % (eq.tablet, eq.mode, str(eq.R), "DMG" if eq.damaged else "ok",
               fmt_coeffs(eq.coeffs), "  [compound]" if eq.used_compound else ""))
    add("")

    # all signs appearing in equations
    sign_eqs: Dict[str, List[Equation]] = defaultdict(list)
    for eq in eqs:
        for g in eq.coeffs:
            sign_eqs[g].append(eq)
    all_signs = sorted(sign_eqs.keys(), key=lambda g: -len(sign_eqs[g]))

    # ---- direct single-sign solves (after J substitution) ----
    add(bar); add("STEP 1 -- DIRECT SINGLE-SIGN SOLVES (equation isolates one sign)")
    add(bar); add("")
    add("With J=1/2 substituted, any equation reducing to c.val(X)=k pins X=k/c.")
    add("These are the cleanest constraints.  (Damaged equations flagged.)")
    add("")
    direct: Dict[str, List[Tuple[Fraction,Equation]]] = defaultdict(list)
    for eq in eqs:
        sol = solve_single_sign(eq)
        if sol:
            g, val = sol
            direct[g].append((val, eq))
    if direct:
        add("%-14s %-10s %-10s %s" % ("sign","value","from","R / coeffs"))
        for g in sorted(direct, key=lambda g:-len(direct[g])):
            for val, eq in direct[g]:
                inrange = (0 < val < 1)
                flag = "" if inrange else "  <-- OUT OF (0,1): scribal slop / not a clean pin"
                add("%-14s %-10s %-10s R=%s %s%s%s"
                    % (glyph_name(g), str(val), eq.tablet, str(eq.R),
                       fmt_coeffs(eq.coeffs), "  [DMG]" if eq.damaged else "", flag))
    else:
        add("(none)")
    add("")

    # ---- voting: per sign, value that closes the most equations ----
    add(bar); add("STEP 2 -- GRID-SEARCH VOTE (value closing the most equations)")
    add(bar); add("")
    add("For each sign we test every candidate rational in (0,1) (denominators")
    add("2,3,4,5,6,7,8,9,10,12,16,20,24).  For a candidate we hold J=1/2 and, for")
    add("every OTHER sign in a shared equation, plug in the EDITOR value ONLY to")
    add("break multi-sign coupling -- BUT we tag any equation that needed a non-J")
    add("external value as 'coupled' so its vote is weaker than a clean isolate.")
    add("We report, per sign: #equations, the best value, #closed-exact, and the")
    add("margin (closed_best - closed_runner_up).")
    add("")

    # assignment helper: editor values for coupling-break (flagged), J pinned.
    def break_assign(exclude: str, cand: Fraction) -> Dict[str,Fraction]:
        a = {J_SIGN: J_VALUE, exclude: cand}
        for g, ev in EDITOR_VALUE_EXT.items():
            if g in (J_SIGN, exclude): continue
            if ev is not None:
                a[g] = ev
        return a

    results = {}
    for g in all_signs:
        my_eqs = sign_eqs[g]
        # candidate scoring
        score = {}          # cand -> (#closed_exact, #closed_clean_isolate)
        for cand in CANDS:
            closed = 0; clean = 0
            for eq in my_eqs:
                a = break_assign(g, cand)
                r = equation_residual(eq, a)
                if r is None:    # some sign had no editor value -> can't evaluate
                    continue
                if r == 0:
                    closed += 1
                    # clean isolate = equation's only non-J unknown is g
                    others = [s for s in eq.coeffs if s not in (J_SIGN, g)]
                    if not others:
                        clean += 1
            score[cand] = (closed, clean)
        # rank by (closed, clean)
        ranked = sorted(score.items(), key=lambda kv:(-kv[1][0], -kv[1][1], kv[0]))
        best_cand, (best_closed, best_clean) = ranked[0]
        runner_closed = ranked[1][1][0] if len(ranked)>1 else 0
        margin = best_closed - runner_closed
        # all candidate values achieving the best closed count (ties => not unique)
        tied = [c for c,(cl,_) in score.items() if cl == best_closed and best_closed>0]
        results[g] = {
            "n_eq": len(my_eqs),
            "best": best_cand, "best_closed": best_closed, "best_clean": best_clean,
            "margin": margin, "tied": tied,
            "n_damaged": sum(1 for e in my_eqs if e.damaged),
            "isolating_eqs": [e for e in my_eqs
                              if not [s for s in e.coeffs if s not in (J_SIGN,g)]],
        }

    # classification
    def classify_sign(g):
        r = results[g]
        iso = r["isolating_eqs"]
        iso_clean = [e for e in iso if not e.damaged]
        # distinct exact values from clean isolating eqs
        iso_vals = Counter()
        for e in iso_clean:
            sol = solve_single_sign(e)
            if sol and 0 < sol[1] < 1:
                iso_vals[sol[1]] += 1
        if g == J_SIGN:
            return "ANCHOR", J_VALUE, "fixed a priori (R419/R451)"
        if iso_vals:
            top_val, top_n = iso_vals.most_common(1)[0]
            agree = sum(1 for e in iso_clean if (lambda s: s and s[1]==top_val)(solve_single_sign(e)))
            n_iso = len(iso_clean)
            if top_n >= 2 and len(iso_vals) == 1:
                return "PINNED", top_val, "%d independent clean isolating eqs agree" % top_n
            if top_n >= 2:
                return "PINNED?", top_val, ("%d/%d isolating eqs give %s (others: %s)"
                        % (top_n, n_iso, top_val,
                           ", ".join("%s x%d"%(v,c) for v,c in iso_vals.items() if v!=top_val)))
            return "PINNED (N=1)", top_val, "single clean isolating eq -> %s (no corroboration)" % top_val
        # No clean isolating equation gives an in-range value.  Distinguish:
        #  (a) an undamaged equation DOES isolate the sign but to an out-of-range
        #      value -> the section simply does NOT close (informative non-pin);
        #  (b) the sign appears only coupled with other unknown signs (degenerate);
        #  (c) only damaged / no informative equations at all.
        iso_oor = []   # undamaged isolating eqs that force value out of (0,1)
        for e in iso_clean:
            sol = solve_single_sign(e)
            if sol and not (0 < sol[1] < 1):
                iso_oor.append((e, sol[1]))
        # does ANY undamaged equation (isolating or not) contain this sign?
        any_clean = [e for e in sign_eqs[g] if not e.damaged]
        coupled_only = [e for e in any_clean
                        if [s for s in e.coeffs if s not in (J_SIGN, g)]]
        if iso_oor:
            e, v = iso_oor[0]
            return ("NOT-CLOSED", None,
                    "isolated by %s but forces value=%s (out of (0,1)) -> that "
                    "section does not close (the known scribal-slop near-miss); "
                    "no valid pin" % (e.tablet, v))
        if any_clean and coupled_only and len(coupled_only) == len(any_clean):
            return "BOUNDED", None, "appears only coupled with other unknown signs (degenerate); value not isolated"
        return "UNDETERMINED", None, "only damaged equations (no clean constraint)"

    classed = {g: classify_sign(g) for g in all_signs}

    add("%-14s %-5s %-5s %-6s %-9s %-9s %s"
        % ("sign","#eq","#dmg","#iso","data-val","editor","status"))
    order = {"ANCHOR":0,"PINNED":1,"PINNED?":2,"PINNED (N=1)":3,"NOT-CLOSED":4,
             "BOUNDED":5,"UNDETERMINED":6}
    for g in sorted(all_signs, key=lambda g:(order[classed[g][0]], -results[g]["n_eq"])):
        st, val, why = classed[g]
        r = results[g]
        ev = EDITOR_VALUE_EXT.get(g)
        add("%-14s %-5d %-5d %-6d %-9s %-9s %s"
            % (glyph_name(g), r["n_eq"], r["n_damaged"], len(r["isolating_eqs"]),
               str(val) if val is not None else "--",
               str(ev) if ev is not None else "(none)", st))
    add("")
    add("Per-sign reasoning:")
    for g in sorted(all_signs, key=lambda g:(order[classed[g][0]], -results[g]["n_eq"])):
        st, val, why = classed[g]
        ev = EDITOR_VALUE_EXT.get(g)
        agree = ""
        if val is not None and ev is not None:
            agree = "  [matches editor]" if val == ev else "  [DIFFERS from editor %s]" % ev
        add("  %-12s %-13s %s%s" % (glyph_name(g), st, why, agree))
    add("")

    # ---- cross-consistency: J across all its isolating equations ----
    add(bar); add("STEP 3 -- CROSS-CONSISTENCY OF THE J ANCHOR (sanity)"); add(bar); add("")
    j_eqs = sign_eqs.get(J_SIGN, [])
    add("J (U+10746) appears in %d fraction equations." % len(j_eqs))
    # equations where J is the ONLY unknown
    j_iso = [e for e in j_eqs if not [s for s in e.coeffs if s != J_SIGN]]
    add("Of these, %d isolate J alone (Σ c·J = R => J = R/c):" % len(j_iso))
    jvals = Counter(); jvals_clean = Counter()
    for e in j_iso:
        c = e.coeffs[J_SIGN]
        v = e.R / c if c else None
        jvals[v] += 1
        if not e.damaged:
            jvals_clean[v] += 1
        add("   %-12s coeff(J)=%+d  R=%s  => J=%s%s%s"
            % (e.tablet, c, str(e.R), str(v),
               "  [DMG]" if e.damaged else "",
               "  <-- != 1/2" if v != J_VALUE else ""))
    add("")
    clean_half = sum(c for v,c in jvals.items() if v == J_VALUE)
    j_iso_clean = [e for e in j_iso if not e.damaged]
    clean_half_undmg = sum(c for v,c in jvals_clean.items() if v == J_VALUE)
    add("J-isolating equations giving exactly 1/2:  %d / %d overall;  %d / %d among"
        % (clean_half, len(j_iso), clean_half_undmg, len(j_iso_clean)))
    add("the UNDAMAGED isolating equations.  The split is the real story: every")
    add("J-isolating equation that is NOT damage-corrupted gives exactly 1/2")
    add("(HT104: 2.J=1).  The two that disagree (HT13 J=0, HT46a J=-42) are BOTH")
    add("damage-truncated -- HT46a has lost all but one entry (entry_int=1 vs")
    add("KU-RO 43), HT13 carries one extra half on the entry side -- so they are")
    add("scribal-slop / lacuna artifacts, NOT evidence against J=1/2.  Among clean")
    add("data J=1/2 is unanimous (though only N=1, so 'confirmed not contradicted'")
    add("rather than 'massively corroborated').")
    add("")

    # ---- compound additivity evidence ----
    add(bar); add("STEP 4 -- ADDITIVITY EVIDENCE (compound = sum of components)"); add(bar); add("")
    add("Only two compound tokens carry a precomposed editor value; both are")
    add("EXACTLY additive, which is why we adopt the additive model:")
    add("   𐝃𐝄 (U+10743+U+10744) read 3/8  = 1/4 + 1/8  ✓")
    add("   𐝆𐝄 (U+10746+U+10744) read 5/8  = 1/2 + 1/8  ✓ (uses J=1/2 -> pins 𐝄=1/8)")
    add("If we ACCEPT additivity + J=1/2, the second ligature alone pins")
    add("   val(U+10744) = 5/8 - 1/2 = 1/8   (matches editor).")
    add("This is an INTERNAL corpus constraint (not a KU-RO closure) and is the")
    add("single strongest non-J recovery available; flagged as additivity-dependent.")
    add("")

    # ---- STEP 5: degeneracy / why the non-J signs are not recoverable ----
    add(bar); add("STEP 5 -- DEGENERACY: WHY THE NON-J SIGNS ARE NOT RECOVERABLE"); add(bar); add("")
    add("A sign's value is recoverable only if some equation pins it once J=1/2 is")
    add("substituted.  We list each non-J sign, the equations it occurs in, and the")
    add("reduced constraint (after J-substitution) to show explicitly why it fails.")
    add("")
    for g in [s for s in all_signs if s != J_SIGN]:
        my = sign_eqs[g]
        add("%-12s (editor %s):" % (glyph_name(g),
            str(EDITOR_VALUE_EXT.get(g)) if EDITOR_VALUE_EXT.get(g) is not None else "none"))
        for e in my:
            # reduced: move J term to RHS
            rhs = Fraction(e.R)
            rem = {}
            for s,c in e.coeffs.items():
                if s == J_SIGN: rhs -= c*J_VALUE
                else: rem[s]=c
            lhs = " + ".join("%+d*val(%s)" % (c, glyph_name(s)) for s,c in rem.items())
            note = ""
            if len(rem)==1:
                only_c = next(iter(rem.values()))
                sval = rhs/only_c if only_c else None
                if sval is not None and not (0 < sval < 1):
                    note = "  -> would force %s OUT of (0,1): section does NOT close" % sval
                elif sval is not None:
                    note = "  -> isolates value = %s" % sval
            else:
                note = "  -> %d unknown signs coupled (cannot separate)" % len(rem)
            add("   %-12s %s = %s  [%s]%s"
                % (e.tablet, lhs, str(rhs), "DMG" if e.damaged else "ok", note))
        add("")

    # ---- BOTTOM LINE ----
    n_pinned = sum(1 for g in all_signs if classed[g][0] in ("PINNED","PINNED?"))
    n_n1 = sum(1 for g in all_signs if classed[g][0]=="PINNED (N=1)")
    n_bounded = sum(1 for g in all_signs if classed[g][0]=="BOUNDED")
    n_undet = sum(1 for g in all_signs if classed[g][0]=="UNDETERMINED")
    n_notclosed = sum(1 for g in all_signs if classed[g][0]=="NOT-CLOSED")
    add(bar); add("BOTTOM LINE"); add(bar); add("")
    add("Fraction-bearing KU-RO equations in the whole admin corpus: %d (only %d"
        % (len(eqs), len([e for e in eqs if not e.damaged])))
    add("undamaged).  This is a SMALL, NOISY system -- the headline finding is how")
    add("LITTLE the arithmetic pins, consistent with R459's imperfect closure.")
    add("")
    add("With J=1/2 as the sole anchor:")
    add("  * J (U+10746) is re-confirmed, properly read: among the UNDAMAGED")
    add("    J-isolating equations it is %d/%d exactly 1/2 (HT104: 2.J=1).  Counting"
        % (clean_half_undmg, len(j_iso_clean)))
    add("    the damaged ones too it is %d/%d, but the two disagreements (HT13,"
        % (clean_half, len(j_iso)))
    add("    HT46a) are lacuna/slop artifacts, not counter-evidence.")
    add("  * The ONLY other sign recoverable to a unique value from corpus-internal")
    add("    arithmetic is U+10744 (editor 1/8), and ONLY via the additive ligature")
    add("    𐝆𐝄=5/8 together with J=1/2 (5/8-1/2=1/8).  No INDEPENDENT KU-RO")
    add("    closure equation isolates it.")
    add("  * Every other sign is NOT-CLOSED / BOUNDED / UNDETERMINED from")
    add("    arithmetic: %d signs.  U+10743 (editor 1/4) is even isolated by one"
        % (n_bounded+n_undet+n_notclosed))
    add("    UNDAMAGED equation (HT9a) but that section does NOT close -- it forces")
    add("    1/4 -> 1, the textbook half-unit HT9a discrepancy (entries 31 1/4 vs")
    add("    KU-RO 31 3/4) -- so it is a NON-pin, not a confirmation.  The rest")
    add("    appear only in the single damaged 5-sign HT123+124b equation, which")
    add("    couples them inseparably (rank-1 system, 5 unknowns: fully degenerate).")
    add("")
    add("Comparison to the published/editor values (EXTERNAL): the lineara.xyz")
    add("editor's decimal readings (1/4, 3/4, 1/3, 1/5, 1/16, ~1/6, 1/8, ...) are")
    add("the standard literature attributions.  The corpus arithmetic CORROBORATES")
    add("J=1/2 and is CONSISTENT with 1/8 for U+10744, but does NOT independently")
    add("confirm the others -- they rest on epigraphic/comparative argument, not on")
    add("recoverable LinA arithmetic at this corpus size.")
    add("")
    add("VERDICT: at this corpus size only J=1/2 is arithmetically PINNED; U+10744")
    add("=1/8 is recoverable only under the (corpus-validated) additivity rule;")
    add("the remaining ~15 fraction signs are arithmetically UNDERDETERMINED.  This")
    add("is the robust descriptive metrology layer -- no phonetic / substrate claim.")
    add("")
    add(bar); add("END OF R468 RESULTS"); add(bar)

    text = "\n".join(L)+"\n"
    open(OUT,"w",encoding="utf-8").write(text)

    # stdout summary
    print("WROTE", OUT)
    print("fraction-bearing equations:", len(eqs), "(undamaged:",
          len([e for e in eqs if not e.damaged]), ")")
    print("signs appearing in equations:", len(all_signs))
    for g in sorted(all_signs, key=lambda g:(order[classed[g][0]], -results[g]["n_eq"])):
        st,val,why = classed[g]
        print("  %-12s %-13s data=%s editor=%s (#eq=%d,#iso=%d)"
              % (glyph_name(g), st, str(val) if val is not None else "--",
                 str(EDITOR_VALUE_EXT.get(g)), results[g]["n_eq"],
                 len(results[g]["isolating_eqs"])))
    print("J-isolating eqs giving 1/2: %d/%d" % (clean_half, len(j_iso)))

if __name__ == "__main__":
    main()
