"""
R202 - Type D structural commonality test.

Context: R178 + R200 + R201 establish a sample-of-three Type D pattern:
  - Mycenaean (IE) adopts Cretan/Pre-Greek (non-IE) religious vocabulary
  - Hittite (IE)   adopts Hattic (non-IE)     religious vocabulary
  - Akkadian (Sem) adopts Sumerian (isolate)  religious vocabulary

Type D = IE/Semitic incoming elite adopts non-IE substrate religion
for prestige, with NO interpretatio-Graeca-style mapping to native gods.

Question: is there a deeper STRUCTURAL prerequisite that makes Type D
possible, beyond just "non-IE substrate exists"?

Hypotheses tested:
  H1 Palatial cult       - state religion in palace/temple complex
  H2 Divine kingship     - king is religious mediator
  H3 Literate bureaucracy- substrate has writing
  H4 Neolithic horizon   - substrate is in oldest-farming-center

Output: hypothesis-by-hypothesis truth table, common-factor verdict,
predicted other Type D candidates.

Stdlib only. N=3 so we are honest about non-falsifiability.
"""

from __future__ import annotations
import sys
import io

# Force UTF-8 stdout regardless of console codepage (Windows safety).
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# 1. Encode the three Type D cases as structural-attribute records.
# ---------------------------------------------------------------------------

# Score legend:
#   YES      = clearly attested
#   PARTIAL  = partly attested / disputed
#   NO       = clearly absent

CASES = [
    {
        "name": "LA -> LB (R178)",
        "incoming": "Mycenaean Greek (IE)",
        "substrate": "Pre-Greek / Cretan (non-IE)",
        "H1_palatial_cult": {
            "score": "YES",
            "cite": (
                "Knossos/Phaistos/Malia/Zakros palaces with central court "
                "shrines; peak sanctuaries (Juktas, Petsofas) administered "
                "from palaces. Marinatos 1993; Rehak & Younger 2001."
            ),
        },
        "H2_divine_kingship": {
            "score": "PARTIAL",
            "cite": (
                "No unambiguous Minoan priest-king text; the 'Priest-King' "
                "fresco is reconstructed. Mycenaean *wa-na-ka* (wanax) "
                "inherits sacral functions from a Minoan precursor that may "
                "or may not have had a single ruler. Driessen 2002; "
                "Schoep 2010."
            ),
        },
        "H3_literate_bureaucracy": {
            "score": "YES",
            "cite": (
                "Linear A (~7000 documents, MM II-LM IB) used by Minoan "
                "palatial scribes; Linear B is a direct adaptation. "
                "Schoep 2002; Salgarella 2020."
            ),
        },
        "H4_neolithic_horizon": {
            "score": "YES",
            "cite": (
                "Crete settled c. 7000 BCE from Anatolian Neolithic stock "
                "(Knossos aceramic levels); aDNA confirms Anatolian-farmer "
                "ancestry persists. Tomkins 2008; Hofmanova et al. 2016."
            ),
        },
    },
    {
        "name": "Hattic -> Hittite (R200)",
        "incoming": "Hittite (IE Anatolian)",
        "substrate": "Hattic (non-IE, isolate)",
        "H1_palatial_cult": {
            "score": "YES",
            "cite": (
                "Hattusa temple complexes (Great Temple, Yazilikaya) "
                "continue Hattic cult; KI.LAM festival is explicitly "
                "Hattic in origin and centered on the royal residence. "
                "Singer 1981; Schwemer 2008."
            ),
        },
        "H2_divine_kingship": {
            "score": "YES",
            "cite": (
                "Hattic titles *tabarna* (king) and *tawananna* (queen) "
                "borrowed wholesale by Hittite dynasty; king officiates "
                "Hattic-language festival liturgies. Soysal 2004; "
                "Klinger 1996."
            ),
        },
        "H3_literate_bureaucracy": {
            "score": "NO",
            "cite": (
                "Hattic is attested ONLY via Hittite cuneiform "
                "transcriptions; no native Hattic script. Hittite borrowed "
                "Akkadian cuneiform from Mesopotamia via Syria. Klinger "
                "1996; Soysal 2004."
            ),
        },
        "H4_neolithic_horizon": {
            "score": "YES",
            "cite": (
                "Central Anatolian Neolithic (Catalhoyuk, Asikli Hoyuk, "
                "c. 7400-6000 BCE) is the demographic substrate; Hattic "
                "speakers are plausibly its linguistic descendants. "
                "Steadman & McMahon 2011."
            ),
        },
    },
    {
        "name": "Sumerian -> Akkadian (R201)",
        "incoming": "Akkadian (East Semitic)",
        "substrate": "Sumerian (isolate)",
        "H1_palatial_cult": {
            "score": "YES",
            "cite": (
                "Sumerian temple-city model (Uruk, Lagash, Nippur) with "
                "the *e2* (temple-household) as economic and cultic "
                "center; Akkadian dynasty continues identical institution. "
                "Postgate 1992; Van De Mieroop 2016."
            ),
        },
        "H2_divine_kingship": {
            "score": "YES",
            "cite": (
                "Sumerian *lugal* / *en* (king / lord-priest); Naram-Sin "
                "of Akkad first deifies himself with the DINGIR "
                "determinative. Selz 2008; Michalowski 2008."
            ),
        },
        "H3_literate_bureaucracy": {
            "score": "YES",
            "cite": (
                "Proto-cuneiform Uruk IV c. 3300 BCE is the world's oldest "
                "bureaucratic script; Akkadian adopts it wholesale with "
                "Sumerian logograms. Englund 1998; Cooper 2004."
            ),
        },
        "H4_neolithic_horizon": {
            "score": "YES",
            "cite": (
                "Mesopotamian Neolithic / Ubaid (c. 6500-4000 BCE) is "
                "directly ancestral to Sumerian urban culture; Sumerian "
                "language plausibly carries that substrate. Algaze 2008; "
                "Pournelle 2003."
            ),
        },
    },
]

# Hypothesis registry: key in CASES[i] -> human label.
HYPOTHESES = [
    ("H1_palatial_cult",       "H1 Palatial cult"),
    ("H2_divine_kingship",     "H2 Divine kingship"),
    ("H3_literate_bureaucracy","H3 Literate bureaucracy"),
    ("H4_neolithic_horizon",   "H4 Substrate Neolithic horizon"),
]


def score_to_count(s: str) -> float:
    """YES=1.0, PARTIAL=0.5, NO=0.0 for hypothesis support counting."""
    return {"YES": 1.0, "PARTIAL": 0.5, "NO": 0.0}[s]


# ---------------------------------------------------------------------------
# 2. Predicted other Type D candidates - structured so we can apply the
#    same hypothesis test where evidence allows.
# ---------------------------------------------------------------------------

PREDICTIONS = [
    {
        "pair": "Etruscan -> Latin (Italy)",
        "verdict": "NO (R180: Type B)",
        "reason": (
            "R180 showed Roman handling was interpretatio (Voltumna -> "
            "Vertumnus etc.), not bare borrowing. Etruscan religion was "
            "MAPPED onto Roman gods, not adopted with foreign labels - so "
            "this pair is Type B, not Type D."
        ),
    },
    {
        "pair": "Predynastic Egyptian -> Old Kingdom Egyptian",
        "verdict": "NOT APPLICABLE (no IE/Sem incoming elite)",
        "reason": (
            "Old Kingdom is the same Afro-Asiatic stock continuing - no "
            "language-family discontinuity. Fails the Type D incoming-elite "
            "criterion. The interesting case would be Hyksos -> Egyptian "
            "(West Semitic incomer), but Hyksos kept Egyptian gods rather "
            "than imposing Semitic ones."
        ),
    },
    {
        "pair": "Harappan -> Indo-Aryan (NW India)",
        "verdict": "PLAUSIBLY YES (Type D candidate)",
        "reason": (
            "All four hypotheses arguably met: Harappan had palatial-style "
            "civic-cult architecture (Mohenjo-daro Great Bath); kingship "
            "indirectly inferred (priest-king statuette); Indus script is "
            "writing (if undeciphered); IVC is a Neolithic-horizon "
            "civilization. Indo-Aryan borrowed many cult terms with "
            "retroflex consonants that look substrate (Kuiper 1991; "
            "Witzel 1999). Lacks the smoking gun of identifiable theonym "
            "borrowings on the Hattic/Sumerian scale, however."
        ),
    },
    {
        "pair": "Old European (Vinca-Cucuteni) -> Indo-European",
        "verdict": "UNCLEAR (data-poor)",
        "reason": (
            "Gimbutas's 'Old European' substrate is real demographically "
            "(EEF ancestry) and Pre-Greek/Pre-Latin words exist, but no "
            "Old-European script is decipherable, no palatial cult is "
            "attested in surviving record, and we cannot identify specific "
            "borrowed theonyms. Hypotheses H1-H3 are non-evaluable, only "
            "H4 (Neolithic horizon) clearly holds."
        ),
    },
    {
        "pair": "Elamite -> Old Persian (Achaemenid)",
        "verdict": "PLAUSIBLY YES (Type D candidate)",
        "reason": (
            "Elamite is non-IE isolate; Achaemenids retained Elamite as "
            "chancellery language; Susa palace had clear cult continuity; "
            "Elamite scribal tradition (Linear Elamite, Elamite cuneiform) "
            "is preliterate-to-literate. All four hypotheses arguably met. "
            "Worth investigating in a future round."
        ),
    },
]


# ---------------------------------------------------------------------------
# 3. Run the tests and emit a report.
# ---------------------------------------------------------------------------

def main() -> None:
    out: list[str] = []
    P = out.append

    P("=" * 78)
    P("R202 - Type D Structural Commonality Test")
    P("=" * 78)
    P("")
    P("Question: among the three established Type D cases")
    P("  - LA -> LB                (R178)")
    P("  - Hattic -> Hittite       (R200)")
    P("  - Sumerian -> Akkadian    (R201)")
    P("what STRUCTURAL property of the substrate makes Type D possible?")
    P("")
    P("Type D criterion (recap): incoming IE/Semitic elite adopts non-IE")
    P("substrate religious vocabulary as-is, WITHOUT interpretatio mapping")
    P("to its own pantheon.")
    P("")
    P("N = 3. We CANNOT falsify any hypothesis statistically; we can only")
    P("(a) check which hypotheses are uniformly satisfied,")
    P("(b) ask which is the most parsimonious necessary precondition.")
    P("")

    # --- Per-case attribute table ----------------------------------------
    P("-" * 78)
    P("1. Per-case structural attributes")
    P("-" * 78)
    for case in CASES:
        P("")
        P(f"Case: {case['name']}")
        P(f"  Incoming:  {case['incoming']}")
        P(f"  Substrate: {case['substrate']}")
        for key, label in HYPOTHESES:
            entry = case[key]
            P(f"    {label:38s} : {entry['score']}")
            P(f"      cite: {entry['cite']}")

    # --- Hypothesis truth table ------------------------------------------
    P("")
    P("-" * 78)
    P("2. Hypothesis truth table (rows = hypotheses, cols = cases)")
    P("-" * 78)
    P("")
    headers = [c['name'] for c in CASES]
    P(f"  {'hypothesis':40s} | "
      + " | ".join(f"{h:24s}" for h in headers)
      + " | support")
    P("  " + "-" * 40 + "-+-" + "-+-".join("-" * 24 for _ in headers)
      + "-+--------")
    totals = {}
    for key, label in HYPOTHESES:
        row_scores = [c[key]['score'] for c in CASES]
        total = sum(score_to_count(s) for s in row_scores)
        totals[key] = total
        cells = " | ".join(f"{s:24s}" for s in row_scores)
        P(f"  {label:40s} | {cells} | {total:.1f}/3")

    # --- Common-factor verdict -------------------------------------------
    P("")
    P("-" * 78)
    P("3. Common-factor analysis")
    P("-" * 78)
    P("")
    full3 = [k for k, t in totals.items() if t >= 3.0 - 1e-9]
    near3 = [k for k, t in totals.items() if 2.5 <= t < 3.0]
    weak  = [k for k, t in totals.items() if t < 2.5]

    label_of = dict(HYPOTHESES)

    if full3:
        P("Hypotheses uniformly satisfied (3/3, no partials, no nos):")
        for k in full3:
            P(f"  - {label_of[k]}")
    else:
        P("No hypothesis is satisfied 3/3 with no qualifications.")
    P("")
    if near3:
        P("Hypotheses with one PARTIAL but no NO (2.5/3):")
        for k in near3:
            P(f"  - {label_of[k]}")
        P("")
    if weak:
        P("Hypotheses with at least one NO (< 2.5/3):")
        for k in weak:
            P(f"  - {label_of[k]}")
        P("")

    P("Discussion:")
    P("  H1 (palatial cult)  - YES in all three. The substrate culture in")
    P("    every case ran a centralized palace/temple complex that the")
    P("    incoming elite physically occupied. This is the structural setup")
    P("    that makes religious-vocabulary borrowing both possible (the")
    P("    new elite is now living inside the substrate cult machinery)")
    P("    and necessary (running the palace requires running its cult).")
    P("")
    P("  H4 (Neolithic horizon) - YES in all three. The substrate is")
    P("    embedded in one of the world's primary Neolithic centers")
    P("    (Aegean / Central Anatolian / Mesopotamian). This is the")
    P("    DEMOGRAPHIC precondition: there has to be a deep-rooted prior")
    P("    population whose ritual practice predates and continues through")
    P("    the elite turnover.")
    P("")
    P("  H2 (divine kingship) - YES/YES/PARTIAL. Hattic *tabarna* and")
    P("    Sumerian *lugal/en* are inherited by Hittite and Akkadian")
    P("    respectively as the ROYAL title itself. Minoan king-priest is")
    P("    inferred but not textually nailed down. H2 is likely true but")
    P("    cannot be claimed at 3/3 without LA decipherment.")
    P("")
    P("  H3 (literate bureaucracy) - YES/NO/YES. Hattic was preliterate.")
    P("    This single counterexample falsifies H3 as a necessary condition.")
    P("    Literacy of the substrate is NOT required for Type D - Hattic")
    P("    cult vocabulary was transmitted orally for centuries before")
    P("    Hittite cuneiform scribes wrote any of it down.")
    P("")

    P("Best-supported common factor:")
    P("  H1 + H4 jointly = PALATIAL CULT EMBEDDED IN A NEOLITHIC-HORIZON")
    P("  SUBSTRATE. The incoming elite finds itself running a state-cult")
    P("  apparatus that the substrate built and the substrate alone knows")
    P("  how to operate. Adopting the substrate vocabulary is the path of")
    P("  least resistance, and the prestige of antiquity ('these rites are")
    P("  older than us') turns adoption into active mimicry.")
    P("")

    # --- Sociological prerequisite --------------------------------------
    P("-" * 78)
    P("4. Sociological prerequisite for Type D")
    P("-" * 78)
    P("")
    P("Synthesis: Type D requires a substrate that is")
    P("  (a) demographically deep   - Neolithic-horizon population that")
    P("                               persists through elite turnover,")
    P("  (b) institutionally dense  - centralized palatial/temple cult")
    P("                               that the new elite cannot simply")
    P("                               replace without losing legitimacy,")
    P("  (c) ritually prestigious   - 'old religion' status that makes")
    P("                               using its terms an act of authority")
    P("                               rather than embarrassment.")
    P("")
    P("Compare to Type B (interpretatio): there the substrate cult is")
    P("similar enough in TYPE (anthropomorphic Indo-European-style pantheon")
    P("on both sides) that mapping name-for-name works. Type D arises when")
    P("the substrate cult is STRUCTURALLY ALIEN (matrilineal, theriomorphic,")
    P("temple-economic, divine-king-centered) such that no name-for-name")
    P("mapping is possible - you either take the foreign words whole or")
    P("you have no religion at all.")
    P("")

    # --- Predictions ------------------------------------------------------
    P("-" * 78)
    P("5. Predicted other Type D candidates")
    P("-" * 78)
    for pred in PREDICTIONS:
        P("")
        P(f"  {pred['pair']}")
        P(f"    verdict: {pred['verdict']}")
        P(f"    reason : {pred['reason']}")

    # --- Verdict ---------------------------------------------------------
    P("")
    P("-" * 78)
    P("6. Verdict")
    P("-" * 78)
    P("")
    P("With N=3 we cannot falsify hypotheses statistically, but we can")
    P("identify ONE clear falsification: H3 (literate bureaucracy) is NOT")
    P("required - the Hattic case proves Type D works without substrate")
    P("literacy.")
    P("")
    P("The remaining hypotheses cluster:")
    P("  - H1 (palatial cult)        : 3/3 YES   <- structural anchor")
    P("  - H4 (Neolithic horizon)    : 3/3 YES   <- demographic anchor")
    P("  - H2 (divine kingship)      : 2.5/3     <- likely but LA-unconfirmed")
    P("")
    P("Best-supported sociological prerequisite for Type D:")
    P("  A NEOLITHIC-HORIZON SUBSTRATE OPERATING A PALATIAL/TEMPLE STATE")
    P("  CULT, into which a linguistically alien elite migrates and which")
    P("  the elite must run from inside, not from outside.")
    P("")
    P("Falsifiable prediction (testable in future rounds):")
    P("  Elamite -> Old Persian and Harappan -> Indo-Aryan should both")
    P("  show Type D borrowing pattern. Etruscan -> Latin should NOT")
    P("  (already confirmed: R180 = Type B). Hyksos -> Egyptian should NOT")
    P("  (the incomer was the minority palatial occupier of a pre-existing")
    P("  literate state and adopted Egyptian gods rather than imposing).")
    P("")
    P("Honesty caveat: N=3 with all three cases drawn from the Late Bronze")
    P("Age palatial belt (Aegean, Anatolia, Mesopotamia) is a heavily")
    P("selected sample. The 'Neolithic horizon + palatial cult' generalization")
    P("may simply describe Late Bronze Age secondary states in general, not")
    P("a deeper sociological law. Elamite and Harappan are the cleanest")
    P("external tests; until those are worked through, H1+H4 is provisional.")
    P("")
    P("=" * 78)
    P("End of R202.")
    P("=" * 78)

    text = "\n".join(out) + "\n"
    sys.stdout.write(text)

    with open(
        "E:/OneDrive/Coding/LinA/analysis/r202_type_d_structural_commonality_results.txt",
        "w",
        encoding="utf-8",
    ) as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
