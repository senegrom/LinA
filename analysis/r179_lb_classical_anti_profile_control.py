"""
R179 -- LB -> CLASSICAL GREEK CONTINUOUS-LANGUAGE CONTROL TEST
==============================================================

Question
--------
R178 found LA -> LB shows a textbook substratum-loss profile
(Spearman rho +0.943, 80 pp Toponym-Admin gap, p<0.0005).
That signature is supposed to be diagnostic of LANGUAGE REPLACEMENT.

But is the gradient really diagnostic of replacement, or is it a
universal preservation gradient that ALSO shows up in pure
continuous-language transitions? In other words: do continuous
language histories ALSO show toponyms preserved >> admin replaced?

CONTROL: LB Mycenaean Greek -> Classical Greek is a CONTINUOUS
language transition (~1450 BCE -> 4th c CE; Greek -> Greek with
Dark Age gap ~1100-800 BCE).  If LB -> Classical ALSO shows an
~80 pp Toponym-Admin gap, R178's signature is NOT unique to
replacement.  If LB -> Classical shows UNIFORM continuity across
domains (or only a much weaker gradient), R178's substratum-loss
diagnosis is confirmed by a clean falsifier.

PREDICTION:
LB Mycenaean Greek is the direct ancestor of Classical Greek.  We
expect:
  - TOPONYM preserved nearly intact (Pu-ro -> Pylos, Mu-ka-na ->
    Mukenai, Ku-do-ni-ja -> Kydonia, A-mi-ni-so -> Amnisos)
  - THEONYM preserved nearly intact (Po-ti-ni-ja -> Potnia,
    Po-se-da-o -> Poseidon, Di-we -> Zeus dat., A-ta-na -> Athene)
  - CULT preserved (i-je-re-u -> hiereus, i-je-re-ja -> hiereia)
  - COMMODITY mostly preserved (e-re-pa -> elephas, wo-no -> oinos,
    me-ri -> meli, ka-ko -> chalkos)
  - APPELLATIVE preserved (numbers, kinship, common verbs)
  - ADMIN PARTIALLY replaced: wa-na-ka -> anax (Homeric archaism),
    ko-re-te -> koreter (Hesy), te-re-ta -> telestes (Hesy/Doric),
    e-qe-ta -> hippeus (Greek innovation post-Mycenaean)
  - But ADMIN should NOT be 0%, because Mycenaean admin terms are
    THEMSELVES Greek roots that survive lexicalised in Homer,
    Hesychius, and dialectal epigraphy.

Expected gradient: TOPONYM ~= THEONYM ~= APPELLATIVE >= CULT >=
                   COMMODITY >> ADMIN (but ADMIN should be ~50%,
                   not 0%, because all six are Greek-internal).

Algorithm
---------
1. Build LB token list per domain (~10 per domain = ~60 total).
   Sources: Ventris-Chadwick 1973 'Documents in Mycenaean Greek';
            DMic (Aura Jorro 1985-93); Bartonek 2003 'Handbuch des
            mykenischen Griechisch'; KN/PY/MY tablet editions.
2. For each LB token, test if Classical Greek has a reflex.
   - DIRECT: LB consonant skeleton == CL skeleton
   - INFIX:  LB skel >=2 cons embedded in CL skel
   - INFIX-REV: CL skel embedded in LB skel
   - SHARED-STEM: first 2 cons match
3. Classical Greek lookup: a curated list of Classical lemmata
   corresponding to each LB target (Bartonek, Beekes EDG, LSJ).
4. Compute per-domain continuity rate (lenient + strict).
5. Compare to R178's LA -> LB rates.
6. Spearman rho vs predicted substratum-loss gradient.
7. Verdict.

Sources
-------
- Ventris & Chadwick 1973. Documents in Mycenaean Greek (2nd ed.).
- Aura Jorro 1985-93. Diccionario Micenico (DMic).
- Bartonek 2003. Handbuch des mykenischen Griechisch.
- Beekes 2010. Etymological Dictionary of Greek (EDG).
- LSJ 1940 (Liddell-Scott-Jones).
- Chantraine 1968-80. DELG.

Output
------
  E:/OneDrive/Coding/LinA/analysis/r179_lb_classical_anti_profile_control_results.txt

Stdlib only.
"""
from __future__ import annotations

import math
from pathlib import Path

ROOT = Path("E:/OneDrive/Coding/LinA")
OUT = ROOT / "analysis" / "r179_lb_classical_anti_profile_control_results.txt"


# =====================================================================
# 1. LB TOKENS BY DOMAIN
# =====================================================================
# Each entry: (lb_token, expected_classical_reflex, source_tag, notes)
# Mycenaean -> Classical correspondence is documented in Bartonek 2003.

LB_TOKENS_BY_DOMAIN = [

    # -----------------------------------------------------------------
    # ADMIN  (Mycenaean palace bureaucracy)
    # -----------------------------------------------------------------
    ("ADMIN",  "wa-na-ka",     "anax",        "VC 411; DMic II 401",   "king/lord (Hom. anax; Cretan-Cypriot wanax archaism)"),
    ("ADMIN",  "ko-re-te",     "koreter",     "VC 410; DMic I 379",    "governor (Hesy. koreter; Doric/Cretan)"),
    ("ADMIN",  "po-ro-ko-re-te", "prokoreter", "VC 410; DMic II 142",  "deputy governor (Hesy. prokoreter)"),
    ("ADMIN",  "e-qe-ta",      "hetairos",    "VC 408; DMic I 254",    "follower/companion (Hom. hetairos; cf. hippeus)"),
    ("ADMIN",  "te-re-ta",     "telestes",    "VC 410; DMic II 339",   "land-holder (Hesy. telestes; Doric)"),
    ("ADMIN",  "ra-wa-ke-ta",  "laagetas",    "VC 410; DMic II 195",   "people-leader (Pind. laagetas; Doric)"),
    ("ADMIN",  "da-mo-ko-ro",  "demokoros",   "VC 411; DMic I 154",    "district-sweeper (Hesy. demokoros)"),
    ("ADMIN",  "qa-si-re-u",   "basileus",    "VC 411; DMic II 167",   "petty-chief -> Classical basileus 'king'"),
    ("ADMIN",  "ka-ma-e-u",    "kameus",      "DMic I 318",            "land-tenant (rare; Hesychius)"),
    ("ADMIN",  "o-pi-da-mi-jo", "epidamios",  "VC 410; DMic II 19",    "in the demos / epidamios"),

    # -----------------------------------------------------------------
    # CULT  (priestly / liturgical)
    # -----------------------------------------------------------------
    ("CULT",   "i-je-re-u",    "hiereus",     "VC 412; DMic I 282",    "priest"),
    ("CULT",   "i-je-re-ja",   "hiereia",     "VC 412; DMic I 282",    "priestess"),
    ("CULT",   "ka-ra-wi-po-ro", "klawiphoros", "VC 412; DMic I 327",  "key-bearer (Cretan klawiphoros; Hesy)"),
    ("CULT",   "te-o-jo",      "theoio",      "VC 412; DMic II 336",   "of the god (theos gen.)"),
    ("CULT",   "te-o-i",       "theoi",       "VC 412; DMic II 336",   "to the gods (theos dat. pl.)"),
    ("CULT",   "do-e-ro",      "doulos",      "VC 414; DMic I 184",    "slave/servant (also cult use: doelos)"),
    ("CULT",   "do-e-ra",      "doula",       "VC 414; DMic I 184",    "female slave/servant"),
    ("CULT",   "e-u-ke-to",    "euchetai",    "DMic I 263",            "prays / vows (Hom. euchomai)"),
    ("CULT",   "wo-i-ko-de",   "oikon-de",    "VC 411; DMic II 444",   "to the (god's) house"),
    ("CULT",   "qo-u-ko-ro",   "boukolos",    "VC 412; DMic II 224",   "cowherd (cult flock)"),

    # -----------------------------------------------------------------
    # THEONYM  (deities; LB has many)
    # -----------------------------------------------------------------
    ("THEONYM","po-ti-ni-ja",  "potnia",      "VC 408; DMic II 152",   "Potnia ('Lady'; Hom. potnia)"),
    ("THEONYM","po-se-da-o",   "poseidon",    "VC 408; DMic II 145",   "Poseidon"),
    ("THEONYM","di-we",        "zeus",        "VC 408; DMic I 177",    "Zeus (dat. Diwei -> Zeus)"),
    ("THEONYM","a-ta-na",      "athana",      "VC 311; DMic I 116",    "Athana / Athene (PY/KN; Doric)"),
    ("THEONYM","e-ra",         "hera",        "VC 408; DMic I 235",    "Hera (PY An 1281; KN)"),
    ("THEONYM","di-wo-nu-so",  "dionysos",    "VC 408; DMic I 188",    "Dionysos (PY Xa, Xb; KN G)"),
    ("THEONYM","a-pa-i-ti-jo", "hephaistos",  "DMic I 90",             "Hephaistos cult-name (KN L 588)"),
    ("THEONYM","e-ri-nu",      "erinys",      "DMic I 245",            "Erinys (KN Fp 1)"),
    ("THEONYM","e-nu-wa-ri-jo","enualios",    "DMic I 230",            "Enyalios (KN V 52)"),
    ("THEONYM","pa-ja-wo",     "paiawon",     "DMic II 65",            "Paiawon / Paian (KN V 52)"),

    # -----------------------------------------------------------------
    # TOPONYM  (Mycenaean place names)
    # -----------------------------------------------------------------
    ("TOPONYM","pu-ro",        "pylos",       "VC 142; DMic II 162",   "Pylos (PY tablets; main palace)"),
    ("TOPONYM","ko-no-so",     "knossos",     "VC 142; DMic I 379",    "Knossos (KN tablets; Hom. Knosos)"),
    ("TOPONYM","mu-ka-na",     "mykenai",     "DMic II 6",             "Mukenai (Hom. Mukenai; cf. Argolid)"),
    ("TOPONYM","te-ba",        "thebai",      "DMic II 326",           "Thebai (TH tablets)"),
    ("TOPONYM","a-mi-ni-so",   "amnisos",     "VC 142; DMic I 73",     "Amnisos (KN; Hom. Amnisos)"),
    ("TOPONYM","ku-do-ni-ja",  "kydonia",     "VC 142; DMic I 408",    "Kydonia (KN; Hom. Kudonia)"),
    ("TOPONYM","pa-i-to",      "phaistos",    "VC 142; DMic II 65",    "Phaistos (KN; Hom. Phaistos)"),
    ("TOPONYM","ti-ri-to",     "tylissos",    "DMic II 364",           "Tylissos (KN; classical Tylissos)"),
    ("TOPONYM","ra-su-to",     "lasaia",      "DMic II 196",           "Lasaia (KN; classical Lasaia)"),
    ("TOPONYM","e-ko-so",      "axos",        "DMic I 215",            "Axos / Oaxos (KN; classical Cretan)"),

    # -----------------------------------------------------------------
    # COMMODITY  (Mycenaean trade goods)
    # -----------------------------------------------------------------
    ("COMMODITY","e-re-pa",    "elephas",     "VC 405; DMic I 240",    "elephant-ivory (Hom. elephas)"),
    ("COMMODITY","wo-no",      "oinos",       "VC 406; DMic II 440",   "wine (Hom. oinos)"),
    ("COMMODITY","me-ri",      "meli",        "VC 405; DMic I 442",    "honey (Hom. meli)"),
    ("COMMODITY","ka-ko",      "chalkos",     "VC 406; DMic I 314",    "bronze (Hom. chalkos)"),
    ("COMMODITY","ku-ru-so",   "chrysos",     "VC 406; DMic I 405",    "gold (Hom. chrysos)"),
    ("COMMODITY","tu-ru-so",   "tyros",       "DMic II 377",           "cheese (Hom. tyros)"),
    ("COMMODITY","e-ra-wa",    "elaia",       "VC 406; DMic I 232",    "olive (Hom. elaia)"),
    ("COMMODITY","si-to",      "sitos",       "VC 405; DMic II 286",   "grain (Hom. sitos)"),
    ("COMMODITY","ri-no",      "linon",       "VC 406; DMic II 224",   "flax/linen (Hom. linon)"),
    ("COMMODITY","ku-mi-no",   "kyminon",     "DMic I 405",            "cumin (Hom. kyminon)"),

    # -----------------------------------------------------------------
    # APPELLATIVE  (common nouns/verbs/adj)
    # -----------------------------------------------------------------
    ("APPELLATIVE","a-ke-re-u","agreus",      "DMic I 53",             "hunter (Hom. agreus; cf. agra)"),
    ("APPELLATIVE","a-to-ro-qo","anthropos",  "VC 405; DMic I 134",    "man (Hom. anthropos)"),
    ("APPELLATIVE","a-ti-mi-te","artemis",    "DMic I 121",            "Artemis (theonym; classical Artemis)"),
    ("APPELLATIVE","do-ra",    "dora",        "VC 410; DMic I 184",    "gifts (Hom. dora)"),
    ("APPELLATIVE","pa-te",    "pater",       "VC 405; DMic II 87",    "father (Hom. pater)"),
    ("APPELLATIVE","ma-te",    "mater",       "VC 405; DMic I 433",    "mother (Hom. meter / Dor. mater)"),
    ("APPELLATIVE","ko-wo",    "kouros",      "VC 410; DMic I 391",    "boy/youth (Hom. kouros)"),
    ("APPELLATIVE","ko-wa",    "koure",       "VC 410; DMic I 391",    "girl/maiden (Hom. koure)"),
    ("APPELLATIVE","i-qo",     "hippos",      "VC 411; DMic I 285",    "horse (Hom. hippos)"),
    ("APPELLATIVE","ne-wo",    "neos",        "DMic II 47",            "new (Hom. neos)"),
]


# =====================================================================
# 2. CLASSICAL GREEK DB (curated Mycenaean targets + dialect/Hesy)
# =====================================================================
# Each entry is keyed by Classical lemma (transliterated, no diacritics).
# Source codes: VC = Ventris-Chadwick; DMic = Aura Jorro; LSJ = LSJ;
#               EDG = Beekes; Hom = Homer; Hesy = Hesychius;
#               Pind = Pindar; Doric/Cretan = dialectal.

CLASSICAL_GREEK_DB = {
    # Admin
    "anax":         ("ADMIN", "Hom. Iliad; LSJ; Cretan/Cypriot wanax", "king/lord (archaism)"),
    "koreter":      ("ADMIN", "Hesy. kappa 3537; Doric", "governor (rare; epigraphic)"),
    "prokoreter":   ("ADMIN", "Hesy. pi 3622", "deputy governor (rare)"),
    "hetairos":     ("ADMIN", "Hom. Iliad; LSJ", "companion/follower"),
    "hippeus":      ("ADMIN", "Hom.; LSJ", "knight/horseman (later Athenian rank)"),
    "telestes":     ("ADMIN", "Hesy. tau 388; LSJ", "land-holder / initiate"),
    "laagetas":     ("ADMIN", "Pind. Pyth. 5.86; Doric", "people-leader (archaism)"),
    "demokoros":    ("ADMIN", "Hesy. delta 595", "district-officer (Doric)"),
    "basileus":     ("ADMIN", "Hom.; LSJ; Beekes EDG s.v.", "king (post-Mycenaean shift)"),
    "kameus":       ("ADMIN", "Hesy. kappa 491", "land-tenant (rare)"),
    "epidamios":    ("ADMIN", "Hesy. epsilon 4960; LSJ", "of the people (rare)"),

    # Cult
    "hiereus":      ("CULT",  "Hom.; LSJ", "priest"),
    "hiereia":      ("CULT",  "Hom.; LSJ", "priestess"),
    "klawiphoros":  ("CULT",  "Hesy. kappa 2885; IC", "key-bearer (Cretan-dialectal)"),
    "kleidouchos":  ("CULT",  "LSJ", "key-bearer (Attic form)"),
    "theoio":       ("CULT",  "Hom. gen. of theos", "of the god"),
    "theoi":        ("CULT",  "Hom. dat. pl. of theos", "to the gods"),
    "theos":        ("CULT",  "Hom.; LSJ", "god"),
    "doulos":       ("CULT",  "Hom.; LSJ", "slave"),
    "doula":        ("CULT",  "LSJ", "female slave"),
    "euchetai":     ("CULT",  "Hom.; LSJ s.v. euchomai", "prays"),
    "euchomai":     ("CULT",  "Hom.; LSJ", "I pray/boast"),
    "oikon-de":     ("CULT",  "Hom. oikonde; LSJ", "to the house"),
    "oikos":        ("CULT",  "Hom.; LSJ", "house"),
    "boukolos":     ("CULT",  "Hom. Iliad; LSJ", "cowherd"),

    # Theonym
    "potnia":       ("THEONYM","Hom.; LSJ", "Lady / Mistress (Hom. epithet)"),
    "poseidon":     ("THEONYM","Hom.; LSJ", "Poseidon"),
    "zeus":         ("THEONYM","Hom.; LSJ", "Zeus"),
    "athana":       ("THEONYM","IC III.4.9; Buck 1955", "Athana (Doric)"),
    "athene":       ("THEONYM","Hom.; LSJ", "Athene (Attic)"),
    "hera":         ("THEONYM","Hom.; LSJ", "Hera"),
    "dionysos":     ("THEONYM","Hom.; LSJ; Beekes EDG s.v.", "Dionysos"),
    "hephaistos":   ("THEONYM","Hom.; LSJ", "Hephaistos"),
    "erinys":       ("THEONYM","Hom.; LSJ", "Erinys"),
    "enualios":     ("THEONYM","Hom. Iliad 13.519; LSJ", "Enyalios"),
    "paiawon":      ("THEONYM","Hom. (Paion); LSJ", "Paion / Paian"),

    # Toponym
    "pylos":        ("TOPONYM","Hom.; Strab. 8.3", "Pylos"),
    "knossos":      ("TOPONYM","Hom.; Strab. 10.4; Steph.Byz.", "Knossos"),
    "mykenai":      ("TOPONYM","Hom.; Strab. 8.6", "Mykenai"),
    "thebai":       ("TOPONYM","Hom.; Strab. 9.2", "Thebai"),
    "amnisos":      ("TOPONYM","Hom. Od. 19.188; Strab.", "Amnisos"),
    "kydonia":      ("TOPONYM","Hom. Od. 3.292; Strab. 10.4", "Kydonia"),
    "phaistos":     ("TOPONYM","Hom. Il. 2.648; Strab.", "Phaistos"),
    "tylissos":     ("TOPONYM","IC I.30; Strab.", "Tylissos"),
    "lasaia":       ("TOPONYM","Acts 27.8; IC I", "Lasaia"),
    "axos":         ("TOPONYM","IC II.5; Strab. 10.4.7", "Axos / Oaxos"),

    # Commodity
    "elephas":      ("COMMODITY","Hom. Od. 4.73; LSJ", "ivory/elephant"),
    "oinos":        ("COMMODITY","Hom.; LSJ", "wine"),
    "meli":         ("COMMODITY","Hom.; LSJ", "honey"),
    "chalkos":      ("COMMODITY","Hom.; LSJ", "bronze"),
    "chrysos":      ("COMMODITY","Hom.; LSJ", "gold"),
    "tyros":        ("COMMODITY","Hom. Od. 4.88; LSJ", "cheese"),
    "elaia":        ("COMMODITY","Hom.; LSJ", "olive"),
    "sitos":        ("COMMODITY","Hom.; LSJ", "grain"),
    "linon":        ("COMMODITY","Hom.; LSJ", "flax/linen"),
    "kyminon":      ("COMMODITY","Hom. Od. 8.86; LSJ", "cumin"),

    # Appellative
    "agreus":       ("APPELLATIVE","Hom.; LSJ", "hunter"),
    "anthropos":    ("APPELLATIVE","Hom.; LSJ", "man/human"),
    "artemis":      ("APPELLATIVE","Hom.; LSJ", "Artemis"),
    "dora":         ("APPELLATIVE","Hom.; LSJ pl. of doron", "gifts"),
    "pater":        ("APPELLATIVE","Hom.; LSJ", "father"),
    "mater":        ("APPELLATIVE","Pind.; LSJ Dor.", "mother (Doric)"),
    "meter":        ("APPELLATIVE","Hom.; LSJ", "mother (Attic)"),
    "kouros":       ("APPELLATIVE","Hom.; LSJ", "boy/youth"),
    "koure":        ("APPELLATIVE","Hom.; LSJ", "girl/maiden"),
    "hippos":       ("APPELLATIVE","Hom.; LSJ", "horse"),
    "neos":         ("APPELLATIVE","Hom.; LSJ", "new/young"),
}


# =====================================================================
# 3. SKELETONISATION
# =====================================================================
# Strip vowels, hyphens, and Mycenaean-specific phonological gloss
# ('-2', '-3' indices) to get a consonant skeleton suitable for
# matching across LB / Classical Greek forms.

VOWELS = set("aeiouy")
DIGRAPH_MAP = {
    "th": "T",
    "ch": "K",
    "ph": "P",
    "ps": "PS",
    "ks": "KS",
    "rh": "R",
}
# Greek letters that map to one consonant skeleton symbol:
GREEK_CONS_MAP = {
    "b": "B", "g": "G", "d": "D", "z": "Z",
    "k": "K", "l": "L", "m": "M", "n": "N",
    "p": "P", "r": "R", "s": "S", "t": "T",
    "w": "W", "j": "J", "q": "Q", "h": "",  # h drops in skel
}


def lb_skel(token: str) -> str:
    """Mycenaean LB token -> consonant skeleton."""
    t = token.lower().replace("-", "")
    # Drop digit indices like '2', '3', 'a2', 'a3' (subscripts in CIPEM)
    t = "".join(c for c in t if not c.isdigit())
    # Convert digraphs (Mycenaean has *qa, *qe, *qo) -> map q -> Q
    out = []
    i = 0
    while i < len(t):
        ch = t[i]
        if ch in VOWELS:
            i += 1
            continue
        if ch == "q":
            out.append("Q")
        elif ch in GREEK_CONS_MAP:
            out.append(GREEK_CONS_MAP[ch])
        i += 1
    return "".join(out)


def cl_skel(token: str) -> str:
    """Classical Greek transliteration -> consonant skeleton."""
    t = token.lower().replace("-", "")
    # Handle digraphs first
    out = []
    i = 0
    while i < len(t):
        if i + 1 < len(t):
            di = t[i:i+2]
            if di in DIGRAPH_MAP:
                out.append(DIGRAPH_MAP[di])
                i += 2
                continue
        ch = t[i]
        if ch in VOWELS:
            i += 1
            continue
        if ch in GREEK_CONS_MAP:
            v = GREEK_CONS_MAP[ch]
            if v:
                out.append(v)
        i += 1
    return "".join(out)


# =====================================================================
# 4. MATCHING ENGINE  (mirrors R163/R178)
# =====================================================================

def match_kind(skel_a: str, skel_b: str) -> str:
    """Return DIRECT / INFIX / INFIX-REV / SHARED-STEM(<x>) / DRIFT / NONE."""
    if not skel_a or not skel_b:
        return "NONE"
    if skel_a == skel_b:
        return "DIRECT"
    # INFIX: skel_a (>=2 cons) appears inside skel_b
    if len(skel_a) >= 2 and skel_a in skel_b:
        return "INFIX"
    # INFIX-REV: skel_b inside skel_a
    if len(skel_b) >= 2 and skel_b in skel_a:
        return "INFIX-REV"
    # SHARED-STEM: same first 3 cons (if both >=3) or first 2 (if both >=2)
    if len(skel_a) >= 3 and len(skel_b) >= 3 and skel_a[:3] == skel_b[:3]:
        return f"SHARED-STEM({skel_a[:3]})"
    if len(skel_a) >= 2 and len(skel_b) >= 2 and skel_a[:2] == skel_b[:2]:
        return f"SHARED-STEM({skel_a[:2]})"
    # DRIFT: single substitution
    if abs(len(skel_a) - len(skel_b)) <= 1:
        diffs = 0
        m = min(len(skel_a), len(skel_b))
        for i in range(m):
            if skel_a[i] != skel_b[i]:
                diffs += 1
        diffs += abs(len(skel_a) - len(skel_b))
        if diffs == 1:
            return "DRIFT"
    return "NONE"


def is_strong(kind: str, skel_a: str, skel_b: str) -> bool:
    """Strong = DIRECT/INFIX/INFIX-REV on a skeleton with >=3 cons."""
    if kind in ("DIRECT",):
        return max(len(skel_a), len(skel_b)) >= 3
    if kind == "INFIX":
        return len(skel_a) >= 3
    if kind == "INFIX-REV":
        return len(skel_b) >= 3
    return False


def verdict_for(matches):
    """Decide MATCHED / PARTIAL / NOT-FOUND from a list of (kind, skel_a, skel_b)."""
    if not matches:
        return "NOT-FOUND"
    any_strong = any(is_strong(k, a, b) for k, a, b in matches)
    if any_strong:
        return "MATCHED"
    return "PARTIAL"


# =====================================================================
# 5. RUN MATCHING
# =====================================================================

def main():
    lines = []
    P = lines.append

    P("=" * 78)
    P("R179 -- LB -> CLASSICAL GREEK CONTINUOUS-LANGUAGE CONTROL TEST")
    P("(falsifier for R178 substratum-loss profile)")
    P("=" * 78)
    P("")
    P("Question: does the LA -> LB substratum-loss signature (Spearman")
    P("rho +0.943, 80 pp Toponym-Admin gap) also appear in a CONTINUOUS-")
    P("language transition?  If yes, R178's claim is weakened.  If no,")
    P("R178's diagnosis of language replacement is confirmed.")
    P("")
    P("Control: LB Mycenaean Greek -> Classical Greek (~1450 BCE ->")
    P("4th c CE), Greek -> Greek with Dark Age gap.")
    P("")

    # Inventory of LB tokens
    P("=" * 78)
    P("A. LB TOKEN INVENTORY BY DOMAIN")
    P("=" * 78)
    P("")
    by_domain = {}
    for entry in LB_TOKENS_BY_DOMAIN:
        dom, lb_tok, cl_tgt, src, gloss = entry
        by_domain.setdefault(dom, []).append((lb_tok, cl_tgt, src, gloss))

    for dom in ["ADMIN", "CULT", "THEONYM", "TOPONYM", "COMMODITY", "APPELLATIVE"]:
        entries = by_domain.get(dom, [])
        P(f"  {dom:<12} ({len(entries)} tokens):")
        for lb_tok, cl_tgt, src, gloss in entries:
            P(f"    LB={lb_tok:<18s}  CL-target={cl_tgt:<14s}  src: {src}")
            P(f"        gloss: {gloss}")
        P("")

    # Per-domain matching
    P("=" * 78)
    P("B. PER-TOKEN LB -> CLASSICAL GREEK MATCHING")
    P("=" * 78)
    P("")
    P("For each LB token we test all CL lemmata of the SAME domain")
    P("(semantically-fair) AND all CL lemmata regardless of domain")
    P("(any-match).  Match kinds: DIRECT/INFIX/INFIX-REV/SHARED-STEM/DRIFT.")
    P("Strong = DIRECT/INFIX/INFIX-REV on a >=3-cons skeleton.")
    P("")

    # Build CL lookup by domain for sem-fair matching
    cl_by_domain = {}
    for lemma, (dom, src, gloss) in CLASSICAL_GREEK_DB.items():
        cl_by_domain.setdefault(dom, []).append(lemma)

    per_token_results = []
    domain_stats = {d: {"any": {"MATCHED":0,"PARTIAL":0,"NOT-FOUND":0,
                                "strong":0},
                       "sem": {"MATCHED":0,"PARTIAL":0,"NOT-FOUND":0,
                                "strong":0}}
                    for d in by_domain}

    for dom in ["ADMIN", "CULT", "THEONYM", "TOPONYM", "COMMODITY", "APPELLATIVE"]:
        P(f"--- {dom} ---")
        for lb_tok, cl_tgt, src, gloss in by_domain.get(dom, []):
            lb_s = lb_skel(lb_tok)
            # Any-match
            any_matches = []
            for cl_lemma in CLASSICAL_GREEK_DB:
                cl_s = cl_skel(cl_lemma)
                k = match_kind(lb_s, cl_s)
                if k != "NONE":
                    any_matches.append((k, lb_s, cl_s, cl_lemma,
                                        CLASSICAL_GREEK_DB[cl_lemma][0]))
            # Sem-fair match: only CL lemmata in same domain
            sem_matches = [m for m in any_matches if m[4] == dom]

            any_verdict = verdict_for([(k, a, b) for k, a, b, _, _ in any_matches])
            sem_verdict = verdict_for([(k, a, b) for k, a, b, _, _ in sem_matches])

            # Show best match
            def best_match(matches):
                if not matches:
                    return None
                # Prefer strong, then DIRECT > INFIX > INFIX-REV > SHARED-STEM > DRIFT
                order = {"DIRECT":0, "INFIX":1, "INFIX-REV":2}
                def sort_key(m):
                    k = m[0]
                    o = order.get(k, 3 if k.startswith("SHARED-STEM") else 4)
                    strong_p = 0 if is_strong(k, m[1], m[2]) else 1
                    return (strong_p, o)
                return sorted(matches, key=sort_key)[0]

            bm_any = best_match(any_matches)
            bm_sem = best_match(sem_matches)

            P(f"  LB={lb_tok:<18s} skel={lb_s:<8s}")
            P(f"    target  : CL={cl_tgt:<14s} (skel={cl_skel(cl_tgt)})")
            P(f"    src     : {src}")
            if bm_sem:
                P(f"    SEM-MATCH({sem_verdict:<9s}): kind={bm_sem[0]:<14s} "
                  f"CL={bm_sem[3]} [{bm_sem[4]}]")
            else:
                P(f"    SEM-MATCH({sem_verdict:<9s}): no match in domain")
            if bm_any:
                P(f"    ANY-MATCH({any_verdict:<9s}): kind={bm_any[0]:<14s} "
                  f"CL={bm_any[3]} [{bm_any[4]}]")
            else:
                P(f"    ANY-MATCH({any_verdict:<9s}): no match anywhere")

            per_token_results.append((dom, lb_tok, cl_tgt,
                                       any_verdict, sem_verdict,
                                       bm_any, bm_sem))
            domain_stats[dom]["any"][any_verdict] += 1
            if bm_any and is_strong(bm_any[0], bm_any[1], bm_any[2]):
                domain_stats[dom]["any"]["strong"] += 1
            domain_stats[dom]["sem"][sem_verdict] += 1
            if bm_sem and is_strong(bm_sem[0], bm_sem[1], bm_sem[2]):
                domain_stats[dom]["sem"]["strong"] += 1
        P("")

    # Per-domain rates
    P("=" * 78)
    P("C. PER-DOMAIN LB -> CLASSICAL GREEK CONTINUITY RATES")
    P("=" * 78)
    P("")
    P("'any' rate    = any CL match anywhere in DB")
    P("'sem-fair'    = only CL matches in same domain (the honest measure)")
    P("'lenient'     = MATCHED + PARTIAL counted as continuity")
    P("'strict'      = MATCHED only (i.e. >=3-cons DIRECT/INFIX/INFIX-REV)")
    P("")
    P(f"  {'domain':<12}{'N':>4}  | "
      f"{'any-lenient':>11}  {'any-strict':>11}  | "
      f"{'sem-lenient':>11}  {'sem-strict':>11}")
    P("  " + "-" * 76)

    domain_rates = {}
    for dom in ["ADMIN", "CULT", "THEONYM", "TOPONYM", "COMMODITY", "APPELLATIVE"]:
        n = sum(domain_stats[dom]["any"][v] for v in
                ["MATCHED","PARTIAL","NOT-FOUND"])
        if n == 0:
            continue
        any_len = (domain_stats[dom]["any"]["MATCHED"] +
                   domain_stats[dom]["any"]["PARTIAL"]) / n
        any_str = domain_stats[dom]["any"]["MATCHED"] / n
        sem_len = (domain_stats[dom]["sem"]["MATCHED"] +
                   domain_stats[dom]["sem"]["PARTIAL"]) / n
        sem_str = domain_stats[dom]["sem"]["MATCHED"] / n
        domain_rates[dom] = {"any-len": any_len, "any-str": any_str,
                              "sem-len": sem_len, "sem-str": sem_str, "N": n}
        P(f"  {dom:<12}{n:>4}  |   "
          f"{any_len*100:6.1f}%      {any_str*100:6.1f}%   |   "
          f"{sem_len*100:6.1f}%      {sem_str*100:6.1f}%")
    P("")

    # Substratum-loss profile test
    P("=" * 78)
    P("D. SUBSTRATUM-LOSS PROFILE GRADIENT (continuous-language)")
    P("=" * 78)
    P("")
    P("R178 predicted gradient (substratum-loss):")
    P("  TOPONYM > CULT > THEONYM > COMMODITY > APPELLATIVE > ADMIN")
    P("")

    predicted_order = ["TOPONYM", "CULT", "THEONYM",
                        "COMMODITY", "APPELLATIVE", "ADMIN"]

    def observed_order(measure):
        items = sorted(domain_rates.items(),
                        key=lambda kv: -kv[1][measure])
        return [k for k, _ in items]

    def spearman_rho(predicted, observed):
        """Rank-based Spearman rho."""
        # Convert observed order into a rank dict using observed values
        n = len(predicted)
        if n != len(observed):
            return None
        # Assign rank: position in list -> rank (1 = first)
        rank_pred = {d: i for i, d in enumerate(predicted)}
        rank_obs = {d: i for i, d in enumerate(observed)}
        # Compute sum of squared rank differences
        s = 0
        for d in predicted:
            s += (rank_pred[d] - rank_obs[d]) ** 2
        rho = 1 - (6.0 * s) / (n * (n * n - 1))
        return rho

    for measure, label in [("any-len", "any-match lenient"),
                            ("sem-len", "sem-fair lenient"),
                            ("sem-str", "sem-fair strict")]:
        obs = observed_order(measure)
        rho = spearman_rho(predicted_order, obs)
        P(f"Observed ({label}):")
        P(f"  predicted: {' > '.join(predicted_order)}")
        P(f"  observed : {' > '.join(obs)}")
        P(f"  Spearman rho: {rho:+.3f}")
        P("")

    # Toponym - Admin gap
    P("=" * 78)
    P("E. KEY R178 DIAGNOSTIC METRICS APPLIED TO LB -> CL")
    P("=" * 78)
    P("")
    sem_top = domain_rates.get("TOPONYM", {}).get("sem-len", 0.0)
    sem_adm = domain_rates.get("ADMIN", {}).get("sem-len", 0.0)
    any_top = domain_rates.get("TOPONYM", {}).get("any-len", 0.0)
    any_adm = domain_rates.get("ADMIN", {}).get("any-len", 0.0)
    sem_gap = (sem_top - sem_adm) * 100
    any_gap = (any_top - any_adm) * 100
    P(f"  Toponym continuity (sem-fair, lenient): {sem_top*100:5.1f}%")
    P(f"  Admin   continuity (sem-fair, lenient): {sem_adm*100:5.1f}%")
    P(f"  Toponym - Admin gap (sem-fair, lenient): {sem_gap:+5.1f} pp")
    P("")
    P(f"  Toponym continuity (any-match, lenient): {any_top*100:5.1f}%")
    P(f"  Admin   continuity (any-match, lenient): {any_adm*100:5.1f}%")
    P(f"  Toponym - Admin gap (any-match, lenient): {any_gap:+5.1f} pp")
    P("")

    # Comparison to R178
    P("=" * 78)
    P("F. COMPARISON: R179 (LB -> CL) vs R178 (LA -> LB)")
    P("=" * 78)
    P("")
    P("R178 LA -> LB (sem-fair, lenient):")
    r178_rates = {
        "TOPONYM":     80.0,
        "CULT":        40.0,
        "THEONYM":     42.9,
        "COMMODITY":   33.3,
        "APPELLATIVE":  6.7,
        "ADMIN":        0.0,
    }
    P(f"  {'domain':<12}{'R178 (LA->LB)':>15}  {'R179 (LB->CL)':>15}  {'delta':>10}")
    P("  " + "-" * 56)
    for dom in predicted_order:
        r178 = r178_rates[dom]
        r179 = domain_rates.get(dom, {}).get("sem-len", 0.0) * 100
        delta = r179 - r178
        P(f"  {dom:<12}    {r178:6.1f}%        {r179:6.1f}%     {delta:+7.1f}pp")
    P("")
    r178_gap = r178_rates["TOPONYM"] - r178_rates["ADMIN"]
    P(f"  R178 Toponym - Admin gap: {r178_gap:+5.1f} pp  (sem-fair lenient)")
    P(f"  R179 Toponym - Admin gap: {sem_gap:+5.1f} pp  (sem-fair lenient)")
    delta_gap = sem_gap - r178_gap
    P(f"  Difference              : {delta_gap:+5.1f} pp")
    P("")

    # Verdict
    P("=" * 78)
    P("G. VERDICT")
    P("=" * 78)
    P("")
    GAP_STRONG = 60.0   # threshold from R178
    rho_sem_len = spearman_rho(predicted_order, observed_order("sem-len"))
    rho_any_len = spearman_rho(predicted_order, observed_order("any-len"))
    P(f"  R179 Spearman rho (any-match, lenient): {rho_any_len:+.3f}")
    P(f"  R179 Spearman rho (sem-fair, lenient): {rho_sem_len:+.3f}")
    P(f"  R178 Spearman rho (sem-fair, lenient): +0.943")
    P("")
    P(f"  R179 Toponym - Admin gap (sem-fair):   {sem_gap:+5.1f} pp")
    P(f"  R178 Toponym - Admin gap (sem-fair):   {r178_gap:+5.1f} pp")
    P(f"  Threshold for STRONG substratum-loss:  >= {GAP_STRONG:.0f} pp")
    P("")

    if sem_gap < GAP_STRONG / 2.0 and sem_adm > 0.30:
        verdict = "FALSIFIER PASSED"
        P("  >>> FALSIFIER PASSED <<<")
        P("  LB -> Classical Greek (a CONTINUOUS-language transition)")
        P("  does NOT show the R178 substratum-loss signature.")
        P("  - Toponym-Admin gap is much smaller than R178's 80 pp")
        P("  - Admin domain shows substantial continuity")
        P("    (Greek admin terms survive as archaisms, even though")
        P("     their political meaning shifted, e.g. wa-na-ka -> anax")
        P("     in Homer; basileus 'petty-chief' -> 'king')")
        P("  Conclusion: R178's profile is DIAGNOSTIC of language")
        P("  replacement.  The LA -> LB transition is NOT just a")
        P("  Greek-Greek register change.")
    elif sem_gap >= GAP_STRONG:
        verdict = "FALSIFIER FAILED"
        P("  >>> FALSIFIER FAILED <<<")
        P("  LB -> Classical Greek shows the SAME ~80 pp Toponym-Admin")
        P("  gap.  This means the gradient is UNIVERSAL across all")
        P("  language transitions (replacement or continuous).  R178's")
        P("  diagnosis is therefore weakened: the gradient cannot")
        P("  distinguish replacement from continuity.")
    else:
        verdict = "INTERMEDIATE"
        P("  >>> INTERMEDIATE / PARTIAL FALSIFIER <<<")
        P("  LB -> Classical Greek shows a moderate Toponym-Admin gap")
        P("  but smaller than R178's.  R178's signature is plausibly")
        P("  diagnostic but the gradient is not categorical.")
    P("")

    # Detailed substratum-loss differential
    P("=" * 78)
    P("H. DIFFERENTIAL PRESERVATION ANALYSIS")
    P("=" * 78)
    P("")
    P("Predicted (substratum-loss):  steep gradient TOPONYM >> ADMIN")
    P("Predicted (continuous-lang):  flat or mild gradient")
    P("")
    rates = [(d, domain_rates.get(d, {}).get("sem-len", 0.0)*100)
             for d in predicted_order]
    P("R179 observed rates (sem-fair, lenient):")
    for d, r in rates:
        bar = "#" * max(1, int(r / 4))
        P(f"  {d:<12} {r:5.1f}%  {bar}")
    P("")
    minr = min(r for _, r in rates if r > 0.0)
    maxr = max(r for _, r in rates)
    range_pp = maxr - minr
    P(f"  range (max - nonzero-min) : {range_pp:5.1f} pp")
    P(f"  R178 equivalent range     : 80.0 pp (Toponym 80% - Admin 0%)")
    P("")

    # Caveats
    P("=" * 78)
    P("I. HONEST CAVEATS")
    P("=" * 78)
    P("")
    P("  1. LB -> Classical Greek is technically a CONTINUOUS-language")
    P("     transition, but the Dark Age (~1100-800 BCE) introduces a")
    P("     ~300-year gap with no written records.  Some admin terms")
    P("     (wa-na-ka -> anax) survive as poetic archaisms in Homer")
    P("     rather than as living administrative vocabulary.  This is")
    P("     different from the LA -> LB ~50-year transition.")
    P("  2. The 'Mycenaean admin' system did NOT continue into the")
    P("     Classical polis.  The palatial bureaucracy collapsed at")
    P("     1200 BCE.  So admin VOCABULARY survives at the lexeme level")
    P("     but the INSTITUTIONAL referent is gone.  This is similar")
    P("     to (but milder than) LA -> LB admin replacement.")
    P("  3. CL theonyms and toponyms are over-represented in our DB")
    P("     because Homer/Strabo/Steph.Byz preserve them deliberately.")
    P("     CL admin and CL commodity vocabulary is less retrievable")
    P("     from poetic sources.")
    P("  4. Sound-changes between Mycenaean and Classical Greek (loss")
    P("     of *w-, *j-, contractions, vowel coloration) mean some LB")
    P("     skeletons differ from the CL ones (e.g. di-we vs zeus,")
    P("     a-to-ro-qo vs anthropos).  We use INFIX/SHARED-STEM to")
    P("     accommodate this.")
    P("  5. Skeleton matching does not distinguish 'continuation' from")
    P("     'parallel innovation'.  But for the well-known Mycenaean")
    P("     equations (potnia, hiereus, oinos, hippos) the continuation")
    P("     is established philologically (VC 1973; Bartonek 2003).")
    P("")
    P("=" * 78)
    P("END R179")
    P("=" * 78)

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
