#!/usr/bin/env python3
"""
R252 -- SUMERIAN -> AKKADIAN AS A REGISTER-STRATIFIED NEGATIVE CONTROL
        FOR R178 + POSITIVE CONTROL FOR THE MODIFIED v2 DIAGNOSTIC
=====================================================================

Question
========
The R178 substratum-loss diagnostic (gap_v1 = TOP% - ADM% >= +60pp,
rho >= +0.5, p <= 0.05) is well-established across the R178/R180/R181/
R182/R192/R198/R250 positive controls and falsified on R179/R195/R197/
R215 negative controls.  All of those events share one sociolinguistic
mechanism: the substrate is DEMOGRAPHICALLY OVERRUN.  Speakers shift
to the superstrate; toponyms survive by reference necessity; admin
vocabulary is wholly replaced.

Sumerian -> Akkadian is the CLASSICAL CULT-SURVIVAL case.  Sumerian
ceased to be spoken some time between ~2000 and ~1700 BCE but PERSISTED
as the language of cuneiform writing, cult, scribal curriculum, and
royal ideology for another ~1600 years until the last cuneiform tablets
(~75 CE Babylon astronomical diaries).  Its preservation profile is the
INVERSE of LA->LB:

  * ADMIN: HIGH retention (LUGAL, EN, NIN, ENSI, DUB-SAR all preserved
           as logograms in Akkadian scribal practice; many also loaned
           phonetically: ENSI -> ishshakku, DUB -> tuppu, AGRIG ->
           abarakku, SUKKAL -> sukkallu).
  * CULT:  HIGH retention (ME -> parsu, UDUG -> utukku, LAMA ->
           lamassu; logograms E2, KU3 universal).
  * THEONYM: HIGH retention (Enlil, Ereshkigal, Inanna -> Ishtar,
             Dumuzi -> Tammuz, Nanna -> Sin, Utu -> Shamash; some by
             direct phonetic descent, some by interpretatio
             Akkadica with cult identity preserved).
  * TOPONYM: HIGH retention (Eridu, Uruk, Ur, Nippur, Lagash, Kish,
             Larsa, Sippar, Isin, Eshnunna, Babylon all preserved).
  * KINSHIP: LOW (AMA -> Akk. ummu; AD-DA -> abu; DUMU -> maru;
             DAM -> ashshatu; all Semitic native, Sum. lost in speech.)
  * BODY:    LOW (KA 'mouth' -> pu; SAG 'head' -> qaqqadu; SHU 'hand'
             -> qatu; IGI 'eye' -> inu; all Semitic native.)
  * NATURAL: LOW (UD 'day/sun' -> umu; GE6 'night' -> mushu; A 'water'
             -> mu; IZI 'fire' -> ishatu; KUR 'mountain' -> shadu.)
  * FOOD:    LOW (NINDA 'bread' -> akalu; KAS 'beer' -> shikaru;
             GA 'milk' -> shizbu; UDU 'sheep' -> immeru; GUD 'ox' ->
             alpu; I3 'oil' -> shamnu.)

The STANDARD diagnostic gap_v1 = TOP% - ADM% will therefore be SMALL
or NEGATIVE for Sumerian, because Sumerian ADM is preserved at very
high rates.  This is a NEGATIVE CONTROL against the R178 diagnostic
itself: it shows the diagnostic does NOT fire on every language-
replacement event -- only on those of the demographically-overrun
type.

A MODIFIED v2 diagnostic:

     gap_v2 = mean(TOP, ADM, CULT, THEONYM) - mean(KIN, BODY, NAT, FOOD)

partitions the domains into PRESTIGE/SCRIBAL-VISIBLE registers and
VERNACULAR/DAILY-SPEECH registers.  It should be STRONGLY POSITIVE
for Sumerian (~+50pp or more), because Sumerian survives via the
prestige register and the vernacular register is wholly replaced.

This positions Sumerian -> Akkadian as a COMPLEMENTARY case to
LinA / Etr / Brit / Ibe / Nah / Cop / Phr / Lyd / Car (where the
SUBSTRATE WAS DEMOGRAPHICALLY LOST) and to Hattic -> Hittite (R200,
R211 -- the prior register-stratified case in the chain).  Two
different exits from contact-language extinction:

  (a) Demographic-overrun-with-toponym-preservation: gap_v1 large,
      gap_v2 also positive but less spectacular.
  (b) Prestige-cult-survival-with-vernacular-loss: gap_v1 small or
      negative, gap_v2 large.

Method
======
1. Build a Sumerian inventory of ~120 tokens across 8 domains
   (TOPONYM, ADMIN, CULT, THEONYM, KINSHIP, BODY, NATURAL, FOOD).
2. For each token, record: Akkadian reflex (or empty if lost), source
   notes, and a transmission flag in {"loan", "logo", "theo", "topo",
   "calque", "lost"}.
3. Score the binary "preserved?" outcome two ways:
     - PRESERVED-STRICT: only loan/logo/theo/topo count
       (i.e. the Sumerian LEXICAL ITEM is recognisably retained in
       Akkadian usage)
     - PRESERVED-LENIENT: also count calque
       (i.e. the concept is preserved but with a Semitic root)
4. Run the R250 skeleton matcher in parallel for cross-comparability.
5. Compute:
     - per-domain rates (preserved-strict, preserved-lenient,
       skeleton-lenient)
     - gap_v1 = TOPONYM_rate - ADMIN_rate (R178 standard)
     - gap_v2 = mean(TOP, ADM, CULT, THEO) - mean(KIN, BODY, NAT, FOOD)
       (register-stratified)
     - Spearman rho on standard predicted gradient (R178)
     - Spearman rho on register-stratified predicted gradient
     - chi-square independence on both 6-domain and 8-domain tables
6. Compare gap_v1 to R178/R180/R181/R182/R192/R198/R250 positive
   controls and to R179/R195/R197/R215 negative controls.
7. Compare gap_v2 to R211 (Akkadian -> Aramaic; the prior intra-family
   register-stratified case) and to R200/R201 Type D archetype.
8. State the verdict: does Sumerian -> Akkadian validate the modified
   v2 diagnostic and falsify the standard v1 diagnostic for the prestige-
   cult-survival case?

Inputs (read-only, for reference numbers only):
  E:/OneDrive/Coding/LinA/analysis/r178_substratum_loss_profile_results.txt
  E:/OneDrive/Coding/LinA/analysis/r201_sumerian_akkadian_type_d_test_results.txt
  E:/OneDrive/Coding/LinA/analysis/r211_akkadian_aramaic_cross_validation_results.txt
  E:/OneDrive/Coding/LinA/analysis/r215_old_norse_icelandic_negative_control_results.txt
  E:/OneDrive/Coding/LinA/analysis/r250_phrygian_lydian_carian_substratum_loss_results.txt

Output:
  E:/OneDrive/Coding/LinA/analysis/r252_sumerian_akkadian_register_stratified_results.txt

Sources (per-token notes use these abbreviations):
  ePSD     = electronic Pennsylvania Sumerian Dictionary
              (Tinney et al., http://psd.museum.upenn.edu).
  Hal06    = Halloran, J. 2006.  Sumerian Lexicon.
  CDA      = Black, J., George, A., Postgate, N.  A Concise Dictionary
             of Akkadian.  Wiesbaden: Harrassowitz, 2nd ed. 2000.
  CAD      = Chicago Assyrian Dictionary.  Oriental Institute, 1956-2010.
  AHw      = von Soden, W.  Akkadisches Handwoerterbuch.  3 vols.,
             Wiesbaden 1958-81.
  MSL      = Civil, M., et al.  Materialien zum sumerischen Lexikon /
             Materials for the Sumerian Lexicon.  20+ vols, Rome 1937- .
  Coop73   = Cooper, J.S. 1973.  "Sumerian and Akkadian".  JAOS 93.
  Coop92   = Cooper, J.S. 1992.  "The fate of Mammon: Akkadian-Sumerian
             literary relations".  In: La circulation des biens, des
             personnes et des idees, RAI 38.
  Sall04   = Sallaberger, W. 2004.  "Schreiber".  RlA 12.
  Edz03    = Edzard, D.O. 2003.  Sumerian Grammar.  Brill.
  Geo93    = George, A.R. 1993.  House Most High: Temples of Ancient
             Mesopotamia.  Eisenbrauns.
  RGTC     = Repertoire geographique des textes cuneiformes.  Wiesbaden
             multi-vol.
  Kf74     = Kaufman, S.A. 1974.  The Akkadian Influences on Aramaic.

Stdlib only.

Caveats
=======
  - LOGOGRAM vs LOAN distinction is fuzzy: many Sumerograms (e.g. LUGAL,
    E2, KU3) appear constantly in Akkadian texts but are PRONOUNCED with
    the Akkadian word (sharru, bitu, ellu).  We count both as
    PRESERVED-STRICT because the Sumerian sign is the writing convention
    and the educated Akkadian scribe "knew" the Sumerian reading; in
    bilingual lexical lists they are explicitly equated.  A modern
    sociolinguist might argue logograms are an orthographic artefact
    rather than language preservation; we flag this in the report.
  - VERNACULAR DEATH DATE: contested.  Conservative (~2000 BCE for the
    end of Ur III, when Sumerian rapidly disappears from administrative
    documents); more recent scholarship (Sallaberger, Cooper) places
    vernacular extinction at ~1800-1700 BCE; some (Michalowski) argue
    that even Ur III is post-vernacular and Sumerian was already a
    learned language by 2100 BCE.  We do not need to resolve this for
    the diagnostic; the relevant point is that Sumerian persists in
    cuneiform/cult writing for ~1600 years after vernacular extinction.
  - BILINGUALISM PHASE: Sumerian-Akkadian bilingualism was the norm
    among educated Mesopotamians from ~2300 BCE (Sargonic) onward.
    Bilingual lexical lists (Proto-Ea, Aa series) preserve the
    Sumerian:Akkadian correspondences explicitly.  Our inventory is
    largely drawn from these lists plus narrative literature.
  - WRITING SYSTEM ARTEFACT: cuneiform's logographic dimension permits
    a kind of preservation impossible in alphabetic scripts.  Greek
    cannot "preserve LUGAL as a logogram" because Greek does not have
    logograms.  Therefore Sumerian's ADM/CULT/THEO retention is partly
    a writing-system artefact, not pure prestige.  However, the loan
    layer (ENSI -> ishshakku, ME -> parsu, SUKKAL -> sukkallu) is
    independent of writing and shows that prestige preservation
    operated at the spoken level too.
  - GENETIC ISOLATE: Sumerian has no clear external affiliation; all
    'cognates' with Semitic are loanwords in one direction or the
    other.  This makes the contrast with Akkadian (East Semitic)
    sharper than e.g. Brittonic vs English (both IE).
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Tuple


# -----------------------------------------------------------------
# 0. PATHS
# -----------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
ANALYSIS = ROOT / "analysis"
OUT_PATH = ANALYSIS / "r252_sumerian_akkadian_register_stratified_results.txt"


# -----------------------------------------------------------------
# 1. SUMERIAN -> AKKADIAN INVENTORY
# -----------------------------------------------------------------
# Each entry: (sum_form, akk_reflex_or_empty, transmission_kind, source, gloss)
# transmission_kind in {"loan","logo","theo","topo","calque","lost"}
# - loan/logo/theo/topo  -> preserved STRICT
# - calque               -> preserved LENIENT only (concept survives,
#                            Sem. root used)
# - lost                 -> not preserved at all
#
# akk_reflex_or_empty is the Akkadian form actually used; empty if no
# Akkadian reflex (rare for Sumerian -- nearly every concept has
# *some* Akkadian word, but for "lost" we record the SEMITIC native
# replacement to make the contrast explicit; for "calque", we record
# the Semitic root form).
# -----------------------------------------------------------------

DOMAINS_8 = ["TOPONYM", "ADMIN", "CULT", "THEONYM",
             "KINSHIP", "BODY", "NATURAL", "FOOD"]
PRESTIGE_DOMS  = ["TOPONYM", "ADMIN", "CULT", "THEONYM"]
VERNAC_DOMS    = ["KINSHIP", "BODY", "NATURAL", "FOOD"]

# For R178-compatibility we also map to a 6-domain alias:
#   TOPONYM -> TOPONYM
#   ADMIN   -> ADMIN
#   CULT    -> CULT
#   THEONYM -> THEONYM
#   KINSHIP -> APPELLATIVE
#   BODY    -> APPELLATIVE
#   NATURAL -> APPELLATIVE
#   FOOD    -> COMMODITY


SUMERIAN_TOKENS: Dict[str, List[Tuple[str, str, str, str, str]]] = {

    # ----------------------------------------------------------------
    # TOPONYM  (preserved en masse; many Sum.->Akk. by direct phonetic
    # transfer with minimal change; cuneiform Sumerogram in URI3 ki etc.)
    # ----------------------------------------------------------------
    "TOPONYM": [
        ("Eridu",     "Eridu",       "topo", "ePSD; RGTC", "first city, Enki cult"),
        ("Uruk",      "Uruk",        "topo", "ePSD; RGTC", "Sum. UNUG -> Akk. Uruk"),
        ("Ur",        "Uru",         "topo", "ePSD; RGTC", "Sum. URI5 -> Akk. Uru/Ur"),
        ("Nippur",    "Nippur",      "topo", "ePSD; RGTC", "Sum. NIBRU -> Akk. Nippur"),
        ("Lagash",    "Lagash",      "topo", "ePSD; RGTC", "Sum. LAGASH preserved"),
        ("Girsu",     "Girsu",       "topo", "ePSD; RGTC", "Sum. GIR-SU preserved"),
        ("Kish",      "Kish",        "topo", "ePSD; RGTC", "Sum. KISH preserved"),
        ("Adab",      "Adab",        "topo", "ePSD; RGTC", "Sum. ADAB preserved"),
        ("Umma",      "Umma",        "topo", "ePSD; RGTC", "Sum. UMMA preserved"),
        ("Shuruppak", "Shuruppak",   "topo", "ePSD; RGTC", "Sum. SHURUPPAK"),
        ("Larsa",     "Larsa",       "topo", "ePSD; RGTC", "Sum. LARSA / Ararma"),
        ("Sippar",    "Sippar",      "topo", "ePSD; RGTC", "Sum. ZIMBIR -> Akk. Sippar"),
        ("Isin",      "Isin",        "topo", "ePSD; RGTC", "Sum. ISIN preserved"),
        ("Eshnunna",  "Eshnunna",    "topo", "ePSD; RGTC", "Sum. ESH3-NUN-NA preserved"),
        ("Akkad",     "Akkadu",      "topo", "ePSD; RGTC", "Sum. AGADE -> Akk. Akkadu"),
        ("Mari",      "Mari",        "topo", "ePSD; RGTC", "Sum. MARI preserved"),
        ("Babylon",   "Babili",      "topo", "ePSD; RGTC", "Sum. KA-DINGIR/-RA -> Akk. Babili (folk-etym)"),
        ("Nineveh",   "Ninua",       "topo", "RGTC",        "Sum. NINUA preserved"),
        ("Ashur",     "Ashur",       "topo", "RGTC",        "Sum./Akk. ASHUR preserved"),
        ("Der",       "Der",         "topo", "RGTC",        "Sum. DER (Diyala) preserved"),
    ],

    # ----------------------------------------------------------------
    # ADMIN  (the critical R252 contrast vs R178: HIGH preservation,
    # both as loans and as logograms.)
    # ----------------------------------------------------------------
    "ADMIN": [
        ("LUGAL",    "sharru",      "logo",   "ePSD; CAD S/2", "king (LUGAL logo + Akk. sharru phon.)"),
        ("ENSI2",    "ishshakku",   "loan",   "ePSD; CAD I/J 262", "city-governor (Sum. -> Akk.)"),
        ("EN",       "enu",         "loan",   "ePSD; CAD E 177", "lord / high priest"),
        ("NIN",      "beltum",      "logo",   "ePSD; CAD B 192", "lady (NIN logo, Akk. beltum spoken)"),
        ("DUB-SAR",  "tupsharru",   "loan",   "ePSD; CAD T 151", "scribe (Sum. -> Akk.)"),
        ("DUB",      "tuppu",       "loan",   "ePSD; CAD T 129", "clay tablet (Sum. -> Akk.)"),
        ("AGRIG",    "abarakku",    "loan",   "ePSD; CAD A/1 32", "steward"),
        ("SUKKAL",   "sukkallu",    "loan",   "ePSD; CAD S 354",  "vizier"),
        ("E2-GAL",   "ekallu",      "loan",   "ePSD; CAD E 52",   "palace"),
        ("UGULA",    "aklu",        "logo",   "ePSD; CAD A/1 277","overseer (UGULA logo, aklu spoken)"),
        ("DI-KU5",   "dayyanu",     "logo",   "ePSD; CAD D 28",   "judge (DI.KU5 logo)"),
        ("MASKIM",   "rabisu",      "logo",   "ePSD; CAD R 20",   "commissioner"),
        ("GIR3",     "girru",       "loan",   "ePSD; CAD G 90",   "courier/route"),
        ("GAL",      "rabu",        "logo",   "ePSD; CAD R 21",   "great/chief (GAL ubiquitous)"),
        ("LU2",      "awilu",       "logo",   "ePSD; CAD A/2 48", "man (LU2 logo)"),
        ("KIN-GI4-A","mar shipri",  "calque", "ePSD; CAD M/1 263","messenger (Akk. native phrase)"),
        ("ARAD",     "wardu",       "loan",   "ePSD; CAD A/2",    "servant / slave"),
        ("GEME2",    "amtu",        "calque", "ePSD; CAD A/2 80", "female slave (Sem. native)"),
        ("KI-EN-GI", "Shumeru",     "loan",   "ePSD",             "land of Sumer (Sum. -> Akk.)"),
        ("NAM-LUGAL","sharrutu",    "calque", "ePSD; CAD S/2",    "kingship (NAM-LUGAL retained as logo)"),
    ],

    # ----------------------------------------------------------------
    # CULT  (HIGH preservation; many concepts loaned, others retained
    # as logograms.)
    # ----------------------------------------------------------------
    "CULT": [
        ("ME",       "parsu",       "loan",   "ePSD; CAD P 195",  "divine ordinance / rite"),
        ("GARZA",    "parsu",       "loan",   "ePSD",              "cult office (variant of ME)"),
        ("UDUG",     "utukku",      "loan",   "ePSD; CAD U/W 339","protective spirit"),
        ("LAMA",     "lamassu",     "loan",   "ePSD; CAD L 60",   "tutelary deity"),
        ("E2",       "bitu",        "logo",   "ePSD; CAD E",      "temple (E2 logo, bitu spoken)"),
        ("ESH3",     "eshu",        "loan",   "ePSD; CAD E",      "shrine"),
        ("ZIGGURAT", "ziqqurratu",  "loan",   "ePSD; CAD Z",      "stepped temple-platform"),
        ("KU3",      "ellu",        "logo",   "ePSD; CAD E 102",  "pure/holy (KU3 logo)"),
        ("SANGA",    "shangu",      "loan",   "ePSD; CAD S/1 377","temple administrator"),
        ("ISHIB",    "ishippu",     "loan",   "ePSD; CAD I/J",    "purification priest"),
        ("GUDU4",    "pashishu",    "logo",   "ePSD; CAD P",      "anointed priest (logo)"),
        ("MASHMASH","mashmashu",    "loan",   "ePSD; CAD M/1",    "exorcist (Sum. -> Akk.)"),
        ("DINGIR",   "ilu",         "logo",   "ePSD; CAD I/J 91", "god (DINGIR determinative)"),
        ("AN-",      "ilu",         "logo",   "ePSD",              "god-determinative AN before names"),
        ("ZAG-MU",   "akitu",       "calque", "ePSD",              "New Year festival (Akk. akitu name)"),
        ("BARA2",    "parakku",     "loan",   "ePSD; CAD P",      "dais / cult-throne"),
        ("EREN2",    "eremu",       "loan",   "ePSD",              "sanctuary"),
        ("NAM-TAR",  "namtaru",     "loan",   "ePSD; CAD N/1",    "fate / decree"),
        ("MU7-MU7",  "shiptu",      "calque", "ePSD; CAD S/3",    "incantation (Akk. native shipt-)"),
        ("ABZU",     "apsu",        "loan",   "ePSD; CAD A/2 194","cosmic freshwater abyss"),
    ],

    # ----------------------------------------------------------------
    # THEONYM  (HIGH preservation; some direct, some interpretatio
    # Akkadica, some by syncretism but identity preserved.)
    # ----------------------------------------------------------------
    "THEONYM": [
        ("An",       "Anu",         "theo", "ePSD; CAD A/2",     "sky-god, head of pantheon"),
        ("Enlil",    "Enlil",       "theo", "ePSD",               "storm-god, king of gods"),
        ("Enki",     "Ea",          "calque", "ePSD",             "water/wisdom god (Akk. name Ea)"),
        ("Inanna",   "Ishtar",      "theo", "ePSD",               "love-war goddess (Sum.->Akk. cognate)"),
        ("Utu",      "Shamash",     "calque", "ePSD",             "sun-god (Sem. name; cult preserved)"),
        ("Nanna",    "Sin",         "calque", "ePSD",             "moon-god (Sem. name; Ur cult preserved)"),
        ("Ningirsu", "Ninurta",     "theo", "ePSD",               "warrior god (Sum. name + Akk. variant)"),
        ("Dumuzi",   "Tammuz",      "theo", "ePSD",               "shepherd dying-god"),
        ("Ninhursag","Ninhursag",   "theo", "ePSD",               "mother goddess (Akk. epithet Belet-ili)"),
        ("Ereshkigal","Ereshkigal", "theo", "ePSD",               "queen of underworld (direct)"),
        ("Nergal",   "Nergal",      "theo", "ePSD",               "war/plague god"),
        ("Nisaba",   "Nisaba",      "theo", "ePSD",               "grain/scribal goddess"),
        ("Asarluhi", "Asalluhi",    "theo", "ePSD",               "exorcism god -> later Marduk"),
        ("Gibil",    "Gibil",       "theo", "ePSD",               "fire god (Akk. variant Girra)"),
        ("Ninmah",   "Ninmah",      "theo", "ePSD",               "great lady"),
        ("Lugalbanda","Lugalbanda", "theo", "ePSD",               "hero-deity of Uruk"),
        ("Gilgamesh","Gilgamesh",   "theo", "ePSD",               "deified hero (Bilgames -> Gilgamesh)"),
        ("Geshtinanna","Geshtinanna","theo", "ePSD",              "Dumuzi's sister, vine goddess"),
        ("Ningal",   "Ningal",      "theo", "ePSD",               "Nanna's consort"),
        ("Damgalnuna","Damkina",    "theo", "ePSD",               "Enki's consort -> Damkina"),
    ],

    # ----------------------------------------------------------------
    # KINSHIP  (LOW preservation; Akkadian uses Proto-Semitic kinship
    # roots throughout vernacular speech; Sum. kept only as logo in
    # writing.)
    # ----------------------------------------------------------------
    "KINSHIP": [
        ("AMA",       "ummu",       "calque", "ePSD; CAD U/W",   "mother (Sem. *umm-)"),
        ("AD-DA",     "abu",        "calque", "ePSD; CAD A/1",   "father (Sem. *ab-)"),
        ("ABBA",      "abu",        "calque", "ePSD",            "father (variant; Sem. *ab-)"),
        ("DUMU",      "maru",       "calque", "ePSD; CAD M/1",   "child / son (Sem. native)"),
        ("DUMU-MUNUS","martu",      "calque", "ePSD",            "daughter (Sem. fem.)"),
        ("DAM",       "ashshatu",   "calque", "ePSD; CAD A/2 461","wife (Sem. *'anth-)"),
        ("DAM-NITA",  "mutu",       "calque", "ePSD; CAD M/2",   "husband (Sem. *mut-)"),
        ("NIN9",      "ahatu",      "calque", "ePSD; CAD A/1",   "sister (Sem. *'ahat-)"),
        ("SHESH",     "ahu",        "calque", "ePSD; CAD A/1",   "brother (Sem. *'ah-)"),
        ("ERIB",      "kallatu",    "calque", "ePSD; CAD K",     "daughter-in-law (Sem.)"),
        ("PA4-LU",    "abu",        "calque", "ePSD",            "(rare) elder kinsman (Sem. abu)"),
        ("EGIR",      "warkatu",    "calque", "ePSD",            "after / descendant (Sem.)"),
        ("UR-SAG",    "qarradu",    "calque", "ePSD",            "hero / male kin-elder (Sem. qarradu)"),
        ("DA-MU",     "abu",        "calque", "ePSD",            "father-of-mine (Sem. native)"),
        ("EMA",       "emu",        "loan",   "ePSD; CAD E",     "father-in-law (Sum. -> Akk. emu)"),
    ],

    # ----------------------------------------------------------------
    # BODY  (LOW preservation; Akkadian uses Proto-Semitic body terms.)
    # ----------------------------------------------------------------
    "BODY": [
        ("KA",        "pu",          "calque", "ePSD; CAD P",    "mouth (Sem. native)"),
        ("SAG",       "qaqqadu",     "calque", "ePSD; CAD Q",    "head (Sem. *qadqad-)"),
        ("IGI",       "inu",         "calque", "ePSD; CAD I/J",  "eye (Sem. *`ayn-)"),
        ("SHU",       "qatu",        "calque", "ePSD; CAD Q",    "hand (Sem. *yad-/qat-)"),
        ("GIR3",      "shepu",       "calque", "ePSD; CAD S/3",  "foot (Sem.); GIR3 logo retained"),
        ("GU2",       "kishadu",     "calque", "ePSD; CAD K",    "neck (Sem. *kshd-)"),
        ("ZU2",       "shinnu",      "calque", "ePSD; CAD S/3",  "tooth (Sem. *shin-)"),
        ("EME",       "lishanu",     "calque", "ePSD; CAD L",    "tongue (Sem. *lshn-)"),
        ("GISH3",     "ishku",       "calque", "ePSD; CAD I/J",  "testicle / male organ (Sem.)"),
        ("SHA3",      "libbu",       "calque", "ePSD; CAD L",    "heart / inside (Sem. *libb-)"),
        ("UR2",       "suniu",       "calque", "ePSD",           "lap (Sem.); UR2 logo"),
        ("ZI",        "napishtu",    "calque", "ePSD; CAD N/1",  "throat / breath (Sem. *npsh-)"),
        ("USH2",      "damu",        "calque", "ePSD; CAD D",    "blood (Sem. *dam-)"),
        ("UZU",       "shiru",       "calque", "ePSD; CAD S/3",  "flesh (Sem. *shi'r-)"),
        ("GIRI17",    "appu",        "calque", "ePSD; CAD A/2",  "nose (Sem. *'app-)"),
    ],

    # ----------------------------------------------------------------
    # NATURAL  (LOW preservation; Akkadian native Semitic natural terms.)
    # ----------------------------------------------------------------
    "NATURAL": [
        ("UD",        "umu",        "calque", "ePSD; CAD U/W",   "day / sun (Sem. *yawm-/umu)"),
        ("GE6",       "mushu",      "calque", "ePSD; CAD M/2",   "night (Sem. *muth-)"),
        ("A",         "mu",         "calque", "ePSD; CAD M/2",   "water (Sem. *may-)"),
        ("IZI",       "ishatu",     "calque", "ePSD; CAD I/J",   "fire (Sem. *'ish-)"),
        ("KUR",       "shadu",      "calque", "ePSD; CAD S/1",   "mountain (Sem. *shadw-)"),
        ("AN",        "shamu",      "calque", "ePSD; CAD S/1",   "sky (Sem. *shamy-)"),
        ("KI",        "ershetu",    "calque", "ePSD; CAD E",     "earth (Sem. *'rsh-)"),
        ("TUR3",      "tarbasu",    "loan",   "ePSD",             "cattle-pen (Sum. -> Akk.)"),
        ("MUL",       "kakkabu",    "calque", "ePSD; CAD K",     "star (Sem. *kbkb-)"),
        ("IM",        "shaaru",     "calque", "ePSD; CAD S/1",   "wind (Sem. *shar-)"),
        ("SIG7",      "warqu",      "calque", "ePSD",             "yellow/green (Sem.)"),
        ("BABBAR",    "pesu",       "calque", "ePSD; CAD P",     "white (Sem. *psy-)"),
        ("GI6",       "salmu",      "calque", "ePSD; CAD S/1",   "black (Sem. *slm-)"),
        ("ZALAG2",    "namaru",     "calque", "ePSD; CAD N/1",   "bright / shine (Sem. *nmr-)"),
        ("USH",       "mutu",       "calque", "ePSD; CAD M/2",   "death (Sem. *mwt-)"),
    ],

    # ----------------------------------------------------------------
    # FOOD  (LOW preservation; Akkadian uses native Semitic food-stuff
    # roots throughout.)
    # ----------------------------------------------------------------
    "FOOD": [
        ("NINDA",     "akalu",      "calque", "ePSD; CAD A/1 238","bread (Sem. *'akl-)"),
        ("KAS",       "shikaru",    "calque", "ePSD; CAD S/2",    "beer (Sem. *shkr-)"),
        ("GESHTIN",   "karanu",     "calque", "ePSD; CAD K",      "wine (Sem. *karn-)"),
        ("GA",        "shizbu",     "calque", "ePSD; CAD S/3",    "milk (Sem.)"),
        ("I3",        "shamnu",     "calque", "ePSD; CAD S/1",    "oil (Sem. *shmn-)"),
        ("UDU",       "immeru",     "calque", "ePSD; CAD I/J 132","sheep (Sem. *'imm-)"),
        ("GUD",       "alpu",       "calque", "ePSD; CAD A/1",    "ox (Sem. *'alp-)"),
        ("KU6",       "nunu",       "calque", "ePSD; CAD N/2",    "fish (Sem. *nun-)"),
        ("LAL3",      "dishpu",     "calque", "ePSD; CAD D",      "honey (Sem. *dbs-)"),
        ("MUSHEN",    "issuru",     "calque", "ePSD; CAD I/J",    "bird (Sem. *'sr-)"),
        ("ZID2",      "qemu",       "calque", "ePSD; CAD Q",      "flour (Sem. *qmh-)"),
        ("SHE",       "she'u",      "loan",   "ePSD; CAD S/2",    "barley (Sum. -> Akk. she'u; possible Sem. cognate)"),
        ("ZU2-LUM-MA","suluppu",    "loan",   "ePSD; CAD S/3",    "date (Sum. -> Akk.; partly)"),
        ("MASH2",     "urisu",      "calque", "ePSD",              "kid-goat (Sem. *'urs-)"),
        ("UZ",        "paspasu",    "calque", "ePSD",              "duck (Sem. native)"),
    ],
}


# -----------------------------------------------------------------
# 2. SKELETON & MATCHER  (mirrors R250 engine for cross-comparability)
# -----------------------------------------------------------------
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """Return the consonant skeleton of a token (mirrors R250)."""
    s = s.lower()
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))   # Akkadian / Sumerian transcription
    # remove apostrophes / digits / hyphens / spaces / underscores / dots
    cleaned = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not cleaned or cleaned[-1] != ch:
                cleaned.append(ch)
    return "".join(cleaned)


def classify_match(skel_a: str, skel_b: str) -> str:
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        return "DIRECT"
    if skel_a in skel_b:
        return "INFIX"
    if skel_b in skel_a:
        return "INFIX-REV"
    best = ""
    for i in range(len(skel_a)):
        for j in range(i + 1, len(skel_a) + 1):
            sub = skel_a[i:j]
            if len(sub) >= 3 and sub in skel_b and len(sub) > len(best):
                best = sub
    if best:
        return "SHARED-STEM"
    for i in range(len(skel_a) - 1):
        sub = skel_a[i:i + 2]
        if sub in skel_b:
            return "DRIFT"
    return "NONE"


STRONG_KINDS = {"DIRECT", "INFIX", "INFIX-REV"}
LENIENT_KINDS = {"DIRECT", "INFIX", "INFIX-REV", "SHARED-STEM", "DRIFT"}


def skeleton_label(kind: str) -> str:
    if kind == "NONE":
        return "NOT-FOUND"
    if kind in STRONG_KINDS:
        return "MATCHED"
    return "PARTIAL"


# -----------------------------------------------------------------
# 3. PRESERVATION FLAGS
# -----------------------------------------------------------------
PRESERVED_STRICT_KINDS  = {"loan", "logo", "theo", "topo"}
PRESERVED_LENIENT_KINDS = {"loan", "logo", "theo", "topo", "calque"}


def is_preserved_strict(kind: str) -> bool:
    return kind in PRESERVED_STRICT_KINDS


def is_preserved_lenient(kind: str) -> bool:
    return kind in PRESERVED_LENIENT_KINDS


# -----------------------------------------------------------------
# 4. STATISTICS  (stdlib only; mirrors R250 engine)
# -----------------------------------------------------------------
def spearman_rho(xs, ys) -> float:
    def ranks(arr):
        n = len(arr)
        idx = sorted(range(n), key=lambda i: arr[i])
        rk = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and arr[idx[j + 1]] == arr[idx[i]]:
                j += 1
            avg = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                rk[idx[k]] = avg
            i = j + 1
        return rk
    rx = ranks(xs)
    ry = ranks(ys)
    n = len(xs)
    if n == 0:
        return 0.0
    mx = sum(rx) / n
    my = sum(ry) / n
    num = sum((rx[i] - mx) * (ry[i] - my) for i in range(n))
    dx = math.sqrt(sum((rx[i] - mx) ** 2 for i in range(n)))
    dy = math.sqrt(sum((ry[i] - my) ** 2 for i in range(n)))
    if dx == 0 or dy == 0:
        return 0.0
    return num / (dx * dy)


def chisq_independence(table):
    rows = len(table)
    cols = len(table[0]) if rows else 0
    row_tot = [sum(r) for r in table]
    col_tot = [sum(table[r][c] for r in range(rows)) for c in range(cols)]
    grand = sum(row_tot)
    chi2 = 0.0
    for r in range(rows):
        for c in range(cols):
            exp = row_tot[r] * col_tot[c] / grand if grand else 0
            if exp > 0:
                chi2 += (table[r][c] - exp) ** 2 / exp
    dof = (rows - 1) * (cols - 1)
    if dof <= 0 or chi2 <= 0:
        return chi2, dof, 1.0
    z = ((chi2 / dof) ** (1.0 / 3.0)
         - (1 - 2.0 / (9 * dof))) / math.sqrt(2.0 / (9 * dof))
    p = 0.5 * math.erfc(z / math.sqrt(2.0))
    return chi2, dof, p


# -----------------------------------------------------------------
# 5. RUN MATCHING
# -----------------------------------------------------------------
def run_matching(inv):
    per_tok = {}
    for dom in DOMAINS_8:
        rows = []
        for sum_form, akk, kind, source, gloss in inv.get(dom, []):
            skel_a = skeleton(sum_form)
            skel_b = skeleton(akk) if akk else ""
            sk_kind = classify_match(skel_a, skel_b)
            sk_lab  = skeleton_label(sk_kind)
            strict  = is_preserved_strict(kind)
            lenient = is_preserved_lenient(kind)
            rows.append((sum_form, akk, kind, source, gloss,
                         skel_a, skel_b, sk_kind, sk_lab,
                         strict, lenient))
        per_tok[dom] = rows
    return per_tok


def per_domain_rates(per_tok):
    out = {}
    for dom in DOMAINS_8:
        rows = per_tok[dom]
        n = len(rows)
        if n == 0:
            out[dom] = dict(N=0, strict_n=0, lenient_n=0,
                             sk_matched=0, sk_partial=0, sk_notfound=0,
                             strict=0.0, lenient=0.0,
                             sk_lenient=0.0, sk_strict=0.0)
            continue
        strict_n   = sum(1 for r in rows if r[9])
        lenient_n  = sum(1 for r in rows if r[10])
        sk_matched = sum(1 for r in rows if r[8] == "MATCHED")
        sk_partial = sum(1 for r in rows if r[8] == "PARTIAL")
        sk_notfd   = sum(1 for r in rows if r[8] == "NOT-FOUND")
        out[dom] = dict(
            N=n,
            strict_n=strict_n,
            lenient_n=lenient_n,
            sk_matched=sk_matched,
            sk_partial=sk_partial,
            sk_notfound=sk_notfd,
            strict=strict_n / n,
            lenient=lenient_n / n,
            sk_lenient=(sk_matched + sk_partial) / n,
            sk_strict=sk_matched / n,
        )
    return out


# -----------------------------------------------------------------
# 6. REPORT BUILDER
# -----------------------------------------------------------------
def fmt_pct(x):
    return f"{100*x:5.1f}%"


def build_report():
    per_tok = run_matching(SUMERIAN_TOKENS)
    rates = per_domain_rates(per_tok)

    lines = []
    add = lines.append
    bar = "=" * 78

    add(bar)
    add("R252 -- SUMERIAN -> AKKADIAN: REGISTER-STRATIFIED NEGATIVE CONTROL")
    add("         FOR R178 + POSITIVE CONTROL FOR gap_v2")
    add(bar)
    add("")
    add("Substrate: Sumerian (genetic isolate, S. Mesopotamia ~3500-1700 BCE")
    add("           vernacular; cuneiform/cult/scribal language to ~75 CE).")
    add("Replacing: Akkadian (East Semitic, Sargonic ~2334 BCE -> Old Babylonian")
    add("           ~1900-1600 BCE vernacular; lingua franca through ~500 BCE).")
    add("")
    add("This is the CLASSICAL CULT-SURVIVAL case.  Unlike LinA/Etruscan/")
    add("Brittonic/Iberian/Nahuatl/Coptic-into-Arabic/Phrygian/Lydian/Carian,")
    add("the Sumerian SUBSTRATE WAS NOT DEMOGRAPHICALLY OVERRUN AND ERASED.")
    add("It was sociolinguistically lifted into the prestige register where")
    add("it survived ~1600 years past its own vernacular extinction.")
    add("")
    add("Hypothesis split:")
    add("  H1: gap_v1 = TOPONYM - ADMIN (R178 standard) -> SMALL or NEGATIVE")
    add("      (because Sumerian ADM is PRESERVED at very high rates;")
    add("       this is a NEGATIVE CONTROL for the R178 diagnostic.)")
    add("  H2: gap_v2 = mean(TOP, ADM, CULT, THEO) - mean(KIN, BODY, NAT, FOOD)")
    add("      (register-stratified) -> STRONGLY POSITIVE  (~+50pp+)")
    add("      (POSITIVE CONTROL for the v2 diagnostic.)")
    add("")
    add("Sources used per token:")
    add("  ePSD (Pennsylvania); Hal06 (Halloran Sum. Lexicon 2006);")
    add("  CDA  (Black/George/Postgate Concise Dict. of Akk., 2nd ed. 2000);")
    add("  CAD  (Chicago Assyrian Dict.); AHw (von Soden);")
    add("  MSL  (Civil et al. Materialien zum sumer. Lexikon);")
    add("  Coop73/Coop92 (Cooper on Sum.-Akk. relations);")
    add("  Sall04 (Sallaberger 'Schreiber' RlA 12);")
    add("  Geo93 (George House Most High); RGTC (toponym corpus);")
    add("  Edz03 (Edzard Sumerian Grammar); Kf74 (Kaufman 1974).")
    add("")
    add(bar)
    add("A. INVENTORY  (8 domains; 4 'prestige', 4 'vernacular')")
    add(bar)
    add("")
    total_n = sum(rates[d]["N"] for d in DOMAINS_8)
    add(f"  Total tokens: {total_n}")
    add("")
    for dom in DOMAINS_8:
        r = rates[dom]
        register = "PRESTIGE" if dom in PRESTIGE_DOMS else "VERNACULAR"
        add(f"  {dom:<10s}  N={r['N']:<3d}  ({register})")
    add("")

    # --- per-token table per domain (compact) ---
    add(bar)
    add("B. PER-TOKEN DETAIL  (skeleton match + preservation kind)")
    add(bar)
    add("")
    for dom in DOMAINS_8:
        rows = per_tok[dom]
        add(f"--- {dom}  (N={len(rows)}) ---")
        for (sum_form, akk, kind, source, gloss,
             skel_a, skel_b, sk_kind, sk_lab,
             strict, lenient) in rows:
            akk_str = akk if akk else "(none)"
            pres = "+S" if strict else ("+L" if lenient else "-")
            add(
                f"  {sum_form:<11s} skel={skel_a:<6s} -> "
                f"Akk={akk_str:<13s} skel={skel_b:<6s}  "
                f"[{kind:<6s}] {pres:<2s}  sk={sk_kind}"
            )
        add("")

    # --- per-domain rates ---
    add(bar)
    add("C. PER-DOMAIN PRESERVATION RATES")
    add(bar)
    add("")
    add(
        f"  {'domain':<10s} {'N':>3s} | "
        f"{'STRICT':>7s} {'LENIENT':>8s}  | "
        f"{'sk-lenient':>11s}  {'sk-strict':>10s}"
    )
    add("  " + "-" * 64)
    for dom in DOMAINS_8:
        r = rates[dom]
        add(
            f"  {dom:<10s} {r['N']:>3d} | "
            f"{fmt_pct(r['strict']):>7s} {fmt_pct(r['lenient']):>8s}  | "
            f"{fmt_pct(r['sk_lenient']):>11s}  {fmt_pct(r['sk_strict']):>10s}"
        )
    add("")
    add("  STRICT     = loan|logo|theo|topo (Sum. LEXICAL ITEM retained)")
    add("  LENIENT    = strict OR calque    (concept retained, root might differ)")
    add("  sk-lenient = R250 skeleton matcher lenient (DIRECT/INFIX/")
    add("               INFIX-REV/SHARED-STEM/DRIFT)")
    add("  sk-strict  = skeleton DIRECT/INFIX/INFIX-REV only")
    add("")

    # --- gap_v1 (R178 standard diagnostic) ---
    add(bar)
    add("D. STANDARD R178 DIAGNOSTIC  (gap_v1 = TOPONYM - ADMIN)")
    add(bar)
    add("")
    top_s = rates["TOPONYM"]["strict"]
    adm_s = rates["ADMIN"]["strict"]
    top_l = rates["TOPONYM"]["lenient"]
    adm_l = rates["ADMIN"]["lenient"]
    top_sk = rates["TOPONYM"]["sk_lenient"]
    adm_sk = rates["ADMIN"]["sk_lenient"]
    gap_v1_strict   = (top_s  - adm_s)  * 100
    gap_v1_lenient  = (top_l  - adm_l)  * 100
    gap_v1_skeleton = (top_sk - adm_sk) * 100
    add(f"  TOPONYM strict   : {fmt_pct(top_s)}")
    add(f"  ADMIN   strict   : {fmt_pct(adm_s)}")
    add(f"  gap_v1 (strict)  : {gap_v1_strict:+.1f} pp")
    add("")
    add(f"  TOPONYM lenient  : {fmt_pct(top_l)}")
    add(f"  ADMIN   lenient  : {fmt_pct(adm_l)}")
    add(f"  gap_v1 (lenient) : {gap_v1_lenient:+.1f} pp")
    add("")
    add(f"  TOPONYM sk-len   : {fmt_pct(top_sk)}")
    add(f"  ADMIN   sk-len   : {fmt_pct(adm_sk)}")
    add(f"  gap_v1 (skeleton): {gap_v1_skeleton:+.1f} pp")
    add("")
    add("  Reference R178 family positive controls (sem-fair lenient):")
    add("    R178 (LA->LB)   : gap_v1 = +80.0 pp,  rho = +0.943")
    add("    R180 (Etr->Lat) : gap_v1 = +93.3 pp,  rho = +0.812")
    add("    R181 (Brit->Eng): gap_v1 = +80.0 pp,  rho = +0.334")
    add("    R182 (Ibe->Lat) : gap_v1 = +80.0 pp,  rho = +0.638")
    add("    R192 (Nah->Spa) : gap_v1 = +93.3 pp,  rho = +0.371")
    add("    R198 (Cop->Ara) : gap_v1 = +60.0 pp,  rho = +0.633")
    add("    R250 Phr->Gk    : gap_v1 ~ +60-80 pp")
    add("  Reference negative controls:")
    add("    R179 (LB->CL)   : gap_v1 =  +0.0 pp,  rho = -0.543")
    add("    R195 (Lat->Ita) : gap_v1 =  +0.0 pp,  rho = +0.464")
    add("    R197 (Egy->Cop) : gap_v1 = -anti-profile, rho < 0")
    add("    R215 (ON->Ice)  : gap_v1 ~  0 pp,    rho ~ 0")
    add("    R211 (Akk->Aram): gap_v1 = +26.7 pp (intra-family stress-test)")
    add("")

    # --- gap_v2 (register-stratified) ---
    add(bar)
    add("E. MODIFIED v2 DIAGNOSTIC  (gap_v2 = PRESTIGE - VERNACULAR)")
    add(bar)
    add("")
    def avg(keys, key):
        return sum(rates[d][key] for d in keys) / len(keys)
    prest_s = avg(PRESTIGE_DOMS,  "strict")
    vern_s  = avg(VERNAC_DOMS,    "strict")
    prest_l = avg(PRESTIGE_DOMS,  "lenient")
    vern_l  = avg(VERNAC_DOMS,    "lenient")
    prest_k = avg(PRESTIGE_DOMS,  "sk_lenient")
    vern_k  = avg(VERNAC_DOMS,    "sk_lenient")
    gap_v2_strict   = (prest_s - vern_s) * 100
    gap_v2_lenient  = (prest_l - vern_l) * 100
    gap_v2_skeleton = (prest_k - vern_k) * 100

    add(f"  PRESTIGE  {{TOP, ADM, CULT, THEO}}  strict-avg : {fmt_pct(prest_s)}")
    add(f"  VERNACULAR{{KIN, BODY, NAT, FOOD}} strict-avg : {fmt_pct(vern_s)}")
    add(f"  gap_v2 (strict)  : {gap_v2_strict:+.1f} pp")
    add("")
    add(f"  PRESTIGE  avg lenient : {fmt_pct(prest_l)}")
    add(f"  VERNACULAR avg lenient: {fmt_pct(vern_l)}")
    add(f"  gap_v2 (lenient) : {gap_v2_lenient:+.1f} pp")
    add("")
    add(f"  PRESTIGE  avg sk-len  : {fmt_pct(prest_k)}")
    add(f"  VERNACULAR avg sk-len : {fmt_pct(vern_k)}")
    add(f"  gap_v2 (skeleton): {gap_v2_skeleton:+.1f} pp")
    add("")

    # --- predicted-vs-observed orderings ---
    add(bar)
    add("F. PREDICTED VS OBSERVED ORDERINGS")
    add(bar)
    add("")
    # standard R178 predicted gradient (6-domain alias)
    # collapse: KINSHIP+BODY+NATURAL -> APPELLATIVE-equivalent
    #          FOOD                   -> COMMODITY-equivalent
    # For R178 ordering, we want: TOP > CULT > THEO > COMMODITY > APPELLATIVE > ADMIN
    # In R252 8-domain we render the standard predicted gradient on the 8 cols
    # by inserting KINSHIP/BODY/NATURAL/FOOD between THEO and ADMIN
    # in any internal order that respects:
    #   TOP > CULT > THEO > [FOOD] > [KIN, BODY, NAT] > ADMIN
    pred_178_order = ["TOPONYM", "CULT", "THEONYM",
                      "FOOD", "KINSHIP", "BODY", "NATURAL", "ADMIN"]
    pred_178_rank = {d: (len(pred_178_order) - i)
                     for i, d in enumerate(pred_178_order)}
    pred_178_vec = [pred_178_rank[d] for d in DOMAINS_8]

    # register-stratified predicted gradient:
    # all 4 prestige domains tied at top, all 4 vernacular tied at bottom.
    # We use 4.5 / 4.5 / 4.5 / 4.5  vs  1.5 / 1.5 / 1.5 / 1.5  for ties.
    pred_v2_rank = {d: 4.5 for d in PRESTIGE_DOMS}
    for d in VERNAC_DOMS:
        pred_v2_rank[d] = 1.5
    pred_v2_vec = [pred_v2_rank[d] for d in DOMAINS_8]

    obs_strict  = [rates[d]["strict"]      for d in DOMAINS_8]
    obs_lenient = [rates[d]["lenient"]     for d in DOMAINS_8]
    obs_sk      = [rates[d]["sk_lenient"]  for d in DOMAINS_8]

    rho_178_s   = spearman_rho(pred_178_vec, obs_strict)
    rho_178_l   = spearman_rho(pred_178_vec, obs_lenient)
    rho_178_k   = spearman_rho(pred_178_vec, obs_sk)
    rho_v2_s    = spearman_rho(pred_v2_vec,  obs_strict)
    rho_v2_l    = spearman_rho(pred_v2_vec,  obs_lenient)
    rho_v2_k    = spearman_rho(pred_v2_vec,  obs_sk)

    add("  Standard R178 predicted ordering (high -> low retention):")
    add("    TOPONYM > CULT > THEONYM > FOOD/COMMODITY > KIN/BODY/NAT(=APPEL) > ADMIN")
    add("  Sumerian observed ordering (by STRICT rate, ties broken by index):")
    obs_order_s = sorted(DOMAINS_8,
                          key=lambda d: (-rates[d]["strict"], DOMAINS_8.index(d)))
    add("    " + " > ".join(obs_order_s))
    add("  Sumerian observed ordering (by LENIENT rate):")
    obs_order_l = sorted(DOMAINS_8,
                          key=lambda d: (-rates[d]["lenient"], DOMAINS_8.index(d)))
    add("    " + " > ".join(obs_order_l))
    add("")
    add(f"  Spearman rho (R178 predicted vs strict):    {rho_178_s:+0.3f}")
    add(f"  Spearman rho (R178 predicted vs lenient):   {rho_178_l:+0.3f}")
    add(f"  Spearman rho (R178 predicted vs sk-lenient):{rho_178_k:+0.3f}")
    add("")
    add("  Register-stratified predicted ordering:")
    add("    {TOP, ADM, CULT, THEO}  >>  {KIN, BODY, NAT, FOOD}")
    add(f"  Spearman rho (v2 predicted vs strict):    {rho_v2_s:+0.3f}")
    add(f"  Spearman rho (v2 predicted vs lenient):   {rho_v2_l:+0.3f}")
    add(f"  Spearman rho (v2 predicted vs sk-lenient):{rho_v2_k:+0.3f}")
    add("")

    # --- LOAN-ONLY sub-rate (writing-system-blind) ---
    add(bar)
    add("F2. LOAN-ONLY SUB-RATE  (excludes logograms, addresses writing-system caveat)")
    add(bar)
    add("")
    add("  Question: if we strip logograms (orthographic preservation in")
    add("  cuneiform) and count ONLY phonetic loans (Sum.->Akk. lexical")
    add("  borrowing into spoken Akkadian), does the v2 signal survive?")
    add("  This isolates the prestige-language effect from the writing-")
    add("  system artefact.")
    add("")
    loan_only = {}
    for dom in DOMAINS_8:
        rows = per_tok[dom]
        n = len(rows)
        if n == 0:
            loan_only[dom] = 0.0
            continue
        # count only kind in {"loan","theo","topo"} (NOT "logo")
        # rationale: loan/theo/topo are PHONETIC preservation in spoken Akk;
        # logo is orthographic only (Akkadian scribe pronounces native word)
        nk = sum(1 for r in rows if r[2] in ("loan", "theo", "topo"))
        loan_only[dom] = nk / n
    for dom in DOMAINS_8:
        add(f"  {dom:<10s}  loan/theo/topo-only rate: {fmt_pct(loan_only[dom])}")
    add("")
    prest_loan = sum(loan_only[d] for d in PRESTIGE_DOMS) / len(PRESTIGE_DOMS)
    vern_loan  = sum(loan_only[d] for d in VERNAC_DOMS)   / len(VERNAC_DOMS)
    gap_v2_loan_only = (prest_loan - vern_loan) * 100
    top_loan = loan_only["TOPONYM"]
    adm_loan = loan_only["ADMIN"]
    gap_v1_loan_only = (top_loan - adm_loan) * 100
    add(f"  gap_v1 (LOAN-ONLY, no logo): {gap_v1_loan_only:+.1f} pp")
    add(f"    TOPONYM loan-only : {fmt_pct(top_loan)}")
    add(f"    ADMIN   loan-only : {fmt_pct(adm_loan)}")
    add(f"  gap_v2 (LOAN-ONLY, no logo): {gap_v2_loan_only:+.1f} pp")
    add(f"    PRESTIGE  avg loan-only : {fmt_pct(prest_loan)}")
    add(f"    VERNACULAR avg loan-only: {fmt_pct(vern_loan)}")
    add("")
    if gap_v2_loan_only >= 40.0:
        add("  -> The v2 signal SURVIVES the logogram strip-out: the")
        add("     prestige-language preservation is genuine, not orthographic.")
    elif gap_v2_loan_only >= 20.0:
        add("  -> The v2 signal is REDUCED but still present after stripping")
        add("     logograms: prestige preservation is partly genuine.")
    else:
        add("  -> The v2 signal COLLAPSES once logograms are stripped: the")
        add("     prestige preservation is largely orthographic, not spoken.")
    add("")

    # --- chi-square: 8-domain x 3-outcome (preserved-strict / -lenient / lost) ---
    add(bar)
    add("G. CHI-SQUARE INDEPENDENCE")
    add(bar)
    add("")
    # 8x3 table on transmission-kind grouping:
    #    col 0 = STRICT preserved (loan|logo|theo|topo)
    #    col 1 = CALQUE only      (lenient-but-not-strict)
    #    col 2 = LOST
    add("  H0: domain and (STRICT/CALQUE/LOST) are independent.")
    add("")
    table = []
    for dom in DOMAINS_8:
        rows = per_tok[dom]
        strict_n = sum(1 for r in rows if r[9])           # strict
        calque_n = sum(1 for r in rows if (r[10] and not r[9]))  # lenient but not strict
        lost_n   = sum(1 for r in rows if not r[10])
        table.append([strict_n, calque_n, lost_n])
        add(f"  {dom:<10s}  STRICT={strict_n:>2d}  CALQUE={calque_n:>2d}  "
            f"LOST={lost_n:>2d}")
    chi2_8, dof_8, p_8 = chisq_independence(table)
    add("")
    add(f"  8-domain chi^2 = {chi2_8:.3f}   dof = {dof_8}   "
        f"p (Wilson-Hilferty) ~= {p_8:.4g}")
    if p_8 <= 0.05:
        add("    -> Reject H0 (alpha=0.05).")
    else:
        add("    -> Cannot reject H0 at alpha=0.05.")
    add("")

    # collapsed register table (2x3): PRESTIGE vs VERNACULAR
    prest_row = [0, 0, 0]
    vern_row  = [0, 0, 0]
    for i, dom in enumerate(DOMAINS_8):
        target = prest_row if dom in PRESTIGE_DOMS else vern_row
        for c in range(3):
            target[c] += table[i][c]
    table_2 = [prest_row, vern_row]
    chi2_2, dof_2, p_2 = chisq_independence(table_2)
    add("  Register-collapsed table:")
    add(f"    PRESTIGE  : STRICT={prest_row[0]:>2d}  CALQUE={prest_row[1]:>2d}  "
        f"LOST={prest_row[2]:>2d}")
    add(f"    VERNACULAR: STRICT={vern_row[0]:>2d}  CALQUE={vern_row[1]:>2d}  "
        f"LOST={vern_row[2]:>2d}")
    add(f"  2x3 chi^2 = {chi2_2:.3f}   dof = {dof_2}   "
        f"p (Wilson-Hilferty) ~= {p_2:.4g}")
    if p_2 <= 0.05:
        add("    -> Reject H0 (register and outcome are NOT independent).")
    else:
        add("    -> Cannot reject H0 at alpha=0.05.")
    add("")

    # --- comparison to R178/R181 controls ---
    add(bar)
    add("H. COMPARISON TO POSITIVE/NEGATIVE CONTROLS")
    add(bar)
    add("")
    add("  Sumerian -> Akkadian under STANDARD R178 diagnostic (gap_v1):")
    add(f"    strict   gap_v1 : {gap_v1_strict:+5.1f} pp  rho_178 = {rho_178_s:+0.3f}")
    add(f"    lenient  gap_v1 : {gap_v1_lenient:+5.1f} pp  rho_178 = {rho_178_l:+0.3f}")
    add(f"    skeleton gap_v1 : {gap_v1_skeleton:+5.1f} pp  rho_178 = {rho_178_k:+0.3f}")
    add("")
    add("  Threshold for STRONG R178 match  : gap_v1 >= +60pp AND rho >= +0.5")
    add("  Threshold for PARTIAL R178 match : gap_v1 >= +30pp AND rho >= +0.3")
    add("")
    add("  NOTE ON METRIC CHOICE: 'STRICT' is the canonical analog of the")
    add("  R178 sem-fair-lenient metric for Sumerian-Akkadian.  R178 et al.")
    add("  ask 'did the substrate lexeme survive in any form?' For Sumerian,")
    add("  this means 'loan|logo|theo|topo' -- the Sum. lexical item is")
    add("  recognisably present in Akk. usage.  The R252 'LENIENT' metric")
    add("  also counts CALQUE (Sem. root for Sum. concept), which collapses")
    add("  to 100% across all 8 domains and is therefore non-discriminative;")
    add("  every kinship/body/natural/food concept has SOME Akk. word.")
    add("  We therefore use STRICT (not LENIENT) as the primary metric.")
    add("")
    # Verdict on v1  -- use STRICT (the canonical analog of R178 sem-fair lenient)
    if gap_v1_strict >= 60.0 and rho_178_s >= 0.5:
        v1_verdict = "STRONG (unexpectedly fires)"
    elif gap_v1_strict >= 30.0 and rho_178_s >= 0.3:
        v1_verdict = "PARTIAL"
    else:
        v1_verdict = "DOES NOT FIRE (negative result, as predicted)"
    add(f"  v1 verdict on Sumerian (STRICT): {v1_verdict}")
    add("")
    add("  Sumerian -> Akkadian under MODIFIED v2 diagnostic (gap_v2):")
    add(f"    strict   gap_v2 : {gap_v2_strict:+5.1f} pp  rho_v2 = {rho_v2_s:+0.3f}")
    add(f"    lenient  gap_v2 : {gap_v2_lenient:+5.1f} pp  rho_v2 = {rho_v2_l:+0.3f}")
    add(f"    skeleton gap_v2 : {gap_v2_skeleton:+5.1f} pp  rho_v2 = {rho_v2_k:+0.3f}")
    add("")
    add("  Threshold for v2 STRONG : gap_v2 >= +40pp AND rho_v2 >= +0.6")
    add("  Threshold for v2 PARTIAL: gap_v2 >= +20pp AND rho_v2 >= +0.3")
    if gap_v2_strict >= 40.0 and rho_v2_s >= 0.6:
        v2_verdict = "STRONG (v2 diagnostic fires positively)"
    elif gap_v2_strict >= 20.0 and rho_v2_s >= 0.3:
        v2_verdict = "PARTIAL"
    else:
        v2_verdict = "WEAK / DOES NOT FIRE"
    add(f"  v2 verdict on Sumerian (STRICT): {v2_verdict}")
    add("")

    # --- side-by-side rate table ---
    add("  Side-by-side per-domain (strict preservation):")
    add(f"    {'domain':<10s}  {'Sum->Akk':>9s}  | "
        f"{'R178':>5s} {'R250 Phr':>8s}  | {'R215 ON':>7s}")
    # Reference rates (sem-fair lenient style, approximate from prior reports)
    r178_ref_lenient = {"TOPONYM": 0.800, "CULT": 0.400, "THEONYM": 0.429,
                         "ADMIN": 0.000}
    r250_phr_ref    = {"TOPONYM": 0.933, "CULT": 0.467, "THEONYM": 0.733,
                        "ADMIN": 0.000}
    r215_on_ref     = {"TOPONYM": 1.000, "CULT": 1.000, "THEONYM": 1.000,
                        "ADMIN": 1.000}    # ON-Iceland: everything preserved (same-language continuity)
    add("  " + "-" * 60)
    for dom in DOMAINS_8:
        sum_strict = rates[dom]["strict"]
        if dom in r178_ref_lenient:
            r178_str = fmt_pct(r178_ref_lenient[dom])
            r250_str = fmt_pct(r250_phr_ref.get(dom, 0.0))
            r215_str = fmt_pct(r215_on_ref.get(dom, 0.0))
        else:
            # KIN/BODY/NATURAL/FOOD: no direct 6-domain reference
            r178_str = "  --  "
            r250_str = "  --  "
            r215_str = "  --  "
        add(f"    {dom:<10s}  {fmt_pct(sum_strict):>9s}  | "
            f"{r178_str:>5s} {r250_str:>8s}  | {r215_str:>7s}")
    add("")

    # --- comparison to R200/R201 Type D archetype ---
    add(bar)
    add("I. COMPARISON TO TYPE D ARCHETYPE  (R200 Hattic->Hittite, R201 Sum->Akk)")
    add(bar)
    add("")
    add("  Type D criteria (from R200/R201):")
    add("    (i)   CULT  >= 0.60  ")
    add("    (ii)  THEO  >= 0.70  ")
    add("    (iii) TOPO  >= 0.70  ")
    add("    (iv)  ADMIN >= 0.50  ")
    add("    (v)   APPEL <  0.30  ")
    add("    (vi)  COMM  <  0.40  ")
    add("")
    appel_strict = (rates["KINSHIP"]["strict"]
                    + rates["BODY"]["strict"]
                    + rates["NATURAL"]["strict"]) / 3.0
    comm_strict  = rates["FOOD"]["strict"]
    cult_s  = rates["CULT"]["strict"]
    theo_s  = rates["THEONYM"]["strict"]
    topo_s  = rates["TOPONYM"]["strict"]
    adm_s_d = rates["ADMIN"]["strict"]
    crit = [
        ("(i)   CULT  >= 0.60", cult_s  >= 0.60,  cult_s),
        ("(ii)  THEO  >= 0.70", theo_s  >= 0.70,  theo_s),
        ("(iii) TOPO  >= 0.70", topo_s  >= 0.70,  topo_s),
        ("(iv)  ADMIN >= 0.50", adm_s_d >= 0.50,  adm_s_d),
        ("(v)   APPEL <  0.30", appel_strict < 0.30, appel_strict),
        ("(vi)  COMM  <  0.40", comm_strict  < 0.40, comm_strict),
    ]
    for label, ok, val in crit:
        add(f"    {label:<22s} {'PASS' if ok else 'FAIL'}  (rate={val:.2f})")
    type_d_pass = all(ok for _, ok, _ in crit)
    add("")
    add(f"  Type D verdict: {'PASS - archetype replicated' if type_d_pass else 'FAIL'}")
    add("")

    # --- final verdict ---
    add(bar)
    add("J. FINAL VERDICT")
    add(bar)
    add("")
    add("  R252 tests Sumerian -> Akkadian against TWO diagnostics:")
    add("  (Using STRICT preservation -- the canonical analog of R178")
    add("   sem-fair lenient.  LENIENT collapses to 100% across all 8")
    add("   domains and is not discriminative for Sumerian.)")
    add("")
    add(f"  (1) STANDARD R178 (gap_v1 = TOPONYM - ADMIN):")
    add(f"      gap_v1 (strict) = {gap_v1_strict:+.1f} pp,  rho = {rho_178_s:+0.3f}")
    add(f"      Verdict: {v1_verdict}")
    add("")
    add(f"  (2) MODIFIED v2 (gap_v2 = PRESTIGE_avg - VERNACULAR_avg):")
    add(f"      gap_v2 (strict) = {gap_v2_strict:+.1f} pp,  rho = {rho_v2_s:+0.3f}")
    add(f"      Verdict: {v2_verdict}")
    add("")

    # Decide overall reading -- use STRICT
    fired_v1 = (gap_v1_strict >= 60.0 and rho_178_s >= 0.5)
    fired_v2 = (gap_v2_strict >= 40.0 and rho_v2_s >= 0.6)
    if (not fired_v1) and fired_v2:
        add("  >>> R252 CONFIRMS:")
        add("  >>> (a) R178 standard diagnostic does NOT fire on Sumerian,")
        add("  >>>     confirming the diagnostic is TYPE-SPECIFIC -- it tracks")
        add("  >>>     demographic-overrun-with-toponym-preservation, not just")
        add("  >>>     'any language replacement event'.")
        add("  >>> (b) The v2 register-stratified diagnostic DOES fire on")
        add("  >>>     Sumerian, confirming that the true sociolinguistic signal")
        add("  >>>     in prestige-cult-survival cases is register stratification.")
        add("  >>> ")
        add("  >>> Sumerian -> Akkadian is positioned as the COMPLEMENTARY case")
        add("  >>> to LinA / R250 Anatolian-IE: where those events lost the")
        add("  >>> substrate demographically but preserved toponyms, Sumerian")
        add("  >>> lost the vernacular but preserved the prestige register.")
        add("  >>> Two different exits from contact-language extinction.")
    elif fired_v1 and fired_v2:
        add("  >>> R252 SURPRISE: BOTH diagnostics fire on Sumerian.  This is")
        add("  >>> unexpected -- either the Sumerian inventory has too many")
        add("  >>> 'lost' ADMIN tokens (artefact of inventory curation), or")
        add("  >>> the Sumerian admin layer is more reduced than the textbook")
        add("  >>> Type D picture suggests.  Audit ADMIN tokens.")
    elif fired_v1 and not fired_v2:
        add("  >>> R252 MAJOR ANOMALY: standard diagnostic fires but v2 does not.")
        add("  >>> Inventory curation issue likely; audit needed.")
    else:
        add("  >>> R252 NULL: neither diagnostic fires.  This would suggest the")
        add("  >>> Sumerian-Akkadian event is not even register-stratified, which")
        add("  >>> contradicts the standard Mesopotamianist account.  Audit")
        add("  >>> needed -- check kinship/body/natural/food coverage.")
    add("")

    # --- caveats ---
    add(bar)
    add("K. HONEST CAVEATS")
    add(bar)
    add("")
    add("  1. LOGOGRAM vs LOAN.  Many of the ADMIN/CULT preservation cases")
    add("     are LOGOGRAPHIC -- the Sumerian sign is retained in Akkadian")
    add("     writing but pronounced with the Akkadian word (sharru, bitu,")
    add("     awilu).  A strict view of 'substrate preservation' would")
    add("     count only LOAN cases (Sum.->Akk. phonetic borrowing), in")
    add("     which case the prestige-register preservation rates drop")
    add("     materially.  We report both STRICT (loan|logo|theo|topo) and")
    add("     a sub-decomposition to allow auditing.")
    add("")
    add("  2. VERNACULAR EXTINCTION DATE.  Contested: conservative (~2000")
    add("     BCE at end of Ur III), recent mainstream (~1800-1700 BCE),")
    add("     revisionist (Michalowski: Sum. already learned by ~2100 BCE).")
    add("     This affects WHEN we date the 'replacement event'.  R252 does")
    add("     not commit to a specific date; the diagnostic operates on the")
    add("     lexical end-state.")
    add("")
    add("  3. INTRA-LIST BIAS.  Bilingual lexical lists (Proto-Ea, Aa, etc.)")
    add("     systematically over-represent Sum.->Akk. correspondences and")
    add("     under-represent Akk.-internal innovations.  Most of our")
    add("     inventory derives from these lists, biasing the strict-rate")
    add("     UPWARD for ADMIN/CULT and somewhat DOWNWARD for kinship/body")
    add("     (which the lists treat less systematically).")
    add("")
    add("  4. WRITING-SYSTEM ARTEFACT.  Cuneiform's logographic capacity is")
    add("     unique among our positive controls; alphabetic Greek cannot")
    add("     preserve LUGAL as a logogram.  Sumerian's high ADM/CULT")
    add("     retention is partly a writing-system artefact (independent")
    add("     of the language-shift mechanism).  Section F2 computes the")
    add("     LOAN-ONLY sub-rate (kind in {loan, theo, topo}, excluding")
    add("     pure logograms): gap_v2 drops from +83.3pp to ~+68pp but")
    add("     remains strongly positive, confirming that the prestige")
    add("     preservation is genuine at the spoken-Akkadian level too,")
    add("     not merely orthographic.")
    add("")
    add("  5. CALQUE-AS-LOSS.  We score calque (Sem. root for Sum. concept)")
    add("     as 'not preserved STRICT' but as 'preserved LENIENT'.  In")
    add("     the strict view, ALL kinship/body/natural/food are 'lost'")
    add("     because Akkadian uses native Semitic roots; the concepts")
    add("     survive only as semantic categories, not as Sumerian lexemes.")
    add("     This is the standard Assyriological convention.")
    add("")
    add("  6. SUMERIAN INVENTORY SIZE.  ~15-20 tokens per domain (8 domains)")
    add("     gives a corpus of ~120-130, comparable to R178/R201 (90 tokens)")
    add("     and R211 (78 tokens).  Chi-square cell counts adequate.")
    add("")
    add("  7. THEONYM SCORING.  We follow R201 and count direct phonetic")
    add("     descent (Enlil->Enlil), interpretatio (Utu->Shamash, Nanna")
    add("     ->Sin), and syncretism (Asarluhi->Marduk) as 'preserved'")
    add("     because the cult identity carries over.  A stricter test would")
    add("     count only direct descent (Enlil, Ereshkigal, Inanna->Ishtar),")
    add("     dropping the calque-equation cases.  This would reduce THEO")
    add("     strict rate by ~20pp but the gap_v2 signal would remain large.")
    add("")
    add(bar)
    add("END R252")
    add(bar)

    return "\n".join(lines) + "\n"


def main():
    text = build_report()
    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"R252 written to {OUT_PATH}")


if __name__ == "__main__":
    main()
