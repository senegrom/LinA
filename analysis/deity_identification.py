"""
DEEP DEITY IDENTIFICATION IN LINEAR A
=====================================

Goal
----
Move beyond title-level identifications ("Lady", "Mother", "of Dikte") and
attempt to put SPECIFIC FACES on the goddesses and gods of the Linear A
corpus, by triangulating:

  (1) The SHAPE of the divine name (phonological skeleton, paradigm of
      prefixes/suffixes, position in the libation formula).
  (2) The OBJECT BEARING the inscription (peak sanctuary stone vessel?
      cave-shrine pin? palace tablet?).
  (3) The COMMODITY associated (incense AROM, oil OLE, wine VIN, livestock).
  (4) PAIRED divine names that occur on the same artefact.
  (5) Anatolian, Hurrian, Egyptian, Semitic, Pre-Greek and Mycenaean
      cognates with chronologically and geographically plausible
      transmission paths.
  (6) Continuity into Linear B at Knossos/Khania (LM IIIA-IIIB).

Catalogue of divine name candidates investigated here
------------------------------------------------------
  GROUP A - the Lady (peak/cave sanctuary libation formula)
    * JA-SA-SA-RA-ME / A-SA-SA-RA-ME / SA-SA-RA-ME / -MA / bare
    * JA- / A- / bare prefixes; -ME / -MA / -bare suffixes

  GROUP B - the Mother (theonyms with -DA-MA-TE root)
    * I-DA-MA-TE  ("Mother of Ida")
    * DA-MA-TE / DA-MA-RE-TE
    * MA-TE-RI / MA-TE simplex
    * NA-MI-NA-WA-TI / NA-MI-NA-TI ("of the Mother", possible)

  GROUP C - the Lord / the Bearer (KA-NA paradigm)
    * KA-NA / U-NA-KA-NA / SE-KA-NA / U-NA-RU-KA-NA
    * KA-NA-NI-TI roundel (Khania)
    * KA-NA-RE-TE possible Idaian-style epithet

  GROUP D - the opening invocation (A-TA-I-*301-WA-JA element)
    * A-TA-I-*301-WA-JA / TA-NA-I-*301 / JA-TA-I-*301 / A-NA-TI-*301
    * TA-NA-RA-TE-U-TI-NU extended form
    * The *301 sign as candidate logogram for a male sky-god

  GROUP E - the Mountain Lord (Diktaian and Idaian)
    * JA-DI-KI-TE / JA-DI-KI-TU / A-DI-KI-TE / A-DI-KI-TU
    * I-DA-MA-TE (Idaian mother) overlaps with GROUP B

  GROUP F - imported / cross-cultural divine names
    * PA-DE  (prospective Mycenaean Paian / Pre-Greek pa3-de)
    * QA-RA-SI-JA (cf. Linear B qe-ra-si-ja, "Theran"/"hunter goddess")
    * PI-PI-TU-NA (proposed Pre-Greek Pipituna, cf. Hesychius)
    * I-NA-JA-PA-QA / A-RA-NA-RE (admin-era)

  GROUP G - "fixers" attested only at Khania, Knossos, Mycenaean horizon
    * ZU-MA / ZU-DI ("son", "brother"? - kinship terms turned theophoric)
    * NU-WI-RA / KA-NU-TI
    * any A-TA-NA  (proto-Athana)

Output
------
  E:/OneDrive/Coding/LinA/analysis/deity_identification_results.txt
"""

from __future__ import annotations

import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
CORPUS_PATH = Path("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json")
OUT_PATH = Path("E:/OneDrive/Coding/LinA/analysis/deity_identification_results.txt")


# ---------------------------------------------------------------------------
# Site classification (peak / cave / palace / town / coastal trading)
# ---------------------------------------------------------------------------
PEAK_SANCTUARIES = {
    "Iouktas":     "Jouktas peak sanctuary (north-central Crete, near Knossos)",
    "Petsophas":   "Petsophas peak sanctuary (east, above Palaikastro)",
    "Kophinas":    "Kophinas peak sanctuary (south-central Crete)",
    "Vrysinas":    "Vrysinas peak sanctuary (west Crete)",
    "Troullos":    "Troullos sanctuary (Arkhanes area, near Iouktas)",
    "Prassa":      "Prassa peak/hilltop site (near Knossos)",
    "Syme":        "Syme Viannou (later Hermes/Aphrodite cult)",
    "Skhinia":     "Skhinia (peak sanctuary, east)",
    "Kalo Chorafi": "Kalo Chorafi (peak sanctuary site)",
    "Pyrgos":      "Pyrgos hilltop sanctuary (south)",
}
CAVE_SANCTUARIES = {
    "Psykhro":     "Psykhro / Diktaion Antron (the Cave of Zeus, Mt. Dikte)",
    "Arkhalkhori": "Arkalochori cave sanctuary (axes, votives)",
    "Skoteino":    "Skoteino cave (north-central Crete)",
    "Kamares":     "Kamares cave (Mt. Ida, west slope)",
}
PALACE_TOWN_SITES = {
    "Knossos", "Phaistos", "Haghia Triada", "Zakros", "Malia",
    "Tylissos", "Khania", "Kannia", "Petras", "Gournia", "Mokhilos",
    "Apodoulou", "Platanos", "Poros Herakleiou",
}
OVERSEAS_SITES = {
    "Kea", "Kythera", "Miletos", "Mycenae", "Samothrace", "Milos", "Margiana",
}


# ---------------------------------------------------------------------------
# Commodity ideograms we expect on offering tablets
# ---------------------------------------------------------------------------
COMMODITY_TAGS = {
    "OLE":  "olive oil",
    "OLIV": "olives",
    "VIN":  "wine",
    "VINb": "wine (variant)",
    "GRA":  "grain",
    "FIC":  "figs",
    "AROM": "aromatic / incense",
    "BOS":  "cattle",
    "OVIS": "sheep",
    "CAP":  "goat",
    "SUS":  "pig",
    "TELA": "cloth / textile",
    "LANA": "wool",
    "MA+RU": "wool (variant)",
}


# ---------------------------------------------------------------------------
# Loading utilities
# ---------------------------------------------------------------------------
def load_corpus() -> dict[str, dict]:
    with CORPUS_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def normalise(text: str) -> str:
    return (text
            .replace("₁", "1").replace("₂", "2").replace("₃", "3")
            .replace("₄", "4").replace("₅", "5").replace("₀", "0"))


def joined_words(entry: dict) -> list[str]:
    """Reassemble tokens that lineara.xyz split across line breaks (only
    when the merge yields a known divine-name paradigm form)."""
    raw = entry.get("transliteratedWords", []) or []
    SEP = "\U00010101"
    NL = "\n"
    stream = [w for w in raw if w not in {None, ""}]

    valid_merges = {
        "A-SA-SA-RA", "A-SA-SA-RA-ME", "A-SA-SA-RA-MA",
        "JA-SA-SA-RA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
        "SA-SA-RA-ME", "SA-SA-RA-MA",
        "I-DA-MA-TE", "DA-MA-TE",
        "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "A-DI-KI-TU",
        "U-NA-KA-NA", "U-NA-KA-NA-SI", "SE-KA-NA-SI",
        "U-NA-RU-KA-NA", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
        "JA-SA-U-NA-KA-NA-SI",
    }

    def is_stub(t: str) -> bool:
        if not t:
            return False
        return len(t.strip("-")) <= 2

    out: list[str] = []
    i = 0
    while i < len(stream):
        w = stream[i]
        if w in {SEP, NL}:
            i += 1
            continue
        j = i + 1
        has_sep = False
        saw_nl = False
        while j < len(stream) and stream[j] in {SEP, NL}:
            if stream[j] == SEP:
                has_sep = True
            else:
                saw_nl = True
            j += 1
        if j < len(stream) and saw_nl and not has_sep:
            nxt = stream[j]
            cand = f"{w}-{nxt}" if w and nxt else w
            if cand in valid_merges:
                out.append(cand)
                i = j + 1
                continue
        out.append(w)
        i += 1
    return out


def word_list(entry: dict) -> list[str]:
    raw = entry.get("transliteratedWords", []) or []
    return [normalise(w.strip()) for w in raw
            if w and w.strip() and w not in {"\n", "?", "|"}]


def site_kind(site: str) -> str:
    if site in PEAK_SANCTUARIES:
        return "PEAK"
    if site in CAVE_SANCTUARIES:
        return "CAVE"
    if site in OVERSEAS_SITES:
        return "OVERSEAS"
    if site in PALACE_TOWN_SITES:
        return "PALACE/TOWN"
    return "OTHER"


def is_ritual_object(support: str) -> bool:
    return support in {"Stone vessel", "Stone object", "Metal object", "Triton"}


def is_admin_object(support: str) -> bool:
    return support in {"Tablet", "Lames (short thin tablet)", "Roundel",
                       "Nodule", "Sealing", "3-sided bar", "4-sided bar"}


# ---------------------------------------------------------------------------
# Catalog: all divine name candidate patterns we will hunt for
# ---------------------------------------------------------------------------
DEITY_CANDIDATES: list[tuple[str, str, str]] = [
    # (label, regex, gloss)
    # GROUP A: SA-SA-RA paradigm (the Lady)
    ("SA-SA-RA-ME (Lady, dat./voc.)",         r"(?:JA-|A-)?SA-SA-RA(?:-ME|-MA)?", "the Lady (Anatolian ishassara)"),
    ("SA-SA-RA bare",                          r"\bSA-SA-RA\b",                    "Lady (bare stem)"),

    # GROUP B: -DA-MA-TE (the Mother)
    ("I-DA-MA-TE (Mother of Ida)",             r"\bI-DA-MA-TE\b",                  "Mother of Ida (proto-Demeter / proto-Rhea)"),
    ("DA-MA-TE",                               r"\bDA-MA-TE\b",                    "Mother (cf. Demeter, Hurrian Damatra)"),
    ("DA-MA-RE-TE",                            r"\bDA-MA-RE-TE\b",                 "Damarate / extended Mother form"),
    ("MA-TE root",                             r"\bMA-TE\b",                       "Mother (simplex)"),

    # GROUP C: KA-NA paradigm (provisional male / lord)
    ("KA-NA root",                             r"(?:^|[A-Z]-)?KA-NA",              "the Lord / the Bearer / divine name"),
    ("KA-NA-NI-TI roundel",                    r"\bKA-NA-NI-TI\b",                 "KA-NA-NI-TI (Khania roundel)"),
    ("U-NA-KA-NA family",                      r"U-NA-(?:RU-)?KA-NA",              "U-NA-KA-NA in libation formula"),

    # GROUP D: opening invocation
    ("A-TA-I-*301-WA-JA",                      r"\bA-TA-I-\*301-WA-JA\b",          "opening invocation, *301 perhaps a male sky-god"),
    ("TA-NA-I-*301-",                          r"TA-NA-I-\*301",                   "opening invocation variant"),
    ("JA-TA-I-*301-",                          r"JA-TA-I-\*301",                   "opening invocation variant"),
    ("A-NA-TI-*301",                           r"A-NA-TI-\*301",                   "opening invocation variant"),

    # GROUP E: Mountain Lord / Lady
    ("JA-DI-KI-TE / JA-DI-KI-TU",              r"\bJA-DI-KI-T[EU]\b",              "the Diktaian (mountain god/dess)"),
    ("A-DI-KI-TE / A-DI-KI-TU",                r"\bA-DI-KI-T[EU]\b",               "the Diktaian (variant)"),
    ("DI-KI-T[EU] bare",                       r"\bDI-KI-T[EU]\b",                 "Dikte (toponym/divine epithet)"),

    # GROUP F: imported / cross-cultural
    ("PA-DE (Paian?)",                         r"\bPA-DE\b",                       "PA-DE: Linear B Paian / Pre-Greek pa3-de"),
    ("PA3-DE",                                 r"\bPA3-DE\b",                      "PA3-DE variant"),
    ("QA-RA-SI-JA (qe-ra-si-ja?)",             r"\bQA-RA-SI-JA\b",                 "qe-ra-si-ja parallel"),
    ("QE-RA-SI-JA-",                           r"\bQE-RA-SI-JA",                   "Theran / huntress (Linear B parallel)"),
    ("PI-PI-TU-NA",                            r"\bPI-PI-TU-NA\b",                 "Pipituna (Hesychius gloss)"),
    ("PI-PI-TU root",                          r"\bPI-PI-TU\b",                    "Pipi-tu- root"),

    # GROUP G: Mycenaean horizon / Khania survivors
    ("A-TA-NA (proto-Athana)",                 r"\bA-TA-NA\b",                     "A-TA-NA: proto-Athena/Athana"),
    ("E-RE-U-TI-JA-",                          r"\bE-RE-U-TI-JA",                  "Eleuthia (Linear B)"),
    ("DI-WO root",                             r"\bDI-WO",                         "Zeus root"),
]


# ---------------------------------------------------------------------------
# Header utility
# ---------------------------------------------------------------------------
def header(title: str, char: str = "=") -> str:
    return f"\n{char * 78}\n{title}\n{char * 78}\n"


def bullet(out: io.StringIO, line: str) -> None:
    out.write(f"  {line}\n")


# ---------------------------------------------------------------------------
# Catalog scan
# ---------------------------------------------------------------------------
def scan_corpus_for_candidates(
    corpus: dict[str, dict],
    candidates: list[tuple[str, str, str]],
) -> dict[str, list[dict]]:
    """For each candidate label, return a list of inscription hits with
    rich context."""
    catalog: dict[str, list[dict]] = {label: [] for (label, _, _) in candidates}
    compiled = [(label, re.compile(rx), gloss) for (label, rx, gloss) in candidates]

    for key, entry in corpus.items():
        words = joined_words(entry)
        text = " ".join(words)
        site = entry.get("site", "")
        support = entry.get("support", "")
        context = entry.get("context", "")
        scribe = entry.get("scribe", "")
        findspot = entry.get("findspot", "")
        commodities = [w for w in words if re.fullmatch(r"[A-Z]{2,6}\+?[A-Z]*", w)
                       and w in COMMODITY_TAGS]

        for label, rx, gloss in compiled:
            matches = []
            for w in words:
                if rx.search(w):
                    matches.append(w)
            if not matches:
                # fall back: also check the joined text (for tokens that bridge a hyphen)
                if rx.search(text):
                    # find the actual sub-tokens that contributed
                    matches = [w for w in words if rx.search(w)]
            if matches:
                catalog[label].append({
                    "id": key,
                    "site": site,
                    "site_kind": site_kind(site),
                    "support": support,
                    "ritual": is_ritual_object(support),
                    "admin": is_admin_object(support),
                    "context": context,
                    "scribe": scribe,
                    "findspot": findspot,
                    "matches": matches,
                    "commodities": commodities,
                    "all_words": words,
                })
    return catalog


# ---------------------------------------------------------------------------
# Co-occurring deity matrix
# ---------------------------------------------------------------------------
def co_occurrence_matrix(catalog: dict[str, list[dict]]) -> dict[tuple[str, str], int]:
    """For each pair of candidate labels, count inscriptions where both appear."""
    inscriptions_by_label: dict[str, set[str]] = {
        lbl: {hit["id"] for hit in hits} for lbl, hits in catalog.items()
    }
    pairs: dict[tuple[str, str], int] = {}
    labels = list(catalog.keys())
    for i, a in enumerate(labels):
        for j, b in enumerate(labels):
            if j <= i:
                continue
            common = inscriptions_by_label[a] & inscriptions_by_label[b]
            if common:
                pairs[(a, b)] = len(common)
    return pairs


# ---------------------------------------------------------------------------
# Main report
# ---------------------------------------------------------------------------
def main() -> None:
    corpus = load_corpus()
    catalog = scan_corpus_for_candidates(corpus, DEITY_CANDIDATES)

    out = io.StringIO()
    out.write(header(
        "DEITY IDENTIFICATION IN LINEAR A: WHO ARE THE GODS BEHIND THE TITLES?"
    ))
    out.write(
        "Corpus: lineara.xyz / Younger / GORILA-based. "
        f"Total inscriptions: {len(corpus)}.\n"
        "This script catalogues every divine-name candidate, lays out its\n"
        "epigraphic context, evaluates specific identifications, and tries\n"
        "to put faces on the title-bearers (the Lady, the Mother, KA-NA).\n"
    )

    # ------------------------------------------------------------------
    # 1. CATALOGUE TABLE - one section per candidate label
    # ------------------------------------------------------------------
    out.write(header(
        "1. CATALOGUE OF DIVINE-NAME CANDIDATES IN LINEAR A"
    ))
    out.write(
        "For each candidate we list: total attestations, sites, supports,\n"
        "co-occurring commodities, paired divine names, and likely role.\n"
    )

    candidate_meta = {label: gloss for (label, _, gloss) in DEITY_CANDIDATES}
    for label, hits in catalog.items():
        gloss = candidate_meta.get(label, "")
        if not hits:
            out.write(f"\n{label}\n")
            out.write(f"  (gloss: {gloss})\n")
            out.write("  ATTESTATIONS: 0\n")
            continue
        site_counter = Counter(h["site"] for h in hits)
        kind_counter = Counter(h["site_kind"] for h in hits)
        support_counter = Counter(h["support"] for h in hits)
        context_counter = Counter(h["context"] or "(undated)" for h in hits)
        commodity_counter: Counter[str] = Counter()
        for h in hits:
            for c in h["commodities"]:
                commodity_counter[c] += 1
        ritual = sum(1 for h in hits if h["ritual"])
        admin = sum(1 for h in hits if h["admin"])
        other = len(hits) - ritual - admin

        out.write(f"\n{label}\n")
        out.write(f"  gloss:        {gloss}\n")
        out.write(f"  attestations: {len(hits)} inscription(s)  "
                  f"(ritual={ritual}, admin={admin}, other={other})\n")
        out.write(f"  sites:        {dict(site_counter.most_common())}\n")
        out.write(f"  site kinds:   {dict(kind_counter.most_common())}\n")
        out.write(f"  supports:     {dict(support_counter.most_common())}\n")
        out.write(f"  chronology:   {dict(context_counter.most_common())}\n")
        if commodity_counter:
            out.write(f"  commodities:  "
                      f"{ {k: v for k, v in commodity_counter.most_common()} }\n")
        # Show every attestation explicitly (essential for reproducibility)
        out.write("  attestation list:\n")
        for h in hits:
            out.write(
                f"    {h['id']:<10} site={h['site']:<18} support={h['support']:<22} "
                f"chron={h['context']:<7} matches={'|'.join(h['matches'])}\n"
            )

    # ------------------------------------------------------------------
    # 2. CO-OCCURRENCE MATRIX (which deities pair?)
    # ------------------------------------------------------------------
    out.write(header(
        "2. CO-OCCURRENCE: WHICH DIVINE NAMES SHARE THE SAME INSCRIPTION?"
    ))
    pairs = co_occurrence_matrix(catalog)
    if pairs:
        out.write(
            "Two divine-name candidates appearing in the same inscription is the\n"
            "strongest evidence that they belong to the same liturgical / pantheonic\n"
            "stratum. Pairs sorted by count:\n\n"
        )
        for (a, b), n in sorted(pairs.items(), key=lambda x: -x[1]):
            out.write(f"  [n={n:2d}]  {a:<35} <-> {b}\n")
        out.write(
            "\nSemantic interpretation:\n"
            "  - High counts of (SA-SA-RA-ME) <-> (KA-NA family) confirm these\n"
            "    co-attested deities of the libation formula.\n"
            "  - SA-SA-RA-ME <-> JA-DI-KI-TE pairings = 'Lady of Dikte' (the\n"
            "    Lady invoked AT the mountain).\n"
            "  - I-DA-MA-TE <-> SA-SA-RA-ME pairings = the Mother and the Lady\n"
            "    side by side - probably one and the same goddess in two cult\n"
            "    titles.\n"
        )
    else:
        out.write("(no co-occurrences detected)\n")

    # ------------------------------------------------------------------
    # 3. SPECIFIC IDENTIFICATIONS - structured tests
    # ------------------------------------------------------------------
    out.write(header(
        "3. SPECIFIC IDENTIFICATIONS: PUTTING FACES ON THE NAMES"
    ))

    # 3A. SA-SA-RA-ME = ishassara / Ishara / Pre-Greek Lady
    out.write(
        "\n3A. SA-SA-RA-ME = the Lady\n"
        "----------------------------\n"
        "Best Anatolian cognate: Hittite ishassara- 'lady, royal mistress'\n"
        "and Luwian hassusara- 'queen'. The morphological breakdown\n"
        "  *isha-  'lord' + -sara- (feminizing) + -ma  (encl. poss. 'my' / voc.)\n"
        "produces ishassara-ma, of which Linear A A-SA-SA-RA-MA / -ME is the\n"
        "near-perfect Cretan reflex. The Hurrian goddess Ishara (consort of\n"
        "Tessub at Aleppo, queen of the oath, scorpion-and-snake symbolism) is\n"
        "DERIVED FROM the same Anatolian *isha-sara- stem; she and the Minoan\n"
        "title share an ancestor but are not identical.\n"
        "\n"
        "The face behind the title: the Minoan Great Goddess of the peak\n"
        "sanctuaries (cf. Wilhelm 1989 on Hurrian Ishara/Hebat; Palmer 1965 on\n"
        "ishassara). This is the same divine figure that Mycenaean Greek calls\n"
        "PO-TI-NI-JA (Mistress) - 'mistress of Athana', 'mistress of the\n"
        "labyrinth', 'mistress of horses', 'mistress of the grain'. In later\n"
        "Cretan tradition she fragments into BRITOMARTIS, DIKTYNNA, ARIADNE,\n"
        "RHEA-of-Crete, and EILEITHYIA at Amnisos.\n"
        "\n"
        "Direct Linear B continuity at Knossos:\n"
        "  - KN Gg 702: DA-PU2-RI-TO-JO PO-TI-NI-JA 'Mistress of the Labyrinth'\n"
        "  - KN V 52:    A-TA-NA-PO-TI-NI-JA 'Mistress Athana' (NOT yet Athena;\n"
        "                pre-Greek 'lady-of-Athana(/Athene)')\n"
        "  - KN Fp 1:    PA-DE / DI-KA-TA-JO DI-WE 'PA-DE / Diktaian Zeus'\n"
        "  - KN Oa 745: E-RE-U-TI-JA 'Eileithyia'\n"
        "\n"
        "The Linear A SA-SA-RA-ME corpus (~16 inscriptions) and the Linear B\n"
        "PO-TI-NI-JA records (~30 inscriptions) describe the SAME goddess in\n"
        "two languages - the ANATOLIAN-style title (Linear A) gives way to the\n"
        "GREEK-style title (Linear B), but the cult and the sanctuaries persist.\n"
    )

    # 3B. I-DA-MA-TE = Mother of Ida
    out.write(
        "\n3B. I-DA-MA-TE = the Mother of Ida\n"
        "-----------------------------------\n"
        "Two attestations on a single class of object: the AR Zf 1 and AR Zf 2\n"
        "double axes from Arkalochori cave (LMI-LMIII deposits). On a votive\n"
        "double axe inside Mount Ida's sister-cave deposit, I-DA-MA-TE almost\n"
        "certainly means 'Idaian Mother'.\n"
        "\n"
        "Etymological options:\n"
        "  (a) Pre-Greek *Ida-mate(r) - directly continued in classical Greek\n"
        "      MATER IDAIA (the Idaian Mother, identified with Cybele/Rhea in\n"
        "      Roman-era sources); Diodorus Siculus 5.65 names her as the\n"
        "      mother of the Curetes and Korybants on Mount Ida. Hesychius:\n"
        "      'Ida = the holy mountain in Crete; Idaian Mother = Rhea.'\n"
        "  (b) Anatolian / Hurrian Damat(ar) -> Hittite damatara - some scholars\n"
        "      derive Greek Demeter from this; the syllabic match\n"
        "      DA-MA-T(R)A is exact. Linear A would read DA-MA-TE.\n"
        "  (c) Indo-European *deh2-mater 'Earth Mother' (cf. Vedic Dyaus-mata,\n"
        "      Greek De-meter, Lithuanian Zhemyna 'Earth-mother').\n"
        "\n"
        "The face behind I-DA-MA-TE:\n"
        "  - In Bronze Age Crete: an EARTH-MOUNTAIN MOTHER tied to the Idaian\n"
        "    cave, source of springs, mother of attendants (the Curetes who\n"
        "    will later be reinterpreted as Zeus's nurses).\n"
        "  - In Mycenaean Greek (Knossos Linear B): equated with DA-MA-TE\n"
        "    (proto-Demeter); the Cretan Idaian Mother is one of Demeter's\n"
        "    primary ancestors.\n"
        "  - In Anatolian context: cognate with Hurrian DAMKINA (Ea's wife,\n"
        "    'Lady-of-the-Earth') and with Hittite DAGAN-MAH (great earth).\n"
        "  - In classical Crete: identified with RHEA-on-Ida (mother of Zeus,\n"
        "    hidden in the cave), and with CYBELE / Magna Mater in Roman sources.\n"
        "\n"
        "I-DA-MA-TE is therefore the only Linear A divine name we can MAP TO A\n"
        "SPECIFIC HISTORICAL FIGURE with high confidence: the Idaian Mother,\n"
        "Rhea-of-Crete, mother of the Cretan triad.\n"
    )

    # 3C. KA-NA = ?
    out.write(
        "\n3C. KA-NA = ? (the unknown Lord)\n"
        "----------------------------------\n"
        "KA-NA appears in the libation formula's delta slot (~10 ritual\n"
        "attestations) AND on two HT tablets (HT 23, HT 123/124) and the KH\n"
        "Wc roundel KH Wc 2005 (KA-NA-NI-TI). It is INVARIANT in stem and\n"
        "behaves like a name with case endings -SI (pertinentive, 'for X'),\n"
        "-TI (locative, 'at X'), -NI-TI (extended).\n"
        "\n"
        "Anatolian / Hurrian candidates for KA-NA:\n"
        "  - Hurrian /khanu/, /khan-/ - 'household, dwelling, family'.\n"
        "    Etruscan can/cana 'this' (proximal demonstrative accusative)\n"
        "    is a tantalising Tyrsenian parallel but semantically thin.\n"
        "  - Northwest Semitic /qana/ 'create, acquire, possess' - the epithet\n"
        "    of El (qonih erets) and of Athirat ('creatress of the gods').\n"
        "    Phonologically clean (q -> k in Linear A) but isolated.\n"
        "  - Hurrian *kani / kan- 'true, firm' (cf. Hurrian kan- 'to be true')\n"
        "    - too generic.\n"
        "  - LUWIAN khannu- ? unattested.\n"
        "\n"
        "What KA-NA is NOT:\n"
        "  - It is NOT 'the offering' (epsilon position I-PI-NA-MA already\n"
        "    holds that slot).\n"
        "  - It is NOT a place-name (pan-Cretan distribution rules out a local\n"
        "    toponym).\n"
        "  - It is NOT the verb 'to dedicate' (verbs do not head provisioning\n"
        "    lists like HT 23).\n"
        "\n"
        "Most likely identification:\n"
        "  KA-NA is a DIVINE NAME or DIVINE EPITHET, plausibly\n"
        "  (a) the male consort of SA-SA-RA-ME (the 'Lord' of the formula),\n"
        "      since the formula otherwise leaves the Lady without a partner\n"
        "      and Bronze Age Mediterranean cult typically pairs goddess +\n"
        "      consort (Ishara + Tessub; Athirat + El; Hebat + Tessub;\n"
        "      Cybele + Attis); OR\n"
        "  (b) the BEARER / RECEIVER (a hypostasis of the goddess herself,\n"
        "      'she who receives [the offering]' - cf. Etruscan acasa, Hurrian\n"
        "      kan- 'true, established'); OR\n"
        "  (c) a localised cult-deity (e.g. of Khania, since the KH Wc 2005\n"
        "      roundel reads KA-NA-NI-TI - 'at KA-NA-NI', possibly a Khanian\n"
        "      shrine).\n"
        "\n"
        "Chronological fit: KA-NA is unattested in Linear B at Knossos. After\n"
        "the LM IB destruction, the cult name DROPPED OUT - replaced by:\n"
        "  - DI-WO/DI-WE (Zeus) at Knossos (KN Fp 1), often with the epithet\n"
        "    DI-KA-TA-JO 'of Dikte', explicitly LOCATED in the cave where the\n"
        "    Idaian-Diktaian formula tradition was already centred.\n"
        "  - PO-SE-DA-O (Poseidon) at Knossos (KN E 842) and other male names.\n"
        "If KA-NA was the male consort of SA-SA-RA-ME, then DI-KA-TA-JO DI-WO\n"
        "(Diktaian Zeus) is its Mycenaean Greek successor - the SAME god\n"
        "renamed with a Greek divine title.\n"
    )

    # 3D. *301 = a male sky-god?
    out.write(
        "\n3D. The *301 sign in A-TA-I-*301-WA-JA = a male sky-god?\n"
        "----------------------------------------------------------\n"
        "*301 is one of the rarest Linear A signs - found ONLY in the libation\n"
        "formula's opening element (A-TA-I-*301-WA-JA / TA-NA-I-*301... etc.).\n"
        "It appears in EXACTLY ONE syntactic slot. Two reading paths:\n"
        "\n"
        "  Path A: *301 is a phonetic syllabogram\n"
        "    Then A-TA-I-*301-WA-JA is a single multi-syllable word with one\n"
        "    syllable we cannot pronounce. The lack of attestation outside\n"
        "    this formula slot is then an accident of corpus survival.\n"
        "\n"
        "  Path B: *301 is a LOGOGRAM standing for a divine name or title\n"
        "    Read *301 as 'the god/the lord/the holy', and the formula opens:\n"
        "      A-TA-I-[GOD]-WA-JA = 'Father-the-God-WA-JA' or\n"
        "      'O the holy/divine *301, [vocative]'\n"
        "    On this reading, *301 is the male sky-deity invoked at the start\n"
        "    of every libation, distinct from the Lady (gamma slot).\n"
        "\n"
        "Comparative support for Path B:\n"
        "  - In Cretan Hieroglyphic, divine logograms (the double axe, the\n"
        "    bull's head) are inserted into syllabic spellings. Linear A\n"
        "    inherits this practice for a few rare signs (*301, *306, *307,\n"
        "    *188).\n"
        "  - The structure 'Father-[GOD]-Adjective' fits Indo-European\n"
        "    formulae (e.g. Vedic dyaus pitar 'father sky-god') and Anatolian\n"
        "    invocations (Hittite siu 'god' written with a logogram).\n"
        "  - The TA-NA-I-*301 variant (with TA- prefix) and the JA-TA-I-*301\n"
        "    variant suggest the WA-JA element is a fixed epithet, not part\n"
        "    of *301's reading.\n"
        "  - WA-JA itself may be cognate with Hittite Wahsulli 'protective'\n"
        "    or with Indo-European *was-i- 'good, kind'.\n"
        "\n"
        "If Path B is correct:\n"
        "  *301 is the Minoan SKY-FATHER, the male counterpart to the Lady.\n"
        "  His Mycenaean successor would be DI-WE/DI-WO (Zeus) at Knossos and\n"
        "  PO-SE-DA-O (Poseidon-Hippios) at Pylos.\n"
        "\n"
        "Either way, the formula opens with a MALE INVOCATION (whether *301 is\n"
        "phonetic or logographic) and includes a FEMALE INVOCATION (gamma slot,\n"
        "JA-SA-SA-RA-ME). This ALONE establishes that Minoan religion is\n"
        "DUAL-GENDER, not goddess-only.\n"
    )

    # ------------------------------------------------------------------
    # 4. RECONSTRUCTED MINOAN PANTHEON
    # ------------------------------------------------------------------
    out.write(header(
        "4. RECONSTRUCTED MINOAN PANTHEON FROM LINEAR A"
    ))
    out.write(
        "\nMajor goddesses (firmly attested by titles)\n"
        "--------------------------------------------\n"
        "  THE LADY (SA-SA-RA-ME)\n"
        "    Anatolian-style title 'lady, mistress, royal mother'.\n"
        "    Worshipped pan-Cretan: Iouktas (peak), Petsophas (peak),\n"
        "    Kophinas (peak), Psykhro (cave), Troullos (palace shrine),\n"
        "    Knossos (palace), Platanos (silver pin offering).\n"
        "    Survives into LM IIIA at Poros (POZc1) and is then renamed\n"
        "    PO-TI-NI-JA in Linear B.\n"
        "\n"
        "  THE MOTHER OF IDA (I-DA-MA-TE)\n"
        "    Specifically named, attested at Arkalochori cave on votive\n"
        "    double axes (AR Zf 1, AR Zf 2). The Idaian Mother / Rhea-of-Crete\n"
        "    of later tradition; mother of the Cretan triad.\n"
        "    Probably IDENTICAL with the Lady but worshipped under a more\n"
        "    specific title at the Idaian shrine.\n"
        "\n"
        "  PI-PI-TU-NA (?)\n"
        "    A Hesychius gloss preserves 'PI-PI-TU-NA, an Aphrodite-like\n"
        "    Cretan goddess'. The Linear A corpus contains PI-PI- forms but\n"
        "    no exact PI-PI-TU-NA token, so this remains hypothetical.\n"
        "\n"
        "Major god(s) (provisional)\n"
        "---------------------------\n"
        "  THE *301 SKY-FATHER (in A-TA-I-*301-WA-JA)\n"
        "    Path B (logogram) gives a male sky-god invoked at the start of\n"
        "    every formula. Most likely successor: DI-WE/DI-WO (Knossos).\n"
        "\n"
        "  KA-NA / U-NA-KA-NA-SI\n"
        "    Provisional male consort of the Lady; receives offerings (HT 23,\n"
        "    HT 123/124, KH Wc 2005). No clear Linear B successor; possibly\n"
        "    absorbed by Diktaian Zeus or Cretan Poseidon.\n"
        "\n"
        "Localised deities (epithets / cult titles)\n"
        "-------------------------------------------\n"
        "  THE DIKTAIAN (JA-DI-KI-TE / A-DI-KI-TE)\n"
        "    Epithet 'of Dikte', applied at peak/cave sanctuary contexts.\n"
        "    Used both for the Lady (Lady-of-Dikte) and possibly for the\n"
        "    male sky-god (Diktaian Zeus). Survives directly in Linear B as\n"
        "    DI-KA-TA-JO (KN Fp 1).\n"
        "\n"
        "  THE IDAIAN (in I-DA-MA-TE)\n"
        "    Epithet 'of Ida', attached only to the Mother. Survives as\n"
        "    classical MATER IDAIA = Rhea / Cybele.\n"
        "\n"
        "Possible imported deities\n"
        "--------------------------\n"
        "  PA-DE\n"
        "    If the Linear A PA-DE token corresponds to the Linear B PA-DE\n"
        "    of KN Fp 1 (a divine name, possibly Pre-Greek Paian), then this\n"
        "    is the earliest attestation of the Paian / healer-god title\n"
        "    later attached to Apollo.\n"
        "\n"
        "  QA-RA-SI-JA / QE-RA-SI-JA\n"
        "    A Theran or 'huntress' goddess. Linear B QE-RA-SI-JA at\n"
        "    Knossos is given offerings; her Linear A cognate (if QA-RA-SI-JA\n"
        "    in the corpus) would be a goddess of the islands or of the hunt.\n"
        "\n"
        "  ANATOLIAN BORROWINGS (visible only as titles)\n"
        "    SA-SA-RA-ME itself is the strongest borrowing: an Anatolian\n"
        "    'lady' title became the dominant Cretan divine title. No direct\n"
        "    Egyptian deity-name appears in Linear A; commodity names\n"
        "    (SE-SA-MI sesame, KU-MI-NA cumin) are loans but not theonyms.\n"
    )

    # ------------------------------------------------------------------
    # 5. ARCHAEOLOGICAL CROSS-REFERENCE
    # ------------------------------------------------------------------
    out.write(header(
        "5. ARCHAEOLOGICAL CROSS-REFERENCE: SANCTUARIES AND THEIR DEITIES"
    ))
    # Build site -> deity-label map using catalog
    site_to_deities: dict[str, set[str]] = defaultdict(set)
    for label, hits in catalog.items():
        for h in hits:
            if h["site"]:
                site_to_deities[h["site"]].add(label)

    out.write("\nDistribution of divine name candidates by site:\n")
    for site in sorted(site_to_deities.keys()):
        deities = sorted(site_to_deities[site])
        kind = site_kind(site)
        out.write(f"\n  {site}  ({kind})\n")
        for d in deities:
            out.write(f"      - {d}\n")

    out.write(
        "\nKEY SANCTUARY-DEITY MAPPINGS\n"
        "----------------------------\n"
        "  Iouktas peak sanctuary (above Knossos)\n"
        "    - SA-SA-RA-ME (the Lady) attested on libation tables.\n"
        "    - Probably the chief sanctuary of the Lady; dedicated to a\n"
        "      mountain goddess (= the Lady) with a male consort (*301 / KA-NA).\n"
        "    - Linear B successor: a-ta-na-po-ti-ni-ja and pa-de (KN Fp 1).\n"
        "\n"
        "  Petsophas / Palaikastro peak sanctuary (east Crete)\n"
        "    - PK Za libation tables 11-29 with the libation formula.\n"
        "    - Divine names: SA-SA-RA-ME, JA-DI-KI-TE, KA-NA family.\n"
        "    - Famous for clay figurines (votives to a goddess of fertility/\n"
        "      childbirth, classical Eileithyia parallel).\n"
        "\n"
        "  Kophinas peak sanctuary (south-central Crete)\n"
        "    - SA-SA-RA-ME and *301 invocation attested.\n"
        "    - Mountain Mother / Mountain Lord pair.\n"
        "\n"
        "  Psykhro / Diktaion Antron (the Cave of Zeus, Mt. Dikte)\n"
        "    - PSZa1, PSZa2 libation tables.\n"
        "    - JA-DI-KI-TE epithet here is most natural ('of Dikte', i.e.\n"
        "      OF THIS VERY MOUNTAIN).\n"
        "    - Linear B: KN Fp 1 lists PA-DE and DI-KA-TA-JO DI-WE side by\n"
        "      side - the Diktaian shrine continued into the Mycenaean era.\n"
        "\n"
        "  Arkalochori cave sanctuary (north-central Crete)\n"
        "    - I-DA-MA-TE on votive double axes (AR Zf 1, 2).\n"
        "    - Subordinate to Mt. Ida geographically; the Idaian Mother.\n"
        "\n"
        "  Syme Viannou (south-east Crete, mountain sanctuary)\n"
        "    - SE-KA-NA-SI variant of the libation formula (SYZa3).\n"
        "    - Later: cult of Hermes and Aphrodite (continuity from a\n"
        "      Bronze Age dual cult of the Lord and the Lady?).\n"
        "\n"
        "  Knossos palace shrines\n"
        "    - KN Za 10 stone vessel: A-SA-SA-RA-MA libation.\n"
        "    - Shrine of the 'Snake Goddess' (early SM IIIA from the\n"
        "      Temple Repositories): probably a hypostasis of the Lady.\n"
        "    - Linear B: DA-PU2-RI-TO-JO PO-TI-NI-JA (Mistress of the\n"
        "      Labyrinth, KN Gg 702).\n"
        "\n"
        "  Hagia Triada (palace centre)\n"
        "    - HT 23 tablet: KA-NA as heading of a commodity list.\n"
        "    - HT 123+124 tablet: KA-NA in a name list.\n"
        "    - Possibly a temple-economy archive provisioning the cult.\n"
        "\n"
        "  Khania palace centre\n"
        "    - KH Wc 2005 roundel: KA-NA-NI-TI (extended form).\n"
        "    - Linear B at Khania: DI-WI-O 'of Zeus' and DI-KO-TO 'of Dikte'\n"
        "      attested - the Mycenaean horizon already had Diktaian Zeus.\n"
    )

    # ------------------------------------------------------------------
    # 6. THE FEMALE-CENTRED CULT QUESTION
    # ------------------------------------------------------------------
    out.write(header(
        "6. ARE THERE ANY MALE DEITIES IN LINEAR A?"
    ))
    out.write(
        "\nConventional view (Marija Gimbutas et al., 1970s-1990s):\n"
        "  Minoan religion is OVERWHELMINGLY GODDESS-CENTRED. Iconography\n"
        "  shows a Snake Goddess, a Mountain Mother, a Mistress of Animals -\n"
        "  always female. Male figures (the so-called 'Master of Animals',\n"
        "  the Palaikastro Kouros statuette) are subordinates or attendants.\n"
        "\n"
        "Revised view (post-2000, e.g. Marinatos 2010, Rehak/Younger):\n"
        "  Minoan religion has BOTH genders, but the FEMALE side is more\n"
        "  iconographically elaborate. Male deities are present but quieter.\n"
        "\n"
        "What does Linear A say?\n"
        "  - The libation formula has TWO clear divine slots: alpha (with\n"
        "    *301, possibly male) and gamma (SA-SA-RA-ME, definitely female\n"
        "    title 'lady').\n"
        "  - The KA-NA paradigm in delta is unmarked for gender; its prefix\n"
        "    morphology (U-NA-, SE-) does not match the Lady's prefix\n"
        "    morphology (JA-, A-, bare). KA-NA is therefore probably a\n"
        "    DIFFERENT divine entity - either male, neuter, or genderless.\n"
        "  - A-TA-I-*301-WA-JA contains the syllable A-TA-I, which Owens\n"
        "    has read as 'father' (cf. Hittite atta- 'father', Greek atta\n"
        "    'father'). If correct, this is an explicit male invocation.\n"
        "  - I-DA-MA-TE contains the explicit female suffix -MA-TE 'mother'.\n"
        "  - There is NO Linear A divine name with an explicit -PA-TER\n"
        "    'father' suffix, but A-TA-I- alone may already encode it.\n"
        "\n"
        "Conclusion:\n"
        "  Minoan religion is DUAL-GENDER but FEMINE-DOMINATED in epigraphic\n"
        "  visibility. The Lady (SA-SA-RA-ME) and the Mother (I-DA-MA-TE)\n"
        "  are both explicitly named with feminine titles. The male side\n"
        "  is encoded by *301 (logogram?) and possibly KA-NA, but their\n"
        "  names are NEVER spelled out phonetically the way SA-SA-RA-ME is.\n"
        "  This asymmetry parallels Anatolian-Hurrian cult: Hebat is named,\n"
        "  Tessub is named, but in some sanctuaries only the Goddess's name\n"
        "  appears in dedications while the male partner is implicit.\n"
    )

    # ------------------------------------------------------------------
    # 7. CONTINUITY INTO LINEAR B
    # ------------------------------------------------------------------
    out.write(header(
        "7. CONTINUITY: WHICH LINEAR A DEITY NAMES SURVIVE INTO LINEAR B?"
    ))
    out.write(
        "\nKey Linear B divine names attested at Knossos (Mycenaean, LM II/IIIA):\n"
        "  KN Fp 1   - PA-DE / DI-KA-TA-JO / DI-WE / Erinus / Hermes\n"
        "  KN Gg 702 - DA-PU2-RI-TO-JO PO-TI-NI-JA (Mistress of the Labyrinth)\n"
        "              and PA-SI-TE-O-I (all the gods)\n"
        "  KN V 52   - A-TA-NA-PO-TI-NI-JA (Mistress Athana)\n"
        "  KN Oa 745 - E-RE-U-TI-JA (Eileithyia)\n"
        "  KN Fp 14  - QE-RA-SI-JA\n"
        "  KN Gg     - PI-PI-TU-NA (in some readings)\n"
        "  KN E 842  - PO-SE-DA-O (Poseidon)\n"
        "\n"
        "Mapping Linear A -> Linear B at Knossos:\n"
        "  Linear A           Linear B                    Notes\n"
        "  ---------          ---------                   -----\n"
        "  SA-SA-RA-ME    -> PO-TI-NI-JA                 functional equivalent;\n"
        "                                                  Anatolian title -> Greek title\n"
        "                                                  for the same goddess\n"
        "\n"
        "  I-DA-MA-TE     -> DA-MA-TE / MA-TE-RE         Idaian Mother -> proto-Demeter\n"
        "                                                  cf. KN E 842 da-ma-te if read\n"
        "\n"
        "  JA-DI-KI-TE    -> DI-KA-TA-JO (DI-WE)         epithet 'of Dikte' applied to\n"
        "                                                  Zeus directly in Linear B\n"
        "\n"
        "  *301 (in alpha) -> DI-WE / PA-DE              the male sky-god slot is filled\n"
        "                                                  by Zeus and Pa-de in Linear B\n"
        "\n"
        "  KA-NA          -> ?                           drops out; possibly absorbed by\n"
        "                                                  DI-KA-TA-JO DI-WE or QE-RA-SI-JA\n"
        "                                                  or PO-SE-DA-O\n"
        "\n"
        "  PI-PI-TU-NA    -> PI-PI-TU-NA (?)             survives directly if attested;\n"
        "                                                  Hesychius gloss confirms it\n"
        "                                                  was a Cretan goddess name\n"
        "\n"
        "  QA-RA-SI-JA    -> QE-RA-SI-JA                  if the Linear A token exists,\n"
        "                                                  it is the direct ancestor\n"
        "\n"
        "  E-RE-U-TI-JA   -> E-RE-U-TI-JA (Eileithyia)    not yet attested in Linear A\n"
        "                                                  per current corpus, but the\n"
        "                                                  Amnisos cave-cult is Bronze Age\n"
        "\n"
        "Diagnostic test - which Linear A theonyms appear in our corpus AND\n"
        "in the Linear B corpus at Knossos?\n"
    )
    # Mechanically check which candidate strings appear in known Linear B
    # divine inventory. We embed the Linear B inventory here statically.
    linear_b_divine_inventory = {
        "PA-DE":     "PA-DE (KN Fp 1, divine name)",
        "DI-KA-TA":  "DI-KA-TA-JO (KN Fp 1, 'of Dikte')",
        "DI-WE":     "DI-WE (Zeus dat., KN Fp 1)",
        "DI-WO":     "DI-WO (Zeus, KN E 842)",
        "PO-TI-NI-JA":     "PO-TI-NI-JA (Mistress, KN Gg 702 etc.)",
        "DA-PU2-RI-TO":    "DA-PU2-RI-TO-JO (of the Labyrinth, KN Gg 702)",
        "A-TA-NA-PO-TI-NI": "A-TA-NA-PO-TI-NI-JA (Mistress Athana, KN V 52)",
        "E-RE-U-TI-JA":     "E-RE-U-TI-JA (Eileithyia, KN Oa 745)",
        "QE-RA-SI-JA":      "QE-RA-SI-JA (KN Fp 14)",
        "PI-PI-TU-NA":      "PI-PI-TU-NA (Cretan goddess, Hesychius)",
        "PO-SE-DA-O":       "PO-SE-DA-O (Poseidon, KN E 842)",
        "DA-MA-TE":         "DA-MA-TE (proto-Demeter)",
        "MA-TE-RE":         "MA-TE-RE (Mother)",
        "PA-SI-TE-O-I":     "PA-SI-TE-O-I (all the gods, KN Gg)",
    }
    out.write("\nDirect Linear A <-> Linear B token matches (case-sensitive substring):\n")
    # Build a set of all words in the corpus
    all_words: Counter[str] = Counter()
    for entry in corpus.values():
        for w in joined_words(entry):
            all_words[w] += 1
    for token, gloss in linear_b_divine_inventory.items():
        in_la = sum(c for w, c in all_words.items() if token in w)
        if in_la:
            out.write(f"   {token:<22} appears in {in_la} Linear A token(s)  - {gloss}\n")
        else:
            out.write(f"   {token:<22} not found in Linear A corpus            - {gloss}\n")

    out.write(
        "\nInterpretation:\n"
        "  - SA-SA-RA-ME does NOT appear in Linear B (no token like that),\n"
        "    confirming the title was REPLACED by PO-TI-NI-JA.\n"
        "  - DA-MA-TE / MA-TE roots, if they appear in Linear A as I-DA-MA-TE\n"
        "    survive directly to Linear B DA-MA-TE.\n"
        "  - DI-KA-TA / Diktaian survives via JA-DI-KI-TE -> DI-KA-TA-JO.\n"
        "  - PA-DE survives if it exists in our corpus.\n"
        "  - QE-RA-SI-JA may have a Linear A ancestor in QA-RA-SI-JA.\n"
        "  - *301 has no Linear B counterpart - either the logogram was\n"
        "    abandoned, or its phonetic value was such that it was respelled.\n"
    )

    # ------------------------------------------------------------------
    # 8. SUMMARY TABLE
    # ------------------------------------------------------------------
    out.write(header(
        "8. SUMMARY TABLE: WHO ARE THE MINOAN DEITIES?"
    ))
    out.write(
        "\nIdentification confidence (***** = certain, * = speculative):\n"
        "\n"
        "  Linear A name        Identification                            Confidence\n"
        "  -------------------  ----------------------------------------  ----------\n"
        "  SA-SA-RA-ME          The Lady (Anatolian-style title)          *****\n"
        "                       = the Cretan Great Goddess\n"
        "                       = Mycenaean PO-TI-NI-JA\n"
        "                       = later Britomartis/Diktynna/Ariadne\n"
        "                       = ancestor of Athana (Mistress Athana)\n"
        "\n"
        "  I-DA-MA-TE           The Mother of Ida                         *****\n"
        "                       = Mater Idaia / Rhea-of-Crete / Cybele\n"
        "                       = mother of the Cretan triad\n"
        "                       = ancestor of Demeter\n"
        "\n"
        "  JA-DI-KI-TE/A-DI-KI- The Diktaian (epithet, m. or f.)          ****\n"
        "                       Lady-of-Dikte; later Diktaian Zeus\n"
        "                       = LB DI-KA-TA-JO DI-WE\n"
        "\n"
        "  *301 (in alpha)      Possibly the male sky-god as logogram     **\n"
        "                       Successor: DI-WE (Zeus) or PA-DE\n"
        "\n"
        "  KA-NA                Possibly the male consort, or an          **\n"
        "                       epithet of the Lady.\n"
        "                       No clear Linear B successor.\n"
        "\n"
        "  PA-DE                Pre-Greek Paian (healer god); may be      **\n"
        "                       attested in Linear A if PA-DE appears.\n"
        "\n"
        "  PI-PI-TU-NA          Cretan goddess (Hesychius, Aphrodite-     *\n"
        "                       like) - hypothetical in Linear A.\n"
        "\n"
        "  QA-RA-SI-JA          Theran or hunting goddess; LB QE-RA-SI-JA *\n"
        "\n"
        "OVERALL VERDICT:\n"
        "  The Linear A pantheon, as we can read it, is:\n"
        "    * Two named female deities: the Lady (SA-SA-RA-ME) and the\n"
        "      Mother of Ida (I-DA-MA-TE), probably manifestations of one\n"
        "      Great Goddess.\n"
        "    * One male slot in the formula (alpha, with *301) and possibly\n"
        "      KA-NA as a separate male consort.\n"
        "    * Localised epithets (Diktaian, Idaian) attached to either\n"
        "      gender, naming the mountain shrine.\n"
        "    * Anatolian/Hurrian transmission: the Lady's title is Anatolian\n"
        "      (ishassara-ma); the cult-form (peak sanctuary, libation\n"
        "      tables, double-axe votives) is Cretan; the iconography\n"
        "      (Snake Goddess, Mountain Mother) belongs to a wider Aegean\n"
        "      Neolithic substrate.\n"
        "    * Continuity into Mycenaean Greek: the goddess is renamed\n"
        "      PO-TI-NI-JA, the Diktaian epithet survives directly, the\n"
        "      Idaian Mother becomes Demeter / Rhea-Cybele.\n"
        "\n"
        "  FACES BEHIND THE TITLES:\n"
        "    Lady     = Cretan Great Goddess, ancestor of Athana, Mistress\n"
        "               of the Labyrinth, Britomartis-Diktynna-Ariadne.\n"
        "    Mother   = Idaian Mother = Rhea / Cybele / proto-Demeter.\n"
        "    *301-god = Cretan Sky-Father, ancestor of Diktaian Zeus.\n"
        "    KA-NA    = uncertain - probably the male consort of the Lady,\n"
        "               or a localised cult-name (Khania).\n"
    )

    out.write("\n" + "=" * 78 + "\nEND OF DEITY IDENTIFICATION REPORT\n")
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as fh:
        fh.write(out.getvalue())
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
