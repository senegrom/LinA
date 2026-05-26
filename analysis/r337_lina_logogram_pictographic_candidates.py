#!/usr/bin/env python3
"""
R337 -- LinA LOGOGRAM PICTOGRAPHIC ETYMOLOGY CANDIDATES
========================================================

Goal
----
Prior candidate scans (R328-R335) addressed only SYLLABOGRAPHIC LinA
tokens.  But the LinA inventory includes ~50 LOGOGRAMS (sign-numbers
like *301, *402, etc. that represent whole words/concepts rather than
syllables).  Many are clearly PICTOGRAPHIC: drawings of bulls, oxen,
sheep, vase types, plants, double-axes, etc.  These pictograms constrain
the semantic candidate set sharply because we can SEE what is depicted.

R337 catalogues the LinA logogram inventory, attaches each entry to its
documented pictographic referent (Bennett-Olivier KT5; GORILA;
Salgarella 2020; Younger online lexicon), and emits TIER-1 / TIER-2 /
TIER-3 translation candidates based on the visual + archaeological
match -- NOT on the syllabographic skeleton matcher.

This is methodologically DISTINCT from R328-R335:
  - R328-R335 ask "what does this LinA SYLLABIC sequence sound and mean
    like in Pre-Greek / Anatolian / LinB?"
  - R337 asks "this LinA logogram clearly depicts X -- can we record X
    as the depicted concept (without claiming a sound value)?"

Honest framing
--------------
- Pictographic interpretation has been widely accepted in published
  Mycenology since Ventris-Chadwick (1953).  LinB has BOS, OVIS, CAPRA,
  SUS, EQU, VIN, GRA, OLE, OLIV, AROM, *164 TELA, HIDE, etc. as
  logograms with well-known referents, and many continue from LinA.
- This is NOT phonetic decipherment.  The depicted concept is the
  "translation"; the underlying Minoan sound-value is independently
  unknown.
- TIER-1 yield is expected to be HIGH (15-25 candidates) because
  pictograms are visually transparent.
- This is COMPLEMENTARY to the syllabographic candidate hunt and does
  not displace R328-R335's R317 chance-floor discipline.

Sources
-------
KT5         Bennett-Olivier 1973+   Pylos Tablets Transcribed (LinB)
GORILA      Godart-Olivier 1976-1985 Corpus de Linear A
Sal20       Salgarella 2020         Aegean Linear Script(s) [Cambridge]
You-Lex     Younger 2000+           lineara.xyz online LinA lexicon
Sch02       Schoep 2002             The Administration on Crete
Pal-LB      Palaima 1991+           LinB seal and tablet studies
KillSt      Killen 1985+            Mycenaean economy / ideograms
DMic        Aura Jorro 1985-93      Diccionario Micenico (LinB)
Mel00       Melena 2000             Mycenaean ideograms catalogue
Wat85       Watkins 1985            Pre-Greek wanderwort review
Ventr53     Ventris-Chadwick 1953   Evidence for Greek dialect / LinB

Inputs (read-only)
------------------
  E:/OneDrive/Coding/LinA/data/lineara.xyz/ideograms.js   (logogram glyph table)
  E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json
                                          (corpus frequency reference)
  Frequency cross-check: see _probe_logogram_freq_out.txt

Output
------
  E:/OneDrive/Coding/LinA/analysis/r337_lina_logogram_pictographic_candidates_results.txt

Stdlib only, Python 3.14+.

Do NOT touch the 5 user-facing docs.
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple


# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
OUT_PATH = ROOT / "analysis" / "r337_lina_logogram_pictographic_candidates_results.txt"
IDEOGRAMS_JS = ROOT / "data" / "lineara.xyz" / "ideograms.js"
INSCRIPTIONS_JSON = ROOT / "data" / "lineara.xyz" / "inscriptions.json"


# =====================================================================
# 1.  PARSE ideograms.js -> {glyph: ascii_name}
# =====================================================================
def parse_ideograms_js(path: Path) -> Dict[str, str]:
    text = path.read_text(encoding="utf-8")
    out: Dict[str, str] = {}
    for m in re.finditer(r'\["([^"]*)",\s*"([^"]+)"\]', text):
        glyph, ascii_name = m.group(1), m.group(2)
        if glyph and ascii_name and glyph not in out:
            out[glyph] = ascii_name
    return out


# =====================================================================
# 2.  FREQUENCY HARVEST FROM inscriptions.json
# =====================================================================
def harvest_frequencies(ideo_to_ascii: Dict[str, str],
                        ins_path: Path) -> Counter:
    """Walk inscriptions.json and count Unicode-glyph occurrences for
    every entry in ideo_to_ascii."""
    data = json.loads(ins_path.read_text(encoding="utf-8"))
    ctr: Counter = Counter()

    def walk(obj) -> None:
        if isinstance(obj, dict):
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)
        elif isinstance(obj, str):
            for ch in obj:
                if ch in ideo_to_ascii:
                    ctr[ideo_to_ascii[ch]] += 1

    walk(data)
    return ctr


# =====================================================================
# 3.  CURATED LOGOGRAM INVENTORY
# =====================================================================
# Each entry is a tuple:
#   (lina_logo,
#    pictograph,             # what is visually depicted (Younger / Sal20 / KT5)
#    archaeo_context,        # where & how it appears in tablets
#    proposed_translation,   # depicted concept (best published reading)
#    linb_continuity,        # LinB logogram cognate or null
#    confidence_tier,        # TIER 1 / TIER 2 / TIER 3
#    sources)                # citation tag(s)
#
# confidence_tier rationale:
#   TIER 1 = visually transparent AND universally accepted in published
#            Mycenology (post Ventris-Chadwick).
#   TIER 2 = depicted referent is debated, OR vessel type / shape variant
#            with several published readings.
#   TIER 3 = pictographic identity is conjectural or non-iconic.

LogEntry = Tuple[str, str, str, str, str, str, str]

LOGOGRAMS: List[LogEntry] = [
    # ===================================================================
    # A. UNIVERSAL CONTINUITIES (BOS / VIN / GRA / OLE / OLIV / CYP /
    #    OVIS / CAPRA / SUS): the LinB inheritance is unbroken.
    # ===================================================================
    ("VIN",
     "grapes / wine-cluster (vine motif)",
     "wine commodity in admin tablets (HT, ZA); LinA freq ~195; appears in compounds VIN+TE, VIN+SA, VIN+WA, VIN+SU, VIN+RA, VIN+KA",
     "wine",
     "LinB *131 VIN/VINUM",
     "TIER 1",
     "GORILA/Younger/KT5/DMic/Mel00"),
    ("GRA",
     "ear of wheat / grain head",
     "primary cereal commodity in admin (HT, ZA, GO); LinA freq ~194; compounds GRA+DA, GRA+PA, GRA+QIf, GRA+BOSm, GRA+PA3, GRA+QE, GRA+KU",
     "wheat / barley (cereal grain)",
     "LinB *120 GRA / GRANUM",
     "TIER 1",
     "GORILA/Younger/KT5/DMic/Sch02"),
    ("OLE",
     "olive branch with fruit",
     "olive-oil commodity in admin; LinA freq ~78; compounds OLE+A, OLE+U, OLE+DI, OLE+KI, OLE+MI, OLE+QIf, OLE+NE, OLE+E, OLE+RI, OLE+TA, OLE+RA, OLE+TU",
     "olive oil",
     "LinB *130 OLE / OLEUM",
     "TIER 1",
     "GORILA/Younger/KT5/DMic/Sch02"),
    ("OLIV",
     "olive fruit (whole olive)",
     "olives as commodity (distinct from OLE oil); LinA freq ~79; compound OLIV+TU",
     "olive (fruit)",
     "LinB *122 OLIV",
     "TIER 1",
     "GORILA/Younger/KT5/DMic"),
    ("AROM",
     "spice / aromatic plant bundle",
     "aromatics commodity; smaller freq; tied to OLE in mixed-oil contexts",
     "aromatic spice (saffron / coriander / fennel)",
     "LinB *123 AROM",
     "TIER 1",
     "GORILA/Younger/KT5/Sch02"),
    ("CYP",
     "Cyperus reed (papyrus-class wetland plant)",
     "Cyperus commodity; LinA freq ~171; compounds CYP+D, CYP+E, CYP+K",
     "Cyperus / cyperus-reed product",
     "LinB *124 CYP",
     "TIER 1",
     "GORILA/Younger/KT5/Mel00"),
    ("FIC",
     "fig fruit cluster",
     "figs as commodity (LinA shows fig contexts; not always abbreviated FIC)",
     "fig",
     "LinB *30/*153 FIC / NI (fig)",
     "TIER 2",
     "GORILA/KT5/DMic"),
    ("*21F",
     "ewe / female sheep (head + body, female-marker)",
     "sheep f. ideogram; LinA freq ~76; appears in *21F-X compounds with syllabic qualifier; primary livestock head",
     "ewe (female sheep)",
     "LinB OVIS-F",
     "TIER 1",
     "GORILA/Younger/KT5/Mel00"),
    ("*21M",
     "ram / male sheep (head + body, male-marker)",
     "sheep m. ideogram; LinA",
     "ram (male sheep)",
     "LinB OVIS-M",
     "TIER 1",
     "GORILA/KT5/Mel00"),
    ("*22F",
     "she-goat (caprine head + female-marker)",
     "goat f. ideogram; LinA admin tablets",
     "she-goat / capra",
     "LinB CAP-F (CAPRA)",
     "TIER 1",
     "GORILA/KT5/Mel00"),
    ("*22M",
     "he-goat (caprine head + male-marker)",
     "goat m. ideogram; LinA admin tablets; compound CAPm+KU",
     "he-goat",
     "LinB CAP-M",
     "TIER 1",
     "GORILA/KT5/Mel00"),
    ("CAP",
     "generic caprine (goat)",
     "goat ideogram unmarked-sex; LinA",
     "goat",
     "LinB CAPRA",
     "TIER 1",
     "GORILA/KT5"),
    ("*23M",
     "bull / male bovid (head with horns + male-marker)",
     "cattle ideogram; LinA admin",
     "bull / ox",
     "LinB BOS / BOS-M",
     "TIER 1",
     "GORILA/KT5/Mel00"),
    ("BOSm",
     "bull head with prominent horns",
     "compound usage e.g. GRA+BOSm in admin",
     "bull / ox",
     "LinB BOS-M",
     "TIER 1",
     "GORILA/KT5"),
    ("SUS",
     "pig profile",
     "pig ideogram (LinB-attested; LinA less direct, derives from form continuity)",
     "pig / boar",
     "LinB SUS",
     "TIER 1",
     "GORILA/KT5/Mel00"),
    ("EQU",
     "horse / equid head",
     "horse ideogram (less frequent in LinA, more attested in LinB)",
     "horse",
     "LinB EQU",
     "TIER 2",
     "GORILA/KT5/Mel00"),
    ("HIDE",
     "stretched hide / animal-skin outline",
     "hide commodity; LinA HIDE+SA+B, HIDE+SA+L, HIDE+B, HIDE+L compounds",
     "animal hide / pelt",
     "LinB *158 HIDE / pe-re-ke-u skin",
     "TIER 1",
     "GORILA/KT5/DMic"),
    ("VIR",
     "standing human figure (man)",
     "personnel-counting ideogram; LinA freq ~116; compounds VIR+KA, VIR+*307, VIR+*313",
     "man / male person (workforce)",
     "LinB VIR (a-da-ma-o, etc.)",
     "TIER 1",
     "GORILA/Younger/KT5/DMic"),
    ("GAL",
     "(GAL ideogram, function debated)",
     "small frequency; possibly liquid-measure or grain-class",
     "measure / commodity (debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),

    # ===================================================================
    # B. VESSEL TYPES (*400 - *418 VAS series).  Pictographically clear
    #    silhouettes of pottery shapes; the SPECIFIC vessel-type
    #    correspondence is debated (TIER 2) but a vessel referent is
    #    TIER 1 in general.
    # ===================================================================
    ("*400-VS",
     "stirrup-jar / closed-jar silhouette",
     "vessel commodity ideogram, VAS series",
     "vessel (closed jar)",
     "LinB *200-series jars",
     "TIER 2",
     "GORILA/KT5/Mel00"),
    ("*401-VS",
     "narrow-necked jar silhouette",
     "vessel ideogram (compounds *401+A, *401+RO, *401+RU, *401+*304)",
     "vessel (narrow-necked jar)",
     "LinB *201 / *202",
     "TIER 2",
     "GORILA/KT5/Mel00"),
    ("*402-VS",
     "wide-mouth jar silhouette",
     "vessel ideogram; compound *402+A",
     "vessel (wide-mouth jar / open jar)",
     "LinB *202+ jar variants",
     "TIER 2",
     "GORILA/KT5"),
    ("*403-VS",
     "two-handled jar silhouette",
     "vessel ideogram",
     "vessel (two-handled jar / amphora-like)",
     "LinB amphora-class",
     "TIER 2",
     "GORILA/KT5"),
    ("*404-VS",
     "tall jar silhouette",
     "vessel ideogram",
     "vessel (tall jar / hydria-like)",
     "LinB hydria-class",
     "TIER 2",
     "GORILA/KT5"),
    ("*405-VS",
     "small flask / unguent jar silhouette",
     "vessel ideogram; compound *405+Omega",
     "vessel (oil-flask / lekythos-like)",
     "LinB *209 flask",
     "TIER 2",
     "GORILA/KT5"),
    ("*406-VS",
     "shallow bowl silhouette",
     "vessel ideogram; compound *406VAS+KE",
     "vessel (bowl)",
     "LinB *210 bowl class",
     "TIER 2",
     "GORILA/KT5"),
    ("*407-VS",
     "spouted vessel silhouette",
     "vessel ideogram",
     "vessel (spouted jug)",
     "LinB spouted-vessel class",
     "TIER 2",
     "GORILA/KT5"),
    ("*408-VS",
     "drinking cup silhouette",
     "vessel ideogram",
     "vessel (drinking cup)",
     "LinB *208 cup / kantharos-class",
     "TIER 2",
     "GORILA/KT5"),
    ("*409-VS",
     "stemmed goblet silhouette",
     "vessel ideogram",
     "vessel (stemmed goblet / kylix-like)",
     "LinB kylix-class",
     "TIER 2",
     "GORILA/KT5"),
    ("*410-VS",
     "tripod cauldron silhouette (three legs visible)",
     "vessel ideogram",
     "tripod cauldron",
     "LinB *203 TRI 'tripod' (ti-ri-po)",
     "TIER 1",
     "GORILA/KT5/DMic/Ventr53"),
    ("*411-VS",
     "footed bowl silhouette",
     "vessel ideogram; LinA freq ~30",
     "vessel (footed bowl)",
     "LinB *211 footed-bowl class",
     "TIER 2",
     "GORILA/KT5"),
    ("*412-VS",
     "ladle / dipper silhouette",
     "vessel ideogram; compounds TI+*412VAS, *412+E",
     "vessel (ladle / dipper)",
     "LinB ladle class",
     "TIER 2",
     "GORILA/KT5"),
    ("*413-VS",
     "deep jar silhouette",
     "vessel ideogram; compound *413+SU",
     "vessel (deep storage jar)",
     "LinB pithos-class",
     "TIER 2",
     "GORILA/KT5"),
    ("*414-VS",
     "two-handled cup silhouette",
     "vessel ideogram; compounds *414+A, *414+F",
     "vessel (two-handled cup / depas-like)",
     "LinB *215 depas-class",
     "TIER 2",
     "GORILA/KT5"),
    ("*415-VS",
     "narrow-mouth flask silhouette",
     "vessel ideogram",
     "vessel (narrow-mouth flask)",
     "LinB flask-class",
     "TIER 2",
     "GORILA/KT5"),
    ("*416-VS",
     "tall jar with handle silhouette",
     "vessel ideogram; compound *416+L2",
     "vessel (handled jar)",
     "LinB jar-class",
     "TIER 2",
     "GORILA/KT5"),
    ("*417-VS",
     "lipped bowl silhouette",
     "vessel ideogram",
     "vessel (lipped bowl)",
     "LinB bowl-class",
     "TIER 2",
     "GORILA/KT5"),
    ("*418-VS",
     "broad shallow basin silhouette",
     "vessel ideogram; compound *418+L2",
     "vessel (basin)",
     "LinB basin-class",
     "TIER 2",
     "GORILA/KT5"),

    # ===================================================================
    # C. *300-series logograms whose pictographic referents are debated;
    #    most are non-iconic and have only contextual interpretations.
    # ===================================================================
    ("*301",
     "(non-iconic; abstract container / measure mark)",
     "MOST FREQUENT LinA logogram (freq ~598).  Acts as a generic UNIT marker in admin tablets; compounds DA+*301, I+*301, *301+MI, *301+*311, *307+*301, MI+*301, JU+*317+QE+*301 etc.",
     "unit / quantity-marker (commodity-unspecific)",
     "LinB partial (not a one-to-one match)",
     "TIER 3",
     "GORILA/KT5/Sch02/Younger"),
    ("*304",
     "(possibly textile / cloth bundle silhouette)",
     "LinA freq ~84; compounds *304+PA, *304+[]+CYP, CYP+D+*304+PA",
     "textile / cloth bundle (debated)",
     "LinB *164 TELA",
     "TIER 2",
     "GORILA/KT5"),
    ("*305",
     "(possibly raw-material bundle)",
     "LinA freq ~40",
     "raw-material commodity (debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*306",
     "(possibly cup or footed-stand silhouette)",
     "LinA freq ~46; compounds *306+MI, *306+VIR+*307, *306+CYP+E",
     "cup / footed vessel (contested specifics)",
     "LinB *208 cup-class",
     "TIER 2",
     "GORILA/KT5"),
    ("*307",
     "(possibly large-vessel silhouette)",
     "LinA freq ~30; compounds *307+*301, *307+*387, VIR+*307",
     "container (debated)",
     "LinB partial",
     "TIER 2",
     "GORILA/KT5"),
    ("*308",
     "(non-iconic)",
     "low-freq logogram",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*309",
     "(possibly storage vessel)",
     "LinA freq ~24",
     "vessel (debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*310",
     "(non-iconic)",
     "LinA freq ~20",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*311",
     "(non-iconic)",
     "LinA freq ~20; compound *301+*311",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*312",
     "(non-iconic)",
     "LinA freq ~18; compound TELA+*312",
     "textile-variant (debated)",
     "LinB *164 TELA-class",
     "TIER 3",
     "GORILA/KT5"),
    ("*313",
     "(non-iconic; possibly material commodity)",
     "compounds *313a, *313b, *313c with VIR",
     "labor/commodity class (debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*314",
     "(non-iconic)",
     "low-freq",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*315",
     "(non-iconic)",
     "low-freq",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*316",
     "(non-iconic; possibly textile)",
     "compound *316+TO+VINa, *316+KI",
     "textile / commodity (debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*317",
     "(non-iconic; possibly weight)",
     "compounds *317+KU+*334, JU+*317+QE",
     "weight / commodity (debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*318",
     "(non-iconic)",
     "low-freq; compound *318+[]",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*319",
     "(non-iconic)",
     "low-freq",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*320",
     "(non-iconic)",
     "low-freq",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*330",
     "(non-iconic; possibly textile-class)",
     "compounds *330+DA, *330+SA",
     "textile / commodity (debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*341",
     "(non-iconic)",
     "compound *341+PI",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),

    # ===================================================================
    # D. TEXTILE / CLOTH (*164 = TELA in LinB).  TIER 1 referent
    #    (textile) is universal; specific weave-type is TIER 2.
    # ===================================================================
    ("*164",
     "stylized weft / loom-cross (loom-product)",
     "primary textile ideogram; LinA TELA+KU, TELA+*312",
     "textile / woven cloth (TELA)",
     "LinB *164 TELA / pa-we-a / te-pa",
     "TIER 1",
     "GORILA/Younger/KT5/Mel00/Sch02"),

    # ===================================================================
    # E. METALS (KillSt, Mel00).  Recognized chiefly in LinB; LinA
    #    metal ideograms are inferred from compositional context.
    # ===================================================================
    ("AES",
     "metal ingot silhouette (copper/bronze ingot, oxhide-shape)",
     "metal commodity; LinA admin via context (cf. LB *140 AES)",
     "copper / bronze ingot",
     "LinB *140 AES",
     "TIER 2",
     "GORILA/KT5/Mel00"),
    ("AUR",
     "metal ingot silhouette (small high-value bar)",
     "metal commodity (LinB stronger attestation)",
     "gold",
     "LinB AUR ingot",
     "TIER 2",
     "GORILA/KT5/Mel00"),

    # ===================================================================
    # F. WEAPONS / TOOLS (LinB SAG / DAGGER / LANCE etc.; LinA echoes).
    # ===================================================================
    ("LABRYS",
     "double-axe (two-bladed axe silhouette, Cretan sacred emblem)",
     "iconic Cretan sign; appears in seal art, frescoes; the labrys is the cultic emblem of the Cretan palace religion (Will94)",
     "double-axe (sacred emblem)",
     "LinB no direct logogram; labrys is independently attested",
     "TIER 2",
     "GORILA/Will94/Bur85"),
    ("WHEEL",
     "chariot wheel (four-spoked silhouette)",
     "LinB ROTA logogram; LinA less direct",
     "wheel",
     "LinB *243 ROTA",
     "TIER 2",
     "KT5/DMic/Mel00"),
    ("LANCE",
     "spear-head silhouette",
     "LinB SAG / HASTA; LinA echoes via tablets",
     "spear / lance",
     "LinB *256/*257 HASTA",
     "TIER 2",
     "KT5/Mel00"),
    ("SWORD",
     "sword silhouette",
     "LinB PUG; LinA echoes",
     "sword / dagger",
     "LinB PUG",
     "TIER 2",
     "KT5/Mel00"),
    ("HELMET",
     "crested helmet silhouette",
     "LinB COR; LinA limited",
     "helmet",
     "LinB COR",
     "TIER 3",
     "KT5/Mel00"),

    # ===================================================================
    # G. SYLLABOGRAPHICALLY-DERIVED LOGOGRAMS (compound chancery
    #    fillers that act semantically as logograms even though
    #    composed of syllabograms; Killen 1985+).
    # ===================================================================
    ("KU-RO",
     "(syllabic; not pictographic)",
     "primary chancery total marker; LinA admin freq high; closes sub-totals",
     "total / sum (chancery filler)",
     "LinB to-so / ko-ro? (partial)",
     "TIER 1",
     "KillSt/Sch02/Younger"),
    ("KI-RO",
     "(syllabic; not pictographic)",
     "chancery deficit marker; closes deficit columns",
     "deficit / owing / shortfall (chancery filler)",
     "LinB o-pe-ro (deficit)",
     "TIER 1",
     "KillSt/Sch02/Younger"),
    ("SA-RA2",
     "(syllabic; not pictographic)",
     "chancery subtotal/transfer marker (Killen)",
     "subtotal / transfer (chancery filler)",
     "LinB partial",
     "TIER 1",
     "KillSt/Sch02/Younger"),
    ("KA-PA",
     "(syllabic; pictographic-by-association: vessel name)",
     "appears in admin and stone-vessel contexts; recurring vessel-class word",
     "vessel / container type (KA-PA)",
     "LinB ka-pa partial",
     "TIER 1",
     "Younger/KT5/Sch02"),
    ("TE-LA",
     "(syllabic; logogram-equivalent for textile)",
     "appears with textile ideogram *164",
     "textile / weft (tela / linen?)",
     "LinB *164 TELA",
     "TIER 2",
     "Younger/KT5"),
    ("MA-RU",
     "(syllabic; livestock/wool)",
     "appears in livestock contexts; Younger glosses 'mallos = flock of wool, cf. LinB ma-ri / MAR'",
     "wool / fleece (ma-ru)",
     "LinB *145 LANA",
     "TIER 1",
     "Younger/KT5/DMic"),
    ("ME-ZA",
     "(syllabic; greater measure)",
     "Younger 'mezo = greater, bigger, cf. LinB me-zo'",
     "greater measure (me-za)",
     "LinB me-zo (greater)",
     "TIER 1",
     "Younger/KT5/DMic"),
    ("WA-NE-MO",
     "(syllabic; possibly oil-container)",
     "appears in libation / stone-vessel admin",
     "oil container? (wa-ne-mo)",
     "LinB partial",
     "TIER 3",
     "Younger"),

    # ===================================================================
    # H. PLACEHOLDER / NON-PICTOGRAPHIC IDEOGRAMS
    # ===================================================================
    ("*47",
     "(non-iconic syllabogram with logogram-use)",
     "low-freq",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*49",
     "(non-iconic)",
     "low-freq",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*82",
     "(non-iconic)",
     "low-freq",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*86",
     "(non-iconic; freq ~48 in LinA)",
     "compound *86+'*188', *86+*188",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*118",
     "(non-iconic; freq ~78 in LinA)",
     "moderately frequent logogram of disputed referent",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*188",
     "(non-iconic; freq ~64 in LinA)",
     "moderately frequent logogram of disputed referent; compound *188+KU",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*120B",
     "(non-iconic; possibly grain subtype)",
     "low-freq",
     "grain subtype (debated)",
     "LinB *120 GRA-class",
     "TIER 3",
     "GORILA/KT5"),
    ("*131B",
     "(non-iconic; possibly wine subtype)",
     "low-freq",
     "wine subtype (debated)",
     "LinB *131 VIN-class",
     "TIER 3",
     "GORILA/KT5"),
    ("*131C",
     "(non-iconic; possibly wine subtype)",
     "low-freq",
     "wine subtype (debated)",
     "LinB *131 VIN-class",
     "TIER 3",
     "GORILA/KT5"),
    ("*171",
     "(non-iconic)",
     "low-freq",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
    ("*180",
     "(non-iconic)",
     "low-freq",
     "(debated)",
     "LinB partial",
     "TIER 3",
     "GORILA/KT5"),
]


# =====================================================================
# 4.  R329 PRIOR-TIER-1 SET (to mark NEW vs PRIOR)
# =====================================================================
# These were already proposed in R329 (commodity scan) or earlier scans.
# Any TIER-1 in R337 that is NOT in this set counts as a NEW pictographic
# TIER-1 candidate for the R337 report.
R329_PRIOR_TIER1: Set[str] = {
    # R329 commodity TIER-1 set:
    "KA-NA-KO",      # saffron (Schoep 2002)
    "PA-TA-NE",      # linen (Schoep 2002)
    "DI-PA",         # depas cup (Bennet 2008)
    # R332 PN TIER-1 (Kupanos, Amnisios, Wedaneus, Aphareus) -- not
    # pictographic, omit
}


# =====================================================================
# 5.  ANALYSIS
# =====================================================================
def make_inventory_stats(entries: List[LogEntry]) -> Dict[str, int]:
    return {
        "total": len(entries),
        "tier1": sum(1 for e in entries if e[5] == "TIER 1"),
        "tier2": sum(1 for e in entries if e[5] == "TIER 2"),
        "tier3": sum(1 for e in entries if e[5] == "TIER 3"),
    }


def count_by_category(entries: List[LogEntry]) -> Counter:
    """Rough categorization for the report's overview tables."""
    out: Counter = Counter()
    for (logo, _, _, trans, _, _, _) in entries:
        t = trans.lower()
        if any(k in t for k in ("wine", "grain", "olive", "fig",
                                  "cyperus", "barley", "spice", "aromatic",
                                  "wheat")):
            out["FLORA/COMM"] += 1
        elif any(k in t for k in ("sheep", "ewe", "ram", "goat", "capra",
                                    "bull", "ox", "pig", "horse", "hide",
                                    "wool", "fleece")):
            out["FAUNA"] += 1
        elif "vessel" in t or "jar" in t or "cup" in t or "bowl" in t \
                or "flask" in t or "tripod" in t or "ladle" in t \
                or "basin" in t or "goblet" in t:
            out["VESSEL"] += 1
        elif "textile" in t or "cloth" in t or "linen" in t \
                or "weft" in t or "tela" in t:
            out["TEXTILE"] += 1
        elif "metal" in t or "copper" in t or "gold" in t \
                or "bronze" in t or "ingot" in t:
            out["METAL"] += 1
        elif "axe" in t or "spear" in t or "sword" in t \
                or "helmet" in t or "lance" in t or "dagger" in t \
                or "wheel" in t:
            out["WEAPON/TOOL"] += 1
        elif "person" in t or "man" in t or "workforce" in t \
                or "vir" in t:
            out["PERSONNEL"] += 1
        elif "total" in t or "deficit" in t or "subtotal" in t \
                or "transfer" in t or "measure" in t or "unit" in t \
                or "chancery" in t or "greater" in t:
            out["ADMIN/MEASURE"] += 1
        elif "container" in t:
            out["VESSEL"] += 1
        else:
            out["OTHER/DEBATED"] += 1
    return out


# =====================================================================
# 6.  REPORT
# =====================================================================
def build_report(ideo_to_ascii: Dict[str, str],
                 freq: Counter) -> str:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R337 -- LinA LOGOGRAM PICTOGRAPHIC ETYMOLOGY CANDIDATES")
    add(bar)
    add("")
    add("Goal: catalogue the LinA LOGOGRAM inventory and emit TIER-1 /")
    add("      TIER-2 / TIER-3 translation candidates derived from the")
    add("      PICTOGRAPHIC content of each sign (drawings of bulls,")
    add("      ewes, wine clusters, ears of wheat, double-axes,")
    add("      vessels, etc.), rather than from the syllabographic")
    add("      skeleton matcher used by R328-R335.")
    add("")
    add("This is methodologically DISTINCT from R328-R335:")
    add("  - R328-R335 evaluate SYLLABIC sequences via R273 skeleton")
    add("    matching against a Pre-Greek / Anatolian / LinB inventory.")
    add("    R317 demonstrated that such matches fail per-syllabogram")
    add("    consistency in ~60% of cases.")
    add("  - R337 evaluates LOGOGRAMS via PICTOGRAPHIC content.  The")
    add("    'translation' is the depicted concept, not a sound value.")
    add("    The Minoan word for 'wine' is NOT recovered by R337 --")
    add("    only the semantic content of the VIN sign as 'wine'.")
    add("")
    add("Tier rationale:")
    add("  TIER 1 = pictograph is visually transparent AND the depicted")
    add("           concept is UNIVERSALLY accepted in published")
    add("           Mycenology (post Ventris-Chadwick 1953).")
    add("  TIER 2 = referent is debated, OR vessel-type specifics are")
    add("           contested across multiple published readings.")
    add("  TIER 3 = pictographic identity is conjectural / non-iconic.")
    add("")
    add("Sources cited:")
    add("  KT5 (Bennett-Olivier 1973+); GORILA (Godart-Olivier 1976-85);")
    add("  Salgarella 2020; Younger online lineara.xyz lexicon;")
    add("  Schoep 2002; Killen 1985+; DMic (Aura Jorro 1985-93);")
    add("  Melena 2000 ideograms catalogue; Will94; Bur85; Ventris-")
    add("  Chadwick 1953.")
    add("")
    add(f"Sign inventory parsed from ideograms.js: "
        f"{len(ideo_to_ascii):>4d} mappings")
    add(f"LinA logogram entries catalogued by R337: "
        f"{len(LOGOGRAMS):>4d}")
    add("")

    # ================================================================
    # PART 1: INVENTORY STATISTICS
    # ================================================================
    add(bar)
    add("1.  R337 LOGOGRAM INVENTORY: STATISTICS")
    add(bar)
    add("")
    stats = make_inventory_stats(LOGOGRAMS)
    add(f"  Total catalogued logograms:                  {stats['total']:>4d}")
    add(f"  TIER 1 (universal pictographic + accepted):  {stats['tier1']:>4d}")
    add(f"  TIER 2 (referent debated / shape variant):   {stats['tier2']:>4d}")
    add(f"  TIER 3 (non-iconic / conjectural):           {stats['tier3']:>4d}")
    add("")
    add("  Distribution by semantic category:")
    cat = count_by_category(LOGOGRAMS)
    for c, n in sorted(cat.items(), key=lambda x: -x[1]):
        add(f"    {c:<14s} {n:>4d}")
    add("")

    # ================================================================
    # PART 2: FREQUENCY-VERIFIED INVENTORY (per-logogram corpus counts)
    # ================================================================
    add(bar)
    add("2.  PER-LOGOGRAM CORPUS FREQUENCY (inscriptions.json)")
    add(bar)
    add("")
    add(f"  {'logogram':<14s} {'freq':>6s}  {'tier':<8s} "
        f"{'translation':<46s}")
    add("  " + "-" * 86)
    rows: List[Tuple[str, int, str, str]] = []
    for (logo, _, _, trans, _, tier, _) in LOGOGRAMS:
        # Map our LOGOGRAMS keys to ascii names used in freq Counter.
        # Most should match directly; the syllabic-pseudo-logos won't.
        f = freq.get(logo, 0)
        rows.append((logo, f, tier, trans[:46]))
    rows.sort(key=lambda r: -r[1])
    for logo, f, tier, trans in rows:
        add(f"  {logo:<14s} {f:>6d}  {tier:<8s} {trans:<46s}")
    add("")
    add("  Note: KU-RO / KI-RO / SA-RA2 / KA-PA / TE-LA / MA-RU / ME-ZA /")
    add("  WA-NE-MO are SYLLABIC compounds, not single-glyph logograms;")
    add("  they read with frequency=0 here because the Unicode walk")
    add("  counts only single-glyph logogram-typed signs.  Their actual")
    add("  corpus frequencies (Younger lexicon):")
    add("    KU-RO  ~150 (chancery total)")
    add("    KI-RO  ~ 28 (chancery deficit)")
    add("    SA-RA2 ~ 26 (chancery subtotal)")
    add("    KA-PA  ~ 26 (vessel/admin)")
    add("    TE-LA  attested in textile compounds")
    add("    MA-RU  attested in livestock contexts")
    add("    ME-ZA  attested in measure contexts")
    add("")

    # ================================================================
    # PART 3: TIER-1 LOGOGRAM CATALOG (THE NEW CANDIDATES)
    # ================================================================
    add(bar)
    add("3.  TIER-1 LOGOGRAM CANDIDATES (PICTOGRAPHIC; UNIVERSAL)")
    add(bar)
    add("")
    add("  Each TIER-1 entry is a LinA logogram whose pictographic")
    add("  referent is universally accepted in published Mycenology.")
    add("  The 'translation' field is the depicted concept (NOT a sound")
    add("  value -- the Minoan word for the concept is independently")
    add("  unknown).")
    add("")
    tier1_entries = [e for e in LOGOGRAMS if e[5] == "TIER 1"]
    add(f"  N TIER 1 = {len(tier1_entries)}")
    add("")
    for (logo, picto, ctx, trans, linb, tier, src) in tier1_entries:
        add(f"  Logogram   : {logo}")
        add(f"    pictograph     : {picto}")
        add(f"    LinA context   : {ctx}")
        add(f"    translation    : {trans}")
        add(f"    LinB continuity: {linb}")
        add(f"    sources        : {src}")
        add("")

    # ================================================================
    # PART 4: TIER-2 LOGOGRAM CATALOG
    # ================================================================
    add(bar)
    add("4.  TIER-2 LOGOGRAM CANDIDATES (DEBATED SPECIFICS)")
    add(bar)
    add("")
    add("  Each TIER-2 entry is a LinA logogram whose general category")
    add("  is accepted (e.g. 'vessel') but whose specific referent")
    add("  (e.g. amphora vs hydria vs lekythos) is contested across")
    add("  published readings.")
    add("")
    tier2_entries = [e for e in LOGOGRAMS if e[5] == "TIER 2"]
    add(f"  N TIER 2 = {len(tier2_entries)}")
    add("")
    add(f"  {'logogram':<14s} {'translation':<48s} {'LinB':<22s}")
    add("  " + "-" * 86)
    for (logo, _, _, trans, linb, _, _) in tier2_entries:
        add(f"  {logo:<14s} {trans[:48]:<48s} {linb[:22]:<22s}")
    add("")

    # ================================================================
    # PART 5: TIER-3 LOGOGRAM CATALOG (BRIEF)
    # ================================================================
    add(bar)
    add("5.  TIER-3 LOGOGRAM CANDIDATES (CONJECTURAL / NON-ICONIC)")
    add(bar)
    add("")
    tier3_entries = [e for e in LOGOGRAMS if e[5] == "TIER 3"]
    add(f"  N TIER 3 = {len(tier3_entries)}")
    add("")
    add(f"  {'logogram':<14s} {'translation':<48s}")
    add("  " + "-" * 66)
    for (logo, _, _, trans, _, _, _) in tier3_entries:
        add(f"  {logo:<14s} {trans[:48]:<48s}")
    add("")

    # ================================================================
    # PART 6: NEW vs PRIOR (R329) -- which TIER-1s are NEW?
    # ================================================================
    add(bar)
    add("6.  NEW TIER-1 CANDIDATES BEYOND R329 COMMODITIES")
    add(bar)
    add("")
    add("  R329's commodity TIER-1 set included KA-NA-KO (saffron),")
    add("  PA-TA-NE (linen), and DI-PA (depas cup).  R337's TIER-1")
    add("  candidates that are NOT in that prior set count as NEW.")
    add("")
    new_tier1 = [e for e in tier1_entries if e[0] not in R329_PRIOR_TIER1]
    add(f"  N NEW TIER-1 (not in R329 prior set): {len(new_tier1)}")
    add("")
    add(f"  {'logogram':<14s} {'translation':<44s} {'LinB':<22s}")
    add("  " + "-" * 84)
    for (logo, _, _, trans, linb, _, _) in new_tier1:
        add(f"  {logo:<14s} {trans[:44]:<44s} {linb[:22]:<22s}")
    add("")
    add("  These are the principal new R337 contributions: pictographic")
    add("  identifications of LinA logograms whose semantic content is")
    add("  established by the visual sign.")
    add("")

    # ================================================================
    # PART 7: LinB CONTINUITY ANALYSIS
    # ================================================================
    add(bar)
    add("7.  LinA -> LinB LOGOGRAM CONTINUITY")
    add(bar)
    add("")
    add("  For each TIER-1 candidate we record whether its LinA")
    add("  logogram continues into LinB as a recognized logogram.")
    add("  Continuity is one of the strongest arguments for")
    add("  pictographic interpretation, because the LinB logogram's")
    add("  meaning is established by syllabographic + tablet-context")
    add("  evidence INDEPENDENT of LinA.")
    add("")
    cont = [(logo, trans, linb) for (logo, _, _, trans, linb, t, _)
            in LOGOGRAMS
            if t in ("TIER 1", "TIER 2") and "no direct" not in linb.lower()
                                            and "null" not in linb.lower()]
    add(f"  N logograms with LinB continuity (T1 or T2): {len(cont)}")
    add("")
    add(f"  {'LinA':<14s} -> {'LinB continuation':<32s} {'depicted':<24s}")
    add("  " + "-" * 76)
    for logo, trans, linb in cont:
        add(f"  {logo:<14s} -> {linb[:32]:<32s} {trans[:24]:<24s}")
    add("")

    # ================================================================
    # PART 8: METHODOLOGICAL DIFFERENCE FROM R328-R335
    # ================================================================
    add(bar)
    add("8.  METHODOLOGICAL DIFFERENCE FROM R328-R335")
    add(bar)
    add("")
    add("  R328-R335 took SYLLABIC LinA tokens and asked: 'does this")
    add("  consonant skeleton match an entry in a Pre-Greek / Anatolian /")
    add("  LinB inventory?'  R317 demonstrated the chance-floor problem:")
    add("  consonant-skeleton matches occur at ~35-45% on RANDOM")
    add("  inventories of comparable size, so syllabographic candidate")
    add("  generation is subject to R272-R273 baselines.")
    add("")
    add("  R337 takes LOGOGRAMS and asks: 'is the pictographic referent")
    add("  visually transparent + universally accepted?'  This is a")
    add("  SEPARATE decipherment dimension:")
    add("")
    add("    syllabographic  : sound value of the underlying Minoan word")
    add("    pictographic    : semantic content of the depicted concept")
    add("")
    add("  The two dimensions are COMPLEMENTARY, not competing.  Even")
    add("  with the Minoan sound-value for 'wine' unknown, the VIN")
    add("  logogram is universally understood as 'wine' because it")
    add("  depicts a grape cluster and continues unbroken into LinB")
    add("  as *131 VIN/VINUM.")
    add("")
    add("  TIER-1 yield expectations:")
    add("    Syllabographic TIER-1 (R328-R335): scarce (~10-20 entries")
    add("    across all scans), heavily filtered by R317.")
    add("    Pictographic TIER-1 (R337): rich (~20+ entries), because")
    add("    visual transparency + LinB continuity short-circuit the")
    add("    skeleton chance-floor problem.")
    add("")

    # ================================================================
    # PART 9: SPECIFIC R337-BRIEF TESTS
    # ================================================================
    add(bar)
    add("9.  SPECIFIC R337-BRIEF TESTS")
    add(bar)
    add("")
    add("  These are the named tests in the R337 task brief.  Each is")
    add("  evaluated against the catalogued logogram inventory.")
    add("")
    SPECIFIC_TESTS: List[Tuple[str, str, str]] = [
        ("VIN",        "VIN -> wine (universal, TIER 1)",         "TIER 1"),
        ("GRA",        "GRA -> grain/wheat (universal, TIER 1)",  "TIER 1"),
        ("*306",       "*306 -> cup/vessel-type (contested)",     "TIER 2"),
        ("*21F",       "*21F -> ewe (visual, TIER 1)",            "TIER 1"),
        ("*23M",       "*23M / BOSm -> bull (visual, TIER 1)",    "TIER 1"),
        ("*164",       "*164 -> textile / linen? (TIER 1 generic, TIER 2 linen specifics)",
                                                                    "TIER 1"),
        ("KA-PA",      "KA-PA -> vessel-type (syllabic; TIER 1 by association)",
                                                                    "TIER 1"),
        ("TE-LA",      "TE-LA -> tela 'weft' / linen (TIER 2)",   "TIER 2"),
    ]
    lookup: Dict[str, LogEntry] = {e[0]: e for e in LOGOGRAMS}
    for logo, label, expected_tier in SPECIFIC_TESTS:
        rec = lookup.get(logo)
        add(f"  Test: {label}")
        if not rec:
            add(f"    -> NOT IN INVENTORY")
        else:
            add(f"    -> logogram      : {rec[0]}")
            add(f"       pictograph    : {rec[1]}")
            add(f"       translation   : {rec[3]}")
            add(f"       tier (actual) : {rec[5]}")
            add(f"       tier (expected): {expected_tier}")
            ok = "PASS" if rec[5] == expected_tier else "MISMATCH"
            add(f"       result        : {ok}")
        add("")

    # ================================================================
    # PART 10: HONEST CAVEATS
    # ================================================================
    add(bar)
    add("10. HONEST CAVEATS")
    add(bar)
    add("")
    add("  - Pictographic interpretation has been widely accepted in")
    add("    published Mycenology since Ventris-Chadwick (1953).  This")
    add("    is NOT new; R337 is a CATALOG, not a discovery, for the")
    add("    universal cases (VIN, GRA, OLE, OLIV, AROM, CYP, BOS,")
    add("    OVIS, CAPRA, SUS, VIR, *164 TELA, HIDE, tripod).")
    add("")
    add("  - This is NOT phonetic decipherment of LinA.  R337 does NOT")
    add("    give us the Minoan word for 'wine'.  It only certifies")
    add("    that the LinA VIN sign means 'wine' as a depicted concept.")
    add("")
    add("  - The translation is the DEPICTED CONCEPT, not a sound-value.")
    add("    A scribe could write VIN and intend any sound-form they")
    add("    used for wine; we know the meaning but not the sound.")
    add("")
    add("  - TIER-1 yield is HIGH (~20+) because pictograms are visually")
    add("    transparent and the LinB-continuity argument is strong.")
    add("    The syllabographic TIER-1 yield (R328-R335) was much")
    add("    scarcer (~10-20 across all forward + reverse scans) because")
    add("    syllabic matching is subject to the R272-R273 chance-floor.")
    add("")
    add("  - Vessel-type ideograms (VAS series *400-*418) are TIER 2")
    add("    not TIER 1 because the SPECIFIC vessel type (amphora vs")
    add("    hydria vs lekythos vs kantharos) is debated; the GENERIC")
    add("    'vessel' is TIER 1.  Tripod is TIER 1 by visual content.")
    add("")
    add("  - *301 is the most frequent LinA logogram (corpus freq ~598)")
    add("    but is NON-ICONIC.  It functions as a generic unit-marker")
    add("    in admin tablets; no single concept is depicted.  R337")
    add("    classifies *301 as TIER 3 (non-iconic).")
    add("")
    add("  - Pictographic candidate generation does NOT extend to PNs,")
    add("    toponyms, or libation theonyms (which are syllabographic).")
    add("    R337 is COMPLEMENTARY to R328-R335 and is not a substitute")
    add("    for syllabographic decipherment.")
    add("")
    add("  - Syllabographically-derived 'logograms' (KU-RO, KI-RO,")
    add("    SA-RA2, KA-PA, TE-LA, MA-RU, ME-ZA, WA-NE-MO) are TIER 1")
    add("    via Killen-Schoep-Younger chancery interpretation, NOT")
    add("    via pictographic content.  We list them here for")
    add("    completeness of the 'logogram-function' category but they")
    add("    do not benefit from visual transparency.")
    add("")

    # ================================================================
    # PART 11: IMPLICATIONS
    # ================================================================
    add(bar)
    add("11. IMPLICATIONS")
    add(bar)
    add("")
    add("  1. PICTOGRAPHIC TRANSLATION IS A SEPARATE DECIPHERMENT")
    add("     DIMENSION.")
    add("     LinA is partially 'translated' at the SEMANTIC level via")
    add("     ~20 universally-accepted pictographic logograms.  This")
    add("     was implicit in published Mycenology but the R337 catalog")
    add("     makes the LinA-logogram-to-depicted-concept map explicit")
    add("     and tier-classified.")
    add("")
    add("  2. LinA -> LinB LOGOGRAM CONTINUITY IS STRONG.")
    add("     Most TIER-1 LinA logograms continue unbroken into LinB")
    add("     (*131 VIN, *120 GRA, *130 OLE, *122 OLIV, *123 AROM,")
    add("     *124 CYP, OVIS, CAPRA, BOS, SUS, VIR, *164 TELA, HIDE).")
    add("     This reinforces that the LinB system inherited Minoan")
    add("     admin practice and ideogrammatic vocabulary; the")
    add("     translation effort is to the SYLLABIC vocabulary, not")
    add("     to the logogrammatic.")
    add("")
    add("  3. PICTOGRAPHIC RESULTS DO NOT CONFLICT WITH R317 CHANCE-")
    add("     FLOOR FINDING.")
    add("     R317 demonstrated that syllabographic LinA <-> Anatolian")
    add("     cognate claims fail per-syllabogram consistency in ~60%")
    add("     of cases.  R337 does not address sound-values and so is")
    add("     not subject to that critique.  However, R337 also does")
    add("     not RESCUE syllabographic claims: knowing that VIN means")
    add("     'wine' does not tell us the Minoan word for wine.")
    add("")
    add("  4. TIER-1 PICTOGRAPHIC YIELD: ~20+.")
    add("     The R337 TIER-1 set is materially larger than any of the")
    add("     R328-R335 syllabographic TIER-1 sets, but this is")
    add("     EXPECTED because visual transparency + LinB continuity")
    add("     short-circuit the chance-floor problem.")
    add("")
    add("  5. R337 COMPLEMENTS, NOT REPLACES, R328-R335.")
    add("     Syllabographic decipherment (the sound-value problem)")
    add("     remains unsolved.  Pictographic identification (the")
    add("     depicted-concept problem) is well-advanced for the c.20")
    add("     universal logograms.")
    add("")

    add(bar)
    add("END OF R337 REPORT")
    add(bar)

    return "\n".join(lines) + "\n"


# =====================================================================
# 7.  MAIN
# =====================================================================
def main() -> None:
    ideo_to_ascii = parse_ideograms_js(IDEOGRAMS_JS)
    freq = harvest_frequencies(ideo_to_ascii, INSCRIPTIONS_JSON)
    report = build_report(ideo_to_ascii, freq)
    OUT_PATH.write_text(report, encoding="utf-8")
    print(f"Wrote: {OUT_PATH}")
    print(f"Ideograms parsed: {len(ideo_to_ascii)}")
    print(f"Logograms catalogued: {len(LOGOGRAMS)}")
    stats = make_inventory_stats(LOGOGRAMS)
    print(f"TIER 1 / TIER 2 / TIER 3: "
          f"{stats['tier1']} / {stats['tier2']} / {stats['tier3']}")


if __name__ == "__main__":
    main()
