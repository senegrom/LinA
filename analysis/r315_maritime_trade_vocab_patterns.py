#!/usr/bin/env python3
"""
R315 -- MARITIME TRADE VOCABULARY PATTERN ANALYSIS ACROSS LBA AEGEAN

Goal
====
The LBA Aegean was a maritime trading network.  LinA tablets at coastal
sites (Akrotiri/Thera, Khania, Zakros, Palaikastro, plus the Knossos
maritime hinterland via Amnisos) presumably record commercial
vocabulary related to ships, cargo, port-stations, and trade-units.

TEST: does LinA's MARITIME-TRADE vocabulary show distinct cross-substrate
patterns relative to the INLAND admin/cult registers?

Specifically:
- Are commodity tokens (saffron, olive, wine, wool) Pre-Greek substrate?
- Are port/coastal toponyms (Amnisos, Khania, Zakros) phonotactically
  more Pre-Greek substrate than inland-Cretan ones (Knossos, Phaistos,
  Mt Ida, Mt Dikte)?
- Are vessel-type/transport-related admin terms register-specific?

Approach
========
1.  BUILD a "LinA MARITIME" inventory by combining:
       (a) Tokens predominantly attested at coastal sites
           (KH = Khania, ZA = Zakros, PK = Palaikastro,
            THE = Akrotiri / Thera, MA = Malia, the Aegean-port set)
       (b) Suspected commodity tokens that link admin to trade
           (KA-NA-KO = saffron candidate, KU-NI-SU = Knossos receipt
            also Pre-Greek 'wheat'?, WI-NA-DU = "wine" candidate,
            OLIV/OLE = olive ideogram, PU-VIN = wine-jar,
            KU-PA = "copper" candidate, KU-PA3-NU 'place')
       (c) Established port-station toponyms (Amnisos, Khania,
           the coastal palace sites)
       (d) Trade-unit / chancery-transaction terms that travel via the
           maritime register (KU-RO, KI-RO, SA-RA2)

2.  BUILD a "LinA NON-MARITIME (INLAND)" inventory:
       (a) Tokens predominantly attested at inland sites
           (HT Hagia Triada general admin not in maritime list,
            IO Iouktas libation-set theonyms,
            PE Petras, plus libation-table cult vocabulary)
       (b) Inland Cretan toponyms (Mt Ida, Mt Dikte, Phaistos)
       (c) Personal names with no maritime-tablet attestation
       (d) Cult vocabulary from libation tables

3.  For each LinA token, score four substrate signals using the R273
    symmetric skeleton matcher (min_skel_len=3 both sides):

       - PRE-GREEK / AEGEAN-LOCAL  (R278 inventory; 38 forms)
       - ANATOLIAN-IE             (R270 Hittite + Luwian; 246 forms)
       - CYCLADIC-DISTINCTIVE     (R283 inventory; ~60 forms)
       - LBA RELIGIOUS KOINE      (R290 Hurrian+LinB+CM+Ugaritic; ~45 forms)

4.  COMPUTE substrate-signal differential MARITIME vs NON-MARITIME.

5.  Per-category breakdown:
       - port-toponyms       vs inland-toponyms
       - commodity tokens    vs admin-filler / cult
       - coastal-site PNs    vs inland-site PNs

Predictions / how to read the results
-------------------------------------
If LinA MARITIME vocabulary reflects DIRECT LBA Aegean trade contact:
  - HIGHER Pre-Greek substrate rate (maritime IS the prehistoric Aegean
    inheritance -- the labrys, asaminthos, krokos, etc.)
  - LOWER Anatolian-IE rate (Anatolian-IE was the inland-Cretan cult
    basilect substrate, R263/R288)
  - Possibly Cycladic-distinctive bias on Thera tablets specifically
  - NO Levantine / Egyptian loans (R299 / R301 NULL)

If LinA MARITIME is just a SUB-CONTEXT of the same L0 admin acrolect:
  - Substrate signals roughly identical to inland tokens
  - Maritime is a USE-CASE not a SUBSTRATE-CONTEXT

Honest caveats
--------------
- LinA token classification (maritime vs inland) is INTERPRETIVE.  Most
  tokens have unclear contexts; the assignment uses tablet provenance
  + a small explicit-trade-commodity list.
- The "maritime" tokens are dominated by Khania (KH) and Zakros (ZA)
  attestations.  Thera (THE) is tiny (10 tokens; mostly nodule-recovered).
- The skeleton matcher has known chance-floor (R272/R273) at short
  skeletons.
- A "maritime substrate signal" could itself be an artefact of the
  small Cycladic-distinctive inventory.
- The R207 L0-acrolect / L2-basilect model already predicts a single
  L0 admin acrolect across registers -- a NULL maritime-distinct
  result would CONFIRM, not undermine, R207.

Sources
=======
Schoep 2002       The Administration of Neopalatial Crete
Bennet 2008       Now you see it / disappearance of LinA
Watrous 2004      Cretan harbor archaeology (Kommos & Amnisos)
Wachsmann 1998    Seagoing ships in LBA Aegean
Cherry 1990       Aegean trade routes
Renfrew 1972      The Emergence of Civilization (Cyclades BA)
Doumas 1983       Thera: Pompeii of the Ancient Aegean
GORILA            Godart & Olivier 1976-85 Recueil des inscriptions
EDG               Beekes 2010 Etymological Dictionary of Greek
Palmer 1995       Linear A commodities (Politeia / Aegaeum 12)

Outputs
=======
  E:/OneDrive/Coding/LinA/analysis/r315_maritime_trade_vocab_patterns_results.txt

Stdlib-only Python 3.12+ (3.14 expected).  No third-party dependencies.
"""

from __future__ import annotations

import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

# Force utf-8 stdout (so subscript digits in printed lines do not crash on cp1252)
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


# =====================================================================
# 0.  PATHS
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r315_maritime_trade_vocab_patterns_results.txt"


# =====================================================================
# 1.  R273 SKELETON + SYMMETRIC MATCHER
# =====================================================================
VOWELS = set("aeiouAEIOU")
SEMIVOWELS = set("jwyhJWYH")


def skeleton(s: str) -> str:
    """R273-style consonant skeleton.  Strip vowels, semi-vowels, digits,
    subscripts, hyphens; normalise ch->k, th->t, ph->p, rh->r, sh->s;
    collapse repeated consonants."""
    s = s.lower()
    s = s.replace("-", "").replace("*", "").replace("+", "").replace(".", "")
    s = (s.replace("ch", "k")
           .replace("th", "t")
           .replace("ph", "p")
           .replace("rh", "r")
           .replace("sh", "s"))
    repl = {"á": "a", "é": "e", "í": "i",
            "ó": "o", "ú": "u", "ý": "y",
            "ō": "o", "ē": "e", "ī": "i", "ū": "u",
            "ā": "a", "ğ": "g",
            "š": "s", "ž": "z", "č": "c", "ń": "n",
            "ḥ": "h", "ṣ": "s", "ḍ": "d", "ṭ": "t",
            "ʾ": "", "ʿ": "", "ʔ": "", "ʕ": ""}
    for k, v in repl.items():
        s = s.replace(k, v)
    s = "".join(c for c in s if not c.isdigit())
    s = "".join(c for c in s if not ('₀' <= c <= '₉'))
    out = []
    for ch in s:
        if ch.isalpha() and ch not in VOWELS and ch not in SEMIVOWELS:
            if not out or out[-1] != ch:
                out.append(ch)
    return "".join(out)


MIN_SKEL_LEN = 3


def classify_match(skel_a: str, skel_b: str, min_len: int = MIN_SKEL_LEN) -> str:
    """R273 symmetric classifier."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        if len(skel_a) >= min_len and len(skel_b) >= min_len:
            return "DIRECT"
        return "DIRECT-LO"
    if skel_a in skel_b:
        if len(skel_a) >= min_len:
            return "INFIX"
        return "DRIFT-LO"
    if skel_b in skel_a:
        if len(skel_b) >= min_len:
            return "INFIX-REV"
        return "DRIFT-LO"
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


def match_label(kind: str) -> str:
    if kind == "NONE":
        return "NOT-FOUND"
    if kind in STRONG_KINDS:
        return "MATCHED"
    return "PARTIAL"


def priority(kind: str) -> int:
    return {"DIRECT": 7, "INFIX": 6, "INFIX-REV": 5,
            "SHARED-STEM": 4, "DRIFT": 3,
            "DIRECT-LO": 2, "DRIFT-LO": 1,
            "NONE": 0}[kind]


def best_match(token: str, inventory_skels: List[Tuple[str, str]]
               ) -> Tuple[str, str, str]:
    """For a LinA token, scan inventory and return
    (best_kind, best_inventory_form, best_inventory_skel)."""
    src_skel = skeleton(token)
    if not src_skel:
        return ("NONE", "", "")
    best_kind = "NONE"
    best_form = ""
    best_form_skel = ""
    for form, sk in inventory_skels:
        if not sk:
            continue
        k = classify_match(src_skel, sk)
        if priority(k) > priority(best_kind):
            best_kind = k
            best_form = form
            best_form_skel = sk
            if best_kind == "DIRECT":
                break
    return (best_kind, best_form, best_form_skel)


def make_skel_index(forms: List[str]) -> List[Tuple[str, str]]:
    out = []
    for form in forms:
        sk = skeleton(form)
        if sk and len(sk) >= MIN_SKEL_LEN:
            out.append((form, sk))
    return out


# =====================================================================
# 2.  TOKEN-EXTRACTION HELPERS
# =====================================================================
def is_content_token(w: str) -> bool:
    """Multi-syllable LinA token of the form Syll[-Syll]+ -- the same
    filter used in R270."""
    if not w or len(w) < 3:
        return False
    if "-" not in w:
        return False
    if "*" in w or "+" in w:
        return False
    if any(c in w for c in "⁄"):
        return False
    if w in ("None", "double mina"):
        return False
    if "AROM" in w:
        return False
    parts = w.split("-")
    for p in parts:
        if not p:
            return False
        ok = all((c.isalpha() and c.isupper())
                 or ('₀' <= c <= '₉')
                 for c in p)
        if not ok:
            return False
    return True


def site_prefix(name: str) -> str:
    """Get the alpha prefix of a tablet name (up to 4 letters)."""
    out = ""
    for c in name:
        if c.isalpha():
            out += c
        else:
            break
    return out[:4]


def load_inscriptions() -> Dict:
    return json.loads(DATA.read_text(encoding='utf-8'))


def per_site_token_freqs(data: Dict) -> Dict[str, Counter]:
    """site-prefix -> Counter of content-tokens."""
    s2t: Dict[str, Counter] = defaultdict(Counter)
    for k, e in data.items():
        name = e.get('name', k) or k
        if len(name) < 2:
            continue
        pre = site_prefix(name)
        if not pre:
            continue
        words = e.get('transliteratedWords') or []
        for w in words:
            if isinstance(w, str):
                w = w.strip()
                if is_content_token(w):
                    s2t[pre][w] += 1
    return s2t


# =====================================================================
# 3.  SITE -> MARITIME / INLAND ASSIGNMENT
# =====================================================================
# Per Watrous 2004, Wachsmann 1998, Cherry 1990:
#
# MARITIME / PORT / COASTAL sites in BA Crete + Aegean:
#   KH  = Khania             (W Crete -- major harbour; Mavro Vouni area)
#   ZA  = Zakros             (E Crete -- coastal palace; harbour quarter)
#   PK  = Palaikastro        (E Crete -- coastal town; Roussolakkos)
#   MA  = Malia              (N Crete -- coastal palace, central north)
#   THE = Akrotiri / Thera   (Cycladic harbour / volcanic island town)
#   PH  = Phaistos (a partial maritime: south-central inland palace
#         but with Kommos as its port; we'll treat PH as MIXED and
#         NOT include in MARITIME pool by default)
#   TY  = Tylissos           (small N coast settlement, near Knossos)
#   KE  = Kea / Ayia Irini   (Cycladic coastal site)
#   MI  = Milos / Phylakopi  (Cycladic coastal site)
#   KY  = Kythera            (Cycladic island, southern)
#   AR  = Arkalochori        (mountain shrine cult, NOT coastal -- exclude)
#
# INLAND / NON-MARITIME sites:
#   HT  = Hagia Triada       (central S Crete -- inland of Phaistos /
#         Kommos; but admin centre)  -- treat as MIXED (see below)
#   KN  = Knossos            (inland N Crete; admin)
#   IO  = Mt Juktas / Iouktas (peak-sanctuary cult; libation tables)
#   PE  = Petras             (small admin centre in E Crete) -- treat as
#         maritime-adjacent (Siteia coast)
#   AR  = Arkalochori        (mountain cult)
#   SY  = Syme / Syme Viannou (mountain sanctuary)
#
# Decision rule for R315:
#   MARITIME_SITES = {KH, ZA, PK, MA, THE, TY, KE, MI, KY, PE}
#   INLAND_SITES   = {HT, KN, IO, AR, SY, PH}
#
# NOTE: HT and PH are administratively complex.  We classify HT as
# INLAND (it is the central admin of Mesara, ~5 km inland of Phaistos)
# but flag its tokens as "DOMINANT-INLAND-ADMIN".  PH = Phaistos is also
# inland of Kommos (PH's port).  THE provides the cleanest single-site
# coastal-island maritime context.

MARITIME_SITES = {"KH", "ZA", "PK", "MA", "THE", "TY", "KE",
                  "MI", "KY", "PE"}
INLAND_SITES = {"HT", "KN", "IO", "AR", "SY", "PH"}


def tablet_register(name: str) -> str:
    """Return 'MARITIME' | 'INLAND' | 'OTHER'."""
    pre = site_prefix(name)
    if pre in MARITIME_SITES:
        return "MARITIME"
    if pre in INLAND_SITES:
        return "INLAND"
    # Check 2-letter prefix
    pre2 = pre[:2]
    if pre2 in MARITIME_SITES:
        return "MARITIME"
    if pre2 in INLAND_SITES:
        return "INLAND"
    if pre[:3] in MARITIME_SITES:
        return "MARITIME"
    if pre[:3] in INLAND_SITES:
        return "INLAND"
    return "OTHER"


# =====================================================================
# 4.  BUILD MARITIME and NON-MARITIME LinA INVENTORIES
# =====================================================================
def build_lina_inventories(data: Dict
                           ) -> Tuple[Counter, Counter, Dict[str, Counter]]:
    """Returns (maritime_tokens, inland_tokens, by_site).

    A token is classified MARITIME if it occurs strictly more often at
    MARITIME_SITES than at INLAND_SITES (by count of attestations).
    A token is INLAND if the reverse.  Token-only attested at one register
    is exclusively classified.  Ambiguous (equal) tokens are dropped.
    """
    by_site: Dict[str, Counter] = defaultdict(Counter)
    for k, e in data.items():
        name = e.get('name', k) or k
        if len(name) < 2:
            continue
        pre = site_prefix(name)
        words = e.get('transliteratedWords') or []
        for w in words:
            if isinstance(w, str):
                w = w.strip()
                if is_content_token(w):
                    by_site[pre][w] += 1

    mar_tokens: Counter = Counter()
    inl_tokens: Counter = Counter()

    # Tally maritime / inland per token
    token_mar_count: Counter = Counter()
    token_inl_count: Counter = Counter()
    for pre, ctr in by_site.items():
        # Determine which register this prefix belongs to
        if pre in MARITIME_SITES or pre[:2] in MARITIME_SITES \
                or pre[:3] in MARITIME_SITES:
            for tok, c in ctr.items():
                token_mar_count[tok] += c
        elif pre in INLAND_SITES or pre[:2] in INLAND_SITES \
                or pre[:3] in INLAND_SITES:
            for tok, c in ctr.items():
                token_inl_count[tok] += c
        # else: ignore tokens from non-classified sites

    all_tokens = set(token_mar_count) | set(token_inl_count)
    for tok in all_tokens:
        m = token_mar_count[tok]
        i = token_inl_count[tok]
        if m > 0 and i == 0:
            mar_tokens[tok] = m
        elif i > 0 and m == 0:
            inl_tokens[tok] = i
        elif m > i:
            # Maritime-preponderant
            mar_tokens[tok] = m
        elif i > m:
            inl_tokens[tok] = i
        # if equal -> ambiguous; drop

    return mar_tokens, inl_tokens, by_site


# =====================================================================
# 5.  R278 / R283 / R270 / R290 COMPARATOR INVENTORIES (lifted)
# =====================================================================
# -- Pre-Greek / Aegean-Local (Beekes EDG) ----------------------------
PREGREEK_AEGEAN_LOCAL: List[str] = [
    # Flora (heavily Pre-Greek)
    "elaion", "elaia", "oinos", "krokos", "rhodon",
    "narkissos", "hyakinthos", "kuparissos", "daphne", "kissos",
    "thymos", "erebinthos",
    # Material culture
    "asaminthos", "labrys", "plinthos", "kithara", "phorminx",
    "smaragdos", "chiton",
    # Architecture / settlement
    "megaron", "thalamos", "pyrgos", "akropolis",
    # Natural / geographic
    "thalassa", "pontos", "kolpos",
    # Cult / ritual
    "akoluthos", "therapon", "anaktoron", "temenos",
    # -nth-/-ss- diagnostic Pre-Greek toponyms (Crete-external ones)
    "Korinthos", "Tiryns", "Parnassos", "Halikarnassos", "Olympos",
    # Body / domestic
    "gerontos", "anax", "basileus",
]

# -- Anatolian-IE (R270 Hittite + Luwian pooled) ----------------------
ANATOLIAN_IE: List[str] = [
    # ---------- Hittite TOPONYM ----------
    "Hattusa", "Wilusa", "Taruisa", "Apasa", "Millawanda", "Lukka",
    "Karkisa", "Masa", "Adaniya", "Tarsa", "Kummanni", "Halpa",
    "Kanesh", "Nesa", "Hupisna", "Tuwanuwa", "Lalanda", "Parha",
    "Salapa", "Zalpa", "Marassanta", "Hanigalbat", "Tegarama",
    "Pala", "Kummahu",
    # ---------- Hittite ADMIN ----------
    "labarna", "tabarna", "hassu", "tawananna", "tuhkanti", "panku",
    "auriyas", "antuhsa", "halugatalla", "hattalwa",
    "ishiul", "lingai", "link-", "akkala", "uppessar",
    "sahhan", "luzzi", "tuzziya", "hatreshar", "gulashan",
    "nakkussi",
    # ---------- Hittite CULT ----------
    "hassuwas", "itkalzi", "ambassi", "keldi", "attaliyatar",
    "siwanniyas", "istanu", "huwasi", "nuntarriyashas", "purulli",
    "malduwas", "waganna", "piran-huyatar",
    "hupita", "salli", "hesta", "tarpalli",
    # ---------- Hittite THEONYM ----------
    "Tarhunna", "Tarhunt", "Tarhuntassa", "Telipinu", "Hebat",
    "Sharruma", "Kamrusepa", "Ishara", "Lelwani", "Inara",
    "Pirwa", "Apaliunas", "Hesti", "Wurusemu", "Arinna",
    "Sausga", "Tessub", "Anzili", "Ilaliyantes",
    # ---------- Hittite KINSHIP ----------
    "atta", "anna", "huhha", "hanna", "negna-", "nega-", "haszi",
    "attas", "annas",
    "haszi-", "hassatar",
    # ---------- Hittite BODY/NATURAL ----------
    "aniyatt-", "watar", "nepis", "luli-", "alpa-", "kessar",
    "pata-", "ais", "genu", "appa-", "ishas",
    "siwatt-", "witta-", "nakki-", "salli-", "kursa", "paprata",
    "anda", "para",
    # ---------- Luwian TOPONYM ----------
    "Arzawa", "Mira", "Seha", "Hapalla", "Pitassa",
    "Hiyawa", "Karkamis", "Halpa", "Tabal", "Hama", "Gurgum",
    "Kummuh", "Til-Garimmu", "Ahhiyawa",
    # ---------- Luwian ADMIN ----------
    "tarwana", "hantawat-", "tipas-",  "kuwanza-",
    "huwarkilas", "piyantal-",
    "upati-", "massana-", "tuthali",
    # ---------- Luwian CULT ----------
    "piya-", "nahha-",
    "siwana-", "tatariya-", "hilanni", "tuppi", "malhassan",
    "walliya-", "annari-",
    # ---------- Luwian THEONYM ----------
    "Tarhunzas", "Runtiyas", "Karhuhas", "Iya", "Iyamassis",
    "Kupapa", "Sarruma", "Halki",
    "Hapantali", "Marwainzi", "Maliya", "Pihassassi",
    "Hipatu", "Tatis",
    # ---------- Luwian KINSHIP ----------
    "tati-", "anni-", "huha-", "hana-", "nani-", "nana-", "nimuwa-",
    "hasaman-", "hudara-",
    "tatiya-",
    # ---------- Luwian BODY/NATURAL ----------
    "uwa-", "zarza", "issa-", "haran-", "hawa-",
    "wawa-", "walwa-", "alati-", "tappas-", "nawa-",
    "usni-", "immara-", "ulant-",
    "hudar-",
]

# -- Cycladic-distinctive (R283 inventory) -----------------------------
CYCLADIC_DISTINCTIVE: List[str] = [
    # BA placenames
    "Akrotiri", "Phylakopi", "Chalandriani", "Skarkos", "Kavos",
    "Daskaleio", "Kastri", "Grotta", "Korphi", "Spedos",
    "Plastiras", "Pelos", "Lakkoudes", "Apeiranthos", "Marpissa",
    "Marathi",
    # Cult mountains
    "Kynthos", "Profitis", "Kounados", "Zas", "Marpessa", "Elias",
    # Figurine types
    "Dokathismata", "Koumasa", "Kapsala", "Goulandris",
    "harpist", "lyrist",
    # Theran fresco motifs
    "pirsouli", "krinos", "papyros", "antilope", "delphis",
    "xoanon",
    # Pottery
    "teganon", "kantharos", "amphora", "askos", "pithoeides",
    "kyathos",
    # Rivers/promontories
    "Kykladnos", "Phterolakkos", "Apolakkia", "Aspronisi",
    "Therasia", "Palaia", "Strongyle",
    # Pre-Greek Cycladic-attested
    "Ariadne", "Dionysos", "Leto", "Apollon", "Artemis", "Theseus",
    "Pelasgoi", "Karthaia", "Koressos", "Ioulis", "Poiessa",
]

# -- LBA religious koine (R290 Hurrian theonyms + LinB cult cores) ----
LBA_RELIGIOUS_KOINE: List[str] = [
    # Hurrian theonyms (R289/R290)
    "Teshub", "Hebat", "Hepatu", "Sharruma", "Sarruma",
    "Allani", "Ishhara", "Kushuh", "Shimegi", "Nikkal",
    "Pinikir", "Lelluri", "Tilla", "Nupatik", "Kumarbi",
    "Hutena", "Hutellura", "Hedammu", "Ullikummi", "Tashmishu",
    "Astabi", "Nabarbi",
    # LinB cult (Mycenaean) -- Sharruma chain
    "po-ti-ni-ja", "potnia", "wa-na-ka", "wanax",
    "di-wo-nu-so", "po-se-da-o", "pa-i-to", "ko-no-so",
    "do-ti-ja", "pa-de", "pi-pi-tu-na",
    # Cypro-Minoan
    "ti-ri-pa-na", "su-jo-ku-no",
    # Ugaritic religious key terms
    "Ilu", "Baal", "Asherah", "Anat", "Yam", "Mot",
    "Reshep", "Kothar", "Dagan", "Marduk", "Adad",
    # Aegean cult cores (transcript)
    "asasarame", "atanu", "potniya", "wanaks",
]


# =====================================================================
# 6.  PRE-COMPUTE INVENTORY SKELETONS
# =====================================================================
IDX_PG = make_skel_index(PREGREEK_AEGEAN_LOCAL)
IDX_AN = make_skel_index(ANATOLIAN_IE)
IDX_CY = make_skel_index(CYCLADIC_DISTINCTIVE)
IDX_KOINE = make_skel_index(LBA_RELIGIOUS_KOINE)


# =====================================================================
# 7.  EXPLICIT MARITIME / NON-MARITIME SEMANTIC GROUPS
# =====================================================================
# Explicit commodity, port-toponym, and trade-unit tokens identified
# from prior rounds (R208, R270, R257) and Palmer 1995, Schoep 2002.

# Maritime commodity tokens (LinA candidates per Palmer 1995,
#   Schoep 2002 ch.6, Younger LinA archive):
COMMODITY_MARITIME: List[Tuple[str, str]] = [
    ("KA-NA-KO",      "saffron / safflower candidate (Pal95)"),
    ("KU-NI-SU",      "Knossos receipt / Pre-Greek 'wheat'? (R208)"),
    ("WI-NA-DU",      "wine candidate (cf. LinB wo-no, wi-no)"),
    ("KU-PA",         "copper / KU-PA-NU candidate"),
    ("KU-PA₃-NU",     "place / depot (R208; Pal95)"),
    ("PU-VIN",        "wine-jar transaction (commodity)"),
    ("KU-RO",         "chancery total (Pal95, Scho02)"),
    ("KI-RO",         "lacking / outstanding (Pal95, Scho02)"),
    ("SA-RA₂",        "chancery transfer-to (Scho02)"),
    ("DI-NA-U",       "transaction term (Younger)"),
    ("KA-PA",         "cargo / portion? (admin term)"),
    ("DA-RE",         "transaction term (Younger; commodity-adjacent)"),
    ("KU-PA",         "copper / commodity (alt of KU-PA-NU)"),
]

# Maritime port-toponyms
PORT_TOPONYM: List[Tuple[str, str]] = [
    ("A-MI-NI-SO",    "Amnisos (Knossos's port; LinB a-mi-ni-so)"),
    ("KU-PA₃-NU",     "place (possibly = Kydonia / Khania area; R208)"),
    ("KU-PA-NU",      "place / cult-site (Davis 2014)"),
    ("KU-NI-SU",      "Knossos (KN's reception register)"),
    ("PA-I-TO",       "Phaistos (LinB pa-i-to)"),
    ("SE-TO-I-JA",    "Setoia (East Crete; near Praisos)"),
    ("KI-RE-TA-NA",   "toponym candidate (Younger)"),
]

# Inland Cretan toponyms (mountains / inland cult sites)
INLAND_TOPONYM: List[Tuple[str, str]] = [
    ("I-DA",          "Mt Ida (central Crete cult mtn)"),
    ("I-DA-A",        "Mt Ida (variant)"),
    ("I-DA-MI",       "Mt Ida (variant)"),
    ("JA-DI-KI-TE",   "Mt Dikte (libation theonym; cult-mtn)"),
    ("A-DI-KI-TE",    "Mt Dikte (libation theonym; cult-mtn)"),
    ("JA-DI-KI-TU",   "Mt Dikte (libation theonym; cult-mtn)"),
    ("MA-KA-RI-TE",   "toponym candidate (inland?)"),
    ("DA-KU-SE-NE",   "toponym candidate (inland?)"),
]

# Libation cult vocabulary -- the non-maritime ritual core (R257)
LIBATION_CULT: List[Tuple[str, str]] = [
    ("A-TA-I-WA-JA",      "libation header (R257)"),
    ("A-TA-I-DE-KA",      "libation header (R257)"),
    ("A-NA-TI-WA-JA",     "libation header (R257)"),
    ("JA-TA-I-U-JA",      "libation header (R257)"),
    ("TA-NA-I-U-TI-NU",   "libation header (R257)"),
    ("I-PI-NA-MA",        "libation header (R257)"),
    ("JA-SA-SA-RA-ME",    "theonym (R257)"),
    ("A-SA-SA-RA-ME",     "theonym (R257)"),
    ("SA-SA-RA-ME",       "theonym (R257)"),
    ("U-NA-KA-NA-SI",     "theonym (R257)"),
    ("U-NA-RU-KA-NA-SI",  "theonym (R257)"),
    ("U-NA-KA-NA-TI",     "theonym (R257)"),
    ("DA-MA-TE",          "theonym (Demeter; R257)"),
    ("I-DA-MA-TE",        "theonym (Mt Ida-mother; R257)"),
    ("TA-NA-I-TI",        "theonym (R257)"),
    ("SI-RU-TE",          "theonym (R257)"),
    ("DA-WA",             "cult verb (R257)"),
    ("DU-WA-TO",          "cult verb (R257)"),
    ("DI-DI-KA-SE",       "cult verb (R257)"),
    ("RI-QE-TI",          "cult verb (R257)"),
    ("WI-TE-JA-MU",       "cult verb (R257)"),
    ("U-QE-TI",           "cult verb (R257)"),
    ("PI-TE-RI",          "cult verb (R257)"),
    ("A-KO-A-NE",         "cult verb (R257)"),
    ("JA-PA-QA",          "cult verb (R257)"),
    ("DU-PU₂-RE",         "appellative (R257)"),
    ("PA₃-NI-WI",         "appellative (R257)"),
    ("O-SU-QA-RE",        "appellative (R257)"),
    ("RI-SU-MA",          "appellative (R257)"),
    ("KA-PO-RU",          "appellative (R257)"),
    ("RU-DI",             "appellative (R257)"),
    ("TI-TI-KU",          "appellative (R257)"),
    ("A-RE-PI-RE-NA",     "appellative (R257)"),
    ("PI-PI-NA",          "appellative (R257)"),
    ("DI-RI-NA",          "appellative (R257)"),
]


# =====================================================================
# 8.  ATTRIBUTION ENGINE
# =====================================================================
def attribute(token: str) -> Dict[str, str]:
    """Return per-substrate match labels for one LinA token.

    Returns dict with keys:
       PRE_GREEK, ANATOLIAN_IE, CYCLADIC, LBA_KOINE
    Each value is one of: 'MATCHED', 'PARTIAL', 'NOT-FOUND'.
    Also returns *_FORM and *_KIND keys with the best-match details.
    """
    out = {}
    for label, idx in (("PRE_GREEK", IDX_PG),
                       ("ANATOLIAN_IE", IDX_AN),
                       ("CYCLADIC", IDX_CY),
                       ("LBA_KOINE", IDX_KOINE)):
        kind, form, _ = best_match(token, idx)
        out[label] = match_label(kind)
        out[label + "_FORM"] = form
        out[label + "_KIND"] = kind
    return out


def aggregate(token_attribs: List[Dict[str, str]]
              ) -> Dict[str, Dict[str, float]]:
    """For a list of attribution dicts, compute per-substrate
    MATCHED / PARTIAL / NOT-FOUND counts and rates."""
    out = {}
    n = len(token_attribs) if token_attribs else 0
    for sub in ("PRE_GREEK", "ANATOLIAN_IE", "CYCLADIC", "LBA_KOINE"):
        m = sum(1 for a in token_attribs if a[sub] == "MATCHED")
        p = sum(1 for a in token_attribs if a[sub] == "PARTIAL")
        nf = n - m - p
        out[sub] = {
            "N":       n,
            "matched": m,
            "partial": p,
            "notfound": nf,
            "strict":  m / n if n else 0.0,
            "lenient": (m + p) / n if n else 0.0,
        }
    return out


# =====================================================================
# 9.  STATISTICS
# =====================================================================
def two_prop_z(p1: float, n1: int, p2: float, n2: int) -> Tuple[float, float]:
    """Two-proportion z-test (pooled-variance, two-sided)."""
    if n1 == 0 or n2 == 0:
        return 0.0, 1.0
    p_pool = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    if se == 0:
        return 0.0, 1.0
    z = (p1 - p2) / se
    p = math.erfc(abs(z) / math.sqrt(2.0))
    return z, p


def fisher_exact_2x2(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact for 2x2 (a,b;c,d)."""
    n = a + b + c + d
    if n == 0:
        return 1.0
    r1, r2 = a + b, c + d
    c1, c2 = a + c, b + d
    if r1 == 0 or r2 == 0 or c1 == 0 or c2 == 0:
        return 1.0

    def log_choose(N, k):
        if k < 0 or k > N:
            return float("-inf")
        return (math.lgamma(N + 1) - math.lgamma(k + 1)
                - math.lgamma(N - k + 1))

    def log_prob(a_):
        b_ = r1 - a_
        c_ = c1 - a_
        d_ = r2 - c_
        if a_ < 0 or b_ < 0 or c_ < 0 or d_ < 0:
            return float("-inf")
        return (log_choose(r1, a_) + log_choose(r2, c_)
                - log_choose(n, c1))

    lp_obs = log_prob(a)
    lo = max(0, c1 - r2)
    hi = min(c1, r1)
    p_sum = 0.0
    for a_ in range(lo, hi + 1):
        lp = log_prob(a_)
        if lp <= lp_obs + 1e-12:
            p_sum += math.exp(lp)
    return min(1.0, p_sum)


def fmt_pct(x: float) -> str:
    return f"{100 * x:5.1f}%"


# =====================================================================
# 10. REPORT GENERATION
# =====================================================================
def build_report() -> str:
    lines: List[str] = []
    add = lines.append
    bar = "=" * 78

    # ---- A. Header ------------------------------------------------
    add(bar)
    add("R315 -- MARITIME TRADE VOCABULARY PATTERN ANALYSIS")
    add("        ACROSS LBA AEGEAN")
    add(bar)
    add("")
    add("Question: does LinA MARITIME-TRADE vocabulary show distinct")
    add("cross-substrate patterns compared to INLAND admin/cult vocabulary?")
    add("")
    add("If YES: maritime context defines a substrate-distinct register")
    add("        (predicts higher Pre-Greek rate, lower Anatolian-IE rate).")
    add("If NO:  maritime is a USE-CASE of the same L0 admin acrolect,")
    add("        confirming R207 / R270 homogeneity of L0 across registers.")
    add("")
    add("Method")
    add("------")
    add("1. Site assignment:")
    add(f"     MARITIME_SITES = {sorted(MARITIME_SITES)}")
    add(f"     INLAND_SITES   = {sorted(INLAND_SITES)}")
    add("   (per Watrous 2004 harbour archaeology; Wachsmann 1998;")
    add("    Cherry 1990 trade routes; Doumas 1983 Akrotiri-Thera.)")
    add("")
    add("2. Token classification:")
    add("   - MARITIME if attestations at coastal sites > inland sites")
    add("   - INLAND   if attestations at inland sites > coastal sites")
    add("   - Ambiguous (equal) tokens dropped.")
    add("")
    add("3. Substrate matching (R273 symmetric, min_skel_len=3 both sides):")
    add(f"   - PRE_GREEK  -- Pre-Greek / Aegean-Local (R278): "
        f"{len(IDX_PG)} forms")
    add(f"   - ANATOLIAN  -- Hittite + Luwian (R270):        "
        f"{len(IDX_AN)} forms")
    add(f"   - CYCLADIC   -- Cycladic-distinctive (R283):    "
        f"{len(IDX_CY)} forms")
    add(f"   - LBA_KOINE  -- LBA religious koine (R290):     "
        f"{len(IDX_KOINE)} forms")
    add("")

    # ---- B. Load + classify --------------------------------------
    data = load_inscriptions()
    mar_tokens, inl_tokens, by_site = build_lina_inventories(data)

    add(bar)
    add("PART A.  CORPUS DISTRIBUTION")
    add(bar)
    add("")
    # Sites table
    add(" Site      Records   Content-token-types   Total-tokens")
    add(" " + "-" * 60)
    for pre in sorted(by_site.keys(),
                      key=lambda x: -sum(by_site[x].values())):
        if pre in MARITIME_SITES or pre[:2] in MARITIME_SITES or pre[:3] in MARITIME_SITES:
            tag = "[MARITIME]"
        elif pre in INLAND_SITES or pre[:2] in INLAND_SITES or pre[:3] in INLAND_SITES:
            tag = "[INLAND]  "
        else:
            tag = "[OTHER]   "
        n_types = len(by_site[pre])
        n_toks  = sum(by_site[pre].values())
        if n_types == 0:
            continue
        add(f"  {pre:<5s} {tag}   {n_types:>5d}                {n_toks:>5d}")
    add("")
    add(f"  TOTAL maritime-classified unique tokens: {len(mar_tokens)}")
    add(f"  TOTAL inland-classified  unique tokens:  {len(inl_tokens)}")
    add(f"  Maritime total attestations: {sum(mar_tokens.values())}")
    add(f"  Inland   total attestations: {sum(inl_tokens.values())}")
    add("")

    # ---- C. Build maritime / non-maritime inventories (target 20+ / 30+)
    # Take top-40 maritime tokens by frequency (target 20+)
    top_mar = [t for t, _ in mar_tokens.most_common(40)]
    # Take top-50 inland tokens by frequency (target 30+)
    top_inl = [t for t, _ in inl_tokens.most_common(50)]

    # The explicit lists from prior rounds (R270, R257)
    # also drive the analysis -- but rely on AUTOMATED site classification
    # primarily.

    add(bar)
    add("PART B.  MARITIME INVENTORY  (TOP 40 BY COASTAL ATTESTATION)")
    add(bar)
    add("")
    add("  Site-attestation criterion: maritime-attestations > inland.")
    add("  Sites included: KH, ZA, PK, MA, THE, TY, KE, MI, KY, PE")
    add("")
    add(f"  {'rank':<4s} {'token':<22s} {'count':>5s}")
    add("  " + "-" * 36)
    for i, tok in enumerate(top_mar, 1):
        add(f"  {i:<4d} {tok:<22s} {mar_tokens[tok]:>5d}")
    add("")

    add(bar)
    add("PART C.  INLAND INVENTORY  (TOP 50 BY INLAND ATTESTATION)")
    add(bar)
    add("")
    add("  Site-attestation criterion: inland-attestations > maritime.")
    add("  Sites included: HT, KN, IO, AR, SY, PH")
    add("")
    add(f"  {'rank':<4s} {'token':<22s} {'count':>5s}")
    add("  " + "-" * 36)
    for i, tok in enumerate(top_inl, 1):
        add(f"  {i:<4d} {tok:<22s} {inl_tokens[tok]:>5d}")
    add("")

    # ---- D. Per-token substrate attribution ----------------------
    mar_attribs = [attribute(tok) for tok in top_mar]
    inl_attribs = [attribute(tok) for tok in top_inl]

    def detail_table(title, tokens, attribs):
        add(bar)
        add(title)
        add(bar)
        add(f"  {'token':<22s} {'PG':<8s} {'AnIE':<8s} "
            f"{'Cyc':<8s} {'Koine':<8s}  {'PG-form':<14s}")
        add("  " + "-" * 76)
        for tok, a in zip(tokens, attribs):
            add(f"  {tok:<22s} {a['PRE_GREEK']:<8s} {a['ANATOLIAN_IE']:<8s} "
                f"{a['CYCLADIC']:<8s} {a['LBA_KOINE']:<8s}  {a['PRE_GREEK_FORM']:<14s}")
        add("")

    detail_table("PART D1.  MARITIME-TOKEN SUBSTRATE ATTRIBUTION",
                 top_mar, mar_attribs)
    detail_table("PART D2.  INLAND-TOKEN SUBSTRATE ATTRIBUTION",
                 top_inl, inl_attribs)

    # ---- E. Aggregate substrate rates ----------------------------
    add(bar)
    add("PART E.  AGGREGATE SUBSTRATE RATES (MARITIME vs INLAND)")
    add(bar)
    add("")
    mar_agg = aggregate(mar_attribs)
    inl_agg = aggregate(inl_attribs)

    add(f"  N(maritime tokens) = {mar_agg['PRE_GREEK']['N']}")
    add(f"  N(inland tokens)   = {inl_agg['PRE_GREEK']['N']}")
    add("")

    add(f"  {'substrate':<14s} {'reg':<10s} {'MATCHED':>10s} "
        f"{'PARTIAL':>10s} {'lenient%':>10s} {'strict%':>10s}")
    add("  " + "-" * 70)
    for sub in ("PRE_GREEK", "ANATOLIAN_IE", "CYCLADIC", "LBA_KOINE"):
        for tag, agg in (("MARITIME", mar_agg[sub]),
                         ("INLAND  ", inl_agg[sub])):
            add(f"  {sub:<14s} {tag:<10s} {agg['matched']:>10d} "
                f"{agg['partial']:>10d} "
                f"{fmt_pct(agg['lenient']):>10s} "
                f"{fmt_pct(agg['strict']):>10s}")
        add("")

    # ---- F. Differential analysis --------------------------------
    add(bar)
    add("PART F.  DIFFERENTIAL ANALYSIS: MARITIME vs INLAND")
    add(bar)
    add("")
    add("  Two-proportion z-test (pooled variance, two-sided).")
    add("  H_0: MARITIME and INLAND substrate rates are equal.")
    add("  H_1: They differ.")
    add("")
    add(f"  {'substrate':<14s} {'mar-strict%':<12s} "
        f"{'inl-strict%':<12s} {'diff':<8s} {'z':<8s} {'p':<8s}")
    add("  " + "-" * 74)
    differentials = {}
    for sub in ("PRE_GREEK", "ANATOLIAN_IE", "CYCLADIC", "LBA_KOINE"):
        ma = mar_agg[sub]
        il = inl_agg[sub]
        z, p = two_prop_z(ma['strict'], ma['N'],
                          il['strict'], il['N'])
        diff = ma['strict'] - il['strict']
        differentials[sub] = (diff, z, p)
        add(f"  {sub:<14s} {fmt_pct(ma['strict']):<12s} "
            f"{fmt_pct(il['strict']):<12s} "
            f"{100*diff:+5.1f}pp  {z:<+7.2f}  {p:<6.3f}")
    add("")

    add("  Same for LENIENT rates:")
    add(f"  {'substrate':<14s} {'mar-lenient%':<12s} "
        f"{'inl-lenient%':<12s} {'diff':<8s} {'z':<8s} {'p':<8s}")
    add("  " + "-" * 74)
    differentials_len = {}
    for sub in ("PRE_GREEK", "ANATOLIAN_IE", "CYCLADIC", "LBA_KOINE"):
        ma = mar_agg[sub]
        il = inl_agg[sub]
        z, p = two_prop_z(ma['lenient'], ma['N'],
                          il['lenient'], il['N'])
        diff = ma['lenient'] - il['lenient']
        differentials_len[sub] = (diff, z, p)
        add(f"  {sub:<14s} {fmt_pct(ma['lenient']):<12s} "
            f"{fmt_pct(il['lenient']):<12s} "
            f"{100*diff:+5.1f}pp  {z:<+7.2f}  {p:<6.3f}")
    add("")

    # ---- G. Targeted commodity / port-toponym sub-tables ---------
    add(bar)
    add("PART G.  EXPLICIT SEMANTIC GROUPS (R270 / R257 / Pal95 lift)")
    add(bar)
    add("")

    def report_group(name, items):
        add(f"  {name}  (N={len(items)})")
        add(f"  {'token':<22s} {'gloss':<40s} "
            f"{'PG':<5s} {'AnIE':<5s} {'Cyc':<5s} {'Koi':<5s}")
        add("  " + "-" * 76)
        rows = []
        for tok, gloss in items:
            a = attribute(tok)
            rows.append((tok, gloss, a))
            short = lambda s: 'M' if s == 'MATCHED' else ('P' if s == 'PARTIAL' else '.')
            add(f"  {tok:<22s} {gloss[:38]:<40s} "
                f"{short(a['PRE_GREEK']):<5s} "
                f"{short(a['ANATOLIAN_IE']):<5s} "
                f"{short(a['CYCLADIC']):<5s} "
                f"{short(a['LBA_KOINE']):<5s}")
        agg = aggregate([r[2] for r in rows])
        add("")
        add(f"   summary: "
            f"PG strict={fmt_pct(agg['PRE_GREEK']['strict'])}, "
            f"AnIE strict={fmt_pct(agg['ANATOLIAN_IE']['strict'])}, "
            f"Cyc strict={fmt_pct(agg['CYCLADIC']['strict'])}, "
            f"Koi strict={fmt_pct(agg['LBA_KOINE']['strict'])}")
        add(f"            "
            f"PG lenient={fmt_pct(agg['PRE_GREEK']['lenient'])}, "
            f"AnIE lenient={fmt_pct(agg['ANATOLIAN_IE']['lenient'])}, "
            f"Cyc lenient={fmt_pct(agg['CYCLADIC']['lenient'])}, "
            f"Koi lenient={fmt_pct(agg['LBA_KOINE']['lenient'])}")
        add("")
        return agg

    add("  Group 1: MARITIME COMMODITY (commodities + chancery transaction)")
    add("")
    g1 = report_group("COMMODITY_MARITIME", COMMODITY_MARITIME)

    add("  Group 2: MARITIME PORT-TOPONYMS")
    add("")
    g2 = report_group("PORT_TOPONYM", PORT_TOPONYM)

    add("  Group 3: INLAND TOPONYMS (mountains / cult mtns)")
    add("")
    g3 = report_group("INLAND_TOPONYM", INLAND_TOPONYM)

    add("  Group 4: LIBATION CULT VOCABULARY (non-maritime register)")
    add("")
    g4 = report_group("LIBATION_CULT", LIBATION_CULT)

    # ---- H. Side-by-side comparison of explicit groups -----------
    add(bar)
    add("PART H.  EXPLICIT-GROUP COMPARISON")
    add(bar)
    add("")
    add(f"  {'group':<22s} N    "
        f"{'PGstrict%':<9s} {'AnIEstr%':<9s} "
        f"{'Cycstr%':<9s} {'Koistr%':<9s}")
    add("  " + "-" * 70)
    for name, agg in (("COMM_MARITIME", g1),
                      ("PORT_TOPONYM ", g2),
                      ("INLAND_TOPONYM", g3),
                      ("LIBATION_CULT", g4)):
        add(f"  {name:<22s} {agg['PRE_GREEK']['N']:<4d} "
            f"{fmt_pct(agg['PRE_GREEK']['strict']):<9s} "
            f"{fmt_pct(agg['ANATOLIAN_IE']['strict']):<9s} "
            f"{fmt_pct(agg['CYCLADIC']['strict']):<9s} "
            f"{fmt_pct(agg['LBA_KOINE']['strict']):<9s}")
    add("")
    add(f"  {'group':<22s} N    "
        f"{'PGlen%':<9s} {'AnIElen%':<9s} "
        f"{'Cyclen%':<9s} {'Koilen%':<9s}")
    add("  " + "-" * 70)
    for name, agg in (("COMM_MARITIME", g1),
                      ("PORT_TOPONYM ", g2),
                      ("INLAND_TOPONYM", g3),
                      ("LIBATION_CULT", g4)):
        add(f"  {name:<22s} {agg['PRE_GREEK']['N']:<4d} "
            f"{fmt_pct(agg['PRE_GREEK']['lenient']):<9s} "
            f"{fmt_pct(agg['ANATOLIAN_IE']['lenient']):<9s} "
            f"{fmt_pct(agg['CYCLADIC']['lenient']):<9s} "
            f"{fmt_pct(agg['LBA_KOINE']['lenient']):<9s}")
    add("")

    # ---- I. Statistical comparison ports vs inland-toponyms ------
    add(bar)
    add("PART I.  PORT-TOPONYMS vs INLAND-TOPONYMS  (Fisher exact)")
    add(bar)
    add("")
    add("  Specifically: are port-station names phonotactically MORE")
    add("  Pre-Greek-substrate than inland-Cretan ones?")
    add("")
    for sub in ("PRE_GREEK", "ANATOLIAN_IE", "CYCLADIC", "LBA_KOINE"):
        a = g2[sub]['matched']
        b = g2[sub]['N'] - a
        c = g3[sub]['matched']
        d = g3[sub]['N'] - c
        p_fisher = fisher_exact_2x2(a, b, c, d)
        add(f"  {sub:<14s}: ports {a}/{g2[sub]['N']} vs "
            f"inland {c}/{g3[sub]['N']}  Fisher p = {p_fisher:.3f}")
    add("")

    # ---- J. Per-site Thera-specific check -----------------------
    add(bar)
    add("PART J.  PER-SITE: AKROTIRI / THERA SPECIFIC")
    add(bar)
    add("")
    add("  Cycladic-distinctive bias on Thera tablets?")
    add("  Note: Thera prefixes are 'THEt' (tablet) and 'THEZ' (Z-subseries")
    add("  clay vessels).  We pool all 'THE'-prefix variants here.")
    add("")
    # Pool all THE* prefixes
    the_tokens: Counter = Counter()
    for pre, ctr in by_site.items():
        if pre.startswith("THE"):
            for t, c in ctr.items():
                the_tokens[t] += c
    if the_tokens:
        for tok, c in the_tokens.most_common(20):
            a = attribute(tok)
            tags = []
            for sub, label in (("PRE_GREEK", "PG"), ("ANATOLIAN_IE", "AnIE"),
                              ("CYCLADIC", "Cyc"), ("LBA_KOINE", "Koi")):
                if a[sub] == "MATCHED":
                    tags.append(f"{label}-S")
                elif a[sub] == "PARTIAL":
                    tags.append(f"{label}-P")
            add(f"  {tok:<22s} ({c}) {' '.join(tags)}")
        the_attribs = [attribute(t) for t in the_tokens]
        the_agg = aggregate(the_attribs)
        add("")
        add(f"   N(THE tokens) = {the_agg['PRE_GREEK']['N']}")
        add(f"   PG strict={fmt_pct(the_agg['PRE_GREEK']['strict'])}, "
            f"AnIE strict={fmt_pct(the_agg['ANATOLIAN_IE']['strict'])}, "
            f"Cyc strict={fmt_pct(the_agg['CYCLADIC']['strict'])}, "
            f"Koi strict={fmt_pct(the_agg['LBA_KOINE']['strict'])}")
        add(f"   PG lenient={fmt_pct(the_agg['PRE_GREEK']['lenient'])}, "
            f"AnIE lenient={fmt_pct(the_agg['ANATOLIAN_IE']['lenient'])}, "
            f"Cyc lenient={fmt_pct(the_agg['CYCLADIC']['lenient'])}, "
            f"Koi lenient={fmt_pct(the_agg['LBA_KOINE']['lenient'])}")
    else:
        add("  (no THE-prefix tokens recorded)")
    add("")

    # ---- K. Per-site Khania (KH) specific ------------------------
    add(bar)
    add("PART K.  PER-SITE: KHANIA  (W Crete harbour)")
    add(bar)
    add("")
    kh_tokens = by_site.get("KH", Counter())
    if kh_tokens:
        add(f"   N(KH tokens)        = {len(kh_tokens)} types, "
            f"{sum(kh_tokens.values())} occurrences")
        kh_attribs = [attribute(t) for t in kh_tokens]
        kh_agg = aggregate(kh_attribs)
        add(f"   PG strict={fmt_pct(kh_agg['PRE_GREEK']['strict'])}, "
            f"AnIE strict={fmt_pct(kh_agg['ANATOLIAN_IE']['strict'])}, "
            f"Cyc strict={fmt_pct(kh_agg['CYCLADIC']['strict'])}, "
            f"Koi strict={fmt_pct(kh_agg['LBA_KOINE']['strict'])}")
        add(f"   PG lenient={fmt_pct(kh_agg['PRE_GREEK']['lenient'])}, "
            f"AnIE lenient={fmt_pct(kh_agg['ANATOLIAN_IE']['lenient'])}, "
            f"Cyc lenient={fmt_pct(kh_agg['CYCLADIC']['lenient'])}, "
            f"Koi lenient={fmt_pct(kh_agg['LBA_KOINE']['lenient'])}")
    add("")

    # ---- L. Per-site Zakros (ZA) specific ------------------------
    add(bar)
    add("PART L.  PER-SITE: ZAKROS  (E Crete harbour palace)")
    add(bar)
    add("")
    za_tokens = by_site.get("ZA", Counter())
    if za_tokens:
        add(f"   N(ZA tokens)        = {len(za_tokens)} types, "
            f"{sum(za_tokens.values())} occurrences")
        za_attribs = [attribute(t) for t in za_tokens]
        za_agg = aggregate(za_attribs)
        add(f"   PG strict={fmt_pct(za_agg['PRE_GREEK']['strict'])}, "
            f"AnIE strict={fmt_pct(za_agg['ANATOLIAN_IE']['strict'])}, "
            f"Cyc strict={fmt_pct(za_agg['CYCLADIC']['strict'])}, "
            f"Koi strict={fmt_pct(za_agg['LBA_KOINE']['strict'])}")
        add(f"   PG lenient={fmt_pct(za_agg['PRE_GREEK']['lenient'])}, "
            f"AnIE lenient={fmt_pct(za_agg['ANATOLIAN_IE']['lenient'])}, "
            f"Cyc lenient={fmt_pct(za_agg['CYCLADIC']['lenient'])}, "
            f"Koi lenient={fmt_pct(za_agg['LBA_KOINE']['lenient'])}")
    add("")

    # ---- L2. Admin-tablet maritime tokens ONLY  (Z-subseries excluded) -
    add(bar)
    add("PART L2. MARITIME ADMIN-TABLETS ONLY  (Z-subseries excluded)")
    add(bar)
    add("")
    add("  This refines the maritime register by excluding Z-subseries")
    add("  inscriptions (stone vessels, clay vessels, libation tables),")
    add("  which are religious/votive contexts.  Pure admin-tablet maritime")
    add("  tokens are mostly KH and ZA chancery records.")
    add("")
    admin_mar_tokens: Counter = Counter()
    cult_mar_tokens: Counter = Counter()
    for k, e in data.items():
        name = e.get('name', k) or k
        if len(name) < 2:
            continue
        pre = site_prefix(name)
        if pre not in MARITIME_SITES and pre[:2] not in MARITIME_SITES \
                and pre[:3] not in MARITIME_SITES:
            continue
        # Check whether this is Z-subseries
        # The "Z" in position 2+ marks libation/seal/vessel inscriptions
        is_z = "Z" in name[2:6] if len(name) > 2 else False
        words = e.get('transliteratedWords') or []
        for w in words:
            if isinstance(w, str):
                w = w.strip()
                if is_content_token(w):
                    if is_z:
                        cult_mar_tokens[w] += 1
                    else:
                        admin_mar_tokens[w] += 1

    add(f"  Maritime ADMIN-TABLET tokens (Z-subseries excluded): "
        f"{len(admin_mar_tokens)} types, "
        f"{sum(admin_mar_tokens.values())} occurrences")
    add(f"  Maritime CULT-VESSEL tokens (Z-subseries only):    "
        f"{len(cult_mar_tokens)} types, "
        f"{sum(cult_mar_tokens.values())} occurrences")
    add("")
    add("  Top 30 maritime ADMIN-TABLET tokens:")
    for i, (tok, c) in enumerate(admin_mar_tokens.most_common(30), 1):
        add(f"    {i:<3d} {tok:<22s} {c:>3d}")
    add("")
    add("  Substrate rates -- MARITIME ADMIN-TABLET only:")
    if admin_mar_tokens:
        adm_attribs = [attribute(t) for t, _ in admin_mar_tokens.most_common(30)]
        adm_agg = aggregate(adm_attribs)
        add(f"    N = {adm_agg['PRE_GREEK']['N']}")
        add(f"    PG strict={fmt_pct(adm_agg['PRE_GREEK']['strict'])}, "
            f"AnIE strict={fmt_pct(adm_agg['ANATOLIAN_IE']['strict'])}, "
            f"Cyc strict={fmt_pct(adm_agg['CYCLADIC']['strict'])}, "
            f"Koi strict={fmt_pct(adm_agg['LBA_KOINE']['strict'])}")
        add(f"    PG lenient={fmt_pct(adm_agg['PRE_GREEK']['lenient'])}, "
            f"AnIE lenient={fmt_pct(adm_agg['ANATOLIAN_IE']['lenient'])}, "
            f"Cyc lenient={fmt_pct(adm_agg['CYCLADIC']['lenient'])}, "
            f"Koi lenient={fmt_pct(adm_agg['LBA_KOINE']['lenient'])}")
    add("")
    add("  Substrate rates -- MARITIME CULT-VESSEL only:")
    if cult_mar_tokens:
        cul_attribs = [attribute(t) for t, _ in cult_mar_tokens.most_common(30)]
        cul_agg = aggregate(cul_attribs)
        add(f"    N = {cul_agg['PRE_GREEK']['N']}")
        add(f"    PG strict={fmt_pct(cul_agg['PRE_GREEK']['strict'])}, "
            f"AnIE strict={fmt_pct(cul_agg['ANATOLIAN_IE']['strict'])}, "
            f"Cyc strict={fmt_pct(cul_agg['CYCLADIC']['strict'])}, "
            f"Koi strict={fmt_pct(cul_agg['LBA_KOINE']['strict'])}")
        add(f"    PG lenient={fmt_pct(cul_agg['PRE_GREEK']['lenient'])}, "
            f"AnIE lenient={fmt_pct(cul_agg['ANATOLIAN_IE']['lenient'])}, "
            f"Cyc lenient={fmt_pct(cul_agg['CYCLADIC']['lenient'])}, "
            f"Koi lenient={fmt_pct(cul_agg['LBA_KOINE']['lenient'])}")
    add("")

    # ---- M. Per-site HT (Hagia Triada inland admin) --------------
    add(bar)
    add("PART M.  PER-SITE: HAGIA TRIADA  (central inland admin)")
    add(bar)
    add("")
    ht_tokens = by_site.get("HT", Counter())
    if ht_tokens:
        # restrict to the top-50 by frequency to avoid noise from
        # one-off PNs that swamp the rate
        ht_top = [t for t, _ in ht_tokens.most_common(50)]
        add(f"   N(HT top-50 tokens) = {len(ht_top)}")
        ht_attribs = [attribute(t) for t in ht_top]
        ht_agg = aggregate(ht_attribs)
        add(f"   PG strict={fmt_pct(ht_agg['PRE_GREEK']['strict'])}, "
            f"AnIE strict={fmt_pct(ht_agg['ANATOLIAN_IE']['strict'])}, "
            f"Cyc strict={fmt_pct(ht_agg['CYCLADIC']['strict'])}, "
            f"Koi strict={fmt_pct(ht_agg['LBA_KOINE']['strict'])}")
        add(f"   PG lenient={fmt_pct(ht_agg['PRE_GREEK']['lenient'])}, "
            f"AnIE lenient={fmt_pct(ht_agg['ANATOLIAN_IE']['lenient'])}, "
            f"Cyc lenient={fmt_pct(ht_agg['CYCLADIC']['lenient'])}, "
            f"Koi lenient={fmt_pct(ht_agg['LBA_KOINE']['lenient'])}")
    add("")

    # ---- N. Verdict ----------------------------------------------
    add(bar)
    add("PART N.  VERDICT")
    add(bar)
    add("")
    add("  Substrate-signal differential MARITIME vs INLAND (top-N tokens):")
    add("")
    for sub in ("PRE_GREEK", "ANATOLIAN_IE", "CYCLADIC", "LBA_KOINE"):
        diff, z, p = differentials[sub]
        sig = "***" if p < 0.001 else ("**" if p < 0.01
                                       else ("*" if p < 0.05 else "ns"))
        add(f"    {sub:<14s}: MAR - INL strict diff = {100*diff:+5.1f}pp  "
            f"(z={z:+5.2f}, p={p:.3f})  {sig}")
    add("")
    for sub in ("PRE_GREEK", "ANATOLIAN_IE", "CYCLADIC", "LBA_KOINE"):
        diff, z, p = differentials_len[sub]
        sig = "***" if p < 0.001 else ("**" if p < 0.01
                                       else ("*" if p < 0.05 else "ns"))
        add(f"    {sub:<14s}: MAR - INL lenient diff = {100*diff:+5.1f}pp  "
            f"(z={z:+5.2f}, p={p:.3f})  {sig}")
    add("")

    # Verdict logic
    pg_diff_s, _, pg_p_s = differentials["PRE_GREEK"]
    an_diff_s, _, an_p_s = differentials["ANATOLIAN_IE"]
    cy_diff_s, _, cy_p_s = differentials["CYCLADIC"]
    pg_diff_l, _, pg_p_l = differentials_len["PRE_GREEK"]
    an_diff_l, _, an_p_l = differentials_len["ANATOLIAN_IE"]
    cy_diff_l, _, cy_p_l = differentials_len["CYCLADIC"]

    add("  Interpretation:")
    add("")
    # PG prediction
    if pg_diff_s > 0 and pg_p_s < 0.05:
        add("    PG: MARITIME shows HIGHER Pre-Greek rate (significant).")
        add("        SUPPORTS maritime = Pre-Greek-substrate-heavy register.")
    elif pg_diff_s < 0 and pg_p_s < 0.05:
        add("    PG: INLAND shows HIGHER Pre-Greek rate (significant).")
        add("        UNDERMINES maritime-Pre-Greek-bias prediction.")
    else:
        add("    PG: no significant Pre-Greek rate differential.")
        add("        CONSISTENT with single L0 acrolect spanning registers.")
    # Anatolian-IE prediction
    if an_diff_s < 0 and an_p_s < 0.05:
        add("    AnIE: INLAND shows HIGHER Anatolian-IE rate (significant).")
        add("        SUPPORTS Anatolian-IE = inland-cult-context register.")
    elif an_diff_s > 0 and an_p_s < 0.05:
        add("    AnIE: MARITIME shows HIGHER Anatolian-IE rate (significant).")
        add("        UNEXPECTED -- maritime Anatolian-IE not predicted.")
    else:
        add("    AnIE: no significant Anatolian-IE rate differential.")
        add("        CONSISTENT with single L0 acrolect spanning registers.")
    # Cycladic prediction
    if cy_diff_s > 0 and cy_p_s < 0.05:
        add("    Cyc: MARITIME shows HIGHER Cycladic-distinctive rate.")
        add("        Possible Cycladic bias on the maritime register.")
    elif cy_diff_s < 0 and cy_p_s < 0.05:
        add("    Cyc: INLAND shows HIGHER Cycladic-distinctive rate.")
        add("        Cycladic comparator picks up Cretan inland too.")
    else:
        add("    Cyc: no significant Cycladic rate differential.")
    add("")

    # Overall verdict
    add("  OVERALL VERDICT:")
    add("")
    # significant signals
    sig_any = any(p < 0.05 for _, _, p in differentials.values()) or \
              any(p < 0.05 for _, _, p in differentials_len.values())
    if sig_any:
        sig_substrates_s = [s for s, (_, _, p) in differentials.items()
                            if p < 0.05]
        sig_substrates_l = [s for s, (_, _, p) in differentials_len.items()
                            if p < 0.05]
        add("    AT LEAST ONE significant maritime-vs-inland substrate")
        add(f"    differential observed:")
        add(f"      strict: {sig_substrates_s}")
        add(f"      lenient: {sig_substrates_l}")
        add("    Maritime register is NOT phonotactically indistinguishable")
        add("    from the inland register on at least one axis.")
        add("")
        add("    HOWEVER, the differential may reflect:")
        add("    (i) a real substrate-register interaction, OR")
        add("    (ii) compositional differences (more PNs vs more")
        add("         theonyms in different registers), OR")
        add("    (iii) site-pooling effects (e.g. all THE tokens belong to")
        add("          one or two tablets only).")
    else:
        add("    NO significant maritime-vs-inland substrate differentials.")
        add("    Maritime context is a USE-CASE of the L0 admin acrolect, NOT")
        add("    a substrate-distinct register.  Confirms R207 / R270 / R290")
        add("    in extending L0 homogeneity to the maritime sub-context.")
    add("")

    # ---- O. Implications -----------------------------------------
    add(bar)
    add("PART O.  IMPLICATIONS FOR L0 ADMIN ACROLECT")
    add(bar)
    add("")
    add("  R270 established L0 (admin) is phonotactically distinct from")
    add("  L2 (cult).  R315 asks: within L0, are maritime and inland")
    add("  registers DISTINCT substrate-pools or a SINGLE acrolect used")
    add("  in different contexts?")
    add("")
    add("  The PORT-TOPONYM vs INLAND-TOPONYM Fisher tests (PART I) are")
    add("  the cleanest test: both are toponyms (matched POS), but one is")
    add("  coastal and one is inland.  Significant differential on the PG")
    add("  axis would point to register-distinct lexical layers within L0.")
    add("")
    add("  Note also that COMMODITY_MARITIME pools 'true' commodity tokens")
    add("  with chancery-filler (KU-RO, KI-RO, SA-RA2).  The latter are")
    add("  uniformly L0 admin acrolect and should NOT show register-distinct")
    add("  substrate signals.  The 'pure' maritime commodities (saffron,")
    add("  copper, wine) are too few to support a standalone subgroup test.")
    add("")
    add("  We treat the strongest evidence as the AUTOMATED MARITIME-vs-")
    add("  INLAND (PART F) comparison; the EXPLICIT-GROUP comparison")
    add("  (PART H) is corroborative but smaller-N.")
    add("")

    # ---- P. Caveats ----------------------------------------------
    add(bar)
    add("PART P.  CAVEATS")
    add(bar)
    add("")
    add("  1. LinA token classification is INTERPRETIVE.  We use")
    add("     tablet-prefix as a proxy for register.  HT (which is")
    add("     5 km inland of Phaistos but ALSO the central admin")
    add("     of the Mesara plain via the Kommos port) is treated as")
    add("     INLAND; this is debatable.  IMPORTANT: many 'maritime'")
    add("     tokens (e.g. I-DA at PKZa, ZA stone-vessel libations)")
    add("     are Z-subseries CULT inscriptions placed AT coastal sites,")
    add("     not maritime-trade tokens.  PART L2 separates admin-tablet")
    add("     maritime tokens from Z-subseries cult tokens.")
    add("  2. Thera (THE) sample is tiny: ~10 unique tokens (THEt + THEZ).")
    add("     Per-site Thera results are NOT robust.")
    add("  3. Khania (KH) and Zakros (ZA) are the dominant maritime")
    add("     contributors (~150 unique tokens between them).  The")
    add("     'maritime register' as analysed is heavily KH+ZA-coloured.")
    add("  4. The R273 symmetric matcher has known chance-floor noise")
    add("     at short skeletons (~2 consonants); the min_skel_len=3")
    add("     floor mitigates but does not eliminate this.")
    add("  5. The Pre-Greek comparator is 38 forms; small N limits")
    add("     statistical power.  A negative result does not exclude")
    add("     Pre-Greek substrate -- only that we cannot DETECT it.")
    add("  6. Maritime vs inland TOPONYMS are inherently dominated by")
    add("     -nth- / -ss- Pre-Greek markers in BOTH registers (Knossos,")
    add("     Phaistos for inland; Amnisos for maritime), so the")
    add("     differential may be SMALL by construction.")
    add("  7. Specific commodity vocabulary (KA-NA-KO 'saffron', WI-NA-DU")
    add("     'wine') has NOT been definitively identified in LinA.  The")
    add("     'commodity' group is a SCHOLARLY HYPOTHESIS, not a")
    add("     confirmed semantic set.")
    add("  8. We did NOT test Levantine / Egyptian loans here (R299, R301")
    add("     established NULL); a positive result on these would be")
    add("     surprising and warrant separate investigation.")
    add("")

    return "\n".join(lines)


# =====================================================================
# 11. ENTRY POINT
# =====================================================================
def main():
    report = build_report()
    OUT_PATH.write_text(report, encoding='utf-8')
    print(report)
    print()
    print(f"[wrote] {OUT_PATH}")


if __name__ == "__main__":
    main()
