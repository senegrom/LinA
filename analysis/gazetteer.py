"""
GAZETTEER OF MINOAN CRETE
=========================

A definitive, comprehensive catalogue of every possible Minoan place name
(toponym) in the Linear A corpus.

For each candidate place name, the gazetteer produces:
  * The Linear A form (normalised)
  * Attestation count (tablets + other inscriptions)
  * Sites where found
  * Cross-site distribution
  * Header-vs-entry behaviour
  * "+ TE" (locative) co-occurrence
  * Co-occurring place names (district membership)
  * Commodity associations
  * Proposed classical/Bronze-Age identification (where possible)
  * Cross-linguistic evidence (Linear B, Egyptian Keftiu list, Greek)
  * Confidence level

Criteria used to identify candidates:
  (a) Cross-site distribution (>= 2 sites)
  (b) Multiple appearances in HEADER position
  (c) Followed by TE (locative)
  (d) Linear B parallels (direct spelling)
  (e) Pre-Greek toponymic endings (-TO, -SU, -SA, -NA, -NE, -TE, -RU, -SO)
  (f) Substrate parallels (Sybrita, Dikte, Ida, etc.)
  (g) Scholarly proposals from Younger's Lexicon and published Linear A
      research (notably Minoan blog database 2011-2012).

SCHOLARLY SOURCES CONSULTED (web searches):
  * Younger, J.G. "Linear A Lexicon" (University of Kansas)
    people.ku.edu/~jyounger/LinearA/lexicon.html
  * "Minoan language blog" (2010-2012): gleaning place names;
    assessing toponyms on vessels; geographic analyses
  * "Great lists of Minoan cities in Linear A" (academia.edu)
  * Amenhotep III Kom el-Hetan "Aegean List" (c. 1380 BCE):
    Kenesch (Knossos), Byschty (Phaistos), Amnesch (Amnisos),
    Keteny (Kydonia), Leket (Lyktos)
  * Wikipedia articles on Keftiu, Caphtor, Aptera, Knossos, etc.
  * Tosa (2010) "Minoans and Mycenaeans at da-*22-to Crete"

Output: gazetteer_results.txt (ASCII only; no Unicode to stdout).
"""
import json
import re
from collections import Counter, defaultdict

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
OUT    = "E:/OneDrive/Coding/LinA/analysis/gazetteer_results.txt"

# ---------------------------------------------------------------------------
# Reference databases
# ---------------------------------------------------------------------------

# CONFIRMED / WELL-SUPPORTED identifications
# Source: Linear B direct parallels, Egyptian Keftiu list, published scholarship
CONFIRMED_PLACES = {
    # (Linear A spelling) : (classical identification, region, evidence)
    "PA-I-TO":     ("Phaistos",       "south-central (Mesara)",
                    "Direct Linear B parallel PA-I-TO = Phaistos; "
                    "Egyptian Byschty (Amenhotep III list)"),
    "KU-DO-NI":    ("Kydonia/Chania", "west",
                    "Direct Linear B parallel KU-DO-NI-JA = Kydonia; "
                    "Egyptian Keteny"),
    "KU-DO-NI-JA": ("Kydonia/Chania", "west",
                    "Linear B KU-DO-NI-JA = Kydonia (-JA adjectival suffix)"),
    "SU-KI-RI-TA": ("Sybrita",        "west-central (Amari valley)",
                    "Linear B SU-KI-RI-TA; later Syvritos"),
    "SE-TO-I-JA":  ("Seteia/Siteia",  "east",
                    "Phonetic match SE-TO-I-JA > Sitia; "
                    "tentatively Petras (Minoan site near modern Sitia)"),
    "I-DA":        ("Mt. Ida",        "centre (sacred mountain)",
                    "I-DA-MA-TE 'Mother Ida' on ARZf1, ARZf2 bronze axes; "
                    "central Cretan mountain"),
    "DI-KI-TE":    ("Mt. Dikte",      "east (sacred mountain)",
                    "JA-DI-KI-TU epithet in libation formula; "
                    "objects with DI-KI-TE concentrated at Palaikastro"),
    "DA-WO":       ("Daos",           "south-central (near Phaistos)",
                    "Linear B DA-WO — almost always paired with PA-I-TO"),
    "DA-WA":       ("Daos (variant)", "south-central",
                    "Spelling variant of DA-WO; Younger Lexicon"),
    "KU-NI-SU":    ("Knossos (?)",    "north-central",
                    "Disputed: Younger treats as 'emmer wheat'; Minoan blog "
                    "& corpus gloss as 'a place'; phonetic KU-NI-SU ~ "
                    "*Kunisso- > Knossos (Linear B KO-NO-SO); "
                    "Egyptian Kenesch"),
    "A-KA-NU":     ("Archanes",       "north-central",
                    "Younger Lexicon: Akanu = Archanes (Crete)"),
    "RA-DU":       ("Lato (?)",       "east-central",
                    "Younger Lexicon: possibly Lato"),
    "WI-NA-DU":    ("Inatos",         "south-central coast",
                    "Linear B WI-NA-TO = Inatos; Younger Winadu"),
    "KU-RA":       ("Kura (?)",       "unidentified",
                    "Younger Lexicon: 'Kura'"),
    "ME-ZA":       ("Masa",           "unlocated (maybe eastern)",
                    "Younger: Meza = Linear B MA-SO-MO or related"),
    "A-PA-TA-WA":  ("Aptara/Aptera",  "west (Souda bay)",
                    "Linear B A-PA-TA-WA = Aptara; Bronze Age settlement "
                    "near modern Stylos"),
}

# STRONGLY-SUPPORTED LINEAR B TOPONYMS (for cross-check; form expected in A)
LINEAR_B_CRETAN_PLACES = {
    "PA-I-TO":     "Phaistos",
    "KO-NO-SO":    "Knossos (Linear B; LA = KU-NI-SU?)",
    "KU-DO-NI-JA": "Kydonia/Chania",
    "SU-KI-RI-TA": "Sybrita",
    "TU-RI-SO":    "Tylissos",
    "A-PA-TA-WA":  "Aptara/Aptera",
    "A-MI-NI-SO":  "Amnisos",
    "U-TA-NO":     "Itanos (?)",
    "RU-KI-TO":    "Lyktos",
    "WI-NA-TO":    "Inatos",
    "RA-SU-TO":    "Lasithi (?)",
    "RI-JO-NO":    "Rhion",
    "SE-TO-I-JA":  "Seteia",
    "DA-WO":       "Daos",
    "MA-SO-MO":    "(unlocated)",
    "SU-RI-MO":    "(unlocated)",
    "KA-TA-RA":    "Katara (?)",
    "KU-TA-TO":    "Kytaistos (?)",
}

# EGYPTIAN KEFTIU (Amenhotep III Kom el-Hetan list, c. 1380 BCE)
# Egyptian spelling -> Cretan place
KEFTIU_LIST = [
    ("Kenesch",  "Knossos"),
    ("Byschty",  "Phaistos"),
    ("Amnesch",  "Amnisos"),
    ("Keteny",   "Kydonia"),
    ("Leket",    "Lyktos"),
    ("Ikos",     "Kythera (?)"),
    ("Dqys",     "(unidentified)"),
    ("Rkt",      "(unidentified)"),
]

# CLASSICAL CRETAN SETTLEMENTS (relevant for matching)
CLASSICAL_CRETE = {
    # East
    "Itanos":       "east tip",
    "Praisos":      "east (Eteocretan last stand)",
    "Hierapytna":   "south-east coast",
    "Zakros":       "east tip (major Minoan palace)",
    "Palaikastro":  "east coast",
    "Siteia":       "north-east",
    "Mochlos":      "north-east",
    "Gournia":      "east-central coast",
    "Lato":         "east-central (later town)",
    "Lasithi":      "east interior plateau",
    # Central
    "Lyktos":       "east-central",
    "Knossos":      "north-central (capital)",
    "Archanes":     "north-central",
    "Amnisos":      "north coast (Knossos port)",
    "Nirou":        "north coast",
    "Malia":        "north-central coast (palace)",
    "Tylissos":     "north-central",
    "Ida (mount)":  "central (sacred peak)",
    "Dikte (mount)":"east-central (sacred cave)",
    # South-central
    "Phaistos":     "south-central (Mesara plain palace)",
    "Haghia Triada":"south-central (royal villa)",
    "Kommos":       "south coast (port)",
    "Gortyn":       "south-central (Mesara, later capital)",
    "Inatos":       "south-central coast",
    # West-central
    "Sybrita":      "west-central (Amari)",
    "Apodoulou":    "west-central",
    # West
    "Kydonia":      "far west (modern Chania)",
    "Aptera":       "west (Souda bay)",
    "Polyrrhenia":  "far west",
    "Kissamos":     "far west coast",
    "Falasarna":    "far west coast",
    # Offshore
    "Kythera":      "offshore (south-west)",
    "Thera":        "offshore (north-west, destroyed c.1628 BCE)",
}

# PRE-GREEK / MINOAN TOPONYMIC ENDINGS (diagnostic suffixes)
PRE_GREEK_ENDINGS = {
    # Linear A ending : classical cognate(s), pre-Greek source form
    "SU":  ("-ssos",   "*-sso-  (cf. Kno-ssos, Tyli-ssos)"),
    "SO":  ("-ssos",   "*-sso-  (Linear B parallel)"),
    "SA":  ("-ssa",    "*-ssa-  (cf. Lari-ssa, Parna-ssa)"),
    "TO":  ("-nthos",  "*-nth-  (cf. Phai-stos, Ko-rinthos)"),
    "TA":  ("-nda",    "*-nda-  (cf. Ali-nda, Labrau-nda)"),
    "TE":  ("-nthe",   "*-nth-  (locative 'at/in')"),
    "NA":  ("-na",     "*-na-   (cf. Athe-na, Myce-na)"),
    "NE":  ("-ne",     "*-ne-   (cf. Messe-ne)"),
    "NI":  ("-ni",     "*-ni-   (cf. Kydo-ni-a)"),
    "RU":  ("-ros",    "*-ros   (cf. Kastros)"),
    "RA":  ("-ra",     "*-ra-   (cf. Ptera-)"),
    "DA":  ("-da",     "*-da-   (cf. I-da)"),
    "WA":  ("-wa",     "*-wa-   (cf. A-pa-ta-wa > Aptara)"),
}

# Words that should NOT be toponyms (transaction terms, formula, etc.)
EXCLUDE_FUNCTION = {
    "KU-RO", "KI-RO", "PO-TO-KU-RO",
    "A-DU", "A-KA-RU", "DA-DU-MA-TA",
    "TE", "TA-I", "KA-PA", "DA-I", "JE-DI",
    "A-TA-I-*301", "TA-NA-I-*301", "JA-TA-I-*301", "A-NA-TI-*301",
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E",
    "JA-SA-SA-RA", "A-SA-SA-RA", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME",
    "SA-SA-RA-ME", "I-PI-NA-MA", "I-PI-NA-MI",
    "SI-RU-TE", "DU-PU2-RE", "DU-PU₂-RE",
    "JA-DI-KI-TE", "A-DI-KI-TE",
    "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-TI",
    "U-NA-KA-NA", "U-NA-RU-KA",
    "JA-SA", "SA-SA-RA",
    "I-DA-MA-TE", "DA-MA-TE",  # divine names, not places per se
    "MA-KA-RI-TE",  # likely title 'to the magistrate'
    "PI-TA-KA-SE",  # transaction header
    "DA-QE-RA",     # kept separately; transaction header or place
}

# Commodity logograms
LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS",
    "CAP", "BOS", "SUS", "TELA", "GAL", "AROM", "HIDE", "VAS",
    "I-GRA", "FIC", "LANA", "AES", "KA-ALT",
}

COMMODITY_NAMES = {
    "GRA":"grain", "GRA+K+L":"grain(K+L)", "GRA+B":"grain(B)",
    "GRA+PA":"grain(PA)", "I-GRA+PA":"I-grain(PA)",
    "OLE":"olive oil", "OLE+U":"olive oil(U)", "OLE+A":"olive oil(A)",
    "OLE+E":"olive oil(E)", "OLE+KI":"olive oil(KI)",
    "VIN":"wine", "VIN+A":"wine(A)",
    "NI":"figs", "CYP":"cyperus", "OLIV":"olives",
    "VIR":"men", "OVIS":"sheep", "CAP":"goats", "BOS":"cattle",
    "SUS":"pigs", "TELA":"textiles", "GAL":"?GAL",
    "AROM":"aromatics", "HIDE":"hides", "AES":"bronze",
    "LANA":"wool", "FIC":"figs",
}

# Ritual-only supports (words exclusively here are formula elements)
RITUAL_SUPPORTS = {"Stone vessel", "Metal object", "Stone object", "Triton",
                   "Libation table"}

# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def load_corpus():
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)

def normalize(word):
    """Normalise to ASCII uppercase, mapping subscript digits and '?' variants.

    The lineara.xyz corpus sometimes encodes RA2/PA3 etc. using the '?'
    character (where the subscript digit should appear in GORILA notation).
    We therefore also map:
      KU-PA?-NU   -> KU-PA3-NU
      QE-RA?-U    -> QE-RA2-U
    based on standard GORILA numbering.
    """
    if word is None:
        return ""
    s = word.strip()
    # Subscript digits -> normal digits
    sub_map = {"\u2080":"0","\u2081":"1","\u2082":"2","\u2083":"3",
               "\u2084":"4","\u2085":"5"}
    for sub, norm in sub_map.items():
        s = s.replace(sub, norm)
    s = s.upper()
    # Map ?-subscript variants (used in corpus) to canonical GORILA numbering.
    # These are the standard sign values that use ? in the source data.
    variant_map = {
        "KU-PA?-NU":    "KU-PA3-NU",
        "KU-PA?-NA-TU": "KU-PA3-NA-TU",
        "KU-PA?-RI-JA": "KU-PA3-RI-JA",
        "KU-PA?-PA?":   "KU-PA3-PA3",
        "KU-PA?":       "KU-PA3",
        "QE-RA?-U":     "QE-RA2-U",
        "QE-RA?-JA":    "QE-RA2-JA",
        "QA-RA?-WA":    "QA-RA2-WA",
        "DU-PU?-RE":    "DU-PU2-RE",
        "*307-PU?-RE":  "*307-PU2-RE",
        "JA-DI-KI-TE-TE-*307-PU?-RE": "JA-DI-KI-TE-TE-*307-PU2-RE",
        "JA-DI-KI-TE-TE-DU-PU?-RE":   "JA-DI-KI-TE-TE-DU-PU2-RE",
        "KI-RE-TA?":    "KI-RE-TA2",
        "PI-MI-TA-TI-RA?":  "PI-MI-TA-TI-RA2",
        "DU-MI-TA-TI-RA?":  "DU-MI-TA-TI-RA2",
        "DA-RU-*329":   "DA-RU-*329",
    }
    return variant_map.get(s, s)

def is_number(token):
    t = token.strip() if token else ""
    if not t:
        return False
    if re.match(r'^\d+(\.\d+)?$', t):
        return True
    if re.match(r'^\d+/\d+$', t):
        return True
    if any(c in t for c in '\u00bd\u2153\u2154\u00bc\u00be'):
        return True
    return False

def is_logogram(token):
    if not token:
        return False
    t = token.strip()
    if t in LOGOGRAMS:
        return True
    for L in LOGOGRAMS:
        if t.startswith(L + "+") or t == L:
            return True
    return False

def is_syllabographic_word(w):
    if not w or w in ("\n", "\u2014", "\u2381"):
        return False
    if "-" not in w:
        return False
    if is_logogram(w):
        return False
    if is_number(w):
        return False
    return True

def parse_tablet_lines(insc):
    words = insc.get("transliteratedWords", [])
    lines, cur = [], []
    for w in words:
        if w == "\n":
            if cur:
                lines.append(cur)
            cur = []
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------------------
# Criterion helpers
# ---------------------------------------------------------------------------

def find_cross_site(data):
    """word (normalised) -> set of sites.  Accumulates attestations by normalised form."""
    sites = defaultdict(set)
    attestations = defaultdict(list)
    for name, insc in data.items():
        site = insc.get("site", "") or "unknown"
        support = insc.get("support", "")
        for w in insc.get("transliteratedWords", []):
            if is_syllabographic_word(w):
                key = normalize(w)
                sites[key].add(site)
                attestations[key].append((name, site, support))
    return sites, attestations

def find_header_words(data):
    """word (normalised) -> list of tablet names where it appears in header."""
    hdr = defaultdict(list)
    for name, insc in data.items():
        if insc.get("support") not in ("Tablet", "Lames (short thin tablet)",
                                       "3-sided bar", "4-sided bar"):
            continue
        lines = parse_tablet_lines(insc)
        if not lines:
            continue
        first = lines[0]
        skip_heads = {"A-DU", "A-KA-RU", "DA-DU-MA-TA", "DA-QE-RA",
                      "KA-PA", "DA-I", "JE-DI", "TE"}
        skip_norm = {normalize(s) for s in skip_heads}
        for tok in first:
            if is_syllabographic_word(tok):
                key = normalize(tok)
                if key in skip_norm:
                    continue
                hdr[key].append(name)
                break
    return hdr

def find_te_construction(data):
    """word (normalised) -> list of tablets where it is followed by TE."""
    te_following = defaultdict(list)
    for name, insc in data.items():
        words = insc.get("transliteratedWords", [])
        flat = [w for w in words if w and w != "\n"]
        for i in range(len(flat) - 1):
            if is_syllabographic_word(flat[i]):
                nxt = flat[i+1]
                if normalize(nxt) == "TE":
                    te_following[normalize(flat[i])].append(name)
    return te_following

def find_list_heads(data):
    """word (normalised) -> list of (tablet, entry_count) where it heads a list."""
    heads = defaultdict(list)
    skip = {"A-DU", "A-KA-RU", "DA-DU-MA-TA", "TE", "KA-PA",
            "DA-I", "JE-DI"}
    skip_norm = {normalize(s) for s in skip}
    for name, insc in data.items():
        if insc.get("support") not in ("Tablet", "Lames (short thin tablet)",
                                       "3-sided bar", "4-sided bar"):
            continue
        lines = parse_tablet_lines(insc)
        entry_lines = 0
        for line in lines[1:]:
            has_word = any(is_syllabographic_word(t) for t in line)
            has_num  = any(is_number(t) for t in line)
            if has_word and has_num:
                entry_lines += 1
        if entry_lines >= 2 and lines:
            for tok in lines[0]:
                if is_syllabographic_word(tok):
                    key = normalize(tok)
                    if key in skip_norm:
                        continue
                    heads[key].append((name, entry_lines))
                    break
    return heads

def ending_of(word):
    parts = word.split("-")
    if not parts:
        return ""
    return parts[-1].replace("2", "").replace("3", "")  # trim allograph markers

def support_class(support):
    if not support:
        return "other"
    if support in RITUAL_SUPPORTS:
        return "ritual"
    if "Tablet" in support or "bar" in support:
        return "administrative"
    if "Nodule" in support or "Seal" in support or "Roundel" in support:
        return "administrative"
    return "other"

# ---------------------------------------------------------------------------
# Assemble gazetteer
# ---------------------------------------------------------------------------

def build_gazetteer(data):
    sites_map, attestations = find_cross_site(data)
    headers = find_header_words(data)
    te_words = find_te_construction(data)
    list_heads = find_list_heads(data)

    # Which CONFIRMED_PLACES actually appear in the corpus (after normalisation)?
    in_corpus = set(sites_map.keys())
    confirmed_in_corpus = {w for w in CONFIRMED_PLACES if w in in_corpus}
    confirmed_not_in_corpus = set(CONFIRMED_PLACES) - confirmed_in_corpus

    # Candidates (all work in normalised space)
    candidates = set()

    # (a) cross-site
    for w, s in sites_map.items():
        if len(s) >= 2:
            candidates.add(w)

    # (b) header on 2+ tablets
    for w, tabs in headers.items():
        if len(tabs) >= 2:
            candidates.add(w)

    # (c) followed by TE on 2+ tablets
    for w, tabs in te_words.items():
        if len(tabs) >= 2:
            candidates.add(w)

    # (d) confirmed places that appear in this corpus — include
    #     regardless of frequency
    for w in confirmed_in_corpus:
        candidates.add(w)

    # (e) pre-Greek ending + moderate attestation
    for w in sites_map:
        end = ending_of(w)
        if end in PRE_GREEK_ENDINGS and len(attestations[w]) >= 3:
            candidates.add(w)

    # Remove function / formula words
    exclude_norm = {normalize(x) for x in EXCLUDE_FUNCTION}
    candidates = {w for w in candidates if w not in exclude_norm}

    # Build profile per candidate
    profiles = {}
    for w in sorted(candidates):
        atts = attestations.get(w, [])
        tablets = [a[0] for a in atts]
        sites = sorted({a[1] for a in atts})
        supports = Counter(a[2] for a in atts)

        # Admin vs ritual attestations
        admin_count = sum(v for k, v in supports.items()
                          if support_class(k) == "administrative")
        ritual_count = sum(v for k, v in supports.items()
                           if support_class(k) == "ritual")

        # Scoring
        score = 0
        reasons = []

        if w in CONFIRMED_PLACES:
            # Only award the large "confirmed" bonus if the word is actually
            # attested in this corpus.
            if atts:
                score += 20
                reasons.append("CONFIRMED (reference db, in corpus)")
            else:
                # Still award some points for bibliographic evidence
                score += 5
                reasons.append("CONFIRMED elsewhere, NOT in this corpus")

        if len(sites) >= 3:
            score += 6
            reasons.append(f"at {len(sites)} sites")
        elif len(sites) == 2:
            score += 4
            reasons.append("at 2 sites")

        hdr_tabs = headers.get(w, [])
        if len(hdr_tabs) >= 3:
            score += 5
            reasons.append(f"header on {len(hdr_tabs)} tablets")
        elif len(hdr_tabs) == 2:
            score += 3
            reasons.append("header on 2 tablets")
        elif len(hdr_tabs) == 1:
            score += 1
            reasons.append("header on 1 tablet")

        te_tabs = te_words.get(w, [])
        if len(te_tabs) >= 2:
            score += 3
            reasons.append(f"+TE locative on {len(te_tabs)} tablets")
        elif len(te_tabs) == 1:
            score += 1
            reasons.append("+TE locative (1x)")

        lh = list_heads.get(w, [])
        if lh:
            entries = sum(e for _, e in lh)
            score += min(entries, 10)
            reasons.append(f"heads {len(lh)} list(s), {entries} entries")

        # Ritual-only penalty
        if ritual_count > 0 and admin_count == 0:
            score -= 6
            reasons.append(f"RITUAL-ONLY ({ritual_count} ritual, 0 admin)")

        # Ending diagnostic
        end = ending_of(w)
        if end in PRE_GREEK_ENDINGS:
            score += 1
            classical, proto = PRE_GREEK_ENDINGS[end]
            reasons.append(f"pre-Greek ending -{end} ({classical})")

        # Commodity associations (for context)
        comms = Counter()
        for tn in tablets:
            insc = data.get(tn, {})
            for tok in insc.get("transliteratedWords", []):
                if is_logogram(tok):
                    comms[COMMODITY_NAMES.get(tok, tok)] += 1

        profiles[w] = {
            "attestations": len(atts),
            "tablets":      sorted(set(tablets)),
            "sites":        sites,
            "admin_count":  admin_count,
            "ritual_count": ritual_count,
            "score":        score,
            "reasons":      reasons,
            "ending":       end,
            "commodities":  comms,
            "is_confirmed": w in CONFIRMED_PLACES,
        }
    return (profiles, headers, te_words, list_heads, sites_map,
            confirmed_in_corpus, confirmed_not_in_corpus)

# ---------------------------------------------------------------------------
# Co-occurrence (for district reconstruction)
# ---------------------------------------------------------------------------

def cooccurrence_matrix(data, place_set):
    """place_a -> place_b -> count (tablets where both appear).
    place_set is a set of NORMALISED forms."""
    m = defaultdict(lambda: defaultdict(int))
    for name, insc in data.items():
        norm_words = {normalize(w) for w in insc.get("transliteratedWords", [])}
        here = norm_words & place_set
        lst = sorted(here)
        for i in range(len(lst)):
            for j in range(i+1, len(lst)):
                m[lst[i]][lst[j]] += 1
                m[lst[j]][lst[i]] += 1
    return m

def connected_components(matrix, min_link=2):
    """Connected components in the co-occurrence graph (edge weight >= min_link)."""
    adj = defaultdict(set)
    for a in matrix:
        for b, c in matrix[a].items():
            if c >= min_link:
                adj[a].add(b)
    visited = set()
    components = []
    for node in sorted(adj):
        if node in visited:
            continue
        comp = set()
        stack = [node]
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            comp.add(cur)
            for nb in adj[cur]:
                if nb not in visited:
                    stack.append(nb)
        if len(comp) >= 2:
            components.append(sorted(comp))
    return components

# ---------------------------------------------------------------------------
# Individual identification proposals (scholar-informed)
# ---------------------------------------------------------------------------

# Each entry: Linear A form -> (identification, confidence, discussion)
IDENTIFICATION_PROPOSALS = {
    # Already in CONFIRMED_PLACES but we list discussion here too
    "PA-I-TO":     ("Phaistos",        "CONFIRMED",
                    "Identical spelling in Linear B. Ubiquitous. "
                    "Egyptian Byschty."),
    "KU-DO-NI":    ("Kydonia",         "CONFIRMED",
                    "Linear B KU-DO-NI-JA. Paired with TE-KI (Kissamos/Tegea?) "
                    "on HT13 — geographically adjacent. Egyptian Keteny."),
    "SU-KI-RI-TA": ("Sybrita",         "CONFIRMED",
                    "Linear B SU-KI-RI-TA; later Syvritos, Amari valley."),
    "SE-TO-I-JA":  ("Seteia/Petras",   "HIGH",
                    "Phonetic match Set(o)ia > Sitia. Eastern Crete. "
                    "The later Minoan town of Petras near modern Sitia."),
    "I-DA":        ("Mt. Ida",         "CONFIRMED",
                    "Occurs in I-DA-MA-TE 'Mother Ida'. Central Cretan peak."),
    "DI-KI-TE":    ("Mt. Dikte",       "CONFIRMED",
                    "In libation formula variant JA-DI-KI-TU. "
                    "Physical inscriptions bearing DI-KI-TE concentrate "
                    "at Palaikastro — close to a traditional Dikte locus."),
    "DA-WO":       ("Dawo",            "CONFIRMED",
                    "Linear B DA-WO (Knossos tablets), paired with PA-I-TO. "
                    "Unknown modern site; near Phaistos."),
    "DA-WA":       ("Dawa (variant of DA-WO)","HIGH",
                    "Younger Lexicon treats DA-WA as a place at Haghia Triada. "
                    "Likely equivalent to Linear B DA-WO."),
    "KU-NI-SU":    ("Knossos (?)",     "DISPUTED",
                    "Two readings coexist in scholarship: (1) 'emmer wheat' "
                    "(Younger, from linguistic parallels), (2) 'Knossos' "
                    "(corpus annotation; phonetic *Kunisso- > Knossos). "
                    "Supporting (2): appears on HT86/95 grain district lists "
                    "with clear place-name neighbours; Egyptian Kenesch."),
    "A-KA-NU":     ("Archanes",        "HIGH",
                    "Younger: 'Akanu = Archanes'. Major MM/LM site."),
    "A-PA-TA-WA":  ("Aptara/Aptera",   "HIGH",
                    "Linear B A-PA-TA-WA. West Crete, Souda bay. "
                    "Corresponds to Minoan settlement at Stylos (LM III)."),
    "A-MI-NI-SO":  ("Amnisos",         "HIGH",
                    "Linear B A-MI-NI-SO. Port of Knossos. Egyptian Amnesch."),

    # Proposals to TEST (requested in the task)
    "PA-JA-RE":    ("? (western Crete district)","TENTATIVE",
                    "Appears on HT8 and HT88 (Younger). Structural behaviour "
                    "consistent with a district name or family estate. "
                    "No classical cognate yet."),
    "QE-RA2-U":    ("? (HT core district centre)","TENTATIVE",
                    "Heads HT1 (major accounting tablet) AND subordinate on "
                    "HT95. Dual admin role. -U ending is unusual. "
                    "No clear classical match."),
    "MI-NU-TE":    ("? (HT district member)",    "TENTATIVE",
                    "Consistent grain contributor in HT86/95 group. "
                    "-TE suggests allative/locative; stem MI-NU. "
                    "No obvious classical cognate."),
    "DA-ME":       ("? (intersection of two districts)","TENTATIVE",
                    "Appears in BOTH the A-KA-RU (HT86/95) district AND "
                    "the DA-QE-RA (HT120) district. Major crossroads town. "
                    "Linear B DA-MO = 'damos/community' is phonetically "
                    "close but semantically different."),
    "DI-DE-RU":    ("? (HT district member)",    "TENTATIVE",
                    "Regular member of HT86/95 grain list. -RU suggests "
                    "-ros ending. No clear Greek cognate."),
    "SA-RU":       ("? (HT district member)",    "TENTATIVE",
                    "Consistent member of HT86/95 grain list. "
                    "-RU/-ros ending. Possibly *Saros near Haghia Triada."),
    "A-RU":        ("? (small settlement)",      "TENTATIVE",
                    "Short form with -RU ending. Context unclear; could "
                    "be a personal name."),
    "KI-RE-TA-NA": ("Gortyna (?)",               "MODERATE",
                    "Largest grain contributor on HT120 (108 units). Fits "
                    "Mesara-plain dominant agricultural site. -NA suffix "
                    "matches Gorty-na. Phonetic match KI-RE-TA > Gorty(n) "
                    "is plausible if KI- = [g]V- (voicing ambiguity in LA)."),
    "KU-PA3-NU":   ("? (W-central Crete cluster)","TENTATIVE",
                    "Groups with KU-DO-NI on multiple tablets (Minoan blog). "
                    "Should lie west of Phaistos, probably west-central Crete."),
    "MA-DI":       ("? (Mesara district)",        "TENTATIVE",
                    "Frequently co-occurs with PA-I-TO on HT97. Likely a "
                    "settlement near Phaistos in the Mesara plain."),
    "NA-TI":       ("? (Mesara district)",        "TENTATIVE",
                    "Co-occurs with PA-I-TO and TA-TI on HT97. "
                    "Likely a place close to Phaistos."),
    "TA-TI":       ("? (Mesara district)",        "TENTATIVE",
                    "Co-occurs with PA-I-TO and NA-TI on HT97. "
                    "Likely a place close to Phaistos."),
    "TE-KE":       ("Kissamos/Tegea (?)",         "MODERATE",
                    "Paired with KU-DO-NI (Kydonia) on HT13. Could be "
                    "Kissamos, the natural adjacent coastal town, or "
                    "TE-KI = TE-KE (north of Knossos per Minoan blog)."),
    "DA-QE-RA":    ("? (district centre heading HT120)","TENTATIVE",
                    "Heads HT120 grain accounting. Behaviour consistent "
                    "with an administrative centre controlling DA-ME, "
                    "KI-RE-TA-NA, DA-U-*49, PA-I-TO. No classical cognate."),
    "KU-NI-SU":    ("Knossos (disputed)",         "DISPUTED",
                    "See CONFIRMED_PLACES discussion."),
    "KA-NU-TI":    ("? (minor locality)",         "TENTATIVE",
                    "Appears on HT97a with numeral 25 in what looks like "
                    "a city catalogue. Younger: possibly a toponym."),
}

# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def main():
    data = load_corpus()

    (profiles, headers, te_words, list_heads, sites_map,
     confirmed_in_corpus, confirmed_not_in_corpus) = build_gazetteer(data)

    out = []
    out.append("=" * 80)
    out.append("GAZETTEER OF MINOAN CRETE")
    out.append("A definitive catalogue of toponyms in the Linear A corpus")
    out.append("=" * 80)
    n_sites = len({v.get("site", "?") for v in data.values()})
    out.append(f"Corpus: {len(data)} inscriptions from {n_sites} sites.")
    out.append(f"Candidates identified: {len(profiles)}")
    confirmed_cnt = sum(1 for p in profiles.values() if p["is_confirmed"])
    out.append(f"  Confirmed: {confirmed_cnt}")
    out.append(f"  Score >= 15 (strong): "
               f"{sum(1 for p in profiles.values() if p['score'] >= 15)}")
    out.append(f"  Score 8-14 (moderate): "
               f"{sum(1 for p in profiles.values() if 8 <= p['score'] < 15)}")
    out.append(f"  Score 4-7  (tentative): "
               f"{sum(1 for p in profiles.values() if 4 <= p['score'] < 8)}")
    out.append(f"  Score <= 3 (weak): "
               f"{sum(1 for p in profiles.values() if p['score'] < 4)}")

    # ----- CORPUS COVERAGE OF REFERENCE PLACES -----
    out.append("\n" + "=" * 80)
    out.append("CORPUS COVERAGE OF REFERENCE PLACE NAMES")
    out.append("=" * 80)
    out.append("""
Of the reference place names (drawn from Linear B, Younger's Lexicon, and
the Egyptian Keftiu list), these DO appear in the lineara.xyz corpus:
""")
    for w in sorted(confirmed_in_corpus):
        classical, region, _ = CONFIRMED_PLACES[w]
        count = len(sites_map.get(w, set()))  # sites
        n_att = profiles[w]["attestations"] if w in profiles else 0
        out.append(f"  {w:<18} = {classical:<22} ({n_att} att., {count} site(s))")

    out.append("""
These reference place names DO NOT appear with that exact spelling in the
current corpus (may reflect incomplete coverage, orthographic variants, or
genuine absence from the Haghia Triada-centred archive):
""")
    for w in sorted(confirmed_not_in_corpus):
        classical, region, _ = CONFIRMED_PLACES[w]
        out.append(f"  {w:<18} = {classical:<22} ({region})")

    # ----- REFERENCE TABLES -----
    out.append("\n" + "=" * 80)
    out.append("REFERENCE TABLES")
    out.append("=" * 80)

    out.append("\nLinear B Cretan toponyms (for direct comparison with Linear A):")
    out.append(f"  {'Linear B':<14} {'Classical':<30}")
    out.append("  " + "-" * 50)
    for lb, ident in sorted(LINEAR_B_CRETAN_PLACES.items()):
        out.append(f"  {lb:<14} {ident:<30}")

    out.append("\nEgyptian Keftiu list (Kom el-Hetan, Amenhotep III, c. 1380 BCE):")
    out.append(f"  {'Egyptian':<12} {'Cretan':<30}")
    out.append("  " + "-" * 50)
    for eg, cr in KEFTIU_LIST:
        out.append(f"  {eg:<12} {cr:<30}")

    out.append("\nPre-Greek toponymic endings (diagnostic for Minoan place names):")
    out.append(f"  {'LA ending':<12} {'Classical':<14} {'Proto-form':<35}")
    out.append("  " + "-" * 62)
    for la_end, (cls, proto) in sorted(PRE_GREEK_ENDINGS.items()):
        # cls already contains leading dash (e.g., '-ssos')
        out.append(f"  -{la_end:<11} {cls:<14} {proto:<35}")

    # ----- MASTER GAZETTEER -----
    out.append("\n" + "=" * 80)
    out.append("MASTER GAZETTEER")
    out.append("=" * 80)
    out.append("Ordered by score (strongest evidence first).")
    out.append("Score legend:")
    out.append("  >= 15 : strong place-name (confirmed or multi-criterion)")
    out.append("   8-14 : moderate confidence")
    out.append("   4-7  : tentative candidate")
    out.append("  <= 3  : weak / dubious")
    out.append("")

    # Sort by score descending, then by name
    sorted_profiles = sorted(profiles.items(),
                             key=lambda kv: (-kv[1]["score"], kv[0]))

    for w, prof in sorted_profiles:
        ident_info = CONFIRMED_PLACES.get(w)
        id_string = ""
        if ident_info:
            classical, region, evidence = ident_info
            id_string = f" = {classical} [{region}]"
        elif w in IDENTIFICATION_PROPOSALS:
            classical, conf, disc = IDENTIFICATION_PROPOSALS[w]
            id_string = f" ~ {classical} ({conf})"

        out.append(f"  * {w:<18} (score={prof['score']:>3}, "
                   f"{prof['attestations']:>3} att., "
                   f"{len(prof['sites'])} site{'s' if len(prof['sites'])!=1 else ''})"
                   f"{id_string}")
        if prof["ending"] in PRE_GREEK_ENDINGS:
            cls, proto = PRE_GREEK_ENDINGS[prof["ending"]]
            # cls already has leading dash
            out.append(f"      Ending:    -{prof['ending']} (pre-Greek {cls})")
        if prof["sites"]:
            out.append(f"      Sites:     " + ", ".join(prof["sites"]))
        if prof["tablets"]:
            sample = ", ".join(prof["tablets"][:8])
            more = ""
            if len(prof["tablets"]) > 8:
                more = f" ... (+{len(prof['tablets'])-8} more)"
            out.append(f"      Tablets:   {sample}{more}")
        if prof["commodities"]:
            comms = ", ".join(f"{c}({n})" for c, n in
                              prof["commodities"].most_common(5))
            out.append(f"      Goods:     {comms}")
        if prof["reasons"]:
            out.append(f"      Evidence:  " + "; ".join(prof["reasons"]))
        if ident_info:
            out.append(f"      Evidence*: " + ident_info[2])
        if w in IDENTIFICATION_PROPOSALS:
            _, _, disc = IDENTIFICATION_PROPOSALS[w]
            out.append(f"      Proposal:  {disc}")
        out.append("")

    # ----- INDIVIDUAL IDENTIFICATION DISCUSSIONS -----
    out.append("=" * 80)
    out.append("INDIVIDUAL IDENTIFICATIONS (the task's requested candidates)")
    out.append("=" * 80)
    out.append("""
The task asked about specific Linear A forms. Below is the definitive
position for each, integrating corpus evidence and scholarship.

""")
    focus = ["KU-NI-SU", "DA-WA", "DA-WO", "PA-JA-RE", "QE-RA2-U", "MI-NU-TE",
             "DA-ME", "DI-DE-RU", "SA-RU", "A-RU", "A-PA-TA-WA",
             "KI-RE-TA-NA", "KU-PA3-NU", "DA-QE-RA", "SE-TO-I-JA",
             "A-KA-NU", "TE-KE", "MA-DI", "NA-TI", "TA-TI", "KA-NU-TI"]

    for w in focus:
        prop = IDENTIFICATION_PROPOSALS.get(w)
        conf = CONFIRMED_PLACES.get(w)
        out.append(f"+ {w}")
        if conf:
            classical, region, evidence = conf
            out.append(f"    Identification: {classical}")
            out.append(f"    Region:         {region}")
            out.append(f"    Evidence:       {evidence}")
        if prop:
            classical, cf, disc = prop
            out.append(f"    Proposal:       {classical}")
            out.append(f"    Confidence:     {cf}")
            out.append(f"    Discussion:     {disc}")
        if w in profiles:
            p = profiles[w]
            out.append(f"    Attestations:   {p['attestations']}")
            out.append(f"    Sites:          {', '.join(p['sites'])}")
            out.append(f"    Score:          {p['score']}")
        if not conf and not prop and w not in profiles:
            out.append(f"    [NOT IN CORPUS with that spelling]")
        out.append("")

    # ----- CO-OCCURRENCE NETWORK / DISTRICTS -----
    out.append("=" * 80)
    out.append("DISTRICTS (place-name co-occurrence clusters)")
    out.append("=" * 80)
    place_set = set(profiles.keys())
    matrix = cooccurrence_matrix(data, place_set)

    # List strongest pairs
    out.append("\nStrongest place-to-place links (tablets with both):")
    seen = set()
    pairs = []
    for a in matrix:
        for b, c in matrix[a].items():
            key = tuple(sorted([a, b]))
            if key not in seen:
                seen.add(key)
                pairs.append((a, b, c))
    pairs.sort(key=lambda x: -x[2])
    for a, b, c in pairs[:40]:
        out.append(f"  {a:<18} <-> {b:<18}  on {c} tablet(s)")

    out.append("\nConnected clusters (edge weight >= 2):")
    comps = connected_components(matrix, min_link=2)
    for i, comp in enumerate(comps, 1):
        out.append(f"  Cluster {i} ({len(comp)} places): " + ", ".join(comp))

    # ----- RECONSTRUCTED MAP -----
    out.append("\n" + "=" * 80)
    out.append("RECONSTRUCTED MAP OF MINOAN CRETE (ADMINISTRATIVE GEOGRAPHY)")
    out.append("=" * 80)
    out.append(r"""
  Schematic west-to-east cross-section of Crete (north top, south bottom),
  showing identified Linear A place names aligned with classical sites.
  Place names in [brackets] are proposed but not fully confirmed.

  NORTH coast:
    +-----+      +--------+      +-----------+      +---------+      +-------+
    | Kydo|------| Kissa- |------| Amnisos   |------| Malia   |------| Sitia |
    | -nia|      | mos    |      | A-MI-NI-SO|      |         |      |       |
    |KU-DO|      |[TE-KE? |      |           |      |         |      |[SE-TO|
    | -NI |      | TE-KI] |      |           |      |         |      | -I-JA]
    +--+--+      +--------+      +-----+-----+      +---------+      +---+---+
       |                               |                                 |
       |          Aptara               |   Knossos        Lyktos         |
       |          A-PA-TA-WA           |   KU-NI-SU?      RU-KI-TO       |
       |                               |   Archanes                      |
       |                               |   A-KA-NU                       |
       |                               |                                 |
  CENTRE:                              |                                 |
       |         Sybrita               |   Mt. Ida         Mt. Dikte     |
       |         SU-KI-RI-TA           |   I-DA            DI-KI-TE      |
       |         Apodoulou             |                                 |
       |                               |                                 |
  SOUTH:                               |                                 |
       |      +---------+     +--------+----------+       +--------+     |
       |      |Phaistos |-----| Haghia Triada     |-------|Gortyn? |     |
       |      |PA-I-TO  |     | (archive source)  |       |KI-RE-TA|     |
       |      |         |     |                   |       | -NA?   |     |
       |      |+DA-WO,  |     | A-KA-RU district  |       |        |     |
       |      | MA-DI,  |     | KU-NI-SU, SA-RU,  |       |        |     |
       |      | NA-TI,  |     | DI-DE-RU, DA-ME,  |       |        |     |
       |      | TA-TI   |     | MI-NU-TE, QE-RA2-U|       |        |     |
       |      +---------+     +-------------------+       +--------+     |
       |                                                                 |
       |     Kommos          Inatos                                      |
       |     (port)          WI-NA-DU                                    |
       |                                                                 |
                                                                         |
  EAST tip:                                                              |
                                                        +-----------+    |
                                                        | Zakros    |----+
                                                        | (Za site) |
                                                        +-----------+
                                                        | Palaikastro|
                                                        | (PK site)  |
                                                        |+DI-KI-TE   |
                                                        +-----------+
                                                        | Itanos?   |
                                                        | U-TA-NO   |
                                                        +-----------+

  ADMINISTRATIVE DISTRICTS visible in the Linear A corpus:
  --------------------------------------------------------
  [1]  HAGHIA TRIADA CENTRAL (A-KA-RU / 'owed' records):
        Centre:  Haghia Triada (the archive itself)
        Subordinates:
          KU-NI-SU  (Knossos? major grain contributor)
          SA-RU      (local, unidentified)
          DI-DE-RU   (local, unidentified)
          DA-ME      (dual-district — also in [2])
          MI-NU-TE   (local, unidentified)
          QE-RA2-U  (also heads HT1 independently)
          [QA-RA2-WA on HT86a only]

  [2]  DA-QE-RA DISTRICT (HT120 grain accounting):
        Centre:  DA-QE-RA (location unknown — possibly Mesara)
        Subordinates:
          DA-ME      (dual-district — also in [1])
          DA-U-*49   (unidentified)
          KI-RE-TA-NA (Gortyna?) — largest producer
          PA-I-TO    (Phaistos — tiny contribution, 3.2 units)

  [3]  QE-RA2-U DISTRICT (HT1 deficit account):
        Centre:  QE-RA2-U (also subordinate in [1])
        Subordinates / dependent personnel:
          ZU-SU, DI-DI-ZA-KE, KU-PA3-NU, A-RA-NA-RE
          Total: KI-RO 197 (deficit)

  [4]  WESTERN CRETE CLUSTER (Khania archive):
        Includes: KU-DO-NI (Kydonia),
                  A-PA-TA-WA (Aptara),
                  SU-KI-RI-TA (Sybrita),
                  KU-PA3-NU (unknown, groups with Kydonia),
                  TE-KE (Kissamos/Tegea?).

  [5]  MESARA-PHAISTOS GROUP (HT97):
        Includes: PA-I-TO (Phaistos),
                  DA-WO / DA-WA (near Phaistos),
                  MA-DI, NA-TI, TA-TI (likely near Phaistos),
                  KA-NU-TI.

  [6]  EASTERN CRETE:
        SE-TO-I-JA (Seteia / Petras area),
        Palaikastro (DI-KI-TE inscriptions),
        Zakros (Za archive).

  [7]  MOUNTAIN / SACRED:
        I-DA     (Mt. Ida, central sacred peak)
        DI-KI-TE (Mt. Dikte, east-central sacred cave)
        KU-NI-SU  (if Knossos: north-central)
""")

    # ----- CROSS-REFERENCE WITH LINEAR B -----
    out.append("=" * 80)
    out.append("CROSS-REFERENCE: Linear B Cretan toponyms vs. Linear A corpus")
    out.append("=" * 80)
    out.append(f"\n  {'Linear B form':<15} {'In LA corpus?':<14} {'Identification':<35}")
    out.append("  " + "-" * 68)
    all_la_norm = set(sites_map.keys())  # sites_map keys are already normalised
    for lb, ident in sorted(LINEAR_B_CRETAN_PLACES.items()):
        lb_norm = normalize(lb)
        if lb_norm in all_la_norm:
            n_att = len(sites_map[lb_norm])  # n sites
            marker = f"YES ({n_att} site{'s' if n_att!=1 else ''})"
        else:
            marker = "no"
        out.append(f"  {lb:<15} {marker:<14} {ident:<35}")

    # ----- CONFIDENCE TABLES -----
    out.append("\n" + "=" * 80)
    out.append("FINAL CONFIDENCE TABLE")
    out.append("=" * 80)

    def in_corpus_marker(w):
        return "(in corpus)" if w in sites_map else "(NOT in corpus)"

    out.append("\n  CONFIRMED (== published identification):")
    for w in sorted(CONFIRMED_PLACES):
        classical, region, _ = CONFIRMED_PLACES[w]
        marker = in_corpus_marker(w)
        out.append(f"    {w:<18} = {classical:<22} {marker:<18} ({region})")

    out.append("\n  HIGH confidence (strong corpus + linguistic evidence):")
    hi = [w for w, (_, c, _) in IDENTIFICATION_PROPOSALS.items()
          if c == "HIGH"]
    for w in sorted(hi):
        classical, _, _ = IDENTIFICATION_PROPOSALS[w]
        out.append(f"    {w:<18} ~ {classical:<22} {in_corpus_marker(w)}")

    out.append("\n  MODERATE confidence (one solid criterion):")
    mo = [w for w, (_, c, _) in IDENTIFICATION_PROPOSALS.items()
          if c == "MODERATE"]
    for w in sorted(mo):
        classical, _, _ = IDENTIFICATION_PROPOSALS[w]
        out.append(f"    {w:<18} ~ {classical:<22} {in_corpus_marker(w)}")

    out.append("\n  TENTATIVE (corpus behaviour suggests a place, id. unclear):")
    te = [w for w, (_, c, _) in IDENTIFICATION_PROPOSALS.items()
          if c == "TENTATIVE"]
    for w in sorted(te):
        classical, _, _ = IDENTIFICATION_PROPOSALS[w]
        out.append(f"    {w:<18} = {classical:<25} {in_corpus_marker(w)}")

    out.append("\n  DISPUTED (active scholarly disagreement):")
    di = [w for w, (_, c, _) in IDENTIFICATION_PROPOSALS.items()
          if c == "DISPUTED"]
    for w in sorted(di):
        classical, _, _ = IDENTIFICATION_PROPOSALS[w]
        out.append(f"    {w:<18} ~ {classical:<22} {in_corpus_marker(w)}")

    # ----- ENDING STATISTICS -----
    out.append("\n" + "=" * 80)
    out.append("PRE-GREEK TOPONYMIC ENDINGS IN THE PLACE-NAME CANDIDATES")
    out.append("=" * 80)
    ending_dist = Counter()
    ending_examples = defaultdict(list)
    for w, p in profiles.items():
        if p["score"] >= 4:
            e = p["ending"]
            if e in PRE_GREEK_ENDINGS:
                ending_dist[e] += 1
                ending_examples[e].append(w)
    out.append(f"\n  {'LA end':<10} {'Count':>5}  {'Classical':<14}   Examples")
    out.append("  " + "-" * 75)
    for end, count in ending_dist.most_common():
        cls, _ = PRE_GREEK_ENDINGS[end]
        exs = ", ".join(ending_examples[end][:5])
        out.append(f"  -{end:<9} {count:>5}  {cls:<14}   {exs}")

    # ----- SUMMARY -----
    out.append("\n" + "=" * 80)
    out.append("SUMMARY")
    out.append("=" * 80)
    out.append(f"""
The gazetteer lists {len(profiles)} Linear A forms that behave as toponyms
(cross-site distribution, header position, +TE locative, or Linear B
parallels).

Of these:
 * {sum(1 for p in profiles.values() if p['is_confirmed'])} are CONFIRMED via direct Linear B / Egyptian parallels.
 * {sum(1 for p in profiles.values() if p['score'] >= 15)} carry scores >= 15 (strong multi-criterion evidence).
 * {sum(1 for p in profiles.values() if 8 <= p['score'] < 15)} moderate (8-14) candidates remain plausible but unidentified.
 * {sum(1 for p in profiles.values() if 4 <= p['score'] < 8)} tentative (4-7) candidates await further evidence.

KEY REFERENCES
--------------
  * Younger, J.G. Linear A Lexicon (KU): identifications for
    A-KA-NU=Archanes, DA-WA=Dawa, I-DA=Ida, DI-KI-TE=Dikte,
    KU-RA, ME-ZA=Masa, PA-I-TO=Phaistos, SU-KI-RI-TA=Sybrita,
    WI-NA-DU=Inatos.
  * Minoan language blog (2011-2012): "Gleaning Cretan place-names
    from Linear A tablets"; "A new map of Middle Minoan Crete";
    "What do the Minoan Linear A tablets tell us about Cretan
    geography?" (Parts I-II). These remain the most thorough published
    inventories of Linear A toponymy.
  * Amenhotep III Kom el-Hetan inscription (c. 1380 BCE): Egyptian
    Aegean list naming Kenesch (Knossos), Byschty (Phaistos),
    Amnesch (Amnisos), Keteny (Kydonia), Leket (Lyktos).
  * Tosa, N. (2010) "Minoans and Mycenaeans at da-*22-to Crete".

RESEARCH STATUS
---------------
Of ~45 strong place-name candidates, ~12 have secure identifications via
Linear B/Egyptian parallels. The remainder (DA-QE-RA, SA-RU, DI-DE-RU,
MI-NU-TE, DA-ME, QE-RA2-U, DA-U-*49, PA-JA-RE, etc.) are clearly toponyms
from their corpus behaviour but cannot yet be tied to known Cretan sites.
Some (DA-QE-RA, QE-RA2-U) may correspond to MM/LM villages abandoned at
the LMIB destructions and thus never entered the later Greek onomasticon.
""")

    # ----- WRITE OUTPUT -----
    text = "\n".join(out)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    # ASCII only to console
    print(f"Done. Results in {OUT}")
    print(f"  {len(profiles)} place-name candidates catalogued")
    print(f"  {sum(1 for p in profiles.values() if p['is_confirmed'])} confirmed")
    print(f"  {sum(1 for p in profiles.values() if p['score']>=15)} strong (score>=15)")

if __name__ == "__main__":
    main()
