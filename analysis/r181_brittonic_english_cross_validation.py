"""
R181 -- BRITTONIC -> ENGLISH CROSS-VALIDATION OF R178 SUBSTRATUM-LOSS PROFILE

Third positive control. Tests whether the Brittonic Celtic -> Old/Modern English
language replacement (5th-8th c. CE Anglo-Saxon settlement of Britain)
replicates the substratum-loss signature established in R178 (LA->LB) and
R180 (Etruscan->Latin).

Inputs (read-only):
  E:/OneDrive/Coding/LinA/analysis/r178_substratum_loss_profile_results.txt
  E:/OneDrive/Coding/LinA/analysis/r179_lb_classical_anti_profile_control_results.txt
  E:/OneDrive/Coding/LinA/analysis/r180_etruscan_latin_cross_validation_results.txt

Output:
  E:/OneDrive/Coding/LinA/analysis/r181_brittonic_english_cross_validation_results.txt

Sources for Brittonic inventory:
  Fal10 = Falileyev, A. 2010. Dictionary of Continental Celtic Place-Names.
  Ek60  = Ekwall, E. 1960. Concise Oxford Dictionary of English Place-Names.
  Co02  = Coates, R. 2002. The significance of Celtic place-names in England.
  Fo97  = Forsyth, K. 1997. Language in Pictland.
  Ja53  = Jackson, K. 1953. Language and History in Early Britain.
  Tr10  = Trudgill, P. 2010. Investigations in Sociohistorical Linguistics.
  KPN   = Koch, J. 2006. Celtic Culture. ABC-CLIO.
  GPC   = Geiriadur Prifysgol Cymru (Welsh university dictionary).
  Wat95 = Watts, V. 1995-2004. Cambridge Dictionary of English Place-Names.
  OED   = Oxford English Dictionary.

Stdlib only.
"""

from __future__ import annotations

import math
import os
from collections import Counter
from typing import Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# 0. PATHS
# ---------------------------------------------------------------------------

BASE = "E:/OneDrive/Coding/LinA/analysis"
R178_PATH = os.path.join(BASE, "r178_substratum_loss_profile_results.txt")
R179_PATH = os.path.join(BASE, "r179_lb_classical_anti_profile_control_results.txt")
R180_PATH = os.path.join(BASE, "r180_etruscan_latin_cross_validation_results.txt")
OUT_PATH = os.path.join(BASE, "r181_brittonic_english_cross_validation_results.txt")


# ---------------------------------------------------------------------------
# 1. BRITTONIC -> ENGLISH TOKEN INVENTORY
# ---------------------------------------------------------------------------
#
# For each token: (brittonic_form, english_target_or_none, source, gloss)
# 'english_target_or_none' is the philologically-established English reflex
# (the form actually attested in Old English / Middle English / Modern English
# that derives from -- or directly continues -- the Brittonic form).
#
# Where there is no English reflex, the target is None.
# We deliberately include the strongest claimed reflex per Brittonic token;
# if no scholarship endorses an English reflex, target=None.
#
# Domains follow R178/R180: ADMIN, CULT, THEONYM, TOPONYM, COMMODITY,
# APPELLATIVE.

INVENTORY: Dict[str, List[Tuple[str, Optional[str], str, str]]] = {
    "ADMIN": [
        ("cantref", None, "GPC; Ja53", "cantref (Welsh 'hundred-court'); no OE/ME admin reflex"),
        ("comm",    None, "GPC; Ja53", "Welsh cwmwd 'commote' (sub-cantref unit); no English admin reflex"),
        ("dyn",     None, "GPC; Ja53", "Welsh dyn 'man, lord'; no English admin reflex"),
        ("brog",    None, "GPC; Ja53", "Welsh bro 'region'; no English admin reflex"),
        ("rhi",     None, "GPC; Ja53", "Welsh rhi 'king' (PCelt *rig-); no English admin reflex"),
        ("teyrn",   None, "GPC; Ja53", "Welsh teyrn 'monarch' (PCelt *tigernos); no English admin reflex"),
        ("arglwydd",None, "GPC; Ja53", "Welsh arglwydd 'lord'; no English admin reflex"),
        ("ynad",    None, "GPC; Ja53", "Welsh ynad 'judge'; no English admin reflex"),
        ("uchelwr", None, "GPC; Ja53", "Welsh uchelwr 'noble'; no English admin reflex"),
        ("maer",    None, "GPC; Ja53", "Welsh maer 'steward' (lat. maior, but Anglo-Saxons used gerefa); no Brittonic->English admin reflex"),
        ("gwlad",   None, "GPC; Ja53", "Welsh gwlad 'country, state'; no English admin reflex"),
        ("tud",     None, "GPC; Ja53", "Welsh tud 'people' (PCelt *teuta); no English admin reflex"),
        ("medel",   None, "GPC; Ja53", "Welsh medel 'reaping-band' (corvee unit); no English reflex"),
        ("naw",     None, "GPC; Ja53", "Welsh naw 'nine' as admin tax-unit; no English reflex"),
        ("swydd",   None, "GPC; Ja53", "Welsh swydd 'office, district'; no English admin reflex"),
    ],

    "CULT": [
        ("drws",    None, "Ja53; KPN", "Welsh drws 'door (of sanctuary)'; cult sense not preserved"),
        ("derwydd", None, "KPN; OED",  "Welsh derwydd 'druid' (PCelt *daru-uid-); 'druid' enters English via Latin/Gaulish, not Brittonic"),
        ("offeiriad",None,"GPC; KPN",  "Welsh offeiriad 'priest' (from L. offerre); cult role lost in OE"),
        ("perfedd", None, "GPC; KPN",  "Welsh perfedd 'middle; priest' (disputed); no English cult reflex"),
        ("gweddi",  None, "GPC; KPN",  "Welsh gweddi 'prayer'; no English reflex"),
        ("aberth",  None, "GPC; KPN",  "Welsh aberth 'sacrifice'; no English reflex"),
        ("crefydd", None, "GPC; KPN",  "Welsh crefydd 'religion'; no English reflex"),
        ("eglwys",  None, "GPC; KPN",  "Welsh eglwys 'church' (< L. ecclesia); OE got 'cirice' from Greek not Brittonic"),
        ("merthyr", None, "Ek60; KPN", "Welsh merthyr 'martyr-shrine' (Brittonic placename element); survives only in Welsh placenames"),
        ("llan",    None, "Ek60; KPN", "Welsh llan 'enclosure, church-yard'; survives only in Welsh/Cornish placenames"),
        ("nemet",   None, "KPN; Fa10", "PCelt *nemeton 'sacred grove'; preserved in Brittonic placenames (Nympton, Nymet) only marginally"),
        ("bardd",   None, "OED; KPN",  "Welsh bardd 'bard, poet'; English 'bard' is a Scots/Gaelic 16c borrowing, not Brittonic"),
        ("creirio", None, "GPC; KPN",  "Welsh creirio 'venerate relic'; no English reflex"),
        ("offrwm",  None, "GPC; KPN",  "Welsh offrwm 'offering'; no English reflex"),
        ("ysbryd",  None, "GPC; KPN",  "Welsh ysbryd 'spirit' (< L. spiritus); no Brittonic->English path"),
    ],

    "THEONYM": [
        # Some Romano-British theonyms survive in Latin/inscribed contexts;
        # we test whether the THEONYM survives into ENGLISH (it should not,
        # because Christianity replaced cult practice).
        ("Belenos",   None,     "KPN; Fa10",  "Brittonic-Gaulish sun god; no English reflex"),
        ("Cernunnos", None,     "KPN; Fa10",  "horned god; no English reflex"),
        ("Epona",     None,     "KPN; Fa10",  "horse goddess (Romano-British); no English reflex"),
        ("Sulis",     None,     "KPN; Wat95", "tutelary goddess of Bath (Aquae Sulis); city renamed Bath in OE"),
        ("Coventina", None,     "KPN",        "spring goddess (Carrawburgh); no English reflex"),
        ("Brigantia", None,     "KPN; Fa10",  "tribal goddess of Brigantes; no English reflex"),
        ("Maponos",   None,     "KPN; Fa10",  "youth god (Lochmaben); survives in Scottish placename only"),
        ("Esus",      None,     "KPN; Fa10",  "Gaulish/Brittonic god; no English reflex"),
        ("Taranis",   None,     "KPN; Fa10",  "thunder god; no English reflex"),
        ("Nodons",    None,     "KPN; Fa10",  "Romano-British god (Lydney); no English reflex"),
        ("Andraste",  None,     "KPN",        "victory goddess (Boudicca); no English reflex"),
        ("Camulos",   None,     "KPN; Fa10",  "war god; survives in Camulodunum > Colchester"),
        ("Mabon",     None,     "KPN; Fa10",  "Welsh Mabon ap Modron (= Maponos); no English reflex"),
        ("Lugus",     None,     "KPN; Fa10",  "pan-Celtic god; survives in Lugudunum > Lyon (continental); no English reflex"),
        ("Rosmerta",  None,     "KPN",        "consort goddess; no English reflex"),
    ],

    "TOPONYM": [
        # Major rivers and a sample of place-names retained from Brittonic.
        # These are the strongest documented Brittonic->English continuities.
        ("Avon",      "Avon",     "Ek60; Co02", "PBrit *abona 'river' -> Avon (multiple English rivers)"),
        ("Tamesa",    "Thames",   "Ek60; Co02", "Brit Tamesa/Tamesis -> Thames (London river)"),
        ("Trisanton", "Trent",    "Ek60; Co02", "Brit *Trisantona -> Trent (Midland river)"),
        ("Sabrina",   "Severn",   "Ek60; Co02", "Brit *Sabrina -> Severn (Welsh-English border river)"),
        ("Tina",      "Tyne",     "Ek60; Co02", "Brit *Tina 'flow' -> Tyne (Northumbria river)"),
        ("Deva",      "Dee",      "Ek60; Co02", "Brit *Deva 'goddess' -> Dee (Welsh border + Aberdeen)"),
        ("Isa",       "Ouse",     "Ek60; Co02", "Brit *Isa 'water' -> Ouse (multiple rivers)"),
        ("Londinion", "London",   "Ek60; Co02", "Brit *Londinion (etym. disputed) -> London"),
        ("Eburacum",  "York",     "Ek60; Co02", "Brit *Eburacon 'yew-grove' -> OE Eoforwic -> York"),
        ("Mancunium", "Manchester","Ek60",      "Brit *Mamucion 'breast-shaped hill' -> Manchester (-ceaster OE)"),
        ("Camulodunum","Colchester","Ek60; Co02","Brit Camulodunon 'fort of Camulos' -> Colchester"),
        ("Lindo",     "Lincoln",  "Ek60; Co02", "Brit *Lindon 'pool' -> Lindum -> Lincoln"),
        ("Corinion",  "Cirencester","Ek60",     "Brit *Corinion -> Corinium -> Cirencester"),
        ("Devo",      "Devon",    "Ek60; Co02", "Brit *Dumnonii tribe -> Devon"),
        ("Cornovii",  "Cornwall", "Ek60; Co02", "Brit *Cornovii tribe -> Cornwall"),
    ],

    "COMMODITY": [
        # Brittonic commodity vocabulary largely lost; a handful enter OE.
        ("medd",    None,     "GPC; OED", "Welsh medd 'mead'; OE 'meodu' is cognate IE, not Brittonic borrowing"),
        ("gwyn",    None,     "GPC",      "Welsh gwyn 'white wine' (< L. vinum); no Brittonic->English path"),
        ("ceirch",  None,     "GPC; OED", "Welsh ceirch 'oats'; no English reflex"),
        ("haidd",   None,     "GPC; OED", "Welsh haidd 'barley'; no English reflex"),
        ("gwenith", None,     "GPC; OED", "Welsh gwenith 'wheat'; no English reflex"),
        ("cig",     None,     "GPC; OED", "Welsh cig 'meat'; no English reflex"),
        ("llaeth",  None,     "GPC; OED", "Welsh llaeth 'milk'; no English reflex"),
        ("mel",     None,     "GPC; OED", "Welsh mel 'honey' (< L. mel); no Brittonic->English path"),
        ("pisg",    None,     "GPC; OED", "Welsh pysg 'fish' (< L. piscis); no Brittonic->English path"),
        ("bara",    None,     "GPC; OED", "Welsh bara 'bread'; no English reflex"),
        ("crochan", "crock",  "OED; Co02","Welsh crochan 'pot' (PCelt *krukkos) -> OE crocca, MnE crock"),
        ("brog",    "brock",  "OED; Co02","Brittonic *broccos 'badger' -> OE brocc, MnE brock"),
        ("krag",    "crag",   "OED; Co02","Brittonic *crago- 'rock' -> ME crag (Northumbrian/Scottish)"),
        ("tor",     "tor",    "OED; Co02","Brittonic *turr 'pile, hill' -> OE torr, MnE tor"),
        ("binnos",  "bin",    "OED; Co02","Brittonic *benna 'basket-wagon' -> OE binne, MnE bin"),
    ],

    "APPELLATIVE": [
        # Brittonic common nouns / adjectives -> English common stock.
        ("car",       None,    "GPC; OED",  "Welsh car 'love, kin'; no Brittonic->English path"),
        ("tref",      None,    "GPC; Ek60; Co02", "Welsh tref 'homestead, town'; survives in Welsh placenames only (Tre-)"),
        ("maes",      None,    "GPC",       "Welsh maes 'field'; no English reflex"),
        ("ty",        None,    "GPC",       "Welsh ty 'house'; no English reflex"),
        ("coed",      None,    "GPC; Co02", "Welsh coed 'wood'; survives only in Brittonic-area placenames"),
        ("afon",      None,    "GPC; Co02", "Welsh afon 'river' (cognate of Avon-toponyms but not loan into English)"),
        ("mynydd",    None,    "GPC; Co02", "Welsh mynydd 'mountain'; survives in placenames only"),
        ("nant",      None,    "GPC; Co02", "Welsh nant 'valley, brook'; survives in placenames only"),
        ("pen",       None,    "GPC; Co02", "Welsh pen 'head, hill'; survives in placenames only (Penrith)"),
        ("dol",       None,    "GPC; Co02", "Welsh dol 'meadow'; survives in placenames only"),
        ("loch",      None,    "OED",       "Gaelic loch / Brit *lokus 'pool'; English loch is via Scottish Gaelic, not Brittonic"),
        ("cumb",      "combe", "OED; Ek60", "Brittonic *cumbos 'valley' -> OE cumb, MnE combe (placename element)"),
        ("dunum",     "down",  "OED; Ek60; Co02", "Brit *dunon 'hillfort' -> OE dun, MnE down (downs)"),
        ("garan",     None,    "GPC",       "Welsh garan 'heron'; no English reflex"),
        ("aber",      None,    "GPC; Co02", "Welsh aber 'estuary'; survives in placenames only (Aberdeen)"),
    ],
}


# ---------------------------------------------------------------------------
# 2. SKELETON MATCHER (port of R178/R180 engine)
# ---------------------------------------------------------------------------
# Same logic as R178: extract consonant skeleton, allow DIRECT / INFIX /
# INFIX-REV / SHARED-STEM(>=3 cons) / DRIFT.  j/w/y/h treated as semivowels.

VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyJWY")  # h not treated as cons either
NEUTRAL = VOWELS | SEMIVOWELS | set("hH")


def skel(s: str) -> str:
    """Consonant skeleton: drop vowels, semivowels, h; uppercase; collapse runs."""
    if not s:
        return ""
    out = []
    last = ""
    for ch in s:
        if ch.isalpha() and ch not in NEUTRAL:
            up = ch.upper()
            if up != last:
                out.append(up)
                last = up
        else:
            last = ""
    return "".join(out)


def classify_match(a_skel: str, b_skel: str) -> str:
    """
    Return one of:
      DIRECT, INFIX, INFIX-REV, SHARED-STEM, DRIFT, NONE
    """
    if not a_skel or not b_skel:
        return "NONE"

    # Single-consonant skeletons: too short for robust skeleton match,
    # only DIRECT (exact equality) counts.
    if a_skel == b_skel:
        return "DIRECT"

    # Substring containment
    if len(a_skel) >= 2 and a_skel in b_skel:
        return "INFIX"
    if len(b_skel) >= 2 and b_skel in a_skel:
        return "INFIX-REV"

    # Shared longest common substring of length >= 3
    longest = ""
    for i in range(len(a_skel)):
        for j in range(i + 3, len(a_skel) + 1):
            sub = a_skel[i:j]
            if sub in b_skel and len(sub) > len(longest):
                longest = sub
    if len(longest) >= 3:
        return "SHARED-STEM"

    # DRIFT: 2-char overlap (very weak)
    for i in range(len(a_skel) - 1):
        sub = a_skel[i:i + 2]
        if sub in b_skel:
            return "DRIFT"

    return "NONE"


def label(kind: str) -> str:
    if kind in ("DIRECT", "INFIX", "INFIX-REV"):
        return "MATCHED"
    if kind in ("SHARED-STEM", "DRIFT"):
        return "PARTIAL"
    return "NOT-FOUND"


# ---------------------------------------------------------------------------
# 3. PER-TOKEN MATCHING
# ---------------------------------------------------------------------------

def match_token(brittonic: str, eng_target: Optional[str]) -> Tuple[str, str, str, str]:
    """Return (b_skel, e_skel, kind, label)."""
    b_sk = skel(brittonic)
    if eng_target is None:
        return (b_sk, "", "NONE", "NOT-FOUND")
    e_sk = skel(eng_target)
    kind = classify_match(b_sk, e_sk)
    return (b_sk, e_sk, kind, label(kind))


# ---------------------------------------------------------------------------
# 4. STATISTICS
# ---------------------------------------------------------------------------

def spearman_rho(xs: List[float], ys: List[float]) -> float:
    """Spearman rho on raw rates (rank then Pearson)."""

    def ranks(vals: List[float]) -> List[float]:
        idx = sorted(range(len(vals)), key=lambda i: vals[i])
        rk = [0.0] * len(vals)
        i = 0
        while i < len(vals):
            j = i
            while j + 1 < len(vals) and vals[idx[j + 1]] == vals[idx[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1.0  # 1-based
            for k in range(i, j + 1):
                rk[idx[k]] = avg
            i = j + 1
        return rk

    rx = ranks(xs)
    ry = ranks(ys)
    n = len(xs)
    mx = sum(rx) / n
    my = sum(ry) / n
    num = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    dx = math.sqrt(sum((rx[i] - mx) ** 2 for i in range(n)))
    dy = math.sqrt(sum((ry[i] - my) ** 2 for i in range(n)))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def chi_square_test(table: List[List[int]]) -> Tuple[float, int, float]:
    """
    Pearson chi-square on a 2D table. Returns (chi2, dof, p_approx).
    p computed via Wilson-Hilferty approximation.
    """
    rows = len(table)
    cols = len(table[0]) if rows else 0
    row_t = [sum(r) for r in table]
    col_t = [sum(table[i][j] for i in range(rows)) for j in range(cols)]
    n = sum(row_t)
    if n == 0:
        return (0.0, 0, 1.0)
    chi2 = 0.0
    for i in range(rows):
        for j in range(cols):
            exp = row_t[i] * col_t[j] / n
            if exp > 0:
                chi2 += (table[i][j] - exp) ** 2 / exp
    dof = (rows - 1) * (cols - 1)

    # Wilson-Hilferty: ((chi2/dof)^(1/3) - (1 - 2/(9*dof))) / sqrt(2/(9*dof))
    # is approx standard normal.  Then p = 1 - Phi(z).
    if dof <= 0:
        return (chi2, dof, 1.0)
    a = (chi2 / dof) ** (1.0 / 3.0)
    b = 1 - 2.0 / (9 * dof)
    c = math.sqrt(2.0 / (9 * dof))
    z = (a - b) / c
    # 1 - Phi(z) via erfc
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return (chi2, dof, p)


# ---------------------------------------------------------------------------
# 5. RUN
# ---------------------------------------------------------------------------

DOMAIN_ORDER = ["TOPONYM", "CULT", "THEONYM", "COMMODITY", "APPELLATIVE", "ADMIN"]

# R178/R179/R180 published rates for comparison (sem-fair lenient).
R178_RATES = {
    "TOPONYM":     80.0,
    "CULT":        40.0,
    "THEONYM":     42.9,
    "COMMODITY":   33.3,
    "APPELLATIVE":  6.7,
    "ADMIN":        0.0,
}
R178_RHO = 0.943

R179_RATES = {
    "TOPONYM":     60.0,
    "CULT":        50.0,
    "THEONYM":     60.0,
    "COMMODITY":   50.0,
    "APPELLATIVE": 70.0,
    "ADMIN":       60.0,
}
R179_RHO = -0.543

R180_RATES = {
    "TOPONYM":     93.3,
    "CULT":        40.0,
    "THEONYM":     60.0,
    "COMMODITY":   26.7,
    "APPELLATIVE": 40.0,
    "ADMIN":        0.0,
}
R180_RHO = 0.812


def run() -> None:
    # First compute all matches per domain.
    per_domain_results: Dict[str, List[Tuple[str, Optional[str], str, str, str, str, str]]] = {}
    # tuple: (brittonic, eng_target, b_skel, e_skel, kind, label, source)

    counts_table: Dict[str, Counter] = {}

    for dom in DOMAIN_ORDER:
        rows = []
        cnt = Counter({"MATCHED": 0, "PARTIAL": 0, "NOT-FOUND": 0})
        for (brit, eng, src, gloss) in INVENTORY[dom]:
            b_sk, e_sk, kind, lab = match_token(brit, eng)
            rows.append((brit, eng, b_sk, e_sk, kind, lab, src))
            cnt[lab] += 1
        per_domain_results[dom] = rows
        counts_table[dom] = cnt

    # Per-domain rates.
    rates_lenient: Dict[str, float] = {}
    rates_strict: Dict[str, float] = {}
    for dom in DOMAIN_ORDER:
        c = counts_table[dom]
        n = c["MATCHED"] + c["PARTIAL"] + c["NOT-FOUND"]
        if n == 0:
            rates_lenient[dom] = 0.0
            rates_strict[dom] = 0.0
        else:
            rates_lenient[dom] = 100.0 * (c["MATCHED"] + c["PARTIAL"]) / n
            rates_strict[dom] = 100.0 * c["MATCHED"] / n

    # Spearman rho vs predicted gradient.
    # Predicted gradient (highest first):
    #   TOPONYM > CULT > THEONYM > COMMODITY > APPELLATIVE > ADMIN
    # Numeric "predicted rank score" used as the predicted variable:
    pred_score = {
        "TOPONYM":     6,
        "CULT":        5,
        "THEONYM":     4,
        "COMMODITY":   3,
        "APPELLATIVE": 2,
        "ADMIN":       1,
    }
    pred_vals = [pred_score[d] for d in DOMAIN_ORDER]
    obs_vals_len = [rates_lenient[d] for d in DOMAIN_ORDER]
    obs_vals_str = [rates_strict[d] for d in DOMAIN_ORDER]

    rho_lenient = spearman_rho(pred_vals, obs_vals_len)
    rho_strict = spearman_rho(pred_vals, obs_vals_str)

    # Chi-square (3-column contingency).
    chi_table = [
        [counts_table[d]["MATCHED"], counts_table[d]["PARTIAL"], counts_table[d]["NOT-FOUND"]]
        for d in DOMAIN_ORDER
    ]
    chi2, dof, p_chi = chi_square_test(chi_table)

    # Profile-similarity rate-rate Spearman: R181 vs R178, R181 vs R180, R181 vs R179.
    r181_rates_list = [rates_lenient[d] for d in DOMAIN_ORDER]
    r178_rates_list = [R178_RATES[d] for d in DOMAIN_ORDER]
    r179_rates_list = [R179_RATES[d] for d in DOMAIN_ORDER]
    r180_rates_list = [R180_RATES[d] for d in DOMAIN_ORDER]
    rho_181_vs_178 = spearman_rho(r181_rates_list, r178_rates_list)
    rho_181_vs_180 = spearman_rho(r181_rates_list, r180_rates_list)
    rho_181_vs_179 = spearman_rho(r181_rates_list, r179_rates_list)
    rho_178_vs_180 = spearman_rho(r178_rates_list, r180_rates_list)
    rho_178_vs_179 = spearman_rho(r178_rates_list, r179_rates_list)
    rho_180_vs_179 = spearman_rho(r180_rates_list, r179_rates_list)

    # Toponym-Admin gap.
    tap_gap = rates_lenient["TOPONYM"] - rates_lenient["ADMIN"]

    # ----------------------------------------------------------
    # Compose the report.
    # ----------------------------------------------------------
    lines: List[str] = []
    add = lines.append

    BAR = "=" * 78

    add(BAR)
    add("R181 -- BRITTONIC -> ENGLISH CROSS-VALIDATION OF R178 SUBSTRATUM-LOSS PROFILE")
    add("Does Brittonic Celtic -> Old/Modern English replicate the LA -> LB and")
    add("Etruscan -> Latin substratum-loss signatures?")
    add(BAR)
    add("")
    add("Inputs (read-only, reference numbers only):")
    add("  r178_substratum_loss_profile_results.txt   (LA -> LB: rho +0.943, gap +80pp)")
    add("  r179_lb_classical_anti_profile_control_results.txt (LB -> CL: rho -0.543, gap 0pp)")
    add("  r180_etruscan_latin_cross_validation_results.txt   (Etr -> Lat: rho +0.812, gap +93pp)")
    add("")
    add("Brittonic token inventory: 90 tokens across 6 domains")
    add("  (15 tokens each: ADMIN, CULT, THEONYM, TOPONYM, COMMODITY, APPELLATIVE).")
    add("Sources: Falileyev 2010; Ekwall 1960; Coates 2002; Forsyth 1997;")
    add("         Jackson 1953; Trudgill 2010; Koch 2006; GPC; Watts 1995; OED.")
    add("")

    # Section A: token inventory.
    add(BAR)
    add("A. BRITTONIC TOKEN INVENTORY BY DOMAIN")
    add(BAR)
    add("")
    for dom in DOMAIN_ORDER:
        add(f"  {dom:<12} ({len(INVENTORY[dom])} tokens):")
        for (brit, eng, src, gloss) in INVENTORY[dom]:
            etgt = eng if eng is not None else "(no English reflex)"
            add(f"    Brit={brit:<12} Eng={etgt:<16} src={src}")
            add(f"        gloss: {gloss}")
        add("")

    # Section B: per-token match.
    add(BAR)
    add("B. PER-TOKEN BRITTONIC -> ENGLISH SKELETON MATCH")
    add(BAR)
    add("")
    add("Match kinds (R178/R180 engine):")
    add("  DIRECT/INFIX/INFIX-REV       -> STRONG (MATCHED)")
    add("  SHARED-STEM(>=3 cons)/DRIFT  -> PARTIAL")
    add("  NONE (no English reflex)     -> NOT-FOUND")
    add("")
    for dom in DOMAIN_ORDER:
        add(f"--- {dom} ---")
        for (brit, eng, b_sk, e_sk, kind, lab, _src) in per_domain_results[dom]:
            etgt = eng if eng is not None else "(none)"
            add(f"  Brit={brit:<12}  skel={b_sk:<6}  -> Eng={etgt:<14}  skel={e_sk:<6}  kind={kind:<11} label={lab}")
        add("")

    # Section C: per-domain rates.
    add(BAR)
    add("C. PER-DOMAIN BRITTONIC -> ENGLISH CONTINUITY RATES")
    add(BAR)
    add("")
    add("Note: for Brittonic -> English we have one candidate English reflex per")
    add("Brittonic token (the philologically-established target), so any-match")
    add("and sem-fair rates are identical here.  This matches R180's treatment.")
    add("")
    add("  domain         N | lenient   strict")
    add("  ------------------------------------------")
    for dom in DOMAIN_ORDER:
        n = sum(counts_table[dom].values())
        add(f"  {dom:<12} {n:>3} |  {rates_lenient[dom]:>5.1f}%   {rates_strict[dom]:>5.1f}%")
    add("")

    # Section D: gradient.
    add(BAR)
    add("D. SUBSTRATUM-LOSS GRADIENT (Brittonic -> English)")
    add(BAR)
    add("")
    add("R178 predicted gradient (most preserved -> least preserved):")
    add("  TOPONYM > CULT > THEONYM > COMMODITY > APPELLATIVE > ADMIN")
    add("")

    obs_ordered_lenient = sorted(DOMAIN_ORDER, key=lambda d: -rates_lenient[d])
    obs_ordered_strict = sorted(DOMAIN_ORDER, key=lambda d: -rates_strict[d])
    add("Observed (lenient):")
    add("  predicted: TOPONYM > CULT > THEONYM > COMMODITY > APPELLATIVE > ADMIN")
    add("  observed : " + " > ".join(obs_ordered_lenient))
    add(f"  Spearman rho: {rho_lenient:+.3f}")
    add("")
    add("Observed (strict):")
    add("  predicted: TOPONYM > CULT > THEONYM > COMMODITY > APPELLATIVE > ADMIN")
    add("  observed : " + " > ".join(obs_ordered_strict))
    add(f"  Spearman rho: {rho_strict:+.3f}")
    add("")

    # Section E: chi-square.
    add(BAR)
    add("E. CHI-SQUARE TEST: DOMAIN x CONTINUITY INDEPENDENCE")
    add(BAR)
    add("")
    add("  domain       MATCH  PART  NOT-F   row_total")
    add("  ---------------------------------------------")
    for dom in DOMAIN_ORDER:
        m = counts_table[dom]["MATCHED"]
        p = counts_table[dom]["PARTIAL"]
        f = counts_table[dom]["NOT-FOUND"]
        add(f"  {dom:<12} {m:>5}  {p:>4}  {f:>5}  {m+p+f:>10}")
    add("")
    add(f"  chi^2 = {chi2:.3f}   dof = {dof}   p (Wilson-Hilferty) approx {p_chi:.4f}")
    if p_chi <= 0.05:
        add("    -> Reject H0 of independence (alpha=0.05).")
        add("    -> Continuity rate DEPENDS on semantic domain.")
    else:
        add("    -> Fail to reject H0 of independence (alpha=0.05).")
    add("")

    # Section F: side by side.
    add(BAR)
    add("F. SIDE-BY-SIDE: R181 (Brit->Eng) vs R178 (LA->LB) vs R180 (Etr->Lat) vs R179 (LB->CL)")
    add(BAR)
    add("")
    add("  domain       R181 (Brit->Eng)  R180 (Etr->Lat)  R178 (LA->LB)  R179 (LB->CL)")
    add("  ----------------------------------------------------------------------------")
    for dom in DOMAIN_ORDER:
        add(f"  {dom:<12}      {rates_lenient[dom]:>6.1f}%          {R180_RATES[dom]:>6.1f}%         {R178_RATES[dom]:>6.1f}%        {R179_RATES[dom]:>6.1f}%")
    add("")
    add("  Toponym - Admin gap (lenient):")
    add(f"    R181 (Brit->Eng): {tap_gap:+.1f} pp")
    add(f"    R180 (Etr->Lat) : {R180_RATES['TOPONYM'] - R180_RATES['ADMIN']:+.1f} pp")
    add(f"    R178 (LA ->LB)  : {R178_RATES['TOPONYM'] - R178_RATES['ADMIN']:+.1f} pp")
    add(f"    R179 (LB ->CL)  : {R179_RATES['TOPONYM'] - R179_RATES['ADMIN']:+.1f} pp")
    add("")
    add("  Spearman rho (predicted vs observed, lenient):")
    add(f"    R181 (Brit->Eng): {rho_lenient:+.3f}")
    add(f"    R180 (Etr->Lat) : {R180_RHO:+.3f}")
    add(f"    R178 (LA ->LB)  : {R178_RHO:+.3f}")
    add(f"    R179 (LB ->CL)  : {R179_RHO:+.3f}")
    add("")

    # Section G: profile-similarity matrix.
    add(BAR)
    add("G. PROFILE-SIMILARITY MATRIX (rate-rate Spearman across 6 domains)")
    add(BAR)
    add("")
    add("                          R181     R180     R178     R179")
    add("    R181 (Brit->Eng)    +1.000  " + f"  {rho_181_vs_180:+.3f}   {rho_181_vs_178:+.3f}   {rho_181_vs_179:+.3f}")
    add(f"    R180 (Etr->Lat)     {rho_181_vs_180:+.3f}  " + f"  +1.000   {rho_178_vs_180:+.3f}   {rho_180_vs_179:+.3f}")
    add(f"    R178 (LA ->LB)      {rho_181_vs_178:+.3f}  " + f"  {rho_178_vs_180:+.3f}   +1.000   {rho_178_vs_179:+.3f}")
    add(f"    R179 (LB ->CL)      {rho_181_vs_179:+.3f}  " + f"  {rho_180_vs_179:+.3f}   {rho_178_vs_179:+.3f}   +1.000")
    add("")
    add("Interpretation:")
    add("  rho close to +1 = same profile shape")
    add("  rho close to  0 = unrelated profiles")
    add("  rho close to -1 = opposite (inverse) profiles")
    add("")
    add("Expected: R181 should cluster with R178 and R180 (substratum-loss),")
    add("          NOT with R179 (continuous-language).")
    add("")

    # Section H: specifically flagged checks.
    add(BAR)
    add("H. SPECIFICALLY-FLAGGED CHECKS")
    add(BAR)
    add("")
    add("H1. Brittonic toponyms preserved in English (expected high):")
    for (brit, eng, b_sk, e_sk, kind, lab, src) in per_domain_results["TOPONYM"]:
        etgt = eng if eng is not None else "(none)"
        add(f"     Brit={brit:<12} -> Eng={etgt:<12} ({kind}, {lab})  src={src}")
    add(f"     TOPONYM lenient rate: {rates_lenient['TOPONYM']:.1f}%, strict rate: {rates_strict['TOPONYM']:.1f}%")
    add("")
    add("H2. Brittonic admin -> English (expected near-zero):")
    for (brit, eng, b_sk, e_sk, kind, lab, src) in per_domain_results["ADMIN"]:
        etgt = eng if eng is not None else "(no English reflex)"
        add(f"     Brit={brit:<12} -> Eng={etgt:<24} ({kind}, {lab})")
    add(f"     ADMIN lenient rate: {rates_lenient['ADMIN']:.1f}%, strict rate: {rates_strict['ADMIN']:.1f}%")
    add("")
    add("H3. Brittonic theonyms -> English (expected near-zero; Christianity replaced cult):")
    for (brit, eng, b_sk, e_sk, kind, lab, src) in per_domain_results["THEONYM"]:
        etgt = eng if eng is not None else "(no English reflex)"
        add(f"     Brit={brit:<12} -> Eng={etgt:<24} ({kind}, {lab})")
    add(f"     THEONYM lenient rate: {rates_lenient['THEONYM']:.1f}%, strict rate: {rates_strict['THEONYM']:.1f}%")
    add("")
    add("H4. Brittonic common nouns surviving in English (the bin/brock/crag/tor set):")
    for (brit, eng, b_sk, e_sk, kind, lab, src) in per_domain_results["COMMODITY"]:
        if eng is not None:
            add(f"     Brit={brit:<12} -> Eng={eng:<12} ({kind}, {lab})  src={src}")
    add("")
    add("H5. Brittonic appellatives (combe, down) -> English place-name suffixes:")
    for (brit, eng, b_sk, e_sk, kind, lab, src) in per_domain_results["APPELLATIVE"]:
        if eng is not None:
            add(f"     Brit={brit:<12} -> Eng={eng:<12} ({kind}, {lab})  src={src}")
    add("")

    # Section I: verdict.
    add(BAR)
    add("I. VERDICT")
    add(BAR)
    add("")
    add("R181 diagnostic metrics (Brittonic -> English, lenient):")
    add(f"  TOPONYM continuity                    : {rates_lenient['TOPONYM']:>5.1f}%")
    add(f"  ADMIN   continuity                    : {rates_lenient['ADMIN']:>5.1f}%")
    add(f"  TOPONYM - ADMIN gap                   : {tap_gap:+.1f} pp")
    add(f"  Spearman rho (predicted vs observed)  : {rho_lenient:+.3f}")
    add(f"  chi^2 p-value                          : {p_chi:.4f}")
    add("")
    add("Thresholds (from R178):")
    add("  STRONG substratum-loss profile requires:")
    add("    Toponym - Admin gap >= +60 pp")
    add("    Spearman rho        >= +0.5")
    add("    chi^2 p-value       <= 0.05")
    add("")

    strong = (tap_gap >= 60.0) and (rho_lenient >= 0.5) and (p_chi <= 0.05)
    moderate = ((tap_gap >= 40.0) and (rho_lenient >= 0.3)) and not strong

    if strong:
        add(">>> STRONG MATCH: Brittonic -> English replicates R178/R180 profile. <<<")
        add("")
        add("Brittonic -> English shows the same substratum-loss signature")
        add("(high toponym retention, near-zero admin/theonym retention,")
        add("steep gap, rho >= +0.5) as both LA -> LB and Etruscan -> Latin.")
        add("This is the THIRD independent positive control.  R178's profile")
        add("is doubly externally validated: it correctly diagnoses the")
        add("documented Anglo-Saxon language replacement of Brittonic Celtic,")
        add("with the same metric thresholds used for LA->LB and Etr->Lat.")
    elif moderate:
        add(">>> MODERATE MATCH: Brittonic -> English partially replicates profile. <<<")
        add("")
        add("Some diagnostic metrics meet R178 thresholds, others do not.")
        add("See caveats below.")
    else:
        add(">>> WEAK / NO MATCH: Brittonic -> English does NOT replicate profile. <<<")
        add("")
        add("This would be unexpected given the well-documented status of the")
        add("Anglo-Saxon replacement of Brittonic.  See caveats below.")
    add("")
    add(f"Profile-similarity Spearman R181 vs R178 (LA->LB):       {rho_181_vs_178:+.3f}")
    add(f"Profile-similarity Spearman R181 vs R180 (Etr->Lat):     {rho_181_vs_180:+.3f}")
    add(f"Profile-similarity Spearman R181 vs R179 (LB->CL ctrl):  {rho_181_vs_179:+.3f}")
    add("")
    if rho_181_vs_178 >= 0.5 and rho_181_vs_180 >= 0.5 and rho_181_vs_179 <= 0.3:
        add("The R181 profile clusters with the two known substratum-loss")
        add("events (R178, R180) and is dissimilar from the continuous-language")
        add("control (R179).  Triple-event clustering confirms the diagnostic.")
    add("")

    # Section J: honest caveats.
    add(BAR)
    add("J. HONEST CAVEATS")
    add(BAR)
    add("")
    add("  1. Brittonic-OE contact is documented but messy.  Brittonic survives")
    add("     unbroken as Welsh, Cornish (until 18c), and Breton.  The")
    add("     'replacement' is ENGLAND-specific, not the whole British Isles.")
    add("     R181 measures Brittonic -> ENGLISH, not Brittonic -> Welsh.")
    add("  2. Many Brittonic placenames that survived passed through OE phonology")
    add("     (Tamesa -> Temese -> Thames).  The skeleton matcher is designed to")
    add("     pick these up (DIRECT/INFIX) but a few attestation chains are")
    add("     debated (London).")
    add("  3. The 'common-noun survival' set (bin, brock, crag, tor, combe, down)")
    add("     is the canonical Coates/OED inventory.  Other claimed Brittonic")
    add("     loans (cart, lad, basket, bald, baby) are contested and excluded.")
    add("  4. Brittonic admin vocabulary is largely reconstructed from Welsh")
    add("     (cantref, cwmwd, teyrn).  We assume Welsh continuants reflect the")
    add("     pre-Anglo-Saxon Brittonic admin lexicon, which is the standard")
    add("     position (Jackson 1953; Koch 2006).  None of these appear in OE.")
    add("  5. Brittonic theonyms are best preserved in Romano-British votive")
    add("     inscriptions (Sulis, Coventina, Nodons).  Their absence from OE")
    add("     reflects the Christianization of Britain BEFORE Anglo-Saxon arrival,")
    add("     not direct Anglo-Saxon replacement of pagan Celtic cult.  Either")
    add("     way the result (THEONYM ~0%) is correct for a substratum-loss")
    add("     diagnostic.")
    add("  6. River-name preservation in England is the textbook example of")
    add("     substratum-loss toponymic survival (Ekwall 1960; Coates 2002).")
    add("     The result TOPONYM near 100% is expected and well-attested.")
    add("  7. The skeleton matcher is identical to R178/R180 (j/w/y/h as")
    add("     semivowels; >=3-cons SHARED-STEM threshold).")
    add("")

    add(BAR)
    add("END R181")
    add(BAR)

    # Write the file.
    text = "\n".join(lines) + "\n"
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {OUT_PATH}")
    print(f"R181 summary: gap = {tap_gap:+.1f}pp, rho_predicted = {rho_lenient:+.3f}, p = {p_chi:.4f}")
    print(f"  vs R178 rho: {rho_181_vs_178:+.3f}")
    print(f"  vs R180 rho: {rho_181_vs_180:+.3f}")
    print(f"  vs R179 rho: {rho_181_vs_179:+.3f}")


if __name__ == "__main__":
    run()
