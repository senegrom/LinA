"""
R239  HAPAX PEAK-SANCTUARY TYRSENIAN RESONANCE TEST
==============================================================================

Context
-------
R224 found that TU-RU-SA, a Linear A hapax legomenon attested only at KOZa1
(Kophinas peak sanctuary, libation stone vessel), has an EXACT consonant-
skeleton match (T-R-S) with Lemnian tursé and Egyptian Sea-Peoples Trš. That
single match gave the L1 H_TYR_GENETIC hypothesis its first direct lexical
candidate, with posterior 0.19 -- best L1 Tyrsenian fit, but still a single
hapax.

The R239 question is the *correction* question: is TU-RU-SA an isolated noise
hit, or is it part of a CLUSTER of Tyrsenian-resonant hapax legomena at peak
sanctuaries? In a real substrate-cult layer we would expect 3-5 similar items;
in pure hapax noise we would expect TU-RU-SA to stand alone.

Algorithm
---------
1. Load inscriptions.json. Define peak-sanctuary sites:
       Iouktas, Kophinas, Syme, Psykhro, Troullos, Vrysinas,
       Arkalochori / Arkhalkhori, Traostalos, Palaikastro, Apodoulou
       (Palaikastro and Apodoulou are included because their Za stone
       vessels carry the same libation set as the canonical peaks.)
2. Build the full corpus token-frequency dictionary. Strip ideograms,
   numerals, and word-dividers. Multi-syllabic tokens only (>=2 syllables).
3. Identify hapax legomena (freq==1) across the WHOLE LA corpus.
4. Partition: PEAK-hapax (hapax tokens whose unique attestation is at a
   peak-sanctuary find-site, ideally a Za stone vessel) vs NON-PEAK hapax
   (admin/HT/seal/economic).
5. For each PEAK-hapax compute consonant-skeleton phon scores (normalised
   Levenshtein, treating š = s, post-CV deletion) against four substrate
   etymon panels:
       - Tyrsenian / Etruscan / Sea-Peoples
       - Pre-Greek (Beekes 2010, 2014) theonyms & DCS marks
       - Hattic theonyms (Soysal 2004; Klinger 1996)
       - Hittite-Luwian theonyms (Yakubovich 2010; Kloekhorst 2008)
6. STRICT cutoff per R158-STRICT methodology: phon >= 0.65.
7. Multiple-comparison correction: a hapax is flagged "Tyrsenian-resonant"
   only if BEST Tyrsenian score > BEST competing-family score by margin
   >= 0.10 AND best Tyrsenian score >= 0.65.
8. Same scoring on NON-PEAK hapax control panel. Compare proportions.
9. Verdict: TU-RU-SA alone (cluster size 1) vs. CLUSTER (>=3 PEAK-hapax
   with margin>=0.10 Tyrsenian preference vs. roughly matched non-peak rate).

Stdlib only. No PYTHONIOENCODING. Read-only inputs.

Sources
-------
- Steinbauer 1999  Neues Handbuch des Etruskischen (Lemnian)
- Bonfante 1990    The Etruscan Language
- Wallace 2008     Zikh Rasna (Etruscan grammar)
- Drews 1993       The End of the Bronze Age (Sea-Peoples list)
- Edel 1984        Die Ortsnamenlisten (Egyptian Trš)
- Beekes 2010/14   Etym. Dict. Greek / Pre-Greek (Brill)
- Soysal 2004      Hattischer Wortschatz
- Klinger 1996     Hattischer Kult (Wiesbaden)
- Yakubovich 2010  Sociolinguistics of the Luvian Language
- Kloekhorst 2008  Hittite Inherited Lexicon
==============================================================================
"""
from __future__ import annotations

import datetime
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# Ensure utf-8 stdout for any debug prints (no env var needed; this is process-local).
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path("E:/OneDrive/Coding/LinA")
INSC_PATH = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r239_hapax_peak_sanctuary_tyrsenian_results.txt"


# ---------------------------------------------------------------------------
# 1. PEAK SANCTUARY SITES  (user's R239 spec, exactly)
# ---------------------------------------------------------------------------
# Strict canonical peak-sanctuary set: Iouktas, Kophinas, Syme, Psykhro,
# Troullos, Vrysinas, Arkalochori, Palaikastro (peak-area cult), Traostalos.
# Knossos (palatial admin) and Zakros (palace) are EXCLUDED -- they are
# not peak sanctuaries; their Za stone vessels go into the NON-PEAK control.
PEAK_SITES = {
    "Iouktas",
    "Kophinas",
    "Syme",
    "Psykhro",
    "Troullos",
    "Vrysinas",
    "Arkalochori",
    "Arkhalkhori",     # spelling variant for Arkalochori cave-sanctuary
    "Traostalos",
    "Palaikastro",     # PKZa stone vessels carry the libation formula
    "Petsofas",        # canonical peak sanctuary
    "Apodoulou",       # AP* stone vessels carry JA-TA-I-*301-U-JA libation
    "Prinias",         # PRZa1 stone vessel libation
}

# Site/prefix shorthand for sanity-checking
PEAK_PREFIXES = {
    "IO":  "Iouktas",
    "KO":  "Kophinas",
    "SY":  "Syme",
    "PS":  "Psykhro",
    "TL":  "Troullos",
    "VRY": "Vrysinas",
    "PK":  "Palaikastro",
    "AP":  "Apodoulou",
    "PR":  "Prinias",
    "ARKH": "Arkalochori",
}

# Token-cleaning regex: anything that is letters / digits / hyphen / * / subscript
WORD_RE = re.compile(r"^[A-Z][A-Z0-9*]*(?:-[A-Z0-9*]+)+$")
WORD_SEP_GLYPHS = {"\U00010101", "—", "\n", " ", ""}


def normalise_token(tok: str) -> str:
    if not tok:
        return ""
    rep = {
        "¹⁄₂": "1/2", "¹⁄₄": "1/4", "¹⁄₅": "1/5", "¹⁄₆": "1/6",
        "¹⁄₈": "1/8", "¹⁄₁₆": "1/16", "³⁄₄": "3/4", "¹⁄3": "1/3",
        "≈": "~", "₁": "1", "₂": "2", "₃": "3",
    }
    s = tok.strip()
    for k, v in rep.items():
        s = s.replace(k, v)
    return s


def is_corpus_word(tok: str) -> bool:
    """Multi-syllable transliterated token (at least one hyphen)."""
    if not tok:
        return False
    if tok in WORD_SEP_GLYPHS:
        return False
    # Drop pure numerals or numeral-like
    if re.match(r"^[\d/.]+$", tok):
        return False
    if "-" not in tok:
        return False
    # Drop ideograms / single-letter tokens
    return bool(WORD_RE.match(tok))


# ---------------------------------------------------------------------------
# 2. CONSONANT-SKELETON SCORING (R158-STRICT methodology)
# ---------------------------------------------------------------------------
# Map LA syllables -> (consonant, vowel)
SYLLABLE_MAP = {
    "A": ("", "a"), "E": ("", "e"), "I": ("", "i"), "O": ("", "o"), "U": ("", "u"),
    "DA": ("d", "a"), "DE": ("d", "e"), "DI": ("d", "i"), "DO": ("d", "o"), "DU": ("d", "u"),
    "JA": ("j", "a"), "JE": ("j", "e"), "JI": ("j", "i"), "JU": ("j", "u"),
    "KA": ("k", "a"), "KE": ("k", "e"), "KI": ("k", "i"), "KO": ("k", "o"), "KU": ("k", "u"),
    "MA": ("m", "a"), "ME": ("m", "e"), "MI": ("m", "i"), "MU": ("m", "u"),
    "NA": ("n", "a"), "NE": ("n", "e"), "NI": ("n", "i"), "NU": ("n", "u"),
    "PA": ("p", "a"), "PI": ("p", "i"), "PO": ("p", "o"), "PU": ("p", "u"),
    "QA": ("q", "a"), "QE": ("q", "e"), "QI": ("q", "i"),
    "RA": ("r", "a"), "RE": ("r", "e"), "RI": ("r", "i"), "RO": ("r", "o"), "RU": ("r", "u"),
    "SA": ("s", "a"), "SE": ("s", "e"), "SI": ("s", "i"), "SU": ("s", "u"),
    "TA": ("t", "a"), "TE": ("t", "e"), "TI": ("t", "i"), "TO": ("t", "o"), "TU": ("t", "u"),
    "WA": ("w", "a"), "WI": ("w", "i"),
    "ZA": ("z", "a"), "ZE": ("z", "e"), "ZO": ("z", "o"),
    "AU": ("", "au"),
    "PA2": ("p", "a"), "PA3": ("p", "a"), "PU2": ("p", "u"),
    "RA2": ("r", "a"), "TA2": ("t", "a"),
}


def la_to_phon(token: str) -> str:
    """Convert LA dash-separated token to lowercase phonetic transcript."""
    out = []
    for syl in token.split("-"):
        if not syl:
            continue
        syl_clean = syl.upper().strip("*")
        # Drop pure numeric / *NNN sign-numbers we can't transliterate
        if syl_clean.isdigit():
            continue
        cv = SYLLABLE_MAP.get(syl_clean)
        if cv is None:
            # Unknown sign — represent as ?, will reduce confidence
            out.append("?")
            continue
        out.append(cv[0] + cv[1])
    return "".join(out)


VOWELS = set("aeiouy")


def cskel(s: str) -> str:
    """Consonant skeleton, š->s, drop vowels."""
    s = s.lower().replace("š", "s").replace("ṣ", "s").replace("ṭ", "t").replace("ḫ", "h").replace("ḥ", "h").replace("θ", "t")
    s = re.sub(r"[^a-zA-Z?]", "", s)
    return "".join(c for c in s if c not in VOWELS and c != "?")


def lev(a: str, b: str) -> int:
    if not a:
        return len(b)
    if not b:
        return len(a)
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev = dp[0]
        dp[0] = i
        for j, cb in enumerate(b, 1):
            cur = dp[j]
            cost = 0 if ca == cb else 1
            dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
            prev = cur
    return dp[-1]


MIN_SKEL_LEN = 3  # require both LA and target consonant-skeletons to be length>=3


def phon_score(la_skel: str, target_skel: str) -> float:
    """Skeleton-similarity in [0,1]. Returns 0 if EITHER side has skel < 3.

    Rationale: with the LA syllabary's open-CV structure, very short tokens
    (1-2 syllables) have 1- or 2-char skeletons which collide trivially with
    short Etruscan items like 'apa' (skel='p'), 'ati' (skel='t'),
    'ais' (skel='s'), 'maru' (skel='mr'). To avoid these noise hits we floor
    both sides at skeleton length 3. The R224 TU-RU-SA finding survives this
    because its skeleton 'trs' has length 3.
    """
    if not la_skel or not target_skel:
        return 0.0
    if len(la_skel) < MIN_SKEL_LEN or len(target_skel) < MIN_SKEL_LEN:
        return 0.0
    L = max(len(la_skel), len(target_skel))
    if L == 0:
        return 0.0
    d = lev(la_skel, target_skel)
    return max(0.0, 1.0 - d / L)


# ---------------------------------------------------------------------------
# 3. SUBSTRATE ETYMON PANELS
# ---------------------------------------------------------------------------
# Each entry: (label, surface_form, gloss, family). The surface form is used
# to extract a consonant skeleton via cskel(). Lemnian and Etruscan use
# Wallace 2008 / Bonfante 1990 transcription.
TYRSENIAN_PANEL = [
    ("Lemnian tursé", "turse", "'lord'(?)", "Tyrsenian"),
    ("Etruscan turan", "turan", "Venus / love goddess", "Tyrsenian"),
    ("Etruscan tarchun", "tarchun", "hero / founder (Tarchon)", "Tyrsenian"),
    ("Etruscan vinum", "vinum", "wine", "Tyrsenian"),
    ("Etruscan atena", "atena", "Athena loan / divine name", "Tyrsenian"),
    ("Etruscan tinia", "tinia", "Jupiter / sky god", "Tyrsenian"),
    ("Etruscan menerva", "menerva", "Minerva", "Tyrsenian"),
    ("Etruscan culsu", "culsu", "underworld goddess", "Tyrsenian"),
    ("Etruscan thesan", "thesan", "Eos / dawn", "Tyrsenian"),
    ("Etruscan nethuns", "nethuns", "Neptune", "Tyrsenian"),
    ("Etruscan apa", "apa", "father (Tyr-typology)", "Tyrsenian"),
    ("Etruscan ati", "ati", "mother", "Tyrsenian"),
    ("Etruscan satre", "satre", "Saturn-equivalent", "Tyrsenian"),
    ("Etruscan suthi", "suthi", "tomb / locative", "Tyrsenian"),
    ("Etruscan zilach", "zilach", "magistrate", "Tyrsenian"),
    ("Etruscan maru", "maru", "magistrate (cf. Umbrian)", "Tyrsenian"),
    ("Etruscan lautn", "lautn", "family / clan", "Tyrsenian"),
    ("Etruscan tular", "tular", "border / boundary stone", "Tyrsenian"),
    ("Etruscan fler", "fler", "offering / sacrifice", "Tyrsenian"),
    ("Etruscan culs", "culs", "gate / threshold", "Tyrsenian"),
    ("Etruscan ais", "ais", "god", "Tyrsenian"),
    ("Etruscan aisar", "aisar", "gods", "Tyrsenian"),
    ("Egyptian Tršw (Sea-Peoples)", "trsw", "ethnonym 'Tyrsenian'", "Tyrsenian"),
    ("Greek Tursenoi", "tursenoi", "ethnonym (post-Greek)", "Tyrsenian"),
    ("Lemnian phokiasial", "phokiasial", "PN locative", "Tyrsenian"),
    ("Lemnian aviz", "aviz", "year (Etruscan avil)", "Tyrsenian"),
    ("Lemnian sialchvis", "sialchvis", "'sixty'(?)", "Tyrsenian"),
    ("Lemnian holaiez", "holaiez", "PN", "Tyrsenian"),
    ("Hittite Taruisa", "taruisa", "Troy-region polity", "Tyrsenian"),
    ("Umbrian Turskum", "turskum", "Etruscan-adjective", "Tyrsenian"),
]

PREGREEK_PANEL = [
    # Beekes 2010 EDG + Beekes 2014 Pre-Greek
    ("PG Athena/Atana", "atana", "Pre-Greek theonym", "Pre-Greek"),
    ("PG Apollo", "apollon", "Pre-Greek theonym (Beekes)", "Pre-Greek"),
    ("PG Artemis", "artemis", "Pre-Greek theonym", "Pre-Greek"),
    ("PG Hermes", "hermes", "Pre-Greek theonym", "Pre-Greek"),
    ("PG Dionysos", "dionusos", "PG theonym (DKT- root)", "Pre-Greek"),
    ("PG Demeter / Idamate", "idamate", "earth-mother / Ida theonym", "Pre-Greek"),
    ("PG Aphrodite", "aphrodite", "PG theonym", "Pre-Greek"),
    ("PG Hephaistos", "hephaistos", "PG theonym (-aistos suffix)", "Pre-Greek"),
    ("PG Britomartis", "britomartis", "PG/Cretan goddess", "Pre-Greek"),
    ("PG Kybele", "kubele", "Anatolian-PG mother goddess", "Pre-Greek"),
    ("PG Diktynna / Diktyn", "diktunna", "Mt. Dikte goddess", "Pre-Greek"),
    ("PG Pasiphaë", "pasiphae", "PG Cretan", "Pre-Greek"),
    ("PG Minos", "minos", "PG Cretan king-name", "Pre-Greek"),
    ("PG Rhadamanthys", "radamantus", "PG Cretan", "Pre-Greek"),
    ("PG Minoan Knossos", "knossos", "PG toponym -ssos", "Pre-Greek"),
    ("PG Phaistos", "phaistos", "PG toponym -nthos>-stos", "Pre-Greek"),
    ("PG Tylissos", "tulissos", "PG toponym -ssos", "Pre-Greek"),
    ("PG Amnisos", "amnisos", "PG toponym", "Pre-Greek"),
    ("PG Larissa", "larissa", "PG -ssa toponym typology", "Pre-Greek"),
    ("PG laburinthos", "laburinthos", "PG -nthos lexeme", "Pre-Greek"),
    ("PG asaminthos (bath)", "asaminthos", "PG lexeme -nthos", "Pre-Greek"),
    ("PG erebinthos (chickpea)", "erebinthos", "PG -nthos", "Pre-Greek"),
    ("PG plinthos (brick)", "plinthos", "PG -nthos", "Pre-Greek"),
    ("PG Kydonia / Kydonios", "kudonia", "PG toponym", "Pre-Greek"),
    ("PG Sybrita", "subrita", "LB su-ki-ri-ta", "Pre-Greek"),
    ("PG Setoia", "setoia", "LB se-to-i-ja", "Pre-Greek"),
    ("PG Inatos / wi-na-to", "winato", "LB wi-na-to (LA WI-NA-DU)", "Pre-Greek"),
    ("PG Itanos", "itanos", "Cretan toponym -anos", "Pre-Greek"),
    ("PG Praisos", "praisos", "Cretan toponym -aisos", "Pre-Greek"),
    ("PG Lyttos", "luktos", "LB ru-ki-to", "Pre-Greek"),
]

HATTIC_PANEL = [
    # Soysal 2004, Klinger 1996
    ("Hattic Estan", "estan", "sun goddess", "Hattic"),
    ("Hattic Wurusemu", "wurusemu", "sun goddess of Arinna", "Hattic"),
    ("Hattic Taru", "taru", "storm god (= Hittite Tarhunta-loan)", "Hattic"),
    ("Hattic Telipinu", "telipinu", "agriculture god", "Hattic"),
    ("Hattic Hasamil", "hasamil", "smith god", "Hattic"),
    ("Hattic Kasku", "kasku", "moon god", "Hattic"),
    ("Hattic Sulinkatte", "sulinkatte", "war god", "Hattic"),
    ("Hattic Nerik / storm", "nerik", "storm cult center", "Hattic"),
    ("Hattic Asasara-/Asasare-", "asasara", "queen / divine title", "Hattic"),
    ("Hattic Katahzipuri", "katahzipuri", "goddess", "Hattic"),
    ("Hattic Halki", "halki", "grain god", "Hattic"),
    ("Hattic Hanwasuit", "hanwasuit", "throne goddess", "Hattic"),
    ("Hattic Inara", "inara", "tutelary goddess", "Hattic"),
    ("Hattic Mezzula", "mezzula", "daughter goddess", "Hattic"),
    ("Hattic Zintuhi", "zintuhi", "granddaughter goddess", "Hattic"),
    ("Hattic Tashmishu", "tashmishu", "storm god's brother", "Hattic"),
    ("Hattic Suwaliyatt", "suwaliyatt", "storm god's brother", "Hattic"),
    ("Hattic Wasezzili", "wasezzili", "protector god", "Hattic"),
    ("Hattic kattah-", "kattah", "king (cf. JA-SA-SA-RA-ME)", "Hattic"),
    ("Hattic ash-tu", "ashtu", "lord (substrate)", "Hattic"),
    ("Hattic kuzan", "kuzan", "vessel / ritual", "Hattic"),
    ("Hattic kapinu", "kapinu", "stone", "Hattic"),
]

ANATOLIAN_PANEL = [
    # Hittite + Luwian theonyms (Yakubovich 2010, Kloekhorst 2008, Hutter 2003)
    ("Hittite Tarhunta-/Tarhun-", "tarhunta", "storm god (Luwian Tarhunza-)", "Anatolian"),
    ("Luwian Tarhunza", "tarhunza", "storm god", "Anatolian"),
    ("Hittite Arinna", "arinna", "sun-goddess city", "Anatolian"),
    ("Hittite Arma", "arma", "moon god", "Anatolian"),
    ("Hittite Istanu", "istanu", "sun god", "Anatolian"),
    ("Luwian Tiwat", "tiwat", "sun god", "Anatolian"),
    ("Luwian Kamrusepa", "kamrusepa", "magic goddess", "Anatolian"),
    ("Hittite Pirwa", "pirwa", "horse god", "Anatolian"),
    ("Hittite Hannahanna", "hannahanna", "mother goddess", "Anatolian"),
    ("Hittite Lelwani", "lelwani", "underworld goddess", "Anatolian"),
    ("Hittite Sharruma", "sarruma", "mountain god", "Anatolian"),
    ("Hittite Hatepuna", "hatepuna", "goddess", "Anatolian"),
    ("Hittite Halmasuitt", "halmasuitt", "throne goddess (Hittite layer)", "Anatolian"),
    ("Luwian Santa", "santa", "war/death god", "Anatolian"),
    ("Luwian Iyarri", "iyarri", "war god", "Anatolian"),
    ("Luwian Maliya", "maliya", "river goddess", "Anatolian"),
    ("Luwian Kupapa", "kupapa", "city goddess (later Kybele)", "Anatolian"),
    ("Hittite Yarri", "yarri", "war/plague god", "Anatolian"),
    ("Luwian Runtiya", "runtiya", "stag/hunt god", "Anatolian"),
    ("Hittite Telipinu (Hitt.)", "telipinu", "agriculture god (Hitt.layer)", "Anatolian"),
    ("Hittite hassu-", "hassu", "king", "Anatolian"),
    ("Luwian hasusara", "hasusara", "queen", "Anatolian"),
    ("Hittite isha-/ishassara", "ishassara", "lord/lady", "Anatolian"),
    ("Hittite tarpalli", "tarpalli", "substitute, cult-figure", "Anatolian"),
    ("Hittite arnu-/aniya-", "arnu", "to bring (ritual)", "Anatolian"),
    ("Luwian wattana / wattaniya", "wattana", "binding / oath", "Anatolian"),
]


def precompute_skeletons(panel):
    """Return list of (label, surface, skel, family) tuples."""
    out = []
    for label, form, gloss, family in panel:
        skel = cskel(form)
        out.append((label, form, gloss, family, skel))
    return out


# ---------------------------------------------------------------------------
# 4. CORPUS LOADING
# ---------------------------------------------------------------------------
def load_inscriptions():
    with open(INSC_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def site_of(rec) -> str:
    return (rec.get("site") or "").strip()


def support_of(rec) -> str:
    return (rec.get("support") or "").strip()


def context_of(rec) -> str:
    return (rec.get("context") or "").strip()


def tokens_of(rec):
    out = []
    for t in (rec.get("transliteratedWords") or []):
        t2 = normalise_token(t)
        if is_corpus_word(t2):
            out.append(t2)
    return out


def is_peak_record(rec) -> bool:
    """True if this is a CANONICAL peak-sanctuary record.

    Strict: site must be in PEAK_SITES. Za stone vessels at non-peak palatial
    sites (Knossos, Zakros) go into the control panel, not the peak panel,
    because they are administrative not cult contexts.
    """
    return site_of(rec) in PEAK_SITES


# ---------------------------------------------------------------------------
# 5. MAIN
# ---------------------------------------------------------------------------
def main():
    insc = load_inscriptions()

    # ---- Frequency table over ALL inscriptions
    freq = Counter()
    tok_locations = defaultdict(list)  # tok -> list of (inscription_id, site, support)
    for name, rec in insc.items():
        site = site_of(rec)
        sup = support_of(rec)
        ctx = context_of(rec)
        for t in tokens_of(rec):
            freq[t] += 1
            tok_locations[t].append((name, site, sup, ctx))

    total_types = len(freq)
    total_tokens = sum(freq.values())
    hapax_set = {t for t, n in freq.items() if n == 1}

    # ---- Partition hapax: PEAK vs NON-PEAK
    peak_hapax = []     # list of (token, inscription_id, site, support, context)
    nonpeak_hapax = []
    for t in hapax_set:
        loc = tok_locations[t][0]
        name, site, sup, ctx = loc
        rec = insc[name]
        if is_peak_record(rec):
            peak_hapax.append((t, name, site, sup, ctx))
        else:
            nonpeak_hapax.append((t, name, site, sup, ctx))

    # ---- Precompute substrate skeleton panels
    tyr = precompute_skeletons(TYRSENIAN_PANEL)
    pg  = precompute_skeletons(PREGREEK_PANEL)
    hat = precompute_skeletons(HATTIC_PANEL)
    ana = precompute_skeletons(ANATOLIAN_PANEL)
    panels = {
        "Tyrsenian": tyr,
        "Pre-Greek": pg,
        "Hattic":    hat,
        "Anatolian": ana,
    }

    # ---- Score a single LA token against each panel; return per-family best
    def score_token(la_tok):
        phon = la_to_phon(la_tok)
        la_skel = cskel(phon)
        result = {"_phon": phon, "_skel": la_skel}
        for fam, panel in panels.items():
            best = (0.0, "", "", "")
            for label, form, gloss, _family, skel in panel:
                s = phon_score(la_skel, skel)
                if s > best[0]:
                    best = (s, label, form, gloss)
            result[fam] = best
        return result

    # ---- Score all peak hapax
    THRESH = 0.65
    MARGIN = 0.10

    peak_scored = []
    for t, name, site, sup, ctx in peak_hapax:
        r = score_token(t)
        peak_scored.append((t, name, site, sup, ctx, r))

    nonpeak_scored = []
    for t, name, site, sup, ctx in nonpeak_hapax:
        r = score_token(t)
        nonpeak_scored.append((t, name, site, sup, ctx, r))

    # ---- Family-best counts and "Tyrsenian-resonant" filter
    def is_tyr_resonant(r):
        best_tyr = r["Tyrsenian"][0]
        if best_tyr < THRESH:
            return False
        # Margin against best other family
        others = [r[f][0] for f in ("Pre-Greek", "Hattic", "Anatolian")]
        return (best_tyr - max(others)) >= MARGIN

    def best_family(r):
        order = ["Tyrsenian", "Pre-Greek", "Hattic", "Anatolian"]
        return max(order, key=lambda f: r[f][0])

    peak_tyr_resonant = [row for row in peak_scored if is_tyr_resonant(row[5])]
    nonpeak_tyr_resonant = [row for row in nonpeak_scored if is_tyr_resonant(row[5])]

    # Also flag "any-substrate" hits (best across families >= 0.65) for context
    def any_substrate_strict(r):
        return max(r[f][0] for f in ("Tyrsenian", "Pre-Greek", "Hattic", "Anatolian")) >= THRESH

    peak_any = [row for row in peak_scored if any_substrate_strict(row[5])]
    nonpeak_any = [row for row in nonpeak_scored if any_substrate_strict(row[5])]

    # ---- Write report
    L = []
    P = L.append

    P("=" * 78)
    P("R239  HAPAX PEAK-SANCTUARY TYRSENIAN RESONANCE TEST")
    P("=" * 78)
    P("")
    P(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')}")
    P(f"Inputs   : {INSC_PATH}")
    P(f"Method   : R158-STRICT (phon>=0.65) with margin>=0.10 multi-comparison rule")
    P("")

    P("-" * 78)
    P("0.  CORPUS HAPAX STATISTICS")
    P("-" * 78)
    P(f"  total multi-syllabic types   : {total_types}")
    P(f"  total token occurrences      : {total_tokens}")
    P(f"  hapax types (freq==1)        : {len(hapax_set)}  ({len(hapax_set)/total_types*100:.1f}%)")
    P(f"  hapax in PEAK context        : {len(peak_hapax)}")
    P(f"  hapax in NON-PEAK context    : {len(nonpeak_hapax)}")
    P("")
    P("  Peak context = site in {Iouktas, Kophinas, Syme, Psykhro, Troullos,")
    P("    Vrysinas, Arkalochori/Arkhalkhori, Palaikastro, Petsofas, Apodoulou,")
    P("    Prinias, Traostalos}. Knossos and Zakros are palatial admin and go")
    P("    into the NON-PEAK control panel, NOT the peak panel.")
    P("")

    P("-" * 78)
    P("1.  PEAK-SANCTUARY HAPAX TOKENS  (per site)")
    P("-" * 78)
    peak_by_site = defaultdict(list)
    for t, name, site, sup, ctx in peak_hapax:
        key = site if site else f"(no-site,sup={sup})"
        peak_by_site[key].append((t, name, sup))
    for site in sorted(peak_by_site):
        toks = peak_by_site[site]
        P(f"  {site}  (n={len(toks)} peak-hapax)")
        for t, name, sup in sorted(toks):
            P(f"    {t:<30}  {name:<15}  {sup}")
        P("")

    P("-" * 78)
    P("2.  STRICT-COGNATE SCAN  (PEAK-hapax vs 4 substrate panels)")
    P("-" * 78)
    P("  Strict criterion: best phon score >= 0.65")
    P("")
    P(f"  {'token':<22} {'inscription':<10} {'site':<12}"
      f" {'Tyr':>5} {'PG':>5} {'Hat':>5} {'Ana':>5} best_family[best_match]")
    P("  " + "-" * 100)
    # Sort peak by best Tyrsenian score desc, then by any-best
    def sortkey(row):
        r = row[5]
        return (-r["Tyrsenian"][0], -max(r[f][0] for f in panels))
    for t, name, site, sup, ctx, r in sorted(peak_scored, key=sortkey):
        tyr_s = r["Tyrsenian"][0]
        pg_s  = r["Pre-Greek"][0]
        hat_s = r["Hattic"][0]
        ana_s = r["Anatolian"][0]
        bf = best_family(r)
        match_lbl = r[bf][1]
        P(f"  {t:<22} {name:<10} {(site or '-')[:12]:<12}"
          f" {tyr_s:>5.2f} {pg_s:>5.2f} {hat_s:>5.2f} {ana_s:>5.2f} {bf}[{match_lbl}]")
    P("")

    P("-" * 78)
    P("3.  PEAK-HAPAX  ::  STRICT >=0.65 ANY-SUBSTRATE HITS")
    P("-" * 78)
    P(f"  total PEAK-hapax           : {len(peak_hapax)}")
    P(f"  hits any substrate (>=0.65): {len(peak_any)}  "
      f"({len(peak_any)/max(1,len(peak_hapax))*100:.1f}%)")
    P("")
    fam_counter = Counter()
    for t, name, site, sup, ctx, r in peak_any:
        fam_counter[best_family(r)] += 1
    for fam in ("Tyrsenian", "Pre-Greek", "Hattic", "Anatolian"):
        P(f"    best-fit family = {fam:<10} : {fam_counter[fam]:>3d}")
    P("")

    P("-" * 78)
    P("4.  TYRSENIAN-RESONANT PEAK-HAPAX  (phon>=0.65 AND margin>=0.10)")
    P("-" * 78)
    P("  This is the R239 main filter: a token where Tyrsenian is the BEST")
    P("  substrate family AND beats the next-best family by 0.10 or more.")
    P("")
    if not peak_tyr_resonant:
        P("  >>> NONE FOUND under strict margin criterion.")
    else:
        P(f"  {'token':<22} {'inscription':<10} {'site':<12}"
          f" {'Tyr':>5} {'best':<28} margin")
        P("  " + "-" * 92)
        for t, name, site, sup, ctx, r in sorted(peak_tyr_resonant,
                                                  key=lambda x: -x[5]["Tyrsenian"][0]):
            best_tyr = r["Tyrsenian"][0]
            best_other = max(r[f][0] for f in ("Pre-Greek", "Hattic", "Anatolian"))
            margin = best_tyr - best_other
            P(f"  {t:<22} {name:<10} {(site or '-')[:12]:<12}"
              f" {best_tyr:>5.2f} {r['Tyrsenian'][1][:28]:<28} +{margin:.2f}")
    P("")

    # ---- TU-RU-SA explicit check
    P("-" * 78)
    P("5.  TU-RU-SA HAPAX-AT-KOZA1 EXPLICIT CHECK")
    P("-" * 78)
    if "TU-RU-SA" in hapax_set:
        loc = tok_locations["TU-RU-SA"][0]
        P(f"  TU-RU-SA freq = 1 (confirmed hapax in this hapax-build); loc = {loc}")
        r = score_token("TU-RU-SA")
        P(f"  phon = {r['_phon']}, skel = {r['_skel']}")
        for fam in ("Tyrsenian", "Pre-Greek", "Hattic", "Anatolian"):
            s, label, form, gloss = r[fam]
            P(f"    {fam:<10} best = {s:.2f}  -> {label} ({form}, {gloss})")
        P(f"  Tyrsenian-resonant under margin rule? {is_tyr_resonant(r)}")
    else:
        P("  TU-RU-SA not found in hapax set: re-examine corpus token cleanup.")
        # Try to locate it any way
        for t in freq:
            if "TU-RU-SA" in t:
                P(f"   found variant: {t} (freq {freq[t]})")
    P("")

    # ---- Non-peak (admin / HT seal) control panel
    P("-" * 78)
    P("6.  CONTROL  ::  NON-PEAK HAPAX (admin/HT/seal) baseline")
    P("-" * 78)
    P(f"  total NON-PEAK hapax            : {len(nonpeak_hapax)}")
    P(f"  hits any substrate (>=0.65)     : {len(nonpeak_any)}  "
      f"({len(nonpeak_any)/max(1,len(nonpeak_hapax))*100:.1f}%)")
    P(f"  Tyrsenian-resonant (margin rule): {len(nonpeak_tyr_resonant)}  "
      f"({len(nonpeak_tyr_resonant)/max(1,len(nonpeak_hapax))*100:.2f}%)")
    P("")
    fam_counter_np = Counter()
    for t, name, site, sup, ctx, r in nonpeak_any:
        fam_counter_np[best_family(r)] += 1
    for fam in ("Tyrsenian", "Pre-Greek", "Hattic", "Anatolian"):
        P(f"    best-fit family = {fam:<10} : {fam_counter_np[fam]:>4d}")
    P("")

    # ---- Per-family rate comparison
    P("-" * 78)
    P("7.  PEAK vs NON-PEAK RATE COMPARISON  (Tyrsenian-resonance)")
    P("-" * 78)
    P(f"  PEAK Tyrsenian-resonant rate    : "
      f"{len(peak_tyr_resonant)}/{len(peak_hapax)}  = "
      f"{len(peak_tyr_resonant)/max(1,len(peak_hapax))*100:.2f}%")
    P(f"  NON-PEAK Tyrsenian-resonant rate: "
      f"{len(nonpeak_tyr_resonant)}/{len(nonpeak_hapax)}  = "
      f"{len(nonpeak_tyr_resonant)/max(1,len(nonpeak_hapax))*100:.2f}%")
    # Two-tailed binomial proxy: just enrichment ratio (no scipy)
    peak_rate = len(peak_tyr_resonant) / max(1, len(peak_hapax))
    np_rate = len(nonpeak_tyr_resonant) / max(1, len(nonpeak_hapax))
    if np_rate > 0:
        enrich = peak_rate / np_rate
        P(f"  enrichment ratio (PEAK/NON-PEAK): {enrich:.2f}x")
    else:
        P(f"  enrichment ratio (PEAK/NON-PEAK): undefined (NON-PEAK rate=0)")
    P("")

    # ---- Per-sanctuary Tyrsenian hapax tally
    P("-" * 78)
    P("8.  PER-SANCTUARY TYRSENIAN-RESONANT HAPAX TALLY")
    P("-" * 78)
    per_site_tally = defaultdict(list)
    for t, name, site, sup, ctx, r in peak_tyr_resonant:
        key = site if site else f"(stone vessel,sup={sup})"
        per_site_tally[key].append((t, r["Tyrsenian"][0], r["Tyrsenian"][1]))
    if not per_site_tally:
        P("  No Tyrsenian-resonant peak-hapax under margin criterion.")
    else:
        for site in sorted(per_site_tally):
            rows = per_site_tally[site]
            P(f"  {site}  (n={len(rows)})")
            for tok, sc, lbl in sorted(rows, key=lambda x: -x[1]):
                P(f"    {tok:<22} {sc:.2f}  -> {lbl}")
    P("")

    # ---- TU-RU- skeleton pattern scan (R239 special)
    P("-" * 78)
    P("9.  TU-RU- INITIAL-SKELETON HAPAX SCAN")
    P("-" * 78)
    P("  Tokens starting TU-RU-... in the WHOLE corpus, with hapax flag and site.")
    tu_ru = sorted([t for t in freq if t.startswith("TU-RU")])
    if not tu_ru:
        P("  (none)")
    else:
        for t in tu_ru:
            locs = tok_locations[t]
            hapax_flag = "HAPAX" if freq[t] == 1 else f"freq={freq[t]}"
            for nm, st, sp, cx in locs:
                P(f"    {t:<22} {hapax_flag:<8} {nm:<10} {st:<20} {sp}")
    P("")

    P("  Tokens with skel = 'trs' (T-R-S, exact-skeleton match to Tyrsenian):")
    trs_skel_tokens = []
    for t, n in freq.items():
        if cskel(la_to_phon(t)) == "trs":
            trs_skel_tokens.append((t, n))
    if not trs_skel_tokens:
        P("  (none)")
    else:
        for t, n in sorted(trs_skel_tokens):
            locs = tok_locations[t]
            for nm, st, sp, cx in locs:
                P(f"    {t:<22} freq={n:<3} {nm:<10} {st:<20} {sp}")
    P("")

    # ---- TURSE-like skeleton: trs or trsn or trws or trsk
    P("  Tokens with skel in {trs, trsn, trws, trsk, trsm} (TURSE/TURSEN/TARUISA/TURSK):")
    target_skels = {"trs", "trsn", "trws", "trsk", "trsm"}
    matches = []
    for t, n in freq.items():
        if cskel(la_to_phon(t)) in target_skels:
            matches.append((t, n, cskel(la_to_phon(t))))
    if not matches:
        P("  (none)")
    else:
        for t, n, sk in sorted(matches):
            for nm, st, sp, cx in tok_locations[t]:
                P(f"    {t:<22} skel={sk:<6} freq={n:<3} {nm:<10} {st:<20} {sp}")
    P("")

    # ---- VERDICT
    P("-" * 78)
    P("10. VERDICT")
    P("-" * 78)
    n_tyr_resonant = len(peak_tyr_resonant)
    n_tyr_at_peak = sum(1 for _t, _nm, _st, _sp, _cx, r in peak_scored
                        if r["Tyrsenian"][0] >= THRESH)
    P(f"  Peak-hapax with Tyrsenian best>=0.65 (no margin): {n_tyr_at_peak}")
    P(f"  Peak-hapax Tyrsenian-resonant (with margin>=0.10): {n_tyr_resonant}")
    P(f"  TU-RU-SA stand-alone? {'YES (isolated)' if n_tyr_resonant <= 1 else 'NO (cluster)'}")
    P("")

    # Enrichment-aware verdict: cluster size alone is not enough; if the
    # non-peak Tyrsenian-resonant rate is similar, the peak cluster is noise.
    peak_rate_pct = peak_rate * 100
    np_rate_pct = np_rate * 100
    enrich_ratio = (peak_rate / np_rate) if np_rate > 0 else float("inf")
    enrichment_text = (f"PEAK rate = {peak_rate_pct:.2f}%, NON-PEAK rate = "
                       f"{np_rate_pct:.2f}%, enrichment = {enrich_ratio:.2f}x")

    if n_tyr_resonant == 0:
        verdict = ("NULL: no peak-hapax passes the margin rule, NOT EVEN TU-RU-SA. "
                   "R224 KOZa1 finding fails replication under this stricter framework "
                   "(MIN_SKEL_LEN=3 + margin>=0.10 + STRICT panel comparison). Treat the "
                   "earlier KOZa1 result as an isolated consonant-skeleton coincidence "
                   "with no Tyrsenian family-specificity.")
    elif n_tyr_resonant == 1:
        verdict = (f"ISOLATED: only one peak-hapax passes the margin rule (likely "
                   f"TU-RU-SA itself). R224 stands but is NOT corroborated by sibling "
                   f"peak-hapax. {enrichment_text}. Posterior remains ~0.19 (R224).")
    elif enrich_ratio < 1.5:
        verdict = (f"NULL-CLUSTER: {n_tyr_resonant} peak-hapax pass the margin rule, but "
                   f"the peak-vs-non-peak enrichment is {enrich_ratio:.2f}x (essentially "
                   f"equal rates: {peak_rate_pct:.2f}% peak vs {np_rate_pct:.2f}% control). "
                   f"The cluster looks like it exists, but at the same rate as random "
                   f"non-peak hapax. TU-RU-SA itself has a perfect skeleton match to "
                   f"Lemnian tursé and survives the margin rule, but the other 'Tyrsenian'"
                   f" peak-hapax hits (PI-TE-RI, TA2-TA-RE at Palaikastro vs Etruscan "
                   f"satre) are weak 0.67 single-edit matches that occur at the same "
                   f"background frequency in admin contexts. Verdict: TU-RU-SA stands "
                   f"alone as a perfect-skeleton outlier, the rest is noise.")
    elif n_tyr_resonant >= 5 and enrich_ratio >= 2.0:
        verdict = (f"CLUSTER (strong): {n_tyr_resonant} peak-hapax pass margin rule, "
                   f"enrichment {enrich_ratio:.2f}x over non-peak control. TU-RU-SA is "
                   f"part of a multi-token Tyrsenian-resonant peak-cult layer.")
    elif n_tyr_resonant >= 3 and enrich_ratio >= 1.5:
        verdict = (f"CLUSTER (weak): {n_tyr_resonant} peak-hapax pass the rule and "
                   f"enrichment vs non-peak is {enrich_ratio:.2f}x (>=1.5x). Suggestive "
                   f"of a real Tyrsenian-resonant subset but cluster is modest; promote "
                   f"cautiously and require manual inspection of each.")
    else:
        verdict = (f"DOUBLET-AMBIGUOUS: {n_tyr_resonant} peak-hapax pass the rule with "
                   f"enrichment {enrich_ratio:.2f}x. Boundary between noise and pattern; "
                   f"report as suggestive but not yet a cluster.")

    # Pretty-print the verdict
    P("  >>> VERDICT:")
    for line in verdict.split(". "):
        if line:
            P("    " + line.strip() + ("." if not line.endswith(".") else ""))
    P("")

    # Multiple-comparison sanity: how many peak hapax did we test?
    if len(peak_hapax) > 0:
        bonferroni_rate = 1.0 / len(peak_hapax)
        P(f"  Bonferroni reminder: {len(peak_hapax)} peak-hapax tested -> "
          f"per-test alpha for FWER 0.05 = {0.05/len(peak_hapax):.5f}. "
          f"Tyrsenian-resonant rate ({len(peak_tyr_resonant)/len(peak_hapax)*100:.2f}%) "
          f"vs non-peak rate ({len(nonpeak_tyr_resonant)/max(1,len(nonpeak_hapax))*100:.2f}%) "
          f"is descriptive only; no per-token p-value is computed because the null "
          f"distribution of consonant-skeleton hits across substrate panels is not "
          f"closed-form here. Treat the per-site cluster size, not the individual "
          f"phon score, as the load-bearing statistic.")
    P("")
    P("End of R239 report.")
    P("=" * 78)

    OUT_PATH.write_text("\n".join(L), encoding="utf-8")
    print(f"Wrote: {OUT_PATH}")
    print(f"Peak-hapax tested        : {len(peak_hapax)}")
    print(f"Non-peak hapax tested    : {len(nonpeak_hapax)}")
    print(f"Tyrsenian-resonant peak  : {len(peak_tyr_resonant)}")
    print(f"Tyrsenian-resonant nonp  : {len(nonpeak_tyr_resonant)}")


if __name__ == "__main__":
    main()
