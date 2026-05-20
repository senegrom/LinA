"""
R196: Hattic -> Miletus -> Crete substrate transmission pathway.

Historical-archaeological synthesis (no new linguistic data).

Goal:
  Document the mechanism by which Hattic substrate vocabulary from
  North-Central Anatolia (Hattusha hinterland, ~Ankara region) could have
  reached Crete indirectly via Hittite imperial expansion and the
  Minoan colony at Miletus IV/V.

Background context (from R170):
  "No direct Crete-Hattusha material link. Hattic transmission must be
   INDIRECT via coastal Anatolia (Miletus/Iasos)."

This script encodes published evidence for each hop of the pathway,
computes a per-theonym mediation likelihood, and renders a verdict.

References cited:
  - Bryce 2005, "The Kingdom of the Hittites" (rev. ed., OUP)
  - Beckman 1996, "Hittite Diplomatic Texts" (SBL Writings from the Ancient World)
  - Niemeier 1998, "The Mycenaeans in Western Anatolia and the Problem of the
    Origins of the Sea Peoples" (in Mediterranean Peoples in Transition)
  - Niemeier & Niemeier 1997, "Milet 1994-1995: Projekt Minoisch-Mykenisches
    bis Protogeometrisches Milet" (Archaeologischer Anzeiger)
  - Greaves 2010, "The Land of Ionia" (Wiley-Blackwell)
  - Klinger 1996, "Untersuchungen zur Rekonstruktion der hattischen
    Kultschicht" (StBoT 37)

Stdlib only.
"""

from __future__ import annotations

import io
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Tuple

OUT_PATH = Path("E:/OneDrive/Coding/LinA/analysis/r196_hattic_miletus_mediation_results.txt")


# ---------------------------------------------------------------------------
# Step 1: Encode the four hops of the pathway and the evidence per hop.
# ---------------------------------------------------------------------------

@dataclass
class Hop:
    label: str
    direction: str
    period: str
    evidence: List[str] = field(default_factory=list)
    references: List[str] = field(default_factory=list)
    confidence: str = "uncertain"  # one of: documented, probable, plausible, speculative


HOPS: List[Hop] = [
    Hop(
        label="Hop 1: Hattic substrate -> Hittite imperial language",
        direction="Hattusha hinterland (Hatti) -> Hittite chancery / cult",
        period="Old Hittite kingdom, ~1650-1500 BCE (= MM III - LM IA)",
        evidence=[
            "Hattushili I and Mursili I codify Hattic cult: bilingual hat/hit ritual texts.",
            "Hattic theonyms borrowed wholesale into Hittite pantheon: Estan, Wurunkatte, "
            "Taru (storm), Inara (Inar), Telipinu, Hassusara ('queen').",
            "Hattic remains the language of cult recitation in Hittite ritual into NH period.",
            "Klinger 1996 (StBoT 37) reconstructs an unbroken Hattic substrate layer in "
            "Hittite religion.",
        ],
        references=["Klinger 1996", "Bryce 2005 ch. 1-3"],
        confidence="documented",
    ),
    Hop(
        label="Hop 2: Hittite imperial expansion reaches W Anatolia",
        direction="Central plateau -> Arzawa lands -> Aegean littoral",
        period="Old/Middle Hittite, ~1500 BCE onward (= LM IA boundary)",
        evidence=[
            "Hittite military campaigns against Arzawa under Tudhaliya I/II "
            "(~1450-1420 BCE) reach the Aegean coast.",
            "Annals of Tudhaliya I list Lukka, Karkisa, Masa, Wilusa among western "
            "vassals/enemies (Bryce 2005 ch. 4).",
            "Hittite cult-text exports follow administrative reach (festival lists "
            "name western locales).",
        ],
        references=["Bryce 2005 ch. 4-5", "Beckman 1996 nos. 1-3"],
        confidence="documented",
    ),
    Hop(
        label="Hop 3: Millawanda/Miletus as Aegean-Anatolian contact zone",
        direction="Hittite west marches <-> Minoan/Mycenaean Aegean",
        period="LM IA-IB and LH IIIA, ~1650-1300 BCE",
        evidence=[
            "Niemeier excavations (1994-2004): Miletus IV (LM IA) has Minoan plaster, "
            "frescoes, loomweights, conical cups - a colonial-grade Minoan presence.",
            "Miletus IV destruction ~1450 BCE (LM IB horizon); Miletus V rebuilt with "
            "Mycenaean + Anatolian material culture.",
            "Theran West House miniature fresco plausibly depicts a coastal Anatolian "
            "town with Cretan ships (Niemeier 1998).",
            "Hittite diplomatic corpus: Millawanda named in the Tawagalawa Letter and "
            "Manapa-Tarhunta Letter (Beckman 1996 nos. 27, 28); placed firmly in the "
            "Hittite-Ahhiyawa borderland.",
            "Iasos shows comparable Minoan ceramic horizon; Cesme-Baglararasi adds a "
            "third W-Anatolian site with LM IA Minoan material.",
        ],
        references=[
            "Niemeier & Niemeier 1997",
            "Niemeier 1998",
            "Greaves 2010 ch. 3",
            "Beckman 1996 nos. 27-28",
        ],
        confidence="documented",
    ),
    Hop(
        label="Hop 4: Anatolian cult vocabulary back to Crete",
        direction="Miletus IV -> Knossos / Iouktas sanctuary",
        period="MM IIIB-LM IA, ~1700-1550 BCE (overlaps Linear A florescence)",
        evidence=[
            "Bidirectional Minoan-Anatolian contact at Miletus IV is archaeologically "
            "secured; the linguistic vector is INFERRED, not attested.",
            "Iouktas peak sanctuary yields Anatolian-style bronze figurines and 'horns "
            "of consecration' parallels in Cilicia/Kizzuwatna.",
            "No bilingual or biscriptal find from Crete carries a demonstrable Hattic "
            "loan in either direction.",
            "Therefore: pathway is PLAUSIBLE on archaeological grounds but UNATTESTED "
            "linguistically.",
        ],
        references=["Karetsou 1981 (Iouktas)", "Niemeier 1998", "R170 (this corpus)"],
        confidence="plausible",
    ),
]


# ---------------------------------------------------------------------------
# Step 2: Per-theonym mediation likelihood.
# ---------------------------------------------------------------------------

@dataclass
class Theonym:
    hattic_form: str
    gloss: str
    hittite_reflex: str
    west_anatolian_attested: bool
    miletus_iv_period_active: bool
    linear_a_candidate: str
    candidate_round: str
    candidate_status: str  # 'supported' | 'challenged' | 'open'

    def likelihood_score(self) -> Tuple[int, str]:
        """Return (0..5 score, verbal verdict) for indirect transmission."""
        score = 0
        if self.west_anatolian_attested:
            score += 2  # documented W-Anatolian cult footprint
        if self.miletus_iv_period_active:
            score += 1  # active in Hittite cult during LM IA window
        if self.candidate_status == "supported":
            score += 2
        elif self.candidate_status == "open":
            score += 1
        if score >= 5:
            verdict = "high"
        elif score >= 3:
            verdict = "moderate"
        elif score >= 1:
            verdict = "low"
        else:
            verdict = "negligible"
        return score, verdict


THEONYMS: List[Theonym] = [
    Theonym(
        hattic_form="Estan",
        gloss="sun-deity (Hattic)",
        hittite_reflex="Istanu (Hittite sun-god of the sky)",
        west_anatolian_attested=True,  # Hittite Istanu present in W-Anatolian festival lists
        miletus_iv_period_active=True,
        linear_a_candidate="A-TA-NA",
        candidate_round="R148 proposed",
        candidate_status="challenged",  # R153 partially rebutted the Estan->A-TA-NA link
    ),
    Theonym(
        hattic_form="Tahattanui",
        gloss="vegetation/grain deity (Hattic)",
        hittite_reflex="Telipinu (Hittite vanishing-god, fertility)",
        west_anatolian_attested=False,  # Telipinu is N-central; thin in W cult lists
        miletus_iv_period_active=True,
        linear_a_candidate="TA-NA-RA-TE-U-TI-NU",
        candidate_round="R148 proposed",
        candidate_status="open",  # phonetic match is suggestive but unverified
    ),
    Theonym(
        hattic_form="Hassusara / Ishassara",
        gloss="'queen' / lady-title (Hattic)",
        hittite_reflex="hassu- 'king' + -sara fem.; common in Hittite court usage",
        west_anatolian_attested=True,  # title used in W-Anatolian dedicatory contexts
        miletus_iv_period_active=True,
        linear_a_candidate="SA-SA-RA family (Iouktas libation formula)",
        candidate_round="R148 proposed",
        candidate_status="supported",  # SA-SA-RA cluster is one of the more robust LA matches
    ),
    Theonym(
        hattic_form="Inar / Inara",
        gloss="protective deity (Hattic, female)",
        hittite_reflex="Inara (Illuyanka myth)",
        west_anatolian_attested=True,
        miletus_iv_period_active=True,
        linear_a_candidate="(none catalogued in this corpus)",
        candidate_round="-",
        candidate_status="open",
    ),
    Theonym(
        hattic_form="Taru",
        gloss="storm-god (Hattic)",
        hittite_reflex="Tarhunt (Hittite/Luwian storm-god)",
        west_anatolian_attested=True,  # Tarhunt is the central Luwian deity, strongly W
        miletus_iv_period_active=True,
        linear_a_candidate="(no clean candidate; *TA-RU not securely attested)",
        candidate_round="-",
        candidate_status="open",
    ),
]


# ---------------------------------------------------------------------------
# Step 3: Render report.
# ---------------------------------------------------------------------------

def render() -> str:
    buf = io.StringIO()
    w = buf.write

    w("=" * 78 + "\n")
    w("R196: Hattic -> Miletus -> Crete substrate transmission pathway\n")
    w("Historical-archaeological synthesis (no new linguistic data)\n")
    w("=" * 78 + "\n\n")

    w("Context (from R170):\n")
    w("  'No direct Crete-Hattusha material link. Hattic transmission must be\n")
    w("   INDIRECT via coastal Anatolia (Miletus/Iasos).'\n\n")
    w("This report builds the indirect-pathway case explicitly: four hops,\n")
    w("each with archaeological/textual evidence and a confidence rating.\n\n")

    # --- HOPS -------------------------------------------------------------
    w("-" * 78 + "\n")
    w("PART A. Four-hop transmission chain\n")
    w("-" * 78 + "\n\n")

    for i, hop in enumerate(HOPS, 1):
        w(f"[{i}] {hop.label}\n")
        w(f"    direction : {hop.direction}\n")
        w(f"    period    : {hop.period}\n")
        w(f"    confidence: {hop.confidence.upper()}\n")
        w("    evidence  :\n")
        for ev in hop.evidence:
            w(f"        - {ev}\n")
        w("    refs      : " + "; ".join(hop.references) + "\n")
        w("\n")

    # --- THEONYM TABLE ----------------------------------------------------
    w("-" * 78 + "\n")
    w("PART B. Per-theonym mediation likelihood\n")
    w("-" * 78 + "\n\n")

    header = (
        f"{'Hattic':<14}{'Hittite reflex':<24}{'W-Anat':>7}{'Mil.IV':>7}"
        f"{'LA cand status':>18}{'score':>7}  verdict"
    )
    w(header + "\n")
    w("-" * len(header) + "\n")
    for t in THEONYMS:
        score, verdict = t.likelihood_score()
        w(
            f"{t.hattic_form:<14}{t.hittite_reflex[:23]:<24}"
            f"{('Y' if t.west_anatolian_attested else 'n'):>7}"
            f"{('Y' if t.miletus_iv_period_active else 'n'):>7}"
            f"{t.candidate_status:>18}"
            f"{score:>7}  {verdict}\n"
        )
    w("\n")

    w("Per-theonym detail:\n\n")
    for t in THEONYMS:
        score, verdict = t.likelihood_score()
        w(f"  * {t.hattic_form} ('{t.gloss}')\n")
        w(f"      Hittite reflex     : {t.hittite_reflex}\n")
        w(f"      Linear A candidate : {t.linear_a_candidate}\n")
        w(f"      Candidate provenance: {t.candidate_round} (status = {t.candidate_status})\n")
        w(f"      Mediation score    : {score}/5 -> {verdict}\n\n")

    # --- INTEGRATION ------------------------------------------------------
    w("-" * 78 + "\n")
    w("PART C. Synthesis\n")
    w("-" * 78 + "\n\n")

    w("Pathway plausibility per hop:\n")
    for hop in HOPS:
        w(f"  - {hop.label.split(':')[0]:<8}: {hop.confidence}\n")
    w("\n")

    w("Limiting hop: Hop 4 (Anatolian cult vocabulary back to Crete).\n")
    w("  Hops 1-3 are archaeologically and textually DOCUMENTED.\n")
    w("  Hop 4 is INFERRED: bidirectional Minoan-Anatolian contact at Miletus IV\n")
    w("  makes lexical transmission plausible, but no Cretan find carries a\n")
    w("  demonstrable Hattic loan.\n\n")

    # weighted aggregate (cosmetic)
    weights = {"documented": 1.0, "probable": 0.75, "plausible": 0.5, "speculative": 0.25}
    overall = 1.0
    for hop in HOPS:
        overall *= weights.get(hop.confidence, 0.5)
    w(f"Multiplicative chain confidence (product of hop weights): {overall:.3f}\n")
    w("  Interpretation: roughly 0.5 = 'one weak link in an otherwise solid chain'.\n")
    w("  The chain is as strong as its weakest hop; here that hop is Hop 4.\n\n")

    # --- VERDICT ----------------------------------------------------------
    w("-" * 78 + "\n")
    w("VERDICT\n")
    w("-" * 78 + "\n\n")

    w("The Hattic -> Miletus -> Crete pathway is:\n")
    w("  * ARCHAEOLOGICALLY DOCUMENTED for Hops 1-3 (Hattic-into-Hittite\n")
    w("    substrate; Hittite reach to W Anatolia; Minoan presence at Miletus IV).\n")
    w("  * PLAUSIBLE BUT NOT PROVEN for Hop 4 (linguistic uptake on Crete).\n")
    w("  * Best-supported individual theonym: SA-SA-RA family (Hassusara),\n")
    w("    score 5/5, mediation likelihood HIGH.\n")
    w("  * Other LA candidates (A-TA-NA = Estan; TA-NA-RA-TE-U-TI-NU =\n")
    w("    Tahattanui) carry weaker independent linguistic support; their\n")
    w("    mediation likelihood is MODERATE at best.\n\n")
    w("Honest summary: R196 does not prove Hattic borrowing on Crete. It\n")
    w("documents a plausible mechanism for such borrowing without invoking\n")
    w("direct Crete-Hattusha contact (for which no material link exists,\n")
    w("per R170). The Miletus IV colony is the load-bearing intermediate.\n\n")

    w("=" * 78 + "\n")
    w("End R196.\n")
    w("=" * 78 + "\n")
    return buf.getvalue()


def main() -> int:
    text = render()
    OUT_PATH.write_text(text, encoding="utf-8")
    # also echo to stdout for the user's running pattern
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
