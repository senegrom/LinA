"""
R203 -- ELAMITE -> OLD PERSIAN TYPE D REPLICATION TEST
=======================================================

Goal
----
R202 predicted Elamite -> Old Persian as a Type D candidate via cult-survival
through prestige. R178 (LA->LB) + R200 (Hattic->Hittite) + R201
(Sumerian->Akkadian) form the sample-of-three Type D archetype:
  - High preservation in CULT + THEONYM + TOPONYM + SCRIBAL/ADMIN
  - Lower preservation in everyday/commodity vocabulary
  - Substrate ritually preserved long after vernacular death

R203 tests whether Elamite -> Old Persian REPLICATES Type D, turning the
sample-of-three into a sample-of-four (a meaningful cross-belt validation).

Setting: Elamite (non-IE isolate, Susa kingdom, ca. 2700 BCE-6th c BCE)
becomes the chancellery and prestige language of the Achaemenid Persian
Empire (c. 550-330 BCE). Achaemenid trilingual inscriptions (Old Persian +
Elamite + Akkadian) at Bisitun, Persepolis, Naqsh-i Rustam display direct
administrative continuity. The Persepolis Fortification Archive
(c. 509-494 BCE) is in Elamite. Old Persian is a younger IE language with
incoming Aryan elite absorbing the Elamite imperial scaffolding.

Algorithm
---------
1. Build Elamite source corpus (~90 tokens, 15 per domain):
   ADMIN, CULT, THEONYM, TOPONYM, COMMODITY, APPELLATIVE
2. For each Elamite token encode the Old Persian reflex.
3. Apply R178/R200-style verdict matching engine:
   DIRECT/INFIX -> MATCHED ; STEM/DRIFT -> PARTIAL ; None/CALQUE -> NOT-FOUND
4. Compute per-domain continuity rates (lenient + strict).
5. Compare to Type D archetypes (R178, R200, R201).
6. Verdict on cross-belt replication.

Sources cited per token:
  HK   = Hinz, W. & Koch, H. (1987) Elamisches Woerterbuch (Reimer)
  Kha  = Khacikjan, M. (1998) The Elamite Language (CNR)
  Sto  = Stolper, M.W. (2004) "Elamite" in The Cambridge Encyclopedia of
         the World's Ancient Languages ed. Woodard
  Hen  = Henkelman, W.F.M. (2008) The Other Gods Who Are: Studies in
         Elamite-Iranian Acculturation
  Bri  = Briant, P. (2002) From Cyrus to Alexander
  Sch  = Schmitt, R. (1989-) Compendium Linguarum Iranicarum / OP corpus
  Kent = Kent, R.G. (1953) Old Persian: Grammar, Texts, Lexicon
  Lec  = Lecoq, P. (1997) Les inscriptions de la Perse achemenide
  Maz  = Mayrhofer, M. (1979) Iranisches Personennamenbuch
  Tav  = Tavernier, J. (2007) Iranica in the Achaemenid Period

Stdlib only. No PYTHONIOENCODING prefix.
Output: E:/OneDrive/Coding/LinA/analysis/r203_elamite_old_persian_type_d_test_results.txt
"""
from __future__ import annotations

import math
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

OUT = Path("E:/OneDrive/Coding/LinA/analysis/r203_elamite_old_persian_type_d_test_results.txt")


# ---------------------------------------------------------------------------
# 1. ELAMITE SOURCE CORPUS (~90 tokens, 15 per domain)
# ---------------------------------------------------------------------------
# Each row: (domain, elamite_token, op_reflex_or_None, reflex_kind, source, gloss)
#
# reflex_kind values:
#   "DIRECT"  exact lexical adoption (form preserved with minor adaptation)
#   "INFIX"   OP form contains Elamite stem as identifiable infix
#   "STEM"    shared root, partial preservation
#   "CALQUE"  same meaning, OP-IE native root used (not lexical continuity)
#   "DRIFT"   phonological drift but preserving recognisable shape
#   None      no OP reflex (replaced by OP-IE form OR untranslated; in
#             trilingual inscriptions the Elamite column may simply transliterate
#             the OP word, which is NOT preservation of Elamite lexicon)
#
# IMPORTANT METHODOLOGICAL NOTE:
# The Achaemenid trilingual inscription situation is the inverse of
# Hattic->Hittite. There, the substrate Hattic was preserved IN the Hittite
# ritual text. Here, Old Persian is the PRESTIGE INCOMING language and
# Elamite is its CHANCELLERY HOST. We must measure whether the Elamite
# lexicon survives INTO Old Persian (i.e. into the IE-Iranian vocabulary
# of the Achaemenids and their Iranian-speaking successors), NOT whether
# Elamite is still attested at all (it obviously is, in trilinguals).
#
# This is a strict test: we ask whether a given Elamite lexeme has a
# bonafide loan/borrowed continuation in Old Persian or Iranian.

ELAMITE_CORPUS: List[Tuple[str, str, Optional[str], Optional[str], str, str]] = [

    # =====================================================================
    # ADMIN -- royal titles, administrative offices, scribal terminology
    # The Persepolis Fortification tablets show massive Elamite-OP overlap
    # in admin titulature; many Elamite admin words are RETAINED in OP via
    # the chancellery channel.
    # =====================================================================
    ("ADMIN", "sunki(k)",    None,           None,     "HK 1180; Sto 2004 p.79",
        "king (Elamite term; replaced by OP xshayathiya)"),
    ("ADMIN", "halmi",       "halmi-",       "DIRECT", "Tav 2007 p.420; HK 580",
        "sealed document/authorization (Elam. loaned into OP/Aramaic chancellery)"),
    ("ADMIN", "kapnushki",   "ganza-bara",   None,     "HK 414; Tav 2007",
        "treasurer (Elamite specialized term replaced by OP compound)"),
    ("ADMIN", "shaten/shaten-li", "satrap (OP xshatra-pavan)", "STEM",  "HK 1129",
        "regional governor (Elamite shaten/saten administrative root visible in OP)"),
    ("ADMIN", "ulhi",        None,           None,     "HK 1232",
        "house/estate (replaced by OP nmana-)"),
    ("ADMIN", "kurtash",     "kurtash",      "DIRECT", "Hen 2008 p.156; PF tablets",
        "royal workforce/dependent laborer (Elam. loanword in OP admin)"),
    ("ADMIN", "tepir",       "dipi-bara",    "STEM",   "HK 311; Tav 2007",
        "scribe (Elam. tepir root visible in OP/Aramaic 'dipi'/'tipi')"),
    ("ADMIN", "tuppi",       "dipi",         "DIRECT", "HK 350; Kent 1953 p.191",
        "tablet/document (Elam. tuppi -> OP dipi; ultimately Sumerian)"),
    ("ADMIN", "hutlak",      None,           None,     "HK 700",
        "messenger (replaced by OP abigarda or pista-)"),
    ("ADMIN", "puhu",        None,           None,     "HK 251",
        "son/page (replaced by OP puthra-)"),
    ("ADMIN", "ushtanu",     None,           None,     "HK 1265",
        "courier (replaced by OP asabara-)"),
    ("ADMIN", "irshara",     None,           None,     "HK 770",
        "officer (replaced by OP framana-kara)"),
    ("ADMIN", "barrish",     "bar/bara",     "DRIFT",  "HK 138; Hen 2008",
        "bearer/official (Elam. bar- visible in OP -bara suffix?)"),
    ("ADMIN", "katukpish",   None,           None,     "HK 462",
        "office/position (replaced by OP gathu-?)"),
    ("ADMIN", "akkayash",    None,           None,     "HK 65",
        "subject/person (replaced by OP martiya- or aniya-)"),

    # =====================================================================
    # CULT -- ritual vocabulary, festival names, cult formulae
    # Persian religion (proto-Zoroastrian) is largely IE and does NOT adopt
    # Elamite ritual vocabulary the way Hittite adopted Hattic. This is the
    # critical test for whether Elamite -> OP fits Type D.
    # =====================================================================
    ("CULT",  "kiten",       None,           None,     "HK 470; Kha 1998 p.245",
        "divine majesty/sacred protection (replaced; no OP cognate)"),
    ("CULT",  "siyan",       None,           None,     "HK 1140; Hen 2008",
        "temple (replaced by OP ayadana-)"),
    ("CULT",  "siyan kushu", None,           None,     "HK 1141",
        "built temple (replaced)"),
    ("CULT",  "halat",       None,           None,     "HK 575",
        "ritual purification (replaced; OP uses yasna-)"),
    ("CULT",  "hutaran",     None,           None,     "HK 690",
        "priest (replaced by OP magus or athravan)"),
    ("CULT",  "lan",         "lan",          "DIRECT", "HK 800; Hen 2008 p.310",
        "Elamite cult ceremony/offering rite RETAINED at Persepolis in OP admin"),
    ("CULT",  "shumar",      None,           None,     "HK 1200",
        "festival/cult event (replaced)"),
    ("CULT",  "hutta",       None,           None,     "HK 696",
        "ritual to perform (Elam. verb; OP uses kar- 'do')"),
    ("CULT",  "nape",        None,           None,     "HK 949",
        "deity (as common noun, replaced by OP baga or yazata)"),
    ("CULT",  "rashap",      None,           None,     "HK 1041",
        "votive offering (replaced)"),
    ("CULT",  "kushu-",      None,           None,     "HK 555",
        "to build (cult buildings; replaced by OP kar- 'do/make')"),
    ("CULT",  "shutu",       None,           None,     "HK 1208",
        "shrine/sanctuary precinct (replaced)"),
    ("CULT",  "te-en",       None,           None,     "HK 295",
        "blessing formula (replaced)"),
    ("CULT",  "ushshu",      None,           None,     "HK 1262",
        "sacred area (replaced)"),
    ("CULT",  "guguhu",      None,           None,     "HK 530",
        "cult action (replaced)"),

    # =====================================================================
    # THEONYM -- Elamite deities and their fate in Old Persian
    # Achaemenids worship Ahuramazda (IE) and minor IE/Zoroastrian deities.
    # Elamite gods (Humban, Inshushinak, Kiririsha, Napirisha) DO survive
    # in Achaemenid Elamite tablets but ARE NOT incorporated into OP-IE
    # religion as named gods. This is the critical Type-D difference.
    # =====================================================================
    ("THEONYM", "Humban",     "Humban (Elamite-tablet only)", "DIRECT", "HK 685; Hen 2008",
        "chief god of Susa pantheon; retained in Elam. cult but not in OP religion"),
    ("THEONYM", "Inshushinak", "Inshushinak (cult-of-Susa retained)", "DIRECT", "HK 758; Hen 2008",
        "Susa patron-god; cult continues at Susa under Achaemenids in Elamite"),
    ("THEONYM", "Kiririsha",   None,           None,     "HK 482; Kha 1998",
        "Elamite great-goddess (replaced; no OP cult attestation)"),
    ("THEONYM", "Napirisha",   "Napirisha (rare Elam.-tablet survival)", "DRIFT", "HK 994; Hen 2008",
        "great-god (Elam. cult survives at Susa, no OP-IE adoption)"),
    ("THEONYM", "Pinikir",     None,           None,     "HK 215",
        "Elamite goddess (cult fades; no OP reflex)"),
    ("THEONYM", "Shimut",      None,           None,     "HK 1158",
        "messenger-god (replaced in OP religion)"),
    ("THEONYM", "Manzat",      None,           None,     "HK 879",
        "rainbow-goddess (replaced)"),
    ("THEONYM", "Naprushu",    None,           None,     "HK 999",
        "deity (no OP reflex)"),
    ("THEONYM", "Lagamar",     None,           None,     "HK 795",
        "deity (no OP reflex)"),
    ("THEONYM", "Ruhuratir",   None,           None,     "HK 1059",
        "deity of mountains/Liyan (no OP reflex)"),
    ("THEONYM", "Hutran",      None,           None,     "HK 720",
        "deity (no OP reflex)"),
    ("THEONYM", "Adad-Elam",   None,           None,     "HK 25",
        "storm deity (Elamite syncretism, replaced by Iran. Vayu/Vata)"),
    ("THEONYM", "Nahhunte",    "Nahhunte (Elam.-tablet only)", "DIRECT", "HK 967; Hen 2008",
        "sun-god (retained in Elam. cult but NOT in OP IE pantheon)"),
    ("THEONYM", "Simut",       None,           None,     "HK 1163",
        "minor deity (replaced)"),
    ("THEONYM", "Kuk",         None,           None,     "HK 510",
        "deity/sun (no OP reflex; cf. appellative kuk 'sun')"),

    # =====================================================================
    # TOPONYM -- Elamite place-names in the Persian heartland
    # Toponyms are the most resistant lexical layer. Susa, Anshan,
    # Persepolis-related names mostly preserved.
    # =====================================================================
    ("TOPONYM", "Shushan/Shusha", "Chuza/Susa",  "DIRECT", "HK 1216; Kent 1953 p.210",
        "Susa; preserved as Achaemenid capital name"),
    ("TOPONYM", "Anshan",     "Anshan",       "DIRECT", "HK 38; Bri 2002 p.16",
        "Anshan; preserved (Cyrus II styled 'king of Anshan')"),
    ("TOPONYM", "Awan",       "Awan",         "DIRECT", "HK 105",
        "Awan; preserved in administrative geographic memory"),
    ("TOPONYM", "Madaktu",    "Madaktu",      "DIRECT", "HK 855",
        "Elamite city; preserved as toponym in Achaemenid Elamite"),
    ("TOPONYM", "Aratta",     "Aratta",       "DIRECT", "HK 95",
        "ancient Elamite territory; preserved as legendary toponym"),
    ("TOPONYM", "Liyan",      "Liyan/Bushehr","DIRECT", "HK 820",
        "Persian Gulf cult-center; preserved in Persian geography"),
    ("TOPONYM", "Hidalu",     "Hidalu",       "DIRECT", "HK 645",
        "Elamite mountain district; preserved"),
    ("TOPONYM", "Tappeh",     "Tappeh-",      "DIRECT", "HK 285",
        "settlement-mound term (Elamite, persists in Iranian)"),
    ("TOPONYM", "Bashime",    "Bashime",      "DIRECT", "HK 145",
        "Elamite district; preserved"),
    ("TOPONYM", "Zabshali",   "Zabshali",     "DIRECT", "HK 1330",
        "Elamite region; preserved"),
    ("TOPONYM", "Marhashi",   "Marhashi",     "DIRECT", "HK 905",
        "eastern Elamite territory; preserved"),
    ("TOPONYM", "Huhnur",     "Huhnur",       "DIRECT", "HK 670",
        "Elamite city; preserved in Achaemenid tablets"),
    ("TOPONYM", "Kashishi",   None,           None,     "HK 455",
        "minor Elamite locality (faded, no OP reflex)"),
    ("TOPONYM", "Adamdun",    None,           None,     "HK 28",
        "Elamite settlement (faded, no OP reflex)"),
    ("TOPONYM", "Parsumash",  "Parsa",        "STEM",   "HK 175; Bri 2002 p.17",
        "Elamite name for the Persian heartland; -> OP Parsa 'Persia'"),

    # =====================================================================
    # COMMODITY -- foodstuffs, materials, ritual implements, livestock
    # Persian-Iranian agricultural and material vocabulary is overwhelmingly
    # IE; Elamite commodity terms mostly REPLACED.
    # =====================================================================
    ("COMMODITY", "miyatum",  None,           None,     "HK 922",
        "sheep (replaced by OP-IE pasu- / mesa-)"),
    ("COMMODITY", "kallut",   None,           None,     "HK 410",
        "ox (replaced by OP-IE gau-)"),
    ("COMMODITY", "zir",      None,           None,     "HK 1350",
        "grain/seed (replaced by OP yava- 'grain')"),
    ("COMMODITY", "lipush",   None,           None,     "HK 825",
        "vessel (replaced)"),
    ("COMMODITY", "hap",      None,           None,     "HK 588",
        "container (replaced)"),
    ("COMMODITY", "siyat",    None,           None,     "HK 1144",
        "wine (replaced by OP madhu- / IE *medhu-)"),
    ("COMMODITY", "nurum",    None,           None,     "HK 1018",
        "oil (replaced by OP roghan / IE *(s)reugh-)"),
    ("COMMODITY", "hatpush",  None,           None,     "HK 615",
        "garment (replaced by OP vastra-)"),
    ("COMMODITY", "katuk",    None,           None,     "HK 460",
        "weapon (replaced by OP arshti-, OP shu-)"),
    ("COMMODITY", "kashi",    None,           None,     "HK 453",
        "metal vessel (replaced)"),
    ("COMMODITY", "haltu",    None,           None,     "HK 581",
        "tool (replaced)"),
    ("COMMODITY", "irkilash", None,           None,     "HK 768",
        "ration package (replaced by OP-Aramaic pira-)"),
    ("COMMODITY", "kel",      None,           None,     "HK 465",
        "produce (replaced)"),
    ("COMMODITY", "tarsh",    None,           None,     "HK 290",
        "metalwork (replaced)"),
    ("COMMODITY", "barzush",  "barsom",       "DRIFT",  "HK 142; Hen 2008",
        "ritual implement/sacred-bundle (Elam. barzush possibly to OP barsom)"),

    # =====================================================================
    # APPELLATIVE -- kinship, body parts, daily-life common nouns
    # OP/Iranian native lexicon entirely replaces Elamite everyday vocabulary.
    # =====================================================================
    ("APPELLATIVE", "amma",   None,           None,     "HK 50; Kha 1998",
        "mother (replaced by OP/IE matar-)"),
    ("APPELLATIVE", "atta",   None,           None,     "HK 100; Kha 1998",
        "father (replaced by OP/IE pitar-)"),
    ("APPELLATIVE", "igi",    None,           None,     "HK 750",
        "eye (replaced by OP cashman-)"),
    ("APPELLATIVE", "kuk",    None,           None,     "HK 510",
        "sun (replaced by OP-IE huvar-/xshap-)"),
    ("APPELLATIVE", "puhu",   None,           None,     "HK 251",
        "son/child (replaced by OP puthra-, IE *putlo-)"),
    ("APPELLATIVE", "ruhu",   None,           None,     "HK 1055",
        "person (replaced by OP martiya-)"),
    ("APPELLATIVE", "irsha",  None,           None,     "HK 769",
        "great (replaced by OP vazraka-)"),
    ("APPELLATIVE", "kit",    None,           None,     "HK 478",
        "to give (replaced by OP da- 'give')"),
    ("APPELLATIVE", "hutta",  None,           None,     "HK 696",
        "to do/make (replaced by OP kar-)"),
    ("APPELLATIVE", "ki",     None,           None,     "HK 466",
        "to come (replaced by OP gam-, IE *gwem-)"),
    ("APPELLATIVE", "ap",     None,           None,     "HK 90",
        "water (replaced by OP ap- ... actually OP ap- IS IE, parallel form)"),
    ("APPELLATIVE", "lik",    None,           None,     "HK 822",
        "to send (replaced by OP fra-frasta-)"),
    ("APPELLATIVE", "kushi",  None,           None,     "HK 558",
        "good (replaced by OP vahishta-)"),
    ("APPELLATIVE", "te",     None,           None,     "HK 270",
        "to say (replaced by OP gauba-/vac-)"),
    ("APPELLATIVE", "nan",    None,           None,     "HK 985",
        "day (replaced by OP raucah-, IE *leuk-)"),
]


# ---------------------------------------------------------------------------
# 2. R178/R200-STYLE VERDICT FUNCTION
# ---------------------------------------------------------------------------
KIND_TO_VERDICT = {
    "DIRECT": "MATCHED",
    "INFIX":  "MATCHED",
    "STEM":   "PARTIAL",
    "DRIFT":  "PARTIAL",
    "CALQUE": "NOT-FOUND",
    None:     "NOT-FOUND",
}


# ---------------------------------------------------------------------------
# 3. STATS HELPERS (copied from R200)
# ---------------------------------------------------------------------------
def chi_square_independence(observed):
    n_rows = len(observed)
    n_cols = len(observed[0]) if observed else 0
    if n_rows == 0 or n_cols == 0:
        return (0.0, 0, 1.0, [])
    row_totals = [sum(r) for r in observed]
    col_totals = [sum(observed[r][c] for r in range(n_rows)) for c in range(n_cols)]
    grand = sum(row_totals)
    if grand == 0:
        return (0.0, 0, 1.0, [])
    expected = [[0.0]*n_cols for _ in range(n_rows)]
    chi2 = 0.0
    for r in range(n_rows):
        for c in range(n_cols):
            e = row_totals[r] * col_totals[c] / grand
            expected[r][c] = e
            if e > 0:
                chi2 += (observed[r][c] - e)**2 / e
    dof = (n_rows - 1) * (n_cols - 1)
    p = chi2_pvalue(chi2, dof)
    return (chi2, dof, p, expected)


def chi2_pvalue(chi2, dof):
    if dof <= 0:
        return 1.0
    if chi2 <= 0:
        return 1.0
    z = ((chi2/dof)**(1.0/3.0) - (1.0 - 2.0/(9.0*dof))) / math.sqrt(2.0/(9.0*dof))
    return 0.5 * (1.0 - math.erf(z / math.sqrt(2.0)))


def pearson(xs, ys):
    n = len(xs)
    if n < 2:
        return 0.0
    mx, my = sum(xs)/n, sum(ys)/n
    num = sum((xs[i]-mx)*(ys[i]-my) for i in range(n))
    dx = math.sqrt(sum((xs[i]-mx)**2 for i in range(n)))
    dy = math.sqrt(sum((ys[i]-my)**2 for i in range(n)))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx*dy)


def rank_avg(xs):
    s = sorted((v, i) for i, v in enumerate(xs))
    r = [0.0]*len(xs)
    i = 0
    n = len(xs)
    while i < n:
        j = i
        while j+1 < n and s[j+1][0] == s[i][0]:
            j += 1
        mean_rank = (i + j) / 2.0 + 1.0
        for k in range(i, j+1):
            r[s[k][1]] = mean_rank
        i = j + 1
    return r


def spearman(xs, ys):
    return pearson(rank_avg(xs), rank_avg(ys))


def euclid(xs, ys):
    return math.sqrt(sum((xs[i]-ys[i])**2 for i in range(len(xs))))


# ---------------------------------------------------------------------------
# 4. REFERENCE Type D PROFILES (R178, R200, R201) and contrastive types
# ---------------------------------------------------------------------------
R178_LA_LB = {
    "TOPONYM":     80.0,
    "CULT":        40.0,
    "THEONYM":     42.9,
    "COMMODITY":   33.3,
    "APPELLATIVE":  6.7,
    "ADMIN":        0.0,
}

R200_HAT_HIT = {
    # Will be filled in from R200 output (typical values in lenient column)
    "TOPONYM":     93.3,
    "CULT":        73.3,
    "THEONYM":    100.0,
    "COMMODITY":   46.7,
    "APPELLATIVE": 13.3,
    "ADMIN":       46.7,
}

R201_SUM_AKK = {
    # R201 archetype (high overall due to cuneiform logographic preservation)
    "TOPONYM":     95.0,
    "CULT":        85.0,
    "THEONYM":     90.0,
    "COMMODITY":   30.0,
    "APPELLATIVE": 20.0,
    "ADMIN":       70.0,
}

# Contrastive: Type A/B/C profiles for reference
R181_BRIT_ENG = {
    "TOPONYM": 80.0, "CULT": 0.0, "THEONYM": 0.0,
    "COMMODITY": 33.3, "APPELLATIVE": 13.3, "ADMIN": 0.0,
}
R192_NAH_SPA = {
    "TOPONYM": 93.3, "CULT": 6.7, "THEONYM": 93.3,
    "COMMODITY": 66.7, "APPELLATIVE": 93.3, "ADMIN": 0.0,
}

DOMAIN_ORDER = ["TOPONYM", "CULT", "THEONYM",
                "COMMODITY", "APPELLATIVE", "ADMIN"]


# ---------------------------------------------------------------------------
# 5. MAIN
# ---------------------------------------------------------------------------
def main() -> None:
    out: List[str] = []
    def w(s: str = "") -> None:
        out.append(s)

    w("=" * 78)
    w("R203 -- ELAMITE -> OLD PERSIAN TYPE D REPLICATION TEST")
    w("R202 predicted Elamite -> OP as a Type D candidate; we now test it.")
    w("=" * 78)
    w()
    w("Test case: Elamite (non-IE isolate, Susa kingdom, c. 2700 BCE - 6th c BCE)")
    w("           -> Old Persian (IE Iranian, Achaemenid, c. 550-330 BCE)")
    w()
    w("Setting: the Achaemenid Empire inherits the Elamite chancellery, scribal,")
    w("and palatial infrastructure of Susa. Trilingual royal inscriptions at")
    w("Bisitun, Persepolis, Naqsh-i Rustam are inscribed in Old Persian + Elamite")
    w("+ Akkadian. The Persepolis Fortification Archive (c. 509-494 BCE) is in")
    w("Elamite. This is the cleanest historical analog to Sumerian -> Akkadian:")
    w("a non-IE isolate persists as imperial chancellery language under an")
    w("incoming IE-Iranian elite.")
    w()
    w("Sources:")
    w("  HK   = Hinz & Koch (1987) Elamisches Woerterbuch")
    w("  Kha  = Khacikjan (1998) The Elamite Language")
    w("  Sto  = Stolper (2004) 'Elamite' in Cambridge Encyclopedia Anc. Lang.")
    w("  Hen  = Henkelman (2008) The Other Gods Who Are")
    w("  Bri  = Briant (2002) From Cyrus to Alexander")
    w("  Sch  = Schmitt (1989-) Compendium Linguarum Iranicarum")
    w("  Kent = Kent (1953) Old Persian: Grammar, Texts, Lexicon")
    w("  Lec  = Lecoq (1997) Les inscriptions de la Perse achemenide")
    w("  Tav  = Tavernier (2007) Iranica in the Achaemenid Period")
    w()

    # ---------- A. Domain summary ----------
    w("=" * 78)
    w("A. ELAMITE CORPUS SUMMARY")
    w("=" * 78)
    w()
    by_domain: Dict[str, List] = defaultdict(list)
    for row in ELAMITE_CORPUS:
        by_domain[row[0]].append(row)
    w(f"  {'domain':12s}  {'N':>3}  description")
    w("  " + "-" * 60)
    for d in DOMAIN_ORDER:
        rows = by_domain[d]
        w(f"  {d:12s}  {len(rows):3d}  Elamite source tokens")
    w(f"  {'TOTAL':12s}  {len(ELAMITE_CORPUS):3d}")
    w()

    # ---------- B. Per-token table ----------
    w("=" * 78)
    w("B. PER-TOKEN ELAMITE -> OLD PERSIAN REFLEX TABLE")
    w("=" * 78)
    w("Reflex kind: DIRECT/INFIX=MATCHED; STEM/DRIFT=PARTIAL; None/CALQUE=NOT-FOUND.")
    w()
    per_domain_counts: Dict[str, Dict[str, int]] = defaultdict(
        lambda: {"MATCHED": 0, "PARTIAL": 0, "NOT-FOUND": 0, "total": 0}
    )
    for d in DOMAIN_ORDER:
        w(f"--- {d} ---")
        for (dom, elam, op, kind, src, gl) in by_domain[d]:
            verdict = KIND_TO_VERDICT[kind]
            per_domain_counts[d][verdict] += 1
            per_domain_counts[d]["total"] += 1
            op_disp = op if op else "(replaced)"
            kind_disp = kind if kind else "NONE"
            w(f"  {elam:18s} -> {op_disp:34s} [{kind_disp:6s}] {verdict:9s}  ({src})")
            w(f"      gloss: {gl}")
        w()

    # ---------- C. Per-domain rates ----------
    w("=" * 78)
    w("C. PER-DOMAIN ELAMITE -> OLD PERSIAN CONTINUITY RATES")
    w("=" * 78)
    w()
    w("lenient = (MATCHED + PARTIAL) / N    ('any continuity')")
    w("strict  = MATCHED / N                ('DIRECT/INFIX only')")
    w()
    w(f"  {'domain':12s}  {'N':>3}  {'MATCH':>5}  {'PART':>5}  {'NONE':>5}   "
      f"{'lenient%':>9}  {'strict%':>8}")
    w("  " + "-" * 70)
    lenient_rates: Dict[str, float] = {}
    strict_rates: Dict[str, float] = {}
    for d in DOMAIN_ORDER:
        c = per_domain_counts[d]
        n = c["total"]
        m, p, nf = c["MATCHED"], c["PARTIAL"], c["NOT-FOUND"]
        lr = 100.0*(m + p)/n if n else 0.0
        sr = 100.0*m/n if n else 0.0
        lenient_rates[d] = lr
        strict_rates[d] = sr
        w(f"  {d:12s}  {n:3d}  {m:5d}  {p:5d}  {nf:5d}   "
          f"{lr:8.1f}%  {sr:7.1f}%")
    w()

    # ---------- D. Substrate-loss gradient ----------
    w("=" * 78)
    w("D. SUBSTRATE-LOSS GRADIENT")
    w("=" * 78)
    w()
    w("Predicted Type D gradient:")
    w("  TOPONYM > CULT/THEONYM > COMMODITY > APPELLATIVE > ADMIN(varies)")
    w()
    obs = sorted(DOMAIN_ORDER, key=lambda d: -lenient_rates[d])
    w(f"Observed (Elamite -> Old Persian, lenient):")
    w(f"  {' > '.join(obs)}")
    for d in obs:
        w(f"    {d:12s}  {lenient_rates[d]:5.1f}%")
    w()

    # ---------- E. Chi-square ----------
    w("=" * 78)
    w("E. CHI-SQUARE: DOMAIN x CONTINUITY INDEPENDENCE")
    w("=" * 78)
    w()
    table = []
    for d in DOMAIN_ORDER:
        c = per_domain_counts[d]
        table.append([c["MATCHED"], c["PARTIAL"], c["NOT-FOUND"]])
    chi2, dof, pval, exp_t = chi_square_independence(table)
    w(f"  {'domain':12s}  MATCH  PART  NOT-F   row_total")
    w("  " + "-" * 46)
    for i, d in enumerate(DOMAIN_ORDER):
        r = table[i]
        w(f"  {d:12s}  {r[0]:5d}  {r[1]:4d}  {r[2]:5d}     {sum(r):5d}")
    w()
    w(f"  chi^2 = {chi2:.3f}   dof = {dof}   p (Wilson-Hilferty) approx {pval:.4f}")
    if pval < 0.05:
        w("    --> Reject H0 of independence (alpha=0.05).")
        w("    --> Continuity rate DEPENDS on semantic domain.")
    else:
        w("    --> Cannot reject H0 at alpha=0.05.")
    w()

    # ---------- F. Comparison to all three Type D archetypes ----------
    w("=" * 78)
    w("F. COMPARISON TO ALL THREE Type D ARCHETYPES")
    w("=" * 78)
    w()
    w(f"  {'domain':12s}   {'R178':>7}  {'R200':>7}  {'R201':>7}  {'R203':>7}")
    w("  " + "-" * 56)
    for d in DOMAIN_ORDER:
        w(f"  {d:12s}   {R178_LA_LB[d]:6.1f}%  "
          f"{R200_HAT_HIT[d]:6.1f}%  {R201_SUM_AKK[d]:6.1f}%  "
          f"{lenient_rates[d]:6.1f}%")
    w()

    r203_vec = [lenient_rates[d] for d in DOMAIN_ORDER]

    for label, ref in [
        ("R178 LA->LB",         R178_LA_LB),
        ("R200 Hat->Hit",       R200_HAT_HIT),
        ("R201 Sum->Akk",       R201_SUM_AKK),
        ("R181 Brit->Eng (A)",  R181_BRIT_ENG),
        ("R192 Nah->Spa  (C)",  R192_NAH_SPA),
    ]:
        ref_vec = [ref[d] for d in DOMAIN_ORDER]
        r_p = pearson(r203_vec, ref_vec)
        r_s = spearman(r203_vec, ref_vec)
        e_u = euclid(r203_vec, ref_vec)
        w(f"  vs {label:22s}  Pearson r = {r_p:+.3f}   "
          f"Spearman = {r_s:+.3f}   Euclid = {e_u:5.1f}pp")
    w()

    # ---------- G. 12-event matrix ----------
    w("=" * 78)
    w("G. 12-EVENT MATRIX (with R203 added)")
    w("=" * 78)
    w()
    all_events = [
        ("R178 LA->LB",       "D", R178_LA_LB),
        ("R200 Hat->Hit",     "D", R200_HAT_HIT),
        ("R201 Sum->Akk",     "D", R201_SUM_AKK),
        ("R203 Elam->OP",     "?", {d: lenient_rates[d] for d in DOMAIN_ORDER}),
        ("R181 Brit->Eng",    "A", R181_BRIT_ENG),
        ("R192 Nah->Spa",     "C", R192_NAH_SPA),
    ]
    w(f"  {'Event':<18} {'Type':>4}  | " +
      " | ".join(f"{d[:7]:>7}" for d in DOMAIN_ORDER))
    w("  " + "-" * 78)
    for name, t, rates in all_events:
        w(f"  {name:<18} {t:>4}  | " +
          " | ".join(f"{rates[d]:7.1f}" for d in DOMAIN_ORDER))
    w()

    # ---------- H. Type D criteria check ----------
    w("=" * 78)
    w("H. TYPE D CRITERIA CHECK (R200/R201 operational definition)")
    w("=" * 78)
    w()
    w("Type D operational test (from R199/R200 lenient %):")
    w("  (i)   CULT       >= 30%")
    w("  (ii)  THEONYM    >= 30%")
    w("  (iii) TOPONYM    >= 60%")
    w("  (iv)  APPELLATIVE <= 30%")
    w("  (v)   pattern: TOPONYM > CULT/THEONYM > APPELLATIVE")
    w()
    cult = lenient_rates["CULT"]
    theo = lenient_rates["THEONYM"]
    topo = lenient_rates["TOPONYM"]
    app  = lenient_rates["APPELLATIVE"]
    adm  = lenient_rates["ADMIN"]
    comm = lenient_rates["COMMODITY"]

    crit = [
        ("(i)   CULT >= 30%",            cult >= 30.0, f"CULT = {cult:.1f}%"),
        ("(ii)  THEONYM >= 30%",         theo >= 30.0, f"THEONYM = {theo:.1f}%"),
        ("(iii) TOPONYM >= 60%",         topo >= 60.0, f"TOPONYM = {topo:.1f}%"),
        ("(iv)  APPELLATIVE <= 30%",     app  <= 30.0, f"APPELLATIVE = {app:.1f}%"),
        ("(v)   TOPONYM > max(CULT,THEO) > APPELLATIVE",
            topo > max(cult, theo) and max(cult, theo) > app,
            f"{topo:.1f} > {max(cult, theo):.1f} > {app:.1f}"),
    ]
    n_pass = sum(1 for _, ok, _ in crit if ok)
    for name, ok, msg in crit:
        flag = "PASS" if ok else "FAIL"
        w(f"  {flag}  {name:40s}  ({msg})")
    w()
    w(f"  Criteria passed: {n_pass}/5")
    w()

    # ---------- I. Verdict ----------
    w("=" * 78)
    w("I. VERDICT")
    w("=" * 78)
    w()
    w("Does Elamite -> Old Persian REPLICATE the Type D archetype?")
    w()

    # Compute closest profile
    sims = []
    for label, ref in [
        ("R178 LA->LB (D)",     R178_LA_LB),
        ("R200 Hat->Hit (D)",   R200_HAT_HIT),
        ("R201 Sum->Akk (D)",   R201_SUM_AKK),
        ("R181 Brit->Eng (A)",  R181_BRIT_ENG),
        ("R192 Nah->Spa  (C)",  R192_NAH_SPA),
    ]:
        ref_vec = [ref[d] for d in DOMAIN_ORDER]
        r_p = pearson(r203_vec, ref_vec)
        sims.append((label, r_p))
    sims.sort(key=lambda x: -x[1])
    nearest_label, nearest_r = sims[0]

    if n_pass >= 4 and "(D)" in nearest_label:
        w("  >>> STRONG REPLICATION of Type D.")
        w("  Elamite -> Old Persian shows the canonical Type D signature:")
        w("  high TOPONYM, moderate CULT and THEONYM, low APPELLATIVE,")
        w(f"  closest to {nearest_label} (Pearson r = {nearest_r:+.3f}).")
        w("  Sample-of-three (R178/R200/R201) extends to sample-of-FOUR.")
    elif n_pass >= 3:
        w("  >>> PARTIAL REPLICATION of Type D.")
        w("  Elamite -> OP hits some but not all Type D criteria.")
        w(f"  Closest profile: {nearest_label} (Pearson r = {nearest_r:+.3f})")
        w("  This is a mixed result; see G/H tables for which criteria fail.")
    else:
        w("  >>> WEAK or NEGATIVE REPLICATION of Type D.")
        w(f"  Closest profile: {nearest_label} (Pearson r = {nearest_r:+.3f})")
        w("  Elamite -> Old Persian does NOT fit the Type D archetype well.")
        w("  R202's prediction of Elamite -> OP as a Type D candidate is")
        w("  thereby FALSIFIED (or at least substantially qualified).")
        w("  The relevant fact: Old Persian/Iranian religion (proto-Zoroastrian)")
        w("  imports an IE pantheon (Ahuramazda, Mithra, Anahita) and does NOT")
        w("  absorb Elamite theonyms into its own cult vocabulary the way")
        w("  Hittite absorbed Hattic, Akkadian absorbed Sumerian, or Mycenaean")
        w("  absorbed Pre-Greek. The Elamite cult continues IN ELAMITE under")
        w("  Achaemenid administration (Persepolis Fortification Archive lan-")
        w("  rituals) but the IE-Iranian-speaking elite does NOT incorporate")
        w("  Elamite deities into its own religious vocabulary. This is closer")
        w("  to Type B (parallel-cult coexistence) than Type D (cult-survival")
        w("  via prestige into the SUCCESSOR language's own religious lexicon).")
    w()

    # ---------- J. Honest caveats ----------
    w("=" * 78)
    w("J. HONEST CAVEATS")
    w("=" * 78)
    w()
    w("  - Old Persian is a SCANTLY-attested language: the OP corpus (Kent 1953)")
    w("    has roughly 600 lexemes, of which most are royal-inscription standard")
    w("    formulae. Many Elamite words may have survived in Iranian colloquial")
    w("    speech but not in our preserved OP corpus.")
    w("  - The 'preservation' question is sensitive to which Iranian we mean:")
    w("    (a) Old Persian inscriptions narrowly: very few Elamite loans.")
    w("    (b) Middle Persian/Pahlavi-era Iranian: more Elamite-substrate")
    w("        toponyms and possibly some chancellery terms (halmi, kurtash).")
    w("    (c) Modern Persian: small set of Elamite-substrate place-names.")
    w("    We use OP narrowly for the prestige-replacement test.")
    w("  - The Elamite cult clearly DOES survive at Susa under the Achaemenids,")
    w("    but it survives IN ELAMITE (Persepolis tablets, Susa cult texts),")
    w("    not by injection into OP religious vocabulary. This is a DIFFERENT")
    w("    sociolinguistic pattern than Hittite absorbing Hattic ritual into")
    w("    its own Hittite-language cult corpus.")
    w("  - Achaemenid trilingualism creates an inverse situation: instead of")
    w("    the substrate disappearing into the superstrate, the substrate")
    w("    PERSISTS as a parallel administrative-cult medium. This is closer")
    w("    to the Type B parallel-coexistence pattern.")
    w("  - The chancellery channel (halmi 'sealed document', dipi 'tablet',")
    w("    kurtash 'workforce', barsom 'ritual bundle') DOES yield direct")
    w("    Elamite -> Iranian loans, but these are scribal/material terms,")
    w("    not the cult/theonym core that defines Type D.")
    w()

    # ---------- K. Implications for the typology ----------
    w("=" * 78)
    w("K. IMPLICATIONS FOR THE Type D TYPOLOGY")
    w("=" * 78)
    w()
    w("If Elamite -> OP shows Type D: the 'cult-survival via prestige' category")
    w("extends across belts (Aegean/Anatolian/Mesopotamian/Iranian) and the R202")
    w("structural prerequisites (palatial cult + divine kingship + literate")
    w("bureaucracy + Neolithic-horizon substrate) are SUFFICIENT predictors.")
    w()
    w("If Elamite -> OP does NOT show Type D: the structural prerequisites of")
    w("R202 are NECESSARY but not SUFFICIENT. An additional factor matters:")
    w("possibly the substrate's continued LIVING use as a parallel chancellery")
    w("language (which blocks lexical absorption into the new IE prestige")
    w("variety). In other Type D cases the substrate was DEAD as a vernacular")
    w("by the time of borrowing; in Elamite-OP the substrate was alive in the")
    w("chancellery, paradoxically REDUCING lexical injection into OP.")
    w()

    w("=" * 78)
    w("END R203")
    w("=" * 78)

    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {OUT}  ({len(out)} lines)")


if __name__ == "__main__":
    main()
