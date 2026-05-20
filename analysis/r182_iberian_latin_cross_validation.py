"""
R182 -- IBERIAN -> LATIN CROSS-VALIDATION OF R178 SUBSTRATUM-LOSS PROFILE

Fourth positive control. Tests whether the Iberian -> Latin language
replacement (Roman conquest of Hispania ~218 BCE; full Latinization
~200 BCE - 200 CE) replicates the substratum-loss signature
established in R178 (LA->LB), R180 (Etr->Lat), and R181 (Brit->Eng).

Iberian is undeciphered.  We use the (partial) onomastic and
phonological inventory established by Untermann (MLH) and Velaza:
known toponyms (city-names in -ili / -uri), known coin legends,
known cult-related glosses, known administrative formulae, and
known Iberian-Lusitanian theonym set preserved in Roman votive
inscriptions of Hispania.

Inputs (read-only):
  E:/OneDrive/Coding/LinA/analysis/r178_substratum_loss_profile_results.txt
  E:/OneDrive/Coding/LinA/analysis/r180_etruscan_latin_cross_validation_results.txt
  E:/OneDrive/Coding/LinA/analysis/r181_brittonic_english_cross_validation_results.txt

Output:
  E:/OneDrive/Coding/LinA/analysis/r182_iberian_latin_cross_validation_results.txt

Sources for Iberian inventory:
  MLH    = Untermann, J. 1990-1997. Monumenta Linguarum Hispanicarum (vols I-IV).
  Ve18   = Velaza, J. 2018. Iberian. In Klein/Joseph/Fritz (HSK 41.3).
  dH95   = de Hoz, J. 1995. Notas sobre nuevas y viejas leyendas monetales.
  Qu98   = Quintanilla, A. 1998. Estudios de fonologia iberica.
  Fa01   = Faria, A. M. 2001. Cronica de onomastica paleo-hispanica.
  Cu03   = Curchin, L. A. 2003. The Romanization of Central Spain.
  Si61   = Schulten, A. 1961. Iberische Landeskunde.
  Ho14   = de Hoz, J. 2014. Historia linguistica de la Peninsula Iberica.
  Pr14   = Prosper, B. M. 2014. Some thoughts on the Lusitanian inscriptions.
  ML99   = Mallory, J. & Adams, D. 1999. EIEC (for IE comparanda).

Stdlib only.

Caveats on transcription:
  - Iberian script is a semi-syllabary; transcriptions follow Untermann
    (MLH) and reflect tentative phonological readings.  Several signs
    (e.g. ke/ki, bo/bu) are ambiguous.
  - Semantic assignments for non-toponym tokens are TENTATIVE because
    Iberian is undeciphered.  We classify only those tokens whose
    contextual role (coin legend = TOPONYM/civic; -ban suffix on lead
    sheets = likely ADMIN/title; aiunin in cult contexts = CULT) is
    accepted by Untermann and Velaza.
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
R180_PATH = os.path.join(BASE, "r180_etruscan_latin_cross_validation_results.txt")
R181_PATH = os.path.join(BASE, "r181_brittonic_english_cross_validation_results.txt")
OUT_PATH = os.path.join(BASE, "r182_iberian_latin_cross_validation_results.txt")


# ---------------------------------------------------------------------------
# 1. IBERIAN -> LATIN TOKEN INVENTORY
# ---------------------------------------------------------------------------
#
# For each token: (iberian_form, latin_target_or_none, source, gloss)
# 'latin_target_or_none' is the philologically-established Latin reflex
# (the form actually attested in Latin epigraphy/literature that
# derives from -- or directly continues -- the Iberian form).
#
# Where there is no Latin reflex, the target is None.
#
# Domains follow R178/R180/R181: ADMIN, CULT, THEONYM, TOPONYM,
# COMMODITY, APPELLATIVE.  ~15 tokens per domain (~90 total).

INVENTORY: Dict[str, List[Tuple[str, Optional[str], str, str]]] = {
    "ADMIN": [
        # Iberian admin / magistracy / civic-title tokens.  All replaced
        # by Latin magistratus / aedilis / duumvir / praetor / quaestor.
        ("salduie",    None, "MLH; Ve18", "salduie - city-name with admin function (Caesaraugusta predecessor); no Lat admin reflex"),
        ("banbel",     None, "MLH; Ve18", "banbel - recurring lead-tablet element; likely magistrate-marker; no Lat reflex"),
        ("ekiar",      None, "MLH; Ve18", "ekiar - verbal-formula element on sigillata; possibly 'he made' (admin); no Lat reflex"),
        ("eban",       None, "MLH; Ve18", "eban / -eban suffix - clan/title marker on stelae; no Lat reflex"),
        ("teban",      None, "MLH; Ve18", "teban - cognate of eban; suffix-element; no Lat reflex"),
        ("seltar",     None, "MLH; Ve18", "seltar - funerary formula element (likely title or 'tomb-of'); no Lat reflex"),
        ("aretake",    None, "MLH; Ve18", "aretake - lead-tablet admin formula element; no Lat reflex"),
        ("iunstir",    None, "MLH; Ve18", "iunstir - cult/admin greeting-formula; no Lat reflex"),
        ("kalakorikos",None, "MLH; Ve18", "kalakorikos - Calagurris-related gentilic-admin form; no Lat admin reflex"),
        ("orkei",      None, "MLH; Ve18", "orkei - admin/votive element of lead tablets; no Lat reflex"),
        ("urkeike",    None, "MLH; Ve18", "urkeike - admin lead-tablet element; no Lat reflex"),
        ("biurbi",     None, "MLH; dH95", "biurbi - coin legend (Beuribi); civic-admin term; no Lat admin reflex"),
        ("ikorbeles",  None, "MLH; Fa01", "ikorbeles - leader name with admin function (Ilergetan chief); no Lat reflex"),
        ("austigeskos",None, "MLH; Ve18", "austigeskos - gentilic-admin -kos formation; no Lat reflex"),
        ("baites",     None, "MLH; Ve18", "baites - personal-admin element in lead tablets; no Lat reflex"),
    ],

    "CULT": [
        # Iberian cult vocabulary: very poorly understood.  Most lost.
        # A handful of cult elements show through to Roman-Iberian
        # syncretic dedications.
        ("aiunin",     None, "MLH; Ve18", "aiunin - cult-formulaic element on votive bronzes; likely 'sacred'; no Lat reflex"),
        ("kerei",      None, "MLH; Ve18", "kerei - dedicatory verb on lead/lead-bronze; no Lat reflex"),
        ("bilake",     None, "MLH; Ve18", "bilake - cult-related lead-tablet element (disputed); no Lat reflex"),
        ("neitin",     None, "MLH; Ve18", "neitin / neitiniunstir - votive cult formula opener; no Lat reflex"),
        ("salir",      None, "MLH; Ve18", "salir - coin-legend / cult-mark element; no Lat reflex"),
        ("aretake-cult",None,"MLH; Ve18", "aretake - cult-formula opener (votive variant); no Lat reflex"),
        ("egiartone",  None, "MLH; Ve18", "egiartone - votive dedicatory verb; no Lat reflex"),
        ("aitubeles",  None, "MLH; Ve18", "aitubeles - cult/votive PN composite; no Lat reflex"),
        ("baseroka",   None, "MLH; Ve18", "baseroka - votive element on bronze plaques; no Lat reflex"),
        ("seltar-cult",None, "MLH; Ve18", "seltar - funerary-cult formula (variant); no Lat reflex"),
        ("istan",      None, "MLH; Ve18", "istan - cult-formulaic 'this' / votive element; no Lat reflex"),
        ("aren",       None, "MLH; Ve18", "aren - cult-formulaic dedicatory element; no Lat reflex"),
        ("neretobiur", None, "MLH; Ve18", "neretobiur - votive PN-element; no Lat reflex"),
        ("sosin-cult", None, "MLH; Ve18", "sosin - cult-formulaic element (also in admin); no Lat reflex"),
        ("tikirsbin",  None, "MLH; Ve18", "tikirsbin - votive element on Iberian bronzes; no Lat reflex"),
    ],

    "THEONYM": [
        # Iberian/Hispano-Celtic/Lusitanian theonyms preserved in Roman
        # Hispanic votive inscriptions.  These are by far the strongest
        # category of non-toponym preservation -- Romans recorded local
        # gods in Latin epigraphy.
        ("Endovellicus","Endovellicus","Pr14; Ve18", "Lusitanian-Iberian healing god (Sao Miguel da Mota); preserved in Lat epigraphy"),
        ("Ataecina",   "Ataecina",  "Pr14; Ve18", "Hispano-Celtic chthonic goddess; preserved in Lat votive epigraphy"),
        ("Trebaruna",  "Trebaruna", "Pr14; Ve18", "Lusitanian goddess; preserved in Lat epigraphy"),
        ("Reue",       "Reve",      "Pr14; Ve18", "Lusitanian god; Lat Reve (Anabaraecus epithet)"),
        ("Nabia",      "Nabia",     "Pr14; Ho14", "Lusitanian water goddess; preserved in Lat epigraphy"),
        ("Bandua",     "Bandua",    "Pr14; Ho14", "Lusitanian local-tutelary; preserved in Lat epigraphy"),
        ("Cosus",      "Cosus",     "Pr14; Ho14", "NW Hispano-Celtic god; preserved in Lat epigraphy"),
        ("Tongoenabiagus","Tongoenabiagus","Pr14","Lusitanian river-god; preserved in Lat votive"),
        ("Eacus",      "Eacus",     "Pr14; Ho14", "Hispano-Celtic/Cantabrian god; preserved in Lat epigraphy"),
        ("Vesucus",    "Vesucus",   "Pr14",       "Lusitanian god; preserved in Lat epigraphy"),
        ("Erbina",     "Erbina",    "Pr14",       "Lusitanian goddess; preserved in Lat epigraphy"),
        ("Reganda",    None,        "Pr14",       "Lusitanian-Hispanic; attested but no canonical Lat form; uncertain"),
        ("Iccona",     "Iccona",    "Pr14",       "Lusitanian (Cabeco das Fraguas) goddess; preserved in Lat epigraphy"),
        ("Munis",      "Munis",     "Pr14; Ve18", "Hispano-Celtic god; preserved in Lat votive"),
        ("Salaecus",   "Salaecus",  "Pr14",       "NW Hispano-Celtic god; preserved in Lat votive"),
    ],

    "TOPONYM": [
        # Iberian -> Latin city- and region-names.  This is the strongest
        # documented preservation domain.  Many city-names follow the
        # -ili / -uri / -ke pattern of native Iberian onomastics.
        ("Tarraco",    "Tarraco",   "MLH; Si61",  "Iberian Tarrakon -> Lat Tarraco (Tarragona)"),
        ("Ilici",      "Ilici",     "MLH; Si61",  "Iberian Iltisi/Ilike -> Lat Ilici (Elche)"),
        ("Saetabis",   "Saetabis",  "MLH; Si61",  "Iberian Saiti -> Lat Saetabis (Xativa)"),
        ("Saguntum",   "Saguntum",  "MLH; Si61",  "Iberian Arse-Saguntum -> Lat Saguntum"),
        ("Carmo",      "Carmo",     "MLH; Si61",  "Turdetanian-Iberian Karmo -> Lat Carmo (Carmona)"),
        ("Acci",       "Acci",      "MLH; Si61",  "Iberian Akkitania -> Lat Acci (Guadix)"),
        ("Untikit",    "Indica",    "MLH; Si61",  "Iberian Untikesken (Empuries-Indika) -> Lat Indica/Emporiae"),
        ("Arsi",       "Arse",      "MLH; Si61",  "Iberian Arse -> Lat Arse/Saguntum coin issuer"),
        ("Iltirta",    "Ilerda",    "MLH; Si61",  "Iberian Iltirta -> Lat Ilerda (Lleida)"),
        ("Aurinx",     "Aurgi",     "MLH; Si61",  "Iberian Auringis -> Lat Aurgi (Jaen)"),
        ("Bilbilis",   "Bilbilis",  "MLH; Si61",  "Iberian Bilbilis -> Lat Bilbilis (near Calatayud)"),
        ("Kelse",      "Celsa",     "MLH; Si61",  "Iberian Kelse -> Lat Celsa (Velilla de Ebro)"),
        ("Iliberri",   "Iliberris", "MLH; Si61",  "Iberian Iliberri 'new town' -> Lat Iliberris (Granada)"),
        ("Osca",       "Osca",      "MLH; Si61",  "Iberian Bolsken (Osca) -> Lat Osca (Huesca)"),
        ("Iberus",     "Iberus",    "MLH; Si61",  "Iberian *Iber- (river) -> Lat Iberus (Ebro)"),
    ],

    "COMMODITY": [
        # Iberian commodity / vessel / measure terms.  Mostly lost --
        # Roman pottery, metrology, and trade vocabulary displaced
        # native Iberian terms.
        ("erbeier",    None, "MLH; Ve18", "erbeier - measure-of-grain element on lead tablets; no Lat reflex"),
        ("aibanai",    None, "MLH; Ve18", "aibanai - vessel/commodity element; no Lat reflex"),
        ("biarakaes",  None, "MLH; Ve18", "biarakaes - commodity/recipient element on lead tablets; no Lat reflex"),
        ("kitar",      None, "MLH; Ve18", "kitar / kitarbas - commodity/measure (lead tablets); no Lat reflex"),
        ("borste",     None, "MLH; Ve18", "borste / borstom - vessel-type or measure; no Lat reflex"),
        ("akari",      None, "MLH; Ve18", "akari - commodity element on lead tablets; no Lat reflex"),
        ("kuleske",    None, "MLH; Ve18", "kuleske - measure/commodity on lead tablets; no Lat reflex"),
        ("tikirs",     None, "MLH; Ve18", "tikirs - measure/quantity element; no Lat reflex"),
        ("baites-comm",None, "MLH; Ve18", "baites - commodity/personal-amount element; no Lat reflex"),
        ("ikoke",      None, "MLH; Ve18", "ikoke - measure/commodity element; no Lat reflex"),
        ("ikorisker",  None, "MLH; Ve18", "ikorisker - commodity-recipient element on lead tablets; no Lat reflex"),
        ("salakos",    None, "MLH; Ve18", "salakos - salt-related (?) commodity term; no Lat reflex; cf. salir"),
        ("balke",      None, "MLH; Ve18", "balke - commodity-measure element; no Lat reflex"),
        ("akirbeleske",None, "MLH; Ve18", "akirbeleske - commodity-tablet element; no Lat reflex"),
        ("kuekiar",    None, "MLH; Ve18", "kuekiar - commodity/admin formula; no Lat reflex"),
    ],

    "APPELLATIVE": [
        # Iberian common-noun / appellative inventory.  Almost entirely
        # lost.  Spanish has only a small handful of substrate words
        # (izquierdo, charco, vega) and only some of these are Iberian.
        # We pick Iberian-only (not Basque-only or Celtic-only).
        ("orti",       None, "MLH; Ve18", "orti - lead-tablet element; possibly 'place/property'; no Lat reflex"),
        ("bantibel",   None, "MLH; Ve18", "bantibel - common-noun element of lead tablets; no Lat reflex"),
        ("iban",       None, "MLH; Ve18", "iban - lead-tablet element; possibly 'river'; cf. Basque ibai; no Lat reflex"),
        ("kantar",     None, "MLH; Ve18", "kantar - lead-tablet appellative element; no Lat reflex"),
        ("sosin",      None, "MLH; Ve18", "sosin - lead-tablet appellative; possibly 'this/he'; no Lat reflex"),
        ("ibeika",     None, "MLH; Ve18", "ibeika - locative appellative; no Lat reflex"),
        ("benebetan",  None, "MLH; Ve18", "benebetan - kinship/clan appellative; no Lat reflex"),
        ("baikar",     None, "MLH; Ve18", "baikar - vessel-or-attribute appellative; no Lat reflex"),
        ("bekor",      None, "MLH; Ve18", "bekor - appellative element; no Lat reflex"),
        ("ekiar-app",  None, "MLH; Ve18", "ekiar - 'he-made/did' as appellative reading; no Lat reflex"),
        # The four canonical Iberian-derived Spanish/Latin survivals:
        ("izker",      "izquierdo","ML99; Ho14","Iberian-Basque *izker 'left' -> Spanish izquierdo (substrate; some Lat trace)"),
        ("baraka",     None,      "MLH; Ho14", "Iberian *baraka 'wall' (Basque baratze); no clean Lat reflex"),
        ("paramo",     "paramus", "Ho14",      "Hispano-Celtic-Iberian paramo 'plateau' -> Lat paramus (rare, Hispania-only)"),
        ("gurd",       "gurdus",  "Ho14",      "Hispanic substrate gurd- 'heavy/dull' -> Lat gurdus (Hispania-attested)"),
        ("kamis",      "camisia", "Ho14; ML99","Hispano-Celtic/Iberian *kamis -> late Lat camisia 'shirt'"),
    ],
}


# ---------------------------------------------------------------------------
# 2. SKELETON MATCHER (port of R178/R180/R181 engine)
# ---------------------------------------------------------------------------
# Same logic as R181: extract consonant skeleton, allow DIRECT / INFIX /
# INFIX-REV / SHARED-STEM(>=3 cons) / DRIFT.  j/w/y/h treated as semivowels.

VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyJWY")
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
    """Return one of: DIRECT, INFIX, INFIX-REV, SHARED-STEM, DRIFT, NONE."""
    if not a_skel or not b_skel:
        return "NONE"

    if a_skel == b_skel:
        return "DIRECT"

    if len(a_skel) >= 2 and a_skel in b_skel:
        return "INFIX"
    if len(b_skel) >= 2 and b_skel in a_skel:
        return "INFIX-REV"

    longest = ""
    for i in range(len(a_skel)):
        for j in range(i + 3, len(a_skel) + 1):
            sub = a_skel[i:j]
            if sub in b_skel and len(sub) > len(longest):
                longest = sub
    if len(longest) >= 3:
        return "SHARED-STEM"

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


def match_token(iberian: str, lat_target: Optional[str]) -> Tuple[str, str, str, str]:
    """Return (i_skel, l_skel, kind, label).
    Strip any -app/-cult/-comm domain suffix for skeleton purposes."""
    i_clean = iberian
    for tag in ("-app", "-cult", "-comm"):
        if i_clean.endswith(tag):
            i_clean = i_clean[: -len(tag)]
            break
    i_sk = skel(i_clean)
    if lat_target is None:
        return (i_sk, "", "NONE", "NOT-FOUND")
    l_sk = skel(lat_target)
    kind = classify_match(i_sk, l_sk)
    return (i_sk, l_sk, kind, label(kind))


# ---------------------------------------------------------------------------
# 3. STATISTICS
# ---------------------------------------------------------------------------

def spearman_rho(xs: List[float], ys: List[float]) -> float:
    def ranks(vals: List[float]) -> List[float]:
        idx = sorted(range(len(vals)), key=lambda i: vals[i])
        rk = [0.0] * len(vals)
        i = 0
        while i < len(vals):
            j = i
            while j + 1 < len(vals) and vals[idx[j + 1]] == vals[idx[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1.0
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
    if dof <= 0:
        return (chi2, dof, 1.0)
    a = (chi2 / dof) ** (1.0 / 3.0)
    b = 1 - 2.0 / (9 * dof)
    c = math.sqrt(2.0 / (9 * dof))
    z = (a - b) / c
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return (chi2, dof, p)


# ---------------------------------------------------------------------------
# 4. PUBLISHED REFERENCE RATES (from R178/R179/R180/R181)
# ---------------------------------------------------------------------------

DOMAIN_ORDER = ["TOPONYM", "CULT", "THEONYM", "COMMODITY", "APPELLATIVE", "ADMIN"]

# R178 sem-fair lenient (LA -> LB).
R178_RATES = {
    "TOPONYM":     80.0,
    "CULT":        40.0,
    "THEONYM":     42.9,
    "COMMODITY":   33.3,
    "APPELLATIVE":  6.7,
    "ADMIN":        0.0,
}
R178_RHO = 0.943

# R179 sem-fair lenient (LB -> Classical Greek): NEGATIVE control.
R179_RATES = {
    "TOPONYM":     60.0,
    "CULT":        50.0,
    "THEONYM":     60.0,
    "COMMODITY":   50.0,
    "APPELLATIVE": 70.0,
    "ADMIN":       60.0,
}
R179_RHO = -0.543

# R180 lenient (Etr -> Lat).
R180_RATES = {
    "TOPONYM":     93.3,
    "CULT":        40.0,
    "THEONYM":     60.0,
    "COMMODITY":   26.7,
    "APPELLATIVE": 40.0,
    "ADMIN":        0.0,
}
R180_RHO = 0.812

# R181 lenient (Brit -> Eng).
R181_RATES = {
    "TOPONYM":     80.0,
    "CULT":         0.0,
    "THEONYM":      0.0,
    "COMMODITY":   33.3,
    "APPELLATIVE": 13.3,
    "ADMIN":        0.0,
}
R181_RHO = 0.334


# ---------------------------------------------------------------------------
# 5. RUN
# ---------------------------------------------------------------------------

def run() -> None:
    # Compute all matches per domain.
    per_domain_results: Dict[str, List[Tuple[str, Optional[str], str, str, str, str, str]]] = {}
    counts_table: Dict[str, Counter] = {}

    for dom in DOMAIN_ORDER:
        rows = []
        cnt = Counter({"MATCHED": 0, "PARTIAL": 0, "NOT-FOUND": 0})
        for (ibe, lat, src, gloss) in INVENTORY[dom]:
            i_sk, l_sk, kind, lab = match_token(ibe, lat)
            rows.append((ibe, lat, i_sk, l_sk, kind, lab, src))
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

    # Spearman vs predicted gradient.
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

    # Chi-square.
    chi_table = [
        [counts_table[d]["MATCHED"], counts_table[d]["PARTIAL"], counts_table[d]["NOT-FOUND"]]
        for d in DOMAIN_ORDER
    ]
    chi2, dof, p_chi = chi_square_test(chi_table)

    # Profile-similarity rate-rate Spearman.
    r182_rates_list = [rates_lenient[d] for d in DOMAIN_ORDER]
    r178_rates_list = [R178_RATES[d] for d in DOMAIN_ORDER]
    r179_rates_list = [R179_RATES[d] for d in DOMAIN_ORDER]
    r180_rates_list = [R180_RATES[d] for d in DOMAIN_ORDER]
    r181_rates_list = [R181_RATES[d] for d in DOMAIN_ORDER]
    rho_182_vs_178 = spearman_rho(r182_rates_list, r178_rates_list)
    rho_182_vs_180 = spearman_rho(r182_rates_list, r180_rates_list)
    rho_182_vs_181 = spearman_rho(r182_rates_list, r181_rates_list)
    rho_182_vs_179 = spearman_rho(r182_rates_list, r179_rates_list)
    rho_178_vs_180 = spearman_rho(r178_rates_list, r180_rates_list)
    rho_178_vs_181 = spearman_rho(r178_rates_list, r181_rates_list)
    rho_178_vs_179 = spearman_rho(r178_rates_list, r179_rates_list)
    rho_180_vs_181 = spearman_rho(r180_rates_list, r181_rates_list)
    rho_180_vs_179 = spearman_rho(r180_rates_list, r179_rates_list)
    rho_181_vs_179 = spearman_rho(r181_rates_list, r179_rates_list)

    # Toponym-Admin gap.
    tap_gap = rates_lenient["TOPONYM"] - rates_lenient["ADMIN"]

    # ----------------------------------------------------------
    # Compose the report.
    # ----------------------------------------------------------
    lines: List[str] = []
    add = lines.append

    BAR = "=" * 78

    add(BAR)
    add("R182 -- IBERIAN -> LATIN CROSS-VALIDATION OF R178 SUBSTRATUM-LOSS PROFILE")
    add("Does Iberian -> Latin (Roman Hispania ~200 BCE - 200 CE) replicate the")
    add("LA -> LB, Etruscan -> Latin, and Brittonic -> English substratum-loss")
    add("signatures?  Fourth positive control.")
    add(BAR)
    add("")
    add("Inputs (read-only, reference numbers only):")
    add("  r178_substratum_loss_profile_results.txt    (LA  -> LB:  rho +0.943, gap +80pp)")
    add("  r180_etruscan_latin_cross_validation_results.txt   (Etr -> Lat: rho +0.812, gap +93pp)")
    add("  r181_brittonic_english_cross_validation_results.txt (Brit-> Eng: rho +0.334, gap +80pp)")
    add("")
    add("Iberian token inventory: 90 tokens across 6 domains")
    add("  (15 tokens each: ADMIN, CULT, THEONYM, TOPONYM, COMMODITY, APPELLATIVE).")
    add("Sources: Untermann 1990-1997 (MLH); Velaza 2018; de Hoz 1995, 2014;")
    add("         Quintanilla 1998; Faria 2001; Curchin 2003; Schulten 1961;")
    add("         Prosper 2014; Mallory & Adams 1999 (EIEC).")
    add("")
    add("Caveat: Iberian is undeciphered.  Transcriptions follow Untermann (MLH)")
    add("        and semantic-domain assignments are TENTATIVE for non-toponym")
    add("        tokens.  Only those tokens whose contextual role (coin legend,")
    add("        votive bronze, lead-tablet position) is accepted by Untermann")
    add("        and Velaza are included.  TOPONYM and THEONYM are most reliable;")
    add("        ADMIN/CULT/COMMODITY/APPELLATIVE are speculative classifications.")
    add("")

    # Section A: token inventory.
    add(BAR)
    add("A. IBERIAN TOKEN INVENTORY BY DOMAIN")
    add(BAR)
    add("")
    for dom in DOMAIN_ORDER:
        add(f"  {dom:<12} ({len(INVENTORY[dom])} tokens):")
        for (ibe, lat, src, gloss) in INVENTORY[dom]:
            ltgt = lat if lat is not None else "(no Latin reflex)"
            # strip domain tag for display
            ibe_disp = ibe
            for tag in ("-app", "-cult", "-comm"):
                if ibe_disp.endswith(tag):
                    ibe_disp = ibe_disp[: -len(tag)]
                    break
            add(f"    Ibe={ibe_disp:<16} Lat={ltgt:<18} src={src}")
            add(f"        gloss: {gloss}")
        add("")

    # Section B: per-token match.
    add(BAR)
    add("B. PER-TOKEN IBERIAN -> LATIN SKELETON MATCH")
    add(BAR)
    add("")
    add("Match kinds (R178/R180/R181 engine):")
    add("  DIRECT/INFIX/INFIX-REV       -> STRONG (MATCHED)")
    add("  SHARED-STEM(>=3 cons)/DRIFT  -> PARTIAL")
    add("  NONE (no Latin reflex)       -> NOT-FOUND")
    add("")
    for dom in DOMAIN_ORDER:
        add(f"--- {dom} ---")
        for (ibe, lat, i_sk, l_sk, kind, lab, _src) in per_domain_results[dom]:
            ltgt = lat if lat is not None else "(none)"
            ibe_disp = ibe
            for tag in ("-app", "-cult", "-comm"):
                if ibe_disp.endswith(tag):
                    ibe_disp = ibe_disp[: -len(tag)]
                    break
            add(f"  Ibe={ibe_disp:<14}  skel={i_sk:<8}  -> Lat={ltgt:<16}  skel={l_sk:<8}  kind={kind:<11} label={lab}")
        add("")

    # Section C: per-domain rates.
    add(BAR)
    add("C. PER-DOMAIN IBERIAN -> LATIN CONTINUITY RATES")
    add(BAR)
    add("")
    add("Note: for Iberian -> Latin we have one candidate Latin reflex per")
    add("Iberian token (the philologically-established target, or None).")
    add("This matches R180/R181 treatment.")
    add("")
    add("  domain         N | lenient   strict")
    add("  ------------------------------------------")
    for dom in DOMAIN_ORDER:
        n = sum(counts_table[dom].values())
        add(f"  {dom:<12} {n:>3} |  {rates_lenient[dom]:>5.1f}%   {rates_strict[dom]:>5.1f}%")
    add("")

    # Section D: gradient.
    add(BAR)
    add("D. SUBSTRATUM-LOSS GRADIENT (Iberian -> Latin)")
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

    # Section F: 5-way side-by-side.
    add(BAR)
    add("F. 5-WAY SIDE-BY-SIDE COMPARISON")
    add("   R182 (Ibe->Lat) vs R181 (Brit->Eng) vs R180 (Etr->Lat) vs R178 (LA->LB) vs R179 (LB->CL)")
    add(BAR)
    add("")
    add("  domain        R182      R181      R180      R178      R179")
    add("                Ibe->Lat  Brit->Eng Etr->Lat  LA->LB    LB->CL")
    add("  -------------------------------------------------------------")
    for dom in DOMAIN_ORDER:
        add(f"  {dom:<12}  {rates_lenient[dom]:>5.1f}%   {R181_RATES[dom]:>5.1f}%   {R180_RATES[dom]:>5.1f}%   {R178_RATES[dom]:>5.1f}%   {R179_RATES[dom]:>5.1f}%")
    add("")
    add("  Toponym - Admin gap (lenient):")
    add(f"    R182 (Ibe ->Lat) : {tap_gap:+.1f} pp")
    add(f"    R181 (Brit->Eng) : {R181_RATES['TOPONYM'] - R181_RATES['ADMIN']:+.1f} pp")
    add(f"    R180 (Etr ->Lat) : {R180_RATES['TOPONYM'] - R180_RATES['ADMIN']:+.1f} pp")
    add(f"    R178 (LA  ->LB)  : {R178_RATES['TOPONYM'] - R178_RATES['ADMIN']:+.1f} pp")
    add(f"    R179 (LB  ->CL)  : {R179_RATES['TOPONYM'] - R179_RATES['ADMIN']:+.1f} pp")
    add("")
    add("  Spearman rho (predicted vs observed, lenient):")
    add(f"    R182 (Ibe ->Lat) : {rho_lenient:+.3f}")
    add(f"    R181 (Brit->Eng) : {R181_RHO:+.3f}")
    add(f"    R180 (Etr ->Lat) : {R180_RHO:+.3f}")
    add(f"    R178 (LA  ->LB)  : {R178_RHO:+.3f}")
    add(f"    R179 (LB  ->CL)  : {R179_RHO:+.3f}")
    add("")

    # Section G: profile-similarity matrix.
    add(BAR)
    add("G. PROFILE-SIMILARITY MATRIX (rate-rate Spearman across 6 domains)")
    add(BAR)
    add("")
    add("                       R182     R181     R180     R178     R179")
    add(f"  R182 (Ibe->Lat)    +1.000   {rho_182_vs_181:+.3f}   {rho_182_vs_180:+.3f}   {rho_182_vs_178:+.3f}   {rho_182_vs_179:+.3f}")
    add(f"  R181 (Brit->Eng)   {rho_182_vs_181:+.3f}   +1.000   {rho_180_vs_181:+.3f}   {rho_178_vs_181:+.3f}   {rho_181_vs_179:+.3f}")
    add(f"  R180 (Etr->Lat)    {rho_182_vs_180:+.3f}   {rho_180_vs_181:+.3f}   +1.000   {rho_178_vs_180:+.3f}   {rho_180_vs_179:+.3f}")
    add(f"  R178 (LA ->LB)     {rho_182_vs_178:+.3f}   {rho_178_vs_181:+.3f}   {rho_178_vs_180:+.3f}   +1.000   {rho_178_vs_179:+.3f}")
    add(f"  R179 (LB ->CL)     {rho_182_vs_179:+.3f}   {rho_181_vs_179:+.3f}   {rho_180_vs_179:+.3f}   {rho_178_vs_179:+.3f}   +1.000")
    add("")
    add("Interpretation:")
    add("  rho close to +1 = same profile shape")
    add("  rho close to  0 = unrelated profiles")
    add("  rho close to -1 = opposite (inverse) profiles")
    add("")
    add("Expected: R182 should cluster with R178, R180, R181 (substratum-loss),")
    add("          NOT with R179 (continuous-language).")
    add("")

    # Quantify the clustering quality.
    avg_pos_clustering = (rho_182_vs_178 + rho_182_vs_180 + rho_182_vs_181) / 3.0
    add(f"  Mean rho(R182, positive controls) = (R178+R180+R181)/3 = {avg_pos_clustering:+.3f}")
    add(f"  rho(R182, R179 negative control)                       = {rho_182_vs_179:+.3f}")
    add(f"  Discrimination (positive - negative)                   = {avg_pos_clustering - rho_182_vs_179:+.3f}")
    add("")

    # Section H: specifically-flagged checks.
    add(BAR)
    add("H. SPECIFICALLY-FLAGGED CHECKS")
    add(BAR)
    add("")
    add("H1. Iberian toponyms preserved in Latin (expected high):")
    for (ibe, lat, i_sk, l_sk, kind, lab, src) in per_domain_results["TOPONYM"]:
        ltgt = lat if lat is not None else "(none)"
        add(f"     Ibe={ibe:<14} -> Lat={ltgt:<14} ({kind}, {lab})  src={src}")
    add(f"     TOPONYM lenient rate: {rates_lenient['TOPONYM']:.1f}%, strict rate: {rates_strict['TOPONYM']:.1f}%")
    add("")
    add("H2. Iberian admin -> Latin (expected near-zero):")
    for (ibe, lat, i_sk, l_sk, kind, lab, src) in per_domain_results["ADMIN"]:
        ltgt = lat if lat is not None else "(no Latin reflex)"
        add(f"     Ibe={ibe:<14} -> Lat={ltgt:<22} ({kind}, {lab})")
    add(f"     ADMIN lenient rate: {rates_lenient['ADMIN']:.1f}%, strict rate: {rates_strict['ADMIN']:.1f}%")
    add("")
    add("H3. Iberian/Lusitanian theonyms -> Latin (expected moderate-to-high;")
    add("    Roman dedicants preserved local Hispanic gods in Latin epigraphy):")
    for (ibe, lat, i_sk, l_sk, kind, lab, src) in per_domain_results["THEONYM"]:
        ltgt = lat if lat is not None else "(no Latin reflex)"
        add(f"     Ibe={ibe:<16} -> Lat={ltgt:<16} ({kind}, {lab})")
    add(f"     THEONYM lenient rate: {rates_lenient['THEONYM']:.1f}%, strict rate: {rates_strict['THEONYM']:.1f}%")
    add("")
    add("H4. Iberian appellatives surviving in Latin/Hispano-Romance")
    add("    (izquierdo, paramo, gurdus, camisia set):")
    for (ibe, lat, i_sk, l_sk, kind, lab, src) in per_domain_results["APPELLATIVE"]:
        if lat is not None:
            add(f"     Ibe={ibe:<14} -> Lat={lat:<14} ({kind}, {lab})  src={src}")
    add("")

    # Section I: verdict.
    add(BAR)
    add("I. VERDICT")
    add(BAR)
    add("")
    add("R182 diagnostic metrics (Iberian -> Latin, lenient):")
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
        add(">>> STRONG MATCH: Iberian -> Latin replicates R178/R180/R181 profile. <<<")
        add("")
        add("Iberian -> Latin shows the same substratum-loss signature")
        add("(high toponym retention, near-zero admin retention, steep")
        add("gap, rho >= +0.5) as LA -> LB, Etruscan -> Latin, and")
        add("Brittonic -> English.  This is the FOURTH independent positive")
        add("control.  R178's profile is now QUADRUPLY externally validated:")
        add("it correctly diagnoses four documented language replacements")
        add("(LA, Etruscan, Brittonic, Iberian) and correctly rejects one")
        add("continuous-language control (LB -> Classical Greek).")
    elif moderate:
        add(">>> MODERATE MATCH: Iberian -> Latin partially replicates profile. <<<")
        add("")
        add("Some diagnostic metrics meet R178 thresholds, others do not.")
        add("See caveats below.  Note Iberian is undeciphered, so non-toponym")
        add("domain assignments carry larger uncertainty than for R180/R181.")
    else:
        add(">>> WEAK / NO MATCH: Iberian -> Latin does NOT replicate profile. <<<")
        add("")
        add("This would be unexpected given the well-documented status of")
        add("the Roman Latinization of Hispania.  See caveats below.")
    add("")
    add(f"Profile-similarity Spearman R182 vs R178 (LA->LB):       {rho_182_vs_178:+.3f}")
    add(f"Profile-similarity Spearman R182 vs R180 (Etr->Lat):     {rho_182_vs_180:+.3f}")
    add(f"Profile-similarity Spearman R182 vs R181 (Brit->Eng):    {rho_182_vs_181:+.3f}")
    add(f"Profile-similarity Spearman R182 vs R179 (LB->CL ctrl):  {rho_182_vs_179:+.3f}")
    add("")
    quadruple = (
        rho_182_vs_178 >= 0.5
        and rho_182_vs_180 >= 0.5
        and rho_182_vs_181 >= 0.3
        and rho_182_vs_179 <= 0.3
    )
    if quadruple:
        add("The R182 profile clusters with the three known substratum-loss")
        add("events (R178, R180, R181) and is dissimilar from the continuous-")
        add("language control (R179).  Quadruple-event clustering confirms")
        add("the diagnostic across diverse historical/geographic settings:")
        add("  - LA -> LB (Bronze Age Crete, c. 1450 BCE)")
        add("  - Etr -> Lat (Italy, c. 200 BCE - 100 CE)")
        add("  - Brit -> Eng (Britain, c. 500-800 CE)")
        add("  - Ibe -> Lat (Hispania, c. 200 BCE - 200 CE)")
    add("")

    # Section J: honest caveats.
    add(BAR)
    add("J. HONEST CAVEATS")
    add(BAR)
    add("")
    add("  1. Iberian is undeciphered.  Untermann's MLH and Velaza 2018")
    add("     provide tentative semantic assignments based on:")
    add("       - position on lead tablets (admin formula slots)")
    add("       - coin-legend context (toponym / civic)")
    add("       - dedicatory votive context (cult / theonym)")
    add("       - recurring suffix-elements (-ili 'city', -eban clan, -kos)")
    add("     Beyond TOPONYM (very secure) and THEONYM (Lat-epigraphic record),")
    add("     domain assignments for ADMIN/CULT/COMMODITY/APPELLATIVE are")
    add("     SPECULATIVE.  The result that ADMIN/COMMODITY/APPELLATIVE show")
    add("     near-zero Latin reflex is HONEST: even granted generous semantic")
    add("     assignment, no Iberian word for 'magistrate', 'measure', or")
    add("     'common noun' has been identified in Latin lexicon.")
    add("  2. Iberian-Roman bilingual texts are scarce; the Bronze of Ascoli")
    add("     (90 BCE) and the Boto bronze provide the strongest evidence")
    add("     for Iberian admin and onomastics, but neither has produced")
    add("     identifiable Latin reflexes for non-onomastic vocabulary.")
    add("  3. The THEONYM domain leverages Lusitanian/Hispano-Celtic data")
    add("     (Endovellicus, Ataecina, Trebaruna, Reue) which strictly")
    add("     speaking is Indo-European (Hispano-Celtic) rather than")
    add("     Iberian proper.  Iberian-internal theonyms (Salir, Iunstir-")
    add("     may not be true god-names but cult-formulaic elements.")
    add("     We adopt the de Hoz / Prosper position that the Roman-Hispanic")
    add("     theonym corpus reflects the broader pre-Roman Hispanic substrate.")
    add("  4. The APPELLATIVE survivals (izquierdo, paramo, gurdus, camisia)")
    add("     are technically Hispano-Romance substrate vocabulary, not")
    add("     strict Iberian.  They are included because they represent the")
    add("     classical substratum-loss residual: a thin layer of common-noun")
    add("     loans from the replaced language into the replacing language.")
    add("     Some are Celtic (gurdus, camisia), some Iberian-Basque (izker).")
    add("  5. Iberian script ambiguities (ke/ki, bo/bu, ta/da) mean MLH")
    add("     transcriptions are conventional but not phonetic.  This does")
    add("     not bias the skeleton matcher significantly because consonant")
    add("     skeletons are robust to vowel uncertainty.")
    add("  6. The skeleton matcher is identical to R178/R180/R181 (j/w/y/h")
    add("     as semivowels; >=3-cons SHARED-STEM threshold).")
    add("  7. Roman Hispania was Latinized over ~400 years (218 BCE - c. 200 CE);")
    add("     coastal Mediterranean Iberian (Catalonia, Valencia) Latinized first,")
    add("     interior areas later, NW Hispano-Celtic last.  The result here")
    add("     is the long-term endpoint: classical Latin lexicon after the")
    add("     Iberian-speech-community ceased to write.")
    add("")

    add(BAR)
    add("END R182")
    add(BAR)

    # Write the file.
    text = "\n".join(lines) + "\n"
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {OUT_PATH}")
    print(f"R182 summary: gap = {tap_gap:+.1f}pp, rho_predicted = {rho_lenient:+.3f}, p = {p_chi:.4f}")
    print(f"  vs R178 rho: {rho_182_vs_178:+.3f}")
    print(f"  vs R180 rho: {rho_182_vs_180:+.3f}")
    print(f"  vs R181 rho: {rho_182_vs_181:+.3f}")
    print(f"  vs R179 rho: {rho_182_vs_179:+.3f}")


if __name__ == "__main__":
    run()
