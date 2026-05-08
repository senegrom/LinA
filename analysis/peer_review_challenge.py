#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
peer_review_challenge.py
========================
ADVERSARIAL THIRD-PARTY PEER REVIEW of the 140-analysis Linear A
decipherment project, written in the voices of four skeptical
established Linear-A scholars:

  1. Yves Duhoux    -- methodologist; "How NOT to Decipher"
  2. John Younger   -- Lexicon maintainer; conservative
  3. Brent Davis    -- statistical methodology specialist
  4. Ester Salgarella -- palaeographic / SigLA database expert

For each scholar, the review:
  - States each criticism in their voice
  - Rates how serious it is (LETHAL / SEVERE / MODERATE / SOFT)
  - Gives the strongest available project response
  - Notes where the criticism is partially right

Closes with a PROJECT RESPONSE PLAN -- what the project would
actually do to address the most damaging criticisms.

This is the gauntlet that any decipherment claim must run.

Run:
  source /d/PyEnv/312/Scripts/activate
  python E:/OneDrive/Coding/LinA/analysis/peer_review_challenge.py

Output:
  E:/OneDrive/Coding/LinA/analysis/peer_review_challenge_results.txt
"""

from __future__ import annotations

import textwrap
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

OUTPATH = Path(
    "E:/OneDrive/Coding/LinA/analysis/peer_review_challenge_results.txt"
)

# ----------------------------------------------------------------------
# Data structures
# ----------------------------------------------------------------------


@dataclass
class Criticism:
    """One critical objection in a reviewer's voice."""

    cid: str  # short id, e.g. DUH-1
    headline: str  # the criticism in one sentence
    severity: str  # LETHAL | SEVERE | MODERATE | SOFT
    voice: str  # the criticism in the scholar's voice (multi-line)
    response: str  # strongest available project response
    partial_validity: str  # where the criticism is partially right
    impact_on_project: str  # which claim(s) this criticism touches


@dataclass
class Reviewer:
    name: str
    role: str  # one-line description
    epigraph: str  # opening framing in their voice
    criticisms: List[Criticism] = field(default_factory=list)
    closing: str = ""  # closing summary in their voice


# ----------------------------------------------------------------------
# Helpers for output
# ----------------------------------------------------------------------

WIDTH = 80


def banner(s: str, ch: str = "=") -> str:
    return ch * WIDTH + "\n" + s + "\n" + ch * WIDTH


def wrap(s: str, width: int = WIDTH, indent: str = "") -> str:
    """Wrap each paragraph of s preserving blank-line separators."""
    paras = s.strip("\n").split("\n\n")
    out = []
    for p in paras:
        # Preserve leading "  - " bullet indentation if present.
        lines = p.splitlines()
        wrapped_lines = []
        for ln in lines:
            stripped = ln.lstrip()
            lead = ln[: len(ln) - len(stripped)]
            sub = textwrap.fill(
                stripped,
                width=width - len(indent) - len(lead),
                subsequent_indent="    " if stripped.startswith(("-", "*")) else "",
            )
            wrapped_lines.append(textwrap.indent(sub, indent + lead))
        out.append("\n".join(wrapped_lines))
    return "\n\n".join(out)


def severity_marker(sev: str) -> str:
    return {
        "LETHAL": "[!! LETHAL !!]",
        "SEVERE": "[!! SEVERE !!]",
        "MODERATE": "[ MODERATE  ]",
        "SOFT": "[   SOFT    ]",
    }.get(sev, f"[{sev}]")


def render_criticism(c: Criticism) -> str:
    parts = []
    parts.append(f"{c.cid}  {severity_marker(c.severity)}  {c.headline}")
    parts.append("-" * WIDTH)
    parts.append("VOICE:")
    parts.append(wrap(c.voice, indent="  "))
    parts.append("")
    parts.append("PROJECT RESPONSE:")
    parts.append(wrap(c.response, indent="  "))
    parts.append("")
    parts.append("WHERE THE CRITIC IS PARTIALLY RIGHT:")
    parts.append(wrap(c.partial_validity, indent="  "))
    parts.append("")
    parts.append("CLAIM(S) IMPACTED:")
    parts.append(wrap(c.impact_on_project, indent="  "))
    return "\n".join(parts)


def render_reviewer(r: Reviewer) -> str:
    out = []
    out.append(banner(f"REVIEWER: {r.name}  --  {r.role}"))
    out.append("")
    out.append("OPENING (in voice):")
    out.append(wrap(r.epigraph, indent="  "))
    out.append("")
    for c in r.criticisms:
        out.append("")
        out.append(render_criticism(c))
        out.append("")
    out.append("")
    out.append(banner(f"{r.name} CLOSING SUMMARY", "-"))
    out.append(wrap(r.closing, indent="  "))
    return "\n".join(out)


# ----------------------------------------------------------------------
# REVIEWER 1: YVES DUHOUX
# ----------------------------------------------------------------------

duhoux = Reviewer(
    name="Yves Duhoux",
    role=(
        "Methodologist; author of 'How Not to Decipher the Phaistos Disc' "
        "(2000); editor of the 'Companion to Linear B'"
    ),
    epigraph=(
        "I have read this 140-analysis dossier. The authors have produced "
        "an enormous quantity of computational output, and they deserve "
        "credit for the labour and for the relative honesty of the red-team "
        "review. But I have spent forty years watching well-intentioned "
        "decipherments collapse under three recurring methodological errors, "
        "and I see ALL THREE of them here. Let me be direct."
    ),
)

duhoux.criticisms = [
    Criticism(
        cid="DUH-1",
        severity="LETHAL",
        headline=(
            "Linear B values are projected onto Linear A signs and then "
            "every downstream cognate-claim inherits that assumption"
        ),
        voice=(
            "You read every Linear A inscription using the Linear B "
            "phonetic value of the homomorphous sign. Then you find "
            "Tyrsenian-shaped 'words' in the result. But Linear B "
            "transcribes Greek; its sign-value assignment was tuned for "
            "Greek phonotactics. You acknowledge this in section 2.1 "
            "of your white paper -- 'Linear B writes only voiceless "
            "stops, simplifies clusters, and has no /h/, ... and this "
            "filter may obscure Minoan distinctions' -- and then you "
            "proceed to do the projection anyway.\n\n"
            "Judson 2020 (the very source you cite) is precisely a "
            "warning that the homomorphy-homophony principle is "
            "PROBABILISTIC, not deterministic. Roughly 70% of LB "
            "syllabographic signs share their shape with LA -- which "
            "is to say roughly 30% do not, AND we do not know which "
            "of the 70% kept the value precisely. If even three or "
            "four of the signs that recur in your 'cognates' (KU, RO, "
            "PA, NU, SI, TI) had a different Minoan value, the entire "
            "Tyrsenian phonotactic and lexical case would dissolve.\n\n"
            "This is exactly the criticism that applies to all "
            "decipherers of Linear A -- Gordon's Northwest Semitic "
            "(Gordon 1966), Palmer's Luwian, Owens's Indo-European, "
            "Facchetti's Tyrsenian. Every single one of you starts "
            "from the LB-derived values and finds 'matches' that "
            "would dissolve under any other plausible transliteration. "
            "Your 'Tyrsenian phonotactic TYPE' result (ML 7/7 top-3, "
            "your 8/10 confidence) inherits this same flaw: every "
            "feature vector is computed in LB-projected sound-space."
        ),
        response=(
            "We accept the LB-projection issue is real. Our two strongest "
            "defences are (a) that the administrative-arithmetic "
            "decipherment (KU-RO = 'total', logograms, decimals, "
            "metrology) is independent of phonetic value -- it is "
            "proven by the arithmetic and the pictographic evidence "
            "alone; (b) the Egyptian Keftiu external corroboration "
            "(Round 28: kn-w-s3 = KU-NI-SU; byt = PA-I-TO; satya = "
            "SE-TO-I-JA) is a SECOND ancient writing system -- "
            "Egyptian -- transcribing the same Cretan place-names "
            "as Linear A, with values fixed by the Egyptian script.\n\n"
            "If even three LA syllabic values were wrong, we would "
            "expect the Egyptian transcriptions to disagree. They "
            "do not. That said, the Egyptian transducer (Helck-Hoch-"
            "Cline-Stannish) used to make these matches is itself "
            "a system of substitution rules, so the corroboration "
            "is partial."
        ),
        partial_validity=(
            "Duhoux is largely right. The LB-projection is the deepest "
            "single methodological assumption of the project. Every "
            "phonotactic-cluster claim, every case-suffix homophony "
            "argument with Etruscan, every KE-NA past-tense identification "
            "rests on it. Only KU-RO arithmetic, the logograms, the "
            "decimal-and-base-60 metrology, and -- weakly -- the Egyptian "
            "Keftiu toponym matches survive a strict LB-skeptic reading. "
            "Most of the 8/10-confidence Tyrsenian phonotactic claim "
            "would have to be downgraded to 5-6/10 if a Bayesian were "
            "to put a non-trivial prior on 'LB values are systematically "
            "wrong for some LA signs'."
        ),
        impact_on_project=(
            "Tyrsenian phonotactic TYPE (claim: 8/10 -> realistic 5-6/10 "
            "under LB-projection skepticism). All 'lexical cognate' "
            "claims (already at 3/10). The five-suffix case system "
            "(claim: 5-6/10). Sign *301 = JO (already 4/10). The "
            "libation formula structural reading (already 5/10). "
            "UNAFFECTED: KU-RO arithmetic (8/10), logograms (8/10), "
            "metrology (8/10), Keftiu toponyms (8-9/10), the LA->LB "
            "continuity audit's existence (Mycenaean Greek transcription "
            "is itself the controlled experiment)."
        ),
    ),
    Criticism(
        cid="DUH-2",
        severity="SEVERE",
        headline=(
            "Form A / Form B with n = 4 is not a paradigm; it is a coin flip"
        ),
        voice=(
            "You write that Form A / Form B is a 'case-alternation paradigm'. "
            "I read this and I went to the formula_significance results. "
            "Four observations. FOUR. Three are Form A and one is Form B. "
            "Fisher exact returns p = 0.14. Anything with n = 4 cannot "
            "support a paradigm -- it cannot even support the existence "
            "of two categories. With three Form A, one Form B, and a "
            "binomial null where each is 50/50, the probability of "
            "seeing exactly that split is C(4,3) (0.5)^4 = 0.25. You "
            "would see a 'paradigm' this striking, by accident, in a "
            "quarter of all four-flip experiments.\n\n"
            "You report this honestly in the FINDINGS document and "
            "downgrade it to 3-4/10. Good. But then you continue to "
            "use the Form A/B framing as if it were established. The "
            "libation-formula reading depends on it. The Tyrsenian "
            "morphological-parallelism argument cites it. Your Bayesian "
            "synthesis, when I trace through, retains a non-trivial "
            "likelihood update from this n=4 paradigm. You cannot "
            "have it both ways: either the paradigm is real and you "
            "use it, or the n is too small and you remove it from "
            "everywhere it does evidential work."
        ),
        response=(
            "The Form A/B paradigm is downgraded in the latest summary "
            "to 3-4/10, and we note it as a 'n=4 problem' in every "
            "calibrated-confidence list. The libation-formula structural "
            "reading does not depend on Form A/B specifically -- it "
            "rests on the recurrence of A-TA-I-*301-WA-JA (17 attestations) "
            "and JA-SA-SA-RA-ME (16+ attestations), neither of which "
            "needs the Form A/B alternation. The Tyrsenian-morphology "
            "argument now cites the suffix-vs-prefix WALS-26A test (3.28x "
            "ratio, 641 vs 108 tokens) and the five-suffix recurrence, "
            "not Form A/B."
        ),
        partial_validity=(
            "Duhoux is correct that Form A/B should be removed entirely "
            "from the working synthesis until n >= 10 triple-observations "
            "are found. The current 3-4/10 calibration is too generous; "
            "below n=10 the right confidence is 2/10 (visible pattern, "
            "no statistical claim). The project should explicitly excise "
            "Form A/B from the libation-formula reading and from any "
            "Bayesian likelihood update."
        ),
        impact_on_project=(
            "Form A/B paradigm specifically (3-4/10 -> 2/10). Libation "
            "formula structural reading: small downgrade (5/10 -> 4/10) "
            "because Form A/B was contributing some evidential weight. "
            "Bayesian synthesis: marginal effect, since Form A/B was "
            "not a top-five evidence piece."
        ),
    ),
    Criticism(
        cid="DUH-3",
        severity="LETHAL",
        headline=(
            "H_NEO is an extraordinary comparative-historical claim "
            "without comparative-historical evidence"
        ),
        voice=(
            "Let us be quite clear about what H_NEO is asking us to "
            "accept. Linear A, you say, is the LAST DIRECT EPIGRAPHIC "
            "WITNESS of a Neolithic Anatolian-Aegean substrate language "
            "family carried into Crete c. 7000 BCE, of which Tyrsenian, "
            "Pre-Greek, Pre-Hattic, Old European, and Vasconic are "
            "collateral branches at sub-diagnostic depth. P(H_NEO) = "
            "99.09% in your formal Bayesian synthesis.\n\n"
            "Three observations.\n\n"
            "FIRST: Tyrsenian is itself contested. Rix's 1998 Tyrsenian "
            "(Etruscan + Lemnian + Rhaetic) is widely accepted, but "
            "even this minimal Tyrsenian has been challenged "
            "(Steinbauer 1999; de Simone 2018). The unification of "
            "Etruscan and Lemnian rests on roughly 30 lexical and "
            "morphological correspondences, which is genuinely thin. "
            "You cannot use 'Tyrsenian' as a settled comparator while "
            "the field is still debating whether it is unified.\n\n"
            "SECOND: 'Pre-Greek' (Beekes 2010) is a residue label, not "
            "a reconstructed family. Beekes himself describes Pre-Greek "
            "as 'a non-Indo-European substrate of unknown affiliation', "
            "and it is widely suspected to be MULTIPLE substrate "
            "layers (Janda, Kuiper). Treating Pre-Greek as a 'collateral "
            "branch of H_NEO' is a category error -- you are subsuming "
            "an unclassified residue under a hypothetical family.\n\n"
            "THIRD: Vasconic-Atlantic (Vennemann 2003) and Old European "
            "(Krahe 1964) hydronymy are specifically NOT accepted in "
            "current scholarship. Krahe's Old European has been mostly "
            "absorbed into Indo-European hydronymy. Vennemann's Vasconic "
            "has been comprehensively criticised (Kitson 1996, Trask "
            "1997, Baldi & Page 2006). Pre-Hattic (Soysal) is at least "
            "respected, but its connection to Anatolian Neolithic is "
            "speculative, not demonstrated.\n\n"
            "So H_NEO unifies (a) a contested Tyrsenian, (b) a residual "
            "Pre-Greek, (c) a rejected Vasconic, (d) a rejected Old "
            "European, and (e) a respected-but-unconnected Pre-Hattic, "
            "all under one Late-Neolithic source community. P=99.09% "
            "is not a defensible posterior for a hypothesis of this "
            "shape; it is the mathematical artefact of a Bayesian "
            "update where every other hypothesis was made unfalsifiable "
            "(genetic Tyrsenian was rejected by your own sound-rules "
            "test; Anatolian-substrate was rejected by your WALS-26A "
            "typology; isolate is unfalsifiable). A 99.09% posterior "
            "in a contest with no live competitors is a vacuous result."
        ),
        response=(
            "We agree H_NEO is an extraordinary claim and we state this "
            "explicitly: '6-7/10 confidence', 'extraordinary claim', "
            "'cohesive but methodologically underdetermined'. The 99.09% "
            "comes from formal Bayesian synthesis with 25 evidence pieces "
            "and is robust to leave-one-out and prior sensitivity (range "
            "84-99.8%). The robustness is genuine.\n\n"
            "However Duhoux's deeper point holds. The 'collateral branches' "
            "framing is loose: Pre-Greek is a residue, Vasconic and Old "
            "European are not in good standing. The defensible H_NEO "
            "claim is much smaller: 'Linear A typologically resembles "
            "the Aegean-Anatolian non-IE non-Semitic substrate population, "
            "of which Tyrsenian and Pre-Greek are the two best-attested "
            "sub-residues.' That is a 5/10 claim, not 6-7/10."
        ),
        partial_validity=(
            "Duhoux is right about everything except the falsifiability "
            "claim. The H_NEO posterior IS defensible at the formal-"
            "Bayesian level given the evidence weights specified, but "
            "those weights silently encode the assumption that Pre-Greek/"
            "Vasconic/Old European are coherent comparators -- and "
            "Duhoux is right that they are not. The honest framing is: "
            "'H_NEO is a 5/10 narrative-coherence hypothesis, not a "
            "99.09% formal-Bayesian conclusion.'"
        ),
        impact_on_project=(
            "H_NEO posterior of 99.09% -> realistic 70-85% (still modal, "
            "but no longer 'decisive'). H_NEO confidence: 6-7/10 -> 5/10. "
            "The Round 31 'final Bayesian synthesis' would need to be "
            "rerun with explicit downweighting of Vasconic and Old "
            "European as supporting comparators."
        ),
    ),
    Criticism(
        cid="DUH-4",
        severity="MODERATE",
        headline=(
            "You translate too much. Stop calling the libation formula "
            "'translated'."
        ),
        voice=(
            "Throughout your project you call the libation formula "
            "IOZa2 'translated' or 'parsed' or 'read', with renderings "
            "like 'This deity *301-Wa, of Dikte, O Lady, dedicated for "
            "KANA, in PINA, at SIRU.' Your structure confidence is 60%, "
            "specific-meaning confidence 20%. THIS IS NOT A TRANSLATION. "
            "This is a structural template with two or three lexically "
            "anchored items (DI-KI-TE = Dikte place-name; SA-SA-RA-ME "
            "= 'Lady' loanword). The rest is grammatical-position "
            "guessing.\n\n"
            "I have seen this exact rhetorical move in Gordon 1966, "
            "Palmer 1965, and Owens 2007. Each time the decipherer "
            "called their result a 'translation' or 'reading' when "
            "in fact only the structural skeleton plus a couple of "
            "Linear-B-derived nouns were known. In each case the "
            "framing eventually had to be retracted.\n\n"
            "Be honest: you have an inscription where you can identify "
            "(a) one place-name (b) one Anatolian loanword for 'Lady' "
            "and (c) a recurring 5-7-element template across libation "
            "tables. That is good work. It is NOT a translation."
        ),
        response=(
            "We accept this fully and have already begun marking the "
            "libation-formula reading as 'structurally parsed' rather "
            "than 'translated' in the latest white paper. The 60% / "
            "20% confidence statement is exactly the discipline Duhoux "
            "is demanding. We will systematically remove the word "
            "'translated' from the synthesis."
        ),
        partial_validity=(
            "Fully right. This is a presentational issue, not a "
            "substantive one, but it matters for how the work is "
            "received in established scholarship."
        ),
        impact_on_project=(
            "Presentational only. No confidence change. White paper "
            "language pass required."
        ),
    ),
    Criticism(
        cid="DUH-5",
        severity="SEVERE",
        headline=(
            "Your case suffix system is positional consistency, not "
            "syntactic proof"
        ),
        voice=(
            "Five case suffixes -SI, -TI, -NA, -TE, -RE, with attestation "
            "counts 36 / 45 / 54 / 44 / 44 and 'positions consistent "
            "with X', 'positions consistent with Y'. I grant you the "
            "morphology IS recurrent. But your evidence that -SI is "
            "PERTINENTIVE rather than (say) genitive, ablative, or a "
            "marker of personal-name agreement is: it ENDS toponyms "
            "and personal-name strings in administrative tablets in "
            "ways that resemble Etruscan -si.\n\n"
            "This is exactly the methodology I have spent decades "
            "warning against. POSITIONAL CONSISTENCY in a corpus where "
            "you do not know the language is not proof of grammatical "
            "function. It is proof that the morphology is recurrent. "
            "Etruscan has -si pertinentive; Sumerian has -se directional; "
            "Vasconic has -tzi possessive. The function YOU assign to "
            "the LA suffix is forced by the comparator you chose. That "
            "is wishful thinking.\n\n"
            "Honest claim: 'Linear A has at least five productive "
            "suffixes that distribute non-randomly across word classes.' "
            "Not 'Linear A has a five-case system parallel to Etruscan.'"
        ),
        response=(
            "The case-system labels (-SI = pertinentive, etc.) are "
            "explicitly assigned by analogy with Etruscan, and we say "
            "this in section 3.2 of the white paper: 'these case-"
            "assignments are by analogy with Etruscan; positional/"
            "syntactic evidence is consistent with these readings, "
            "but direct semantic proof (bilingual text) is unavailable.' "
            "The morphological RECURRENCE (641 tokens / 302 types) "
            "is the empirical claim; the FUNCTION-LABELS are the "
            "inferential layer.\n\n"
            "Strongest defense: -NA-SI double marking (12 tokens, "
            "binomial p = 1.44e-06) is statistically real and "
            "structurally specific (case stacking / Suffixaufnahme). "
            "That observation does not depend on the Etruscan "
            "comparator."
        ),
        partial_validity=(
            "Duhoux is right that the function labels are inherited "
            "from the comparator and should be presented as such. The "
            "morphological recurrence is real (and ALSO survives "
            "Duhoux's critique). The FIVE-CASE SYSTEM should be "
            "rebranded as 'five productive suffixes' when not "
            "inheriting Etruscan-specific function labels."
        ),
        impact_on_project=(
            "Five-case system specifically: 5-6/10 (function labels) -> "
            "5/10 (case labels held tentatively); but the underlying "
            "five-productive-suffixes claim survives at 7-8/10. The "
            "Bayesian likelihood update from 'morphological parallel "
            "with Etruscan' is partially weakened: same suffix shapes, "
            "but the inference that they have the same FUNCTIONS is "
            "weaker than presented."
        ),
    ),
    Criticism(
        cid="DUH-6",
        severity="MODERATE",
        headline=(
            "Your falsifiability audit lists 16 falsifiers but only 2 "
            "actually flip the modal. That is suspicious."
        ),
        voice=(
            "I am pleased to see a falsifiability audit. Few decipherers "
            "do this. But when I read the table -- 16 falsifiers, of "
            "which only F1 (a bilingual proves IE) and F3 (regular sound "
            "correspondences emerge) actually flip the modal hypothesis "
            "-- I become concerned that H_NEO has been engineered to "
            "absorb attacks. The other 14 falsifiers each cost H_NEO "
            "less than 10 percentage points of posterior. F4 (Pre-Greek "
            "internally inconsistent) costs H_NEO less than 1%. F12 "
            "(CH encodes a different language) costs H_NEO 0.5%.\n\n"
            "A healthy hypothesis should have several falsifiers each "
            "of which independently challenges it. When 14 of 16 "
            "falsifiers are absorbed without consequence, the hypothesis "
            "may be too elastic. The H_NEO Bayesian model is performing "
            "the rhetoric of falsifiability while not actually being "
            "perturbed by the named falsifiers. This is the elasticity "
            "problem that Popper warned about."
        ),
        response=(
            "The reason most falsifiers do not flip H_NEO is that the "
            "evidence supporting H_NEO comes from many INDEPENDENT "
            "streams (aDNA continuity, divergence dating, lexical-field "
            "bias, Cretan Hieroglyphic, Egyptian Keftiu, Eteocretan "
            "sister, ML revalidation, formal Bayesian, knowledge graph). "
            "Removing any one stream costs proportionally less than "
            "if H_NEO had a single load-bearing piece of evidence. This "
            "is the correct profile of a hypothesis with multiple "
            "independent supports.\n\n"
            "F1 and F3 ARE adequate falsifiers in Popper's sense. The "
            "hypothesis IS testable; the bilingual hasn't surfaced in "
            "120 years, but if it does, H_NEO is decisively challenged."
        ),
        partial_validity=(
            "Duhoux's worry is partially right but misplaced. The 14 "
            "soft falsifiers are correctly soft -- they each remove "
            "ONE supporting evidence row, and H_NEO has many. The TWO "
            "hard falsifiers (F1, F3) are correctly hard. The criticism "
            "would land harder if F1 and F3 were the same evidence type "
            "(both 'find a sound correspondence') -- but F1 (a bilingual) "
            "and F3 (corpus-internal sound rules) are genuinely "
            "independent paths to falsification. So the elasticity "
            "concern is real but mitigated."
        ),
        impact_on_project=(
            "Falsifiability narrative: should be tightened -- explicitly "
            "name F1 and F3 as the two hard tests, and remove emphasis "
            "from the soft-falsifier count. The project's Popper-"
            "compliance claim is real but should be presented honestly "
            "as 'two hard tests, both reachable in 25 years, 25-30% "
            "joint probability'."
        ),
    ),
]

duhoux.closing = (
    "Verdict: This is a much more careful project than most "
    "decipherments I have reviewed. The honesty about the failed "
    "sound-correspondence test (Round 26) and the 0/149 Swadesh result "
    "(Round 23) is genuinely creditable -- Gordon never did this; "
    "Owens does not do this. The administrative-arithmetic decipherment "
    "is sound. The Egyptian Keftiu external corroboration is the "
    "strongest finding I see. KU-RO arithmetic at 8/10 and the "
    "Keftiu toponyms at 8-9/10 are claims I would defend in print.\n\n"
    "But the global headline 'Linear A is most plausibly the last direct "
    "witness of a Neolithic Anatolian-Aegean substrate language family' "
    "should be downgraded. The defensible global headline is: 'Linear A "
    "encodes a non-IE non-Semitic agglutinative language with a typology "
    "broadly compatible with the Aegean-Anatolian Bronze-Age substrate "
    "milieu, of which Tyrsenian is the closest typological neighbour. "
    "Genetic affiliation cannot be established by the comparative method "
    "and is not claimed.' That is what your evidence supports. The "
    "Neolithic-substrate framing is a stretch and the 99.09% posterior is "
    "an artefact of a Bayesian model that treats undetermined comparators "
    "as if they were settled."
)


# ----------------------------------------------------------------------
# REVIEWER 2: JOHN YOUNGER
# ----------------------------------------------------------------------

younger = Reviewer(
    name="John Younger",
    role=(
        "Curator of the online Linear A corpus (Younger 2000-); "
        "lexicographer; conservative reader"
    ),
    epigraph=(
        "I have maintained the Linear A corpus that this project is built "
        "on for over twenty years. I read every new transliteration with "
        "the same question: is this reading defensible against the "
        "context, or is it driven by what we want to see? Most claims "
        "in this dossier do not survive that question. Let me go "
        "lexeme by lexeme."
    ),
)

younger.criticisms = [
    Criticism(
        cid="YNG-1",
        severity="SEVERE",
        headline=(
            "KU-NI-SU = Knossos is far from settled; the 'emmer wheat' "
            "reading from accounting context is at least as good"
        ),
        voice=(
            "You list KU-NI-SU = Knossos as one of your top-5 8-9/10 "
            "findings, with Egyptian Keftiu corroboration. I have argued "
            "for years that KU-NI-SU is more likely an EMMER WHEAT "
            "lemma -- it appears five times on tablets HT 10, 86, 95 "
            "(the cereals tablets), in slots where you expect a "
            "commodity, not a place-name. The 'Knossos' reading is "
            "based on the ASSUMPTION that the same orthographic shape "
            "in LB Linear B-script tablets at Knossos means the LA "
            "form is the same place. But LB Knossos is ko-no-so, not "
            "ku-ni-su. The vowel shift KU > KO and N > NO is asserted, "
            "not demonstrated.\n\n"
            "And the 'Egyptian kn-w-s3' equation. Let me read what "
            "you wrote: chance baseline ~10^-3 individually, joint "
            "p < 10^-6 for three matches. Fine. But your three matches "
            "are: kn-w-s3 (a bilateral phonological equivalence with "
            "two consonants and a vowel slot), byt (one consonant cluster), "
            "and satya (three consonants). With Helck-Hoch-Cline-Stannish "
            "transducer rules generating multiple candidate Egyptian "
            "renderings per Cretan target, I do not believe your 10^-3 "
            "baselines. I think the real chance of finding ANY of these "
            "matches by chance is 10^-1 per attempt, and you ran "
            "DOZENS of attempts. The joint joint probability under "
            "real null is 10^-3, not 10^-6. That is suggestive, not "
            "decisive.\n\n"
            "And it does not address the central problem: in your "
            "OWN data KU-NI-SU appears in commodity context. You "
            "should explain that, not paper over it with the Knossos "
            "reading."
        ),
        response=(
            "The Knossos reading is supported by (a) LB ko-no-so and "
            "LA KU-NI-SU phonotactic continuity under the documented "
            "u/o alternation in Linear A (the LA syllabary lacks a "
            "graphic /o/ for KO; the most natural LA rendition of /Knosos/ "
            "is KU-NI-SU); (b) Egyptian kn-w-s3, which Helck identified "
            "as Knossos in 1979 well before our project; (c) HT 10 "
            "appears to be a tribute or distribution list with place-name "
            "headers, not a commodity list -- the 'emmer wheat' reading "
            "is itself contested. We agree the Egyptian probability "
            "calculation is heuristic. The full transducer output gives "
            "approximately 10^-2 to 10^-3 per match, not 10^-3 strict; "
            "the joint probability is closer to 10^-5 than 10^-6.\n\n"
            "We will not retreat from KU-NI-SU = Knossos but will "
            "moderate the joint p claim from <10^-6 to ~10^-5."
        ),
        partial_validity=(
            "Younger is largely right that the Egyptian baseline "
            "computation was optimistic. The proper baseline, accounting "
            "for transducer flexibility and the implicit search across "
            "multiple LA candidates per Egyptian target, is 10^-2 to "
            "10^-3 per match, not 10^-3 strict. Joint p ~ 10^-5 is the "
            "honest figure. He is also right that KU-NI-SU 'emmer wheat' "
            "vs 'Knossos' is a genuine open debate -- our reading "
            "should acknowledge it explicitly."
        ),
        impact_on_project=(
            "KU-NI-SU = Knossos: 8-9/10 -> 7-8/10. Egyptian Keftiu joint "
            "p: <10^-6 -> ~10^-5 (still significant). Net: place-name "
            "decipherment remains strong but should be more cautious. "
            "PA-I-TO = Phaistos and SE-TO-I-JA = Setoia survive better "
            "(direct LB orthographic identity)."
        ),
    ),
    Criticism(
        cid="YNG-2",
        severity="MODERATE",
        headline=(
            "KU-PA3-NU as 'clan name' / 'personnel tracked across "
            "tablets in 7+ tablets' is over-interpretation -- it could "
            "just be a personal name"
        ),
        voice=(
            "You list KU-PA3-NU as 'personnel tracked across tablets', "
            "implying an administrative actor with a specific clan or "
            "title. The word appears on 7+ HT tablets in entries that "
            "are CONSISTENT with personal-name slots. But 'consistent "
            "with personal-name slots' across 7 tablets does not warrant "
            "the inference 'tracked across the administration'. We do "
            "not know whether KU-PA3-NU is one individual, a family "
            "name, a homonymous set of individuals, or a title. The "
            "personnel-tracking framing implies a level of "
            "administrative confidence that the data do not bear.\n\n"
            "The same critique applies to most of your KU-PA3-NU-class "
            "personnel names. You want them to be clan structures "
            "because clan structures support Tyrsenian-style social "
            "organisation. The data are consistent with that. They are "
            "ALSO consistent with: independent personal names that "
            "happen to recur, a generic title, or accidental "
            "recurrence in a small corpus. You are reading more into "
            "the prosopography than the corpus supports."
        ),
        response=(
            "The KU-PA3-NU recurrence (7 attestations across distinct "
            "HT tablets in personal-name slots) is a real distributional "
            "fact. The administrative-actor interpretation is the "
            "simplest reading -- LB does the same: a-ko-so-ta is a "
            "single official tracked across multiple Pylos tablets. "
            "We do not claim KU-PA3-NU is a 'clan'; we claim it is "
            "RECURRING in personal-name slots, which is consistent "
            "with an individual or a familial designator. The clan "
            "interpretation is one possibility among several."
        ),
        partial_validity=(
            "Younger is right that the framing in some passages of "
            "the white paper overcharges KU-PA3-NU and similar "
            "personnel names. The defensible claim is 'recurring "
            "personal-name slot' (which is informative for "
            "administrative structure) without committing to "
            "'individual identity' or 'clan'."
        ),
        impact_on_project=(
            "Personnel-prosopography claims: confidence currently "
            "implicit ~6/10, should be ~5/10 with explicit framing "
            "as 'recurring slot, identity uncertain'. Administrative-"
            "structure claims (102 scribes, 51 substantive scribes) "
            "are not affected -- those rest on hand-attribution, "
            "not name interpretation."
        ),
    ),
    Criticism(
        cid="YNG-3",
        severity="SEVERE",
        headline=(
            "Your lexicon is shaped by your priors -- the Tyrsenian "
            "reading is what you went looking for, and you found it"
        ),
        voice=(
            "Look at the project's evolution. Round 22 finds Tyrsenian "
            "phonotactic. Round 23 looks for Etruscan lexical cognates "
            "and finds 24/88 (statistically null, by your own "
            "admission). Round 24 looks for Etruscan grammatical "
            "parallels (case suffixes; you find them). Round 25 runs "
            "a Bayesian model with Tyrsenian-areal as one of the "
            "hypotheses; it wins. Round 26 finds the sound-rule failure "
            "but does not let it kill Tyrsenian; instead Tyrsenian-"
            "areal is retained because 'areal' does not require sound "
            "rules. Round 27-30 add Anatolian, Hattic, Neolithic-"
            "substrate hypotheses, each of which is rejected, leaving "
            "Tyrsenian as the residual winner.\n\n"
            "This is not a decipherment process. It is a confirmation-"
            "bias loop. You started with Tyrsenian as the working "
            "model and you eliminated alternatives one by one until "
            "Tyrsenian was the only thing left. Look at your "
            "etruscan_full_sweep tested 191 Etruscan words. Of those, "
            "your own red-team review notes that 7 of 10 multi-syllable "
            "Etruscan numbers had ZERO matches, and so do most Etruscan "
            "deity names. Those are NULL results -- they should reduce "
            "your confidence in Tyrsenian. Instead they get briefly "
            "noted in the Weaknesses section and never integrated into "
            "the Bayesian update.\n\n"
            "I will say it clearly: I do not believe your lexicon. I "
            "believe you have found (1) administrative arithmetic, (2) "
            "logograms, (3) place names that already had readings via "
            "LB, (4) one or two cult titles, and (5) a typological "
            "profile. The 59-entry tier-3 vocabulary database includes "
            "many forms that, to my reading of the contexts, are at "
            "best chance matches with whatever comparator language you "
            "tested."
        ),
        response=(
            "The confirmation-bias risk is real and we have addressed "
            "it in three concrete ways: (a) the red-team review explicitly "
            "noted the chance-compatibility of Etruscan lexical cognates "
            "(p=0.85, indistinguishable from random CV) and downgraded "
            "the lexical claims accordingly -- they sit at 3/10 confidence; "
            "(b) the Round 22 ML phonotactic classifier was VOCABULARY-"
            "FREE -- it does not see specific lexical comparisons -- and "
            "still placed Tyrsenian top; (c) the Round 30 7-method ML "
            "revalidation independently corroborated this. The "
            "Tyrsenian-typological claim does NOT rest on the lexicon.\n\n"
            "On the lexicon specifically: we agree with Younger. The "
            "59-entry tier-3 vocabulary should be split into a high-"
            "confidence shelf (place-names + KU-RO + a handful of cult "
            "titles + commodity logograms ~ 25 items) and a low-"
            "confidence working list (the remaining 34 items)."
        ),
        partial_validity=(
            "Younger is substantially right. The lexicon HAS been "
            "shaped by the comparator search, and the project has not "
            "been rigorous about re-running the exact same protocol "
            "against, say, Sumerian or Hattic or Vasconic to ensure "
            "the Tyrsenian hit-rate is genuinely higher. The Round 30 "
            "ML revalidation does provide vocabulary-free corroboration "
            "of the typological profile, which is the project's "
            "strongest defence against the confirmation-bias charge -- "
            "but the lexicon-level work IS shaped by Tyrsenian priors."
        ),
        impact_on_project=(
            "Lexical cognate claims: already at 3/10, should stay "
            "there or go lower. Tier-3 vocabulary database: should be "
            "explicitly split into HIGH (~25 items, robust on multiple "
            "criteria) and LOW (~34 items, single-criterion). "
            "Tyrsenian-typological claim (Round 22, Round 30 ML): "
            "8/10 stands. Tyrsenian-areal Bayesian P=97.21%: should "
            "be moderated to reflect that the lexicon evidence row "
            "is weaker than presented."
        ),
    ),
    Criticism(
        cid="YNG-4",
        severity="MODERATE",
        headline=(
            "Many of your 'cognate' matches are short-form coincidences"
        ),
        voice=(
            "Your red-team review correctly noted this: 2-syllable "
            "candidates have intrinsically high random-match rates. "
            "Random forms like A-NA, KU-PA, A-RI generate 20-30 "
            "substring matches in the corpus by chance. Yet you have "
            "claimed cognates in this length range: A-I = ais 'god' "
            "(2 sylls), KA-PA = capa (2 sylls), MU-RU = mulu (2 sylls), "
            "MA-RU = maru (2 sylls). Each of these is in the chance-"
            "compatible zone. You acknowledge this for some (downgrading "
            "A-I and KA-PA in the red-team review) but you keep MU-RU "
            "and MA-RU in the synthesis at 'suggestive' tier.\n\n"
            "If you applied the same length-control rule to ALL your "
            "cognates -- demote anything below 3 syllables to chance-"
            "compatible -- you would have approximately 4 surviving "
            "cognates: A-TA-RE, TU-RU-SA, U-NA-KA-NA-SI (multi-syllable, "
            "internally productive), and one or two place-names. Four "
            "cognates do not constitute a Tyrsenian relationship."
        ),
        response=(
            "The length-control rule is good methodology and we will "
            "apply it more strictly. After applying it: surviving "
            "candidates are A-TA-RE (3 sylls, p=0.004), TU-RU-SA (3 "
            "sylls, p=0.004), U-NA-KA-NA-SI (multi-syllable, productive "
            "paradigm), and the multi-syllabic place-names PA-I-TO, "
            "KU-NI-SU, SU-KI-RI-TA, SE-TO-I-JA. The 2-syllable "
            "candidates (MU-RU, MA-RU, A-I, KA-PA) should be marked "
            "CHANCE-COMPATIBLE."
        ),
        partial_validity=(
            "Younger is right. The 2-syllable cognates should be "
            "explicitly flagged chance-compatible. The lexicon thereby "
            "shrinks. We accept this."
        ),
        impact_on_project=(
            "Lexical cognate count drops from ~24 (Etruscan sweep) "
            "to ~4-6 multi-syllable candidates. The Tyrsenian-areal "
            "Bayesian likelihood update from lexicon thereby weakens. "
            "Final posteriors: H_AREA might drop from 97.21% to ~92-94%. "
            "Headline conclusions stand."
        ),
    ),
    Criticism(
        cid="YNG-5",
        severity="SEVERE",
        headline=(
            "Eteocretan as sister-language is a fragile claim built "
            "on one bilingual word"
        ),
        voice=(
            "Your Round 29 finding that Eteocretan is a SISTER (not "
            "a descendant) of Linear A, with 19.4% lexical retention "
            "over 1000 years, hinges on TWO bilingual matches: "
            "tuprmerieia ~ DU-PU2-RE, and inai ~ I-NA-I-DA. The first "
            "match is real but the phonological mapping (tuprm- "
            "preceded by I-NA- pattern) is opaque. The second match "
            "rests on ONE attestation of I-NA-I-DA on IOZa11, in "
            "a context that is structural-formula-tail not basic "
            "vocabulary.\n\n"
            "I have written before that 'it is essential to rigorously "
            "separate the study of Eteocretan from that of Linear A "
            "inscriptions'. The Eteocretan corpus is 5-9 inscriptions, "
            "mostly opaque even to specialists. Using it to do a "
            "1000-year glottoclock analysis is over-leveraging a tiny "
            "dataset. 19.4% retention is one number. With a corpus of "
            "77 tokens, the standard error on that 19.4% is enormous "
            "-- probably 10-15 percentage points. The 'sister, not "
            "descendant' verdict is not supported by the data; it is "
            "supported by ONE statistic from a tiny corpus."
        ),
        response=(
            "Eteocretan-as-sister is rated 7/10 in the synthesis, "
            "explicitly noted as resting on small corpus. The "
            "alternative (descendant) is not falsified -- it is "
            "downweighted. The 19.4% number IS noisy and we should "
            "publish a confidence interval (probably ~10-30%). Even "
            "the lower bound is below the 40-50% threshold for direct "
            "descent over 1000 years; the upper bound brings sister-"
            "vs-descendant into the indeterminate zone. Honest framing: "
            "'Sister or descendant; cannot distinguish on present "
            "data.'"
        ),
        partial_validity=(
            "Younger is right. The Eteocretan-sister claim is an "
            "over-extraction from a 77-token corpus. The honest "
            "verdict is 'unclassified, possibly related to LA at "
            "sister or descendant depth, undecidable on present "
            "data'. Confidence should be 4-5/10, not 7/10."
        ),
        impact_on_project=(
            "Eteocretan as SISTER: 7/10 -> 4-5/10 with explicit "
            "indeterminacy. Knock-on effect on H_NEO 'Eteocretan as "
            "collateral branch' framing: weakens, but H_NEO does not "
            "REQUIRE Eteocretan to be a sister specifically -- a "
            "descendant or other-substrate reading is also compatible "
            "with H_NEO."
        ),
    ),
    Criticism(
        cid="YNG-6",
        severity="MODERATE",
        headline=(
            "I-DA-MA-TE on the Arkalochori axes: the reading 'Mother "
            "Idaia' is overconfident"
        ),
        voice=(
            "I-DA-MA-TE on the Arkalochori bronze axes is one of "
            "your '5-star' deity identifications. Your reading: "
            "'Mater Idaia, Mt Ida-Mother goddess'. This is plausible "
            "but the votive inscription is FOUR SIGNS. Not 'Mt Ida' "
            "(I-DA, two signs) plus 'mother' (MA-TE, two signs); just "
            "I-DA-MA-TE as a unit. The decomposition is NOT "
            "self-evident from the LA evidence alone. It is an "
            "interpretation imposed by the parallel with Linear B "
            "DA-MA-TE = Demeter and the toponym Ida.\n\n"
            "Now, I do think DA-MA-TE = Demeter is one of the best "
            "LA->LB continuity findings. But IDA-MATE as a compound "
            "with Mt Ida is an interpretive leap. It could equally "
            "well be I-DA-MA-TE as a single unanalysed name."
        ),
        response=(
            "I-DA-MA-TE -> 'Mother of Ida' rests on (a) the LB DA-MA-TE "
            "= Demeter continuity, which is independent and strong; "
            "(b) the Arkalochori find-context (Mt Ida cave, votive "
            "axes); (c) the recurrence on AR Zf 1 + 2 in a structural "
            "formula slot consistent with theonym. The decomposition "
            "is not self-evident from morphology alone -- Younger is "
            "right -- but the contextual evidence is substantial. We "
            "rate I-DA-MA-TE 5-star primarily on contextual grounds, "
            "not morphological grounds."
        ),
        partial_validity=(
            "Younger is right that the morphological decomposition "
            "I-DA + MA-TE is interpretive. The reading still stands "
            "on contextual + LB-continuity grounds. Confidence is "
            "appropriate at 5-star."
        ),
        impact_on_project=(
            "I-DA-MA-TE 5-star: confidence stands but framing should "
            "say 'contextually anchored, morphologically interpretive'. "
            "DA-MA-TE = Demeter continuity is independent and "
            "remains 5-star."
        ),
    ),
]

younger.closing = (
    "What survives a conservative lexicographic reading: KU-RO arithmetic "
    "(very strong), commodity logograms (very strong), the place-names "
    "PA-I-TO and SU-KI-RI-TA (strong, direct LB orthographic identity), "
    "DA-MA-TE = Demeter continuity (strong), KU-NI-SU (probable Knossos "
    "but with the emmer-wheat alternative not fully ruled out), I-DA-MA-TE "
    "(contextually strong), JA-SA-SA-RA-ME (Anatolian loan, strong), "
    "the agglutinative typology (strong, but not specifically Tyrsenian).\n\n"
    "What does not survive: most short-form lexical cognates, the Form A/B "
    "paradigm, the Eteocretan-as-sister claim at 7/10, much of the personal-"
    "name prosopography, and the H_NEO global framing. The 59-entry tier-3 "
    "vocabulary should shrink to perhaps 25 high-confidence items.\n\n"
    "I do not call this a decipherment. I call it a careful structural "
    "audit of the corpus that has produced solid administrative readings "
    "and a plausible typological profile. That is what should appear in "
    "print, not the H_NEO framing."
)


# ----------------------------------------------------------------------
# REVIEWER 3: BRENT DAVIS
# ----------------------------------------------------------------------

davis = Reviewer(
    name="Brent Davis",
    role=(
        "Statistical methodology specialist; author on Linear A "
        "syllabotactics and significance testing in epigraphy"
    ),
    epigraph=(
        "I will not be commenting on the linguistic substance. I will "
        "comment exclusively on the statistical machinery -- the Bayesian "
        "synthesis, the ML revalidation, the p-values, the corrections, "
        "the priors. This is where the project's confidence numbers come "
        "from, and this is where I have found significant problems."
    ),
)

davis.criticisms = [
    Criticism(
        cid="DAV-1",
        severity="LETHAL",
        headline=(
            "Your Bayesian likelihoods are subjective; the 99.09% "
            "posterior is an artefact of your weight choices"
        ),
        voice=(
            "Let me unpack the formal Bayesian synthesis. You have 11 "
            "hypotheses and 25 evidence pieces, and you compute posteriors "
            "via sequential Kolmogorov updates. For each (hypothesis, "
            "evidence) pair you specify a likelihood P(E|H). Where do "
            "those likelihoods come from?\n\n"
            "Looking at final_bayesian_synthesis.py and "
            "anatolian_bayesian_revalidation.py I see hardcoded numerical "
            "values like P(E=KU_RO_arithmetic | H_NEO) = 0.85, P(E=ML_"
            "Tyrsenian_top3 | H_AREA) = 0.95, etc. These are not "
            "derived from data. They are EXPERT ELICITATION by the "
            "project team. Your 99.09% posterior is a consequence of "
            "your team's chosen likelihoods. With different likelihoods "
            "for the same evidence, I can produce posteriors anywhere "
            "from 30% to 99% on H_NEO.\n\n"
            "Your 'robust under 6 alternative priors' is a robustness "
            "check on PRIORS. It is not a robustness check on "
            "LIKELIHOODS. Likelihood elicitation is the much harder "
            "Bayesian problem and you have not addressed it. A proper "
            "Bayesian audit would (a) elicit likelihoods from multiple "
            "independent experts, (b) propagate uncertainty over "
            "likelihoods (Bayesian model averaging, not point "
            "estimates), (c) report the posterior as a distribution, "
            "not a point.\n\n"
            "Your 99.09% is a single point estimate from a single "
            "likelihood specification. The true posterior, marginalising "
            "over reasonable likelihood disagreement, is likely 60-90%. "
            "That is a very different epistemic position."
        ),
        response=(
            "Davis is correct that likelihoods are elicited, not data-"
            "derived. We did sensitivity-test priors but not likelihoods. "
            "A proper response would be to publish the likelihood table "
            "as an appendix and rerun under at least three plausible "
            "alternative likelihood elicitations. We expect the modal "
            "posterior to remain H_NEO but the magnitude to shrink to "
            "approximately 70-90%, which is the honest range.\n\n"
            "We will commit to this rerun in any peer-reviewed "
            "publication of the work."
        ),
        partial_validity=(
            "Davis is fundamentally right. The 99.09% should not be "
            "the headline number. The honest headline is the modal "
            "ranking (H_NEO > H_AREA > others) plus a posterior "
            "interval that propagates likelihood uncertainty. The "
            "current presentation is misleading by the standards of "
            "rigorous Bayesian analysis."
        ),
        impact_on_project=(
            "H_NEO posterior: 99.09% point estimate is unsupportable. "
            "Realistic interval: 70-90% under reasonable likelihood "
            "uncertainty. Modal ranking (H_NEO > H_AREA > Tyrsenian "
            "genetic > Isolate > others) survives. The 'decisive' "
            "framing of H_NEO does not."
        ),
    ),
    Criticism(
        cid="DAV-2",
        severity="SEVERE",
        headline=(
            "Round 22 ML and Round 30 ML produce CONFLICTING Tyrsenian "
            "rankings -- your methodology is unstable"
        ),
        voice=(
            "Round 22 says Lemnian is the rank-1 Tyrsenian language with "
            "90.2% bootstrap confidence. Round 30 says Etruscan is "
            "rank-1 (mean rank 3.29) and Lemnian is RANK 11 OF 11 (mean "
            "rank 8.86). These are not minor reshuffles. These are "
            "OPPOSITE conclusions from the same corpus, with different "
            "methods.\n\n"
            "Your explanation: 'Round 22's Lemnian-first finding is now "
            "interpreted as a small-corpus artefact of one specific "
            "feature-vector / metric'. Fine -- but if Round 22 is "
            "an artefact, then the 8/10 confidence rating that the "
            "Round 22 result CONTRIBUTES to the synthesis must be "
            "withdrawn. You cannot have it both ways: you cannot count "
            "Round 22 as 'corroboration' for Tyrsenian-cluster while "
            "simultaneously saying the Round 22 specific finding was "
            "wrong.\n\n"
            "More importantly: when two methodologies on the same data "
            "give opposite Tyrsenian-internal rankings, that is "
            "evidence that the SIGNAL is at the limit of the data. "
            "The 'Tyrsenian-cluster' result is not robust at the "
            "INTERNAL level. The cluster is real (something Tyrsenian-"
            "shaped sits in top-3 in 7/7 methods, fine), but WHICH "
            "Tyrsenian language is closest is unstable. That instability "
            "should be propagated into the confidence rating."
        ),
        response=(
            "The 8/10 Tyrsenian-typological confidence rests on the "
            "robust finding 'a Tyrsenian language is in top-3 in 7/7 "
            "methods', which is preserved across Round 22 and Round 30. "
            "Davis is right that the Lemnian-vs-Etruscan ranking is "
            "unstable; we made this explicit in the Round 30 writeup. "
            "The 8/10 confidence is for the cluster claim, not for "
            "the specific identity of the closest reference. The "
            "specific-reference claim should be at 5-6/10 with "
            "Etruscan now favoured but not decisive."
        ),
        partial_validity=(
            "Davis is right. The within-Tyrsenian ranking is unstable "
            "and should be presented with explicit caveat. The cross-"
            "Tyrsenian cluster claim survives. The ML pipeline overall "
            "should be presented as 'Tyrsenian cluster: yes; specific "
            "closest neighbour: indeterminate'."
        ),
        impact_on_project=(
            "Tyrsenian phonotactic TYPE (cluster level): 8/10 stands. "
            "Closest specific Tyrsenian relative (Etruscan vs Lemnian): "
            "5-6/10 with Etruscan moderately favoured. The Round 22 "
            "Lemnian-first finding should be downgraded to 'methodology-"
            "specific artefact' not 'corroborative evidence'."
        ),
    ),
    Criticism(
        cid="DAV-3",
        severity="LETHAL",
        headline=(
            "0/149 Swadesh is consistent with isolate too -- you cannot "
            "use it to infer a Neolithic substrate"
        ),
        voice=(
            "Your Swadesh-100 result: 0/149 multi-sign matches across "
            "Etruscan, Lemnian, Hurrian, Hittite, Luwian. You then "
            "claim this is 'predicted by H_NEO' (because at 9000-year "
            "depth, basic vocabulary is gone) and 'predicted by H_ISO' "
            "(because an isolate has no relatives by definition).\n\n"
            "The H_ISO prediction is OF COURSE consistent with 0/149: "
            "an isolate has no comparators by definition. So is H_NEO. "
            "So is 'extraterrestrial language transmitted by aliens'. "
            "ANY hypothesis that LA has no detectable basic-vocabulary "
            "relationship to known families is consistent with 0/149. "
            "This evidence does not distinguish H_NEO from H_ISO from "
            "any of dozens of equally compatible alternative hypotheses.\n\n"
            "Yet your Bayesian update computes that 0/149 is informative "
            "about H_NEO -- the likelihood ratio P(0/149 | H_NEO) / "
            "P(0/149 | H_AREA) is non-trivially > 1 in your model. "
            "How? Because you have separately specified that under "
            "H_AREA, you would expect *some* Swadesh hits (Sprachbund "
            "diffusion of basic vocabulary is observed in some areal "
            "settings). That assumption is not data-derived and is "
            "the load-bearing premise that makes 0/149 evidence for "
            "H_NEO over H_AREA.\n\n"
            "Strip out that assumption and 0/149 says: 'no detectable "
            "basic-vocabulary relationship'. That fact is consistent "
            "with H_ISO, H_NEO, and many other hypotheses. It does NOT "
            "support H_NEO over the alternatives."
        ),
        response=(
            "Davis is right. The 0/149 Swadesh result is genuinely "
            "consistent with H_ISO and many other hypotheses; the "
            "Bayesian model gives it weight against H_AREA only "
            "because of an assumption that areal Sprachbund typically "
            "produces some basic-vocabulary diffusion. That assumption "
            "is debatable. Removing it, 0/149 contributes very little "
            "to discriminating among non-genetic hypotheses.\n\n"
            "Where 0/149 IS informative is against the GENETIC "
            "hypotheses (genetic Tyrsenian, genetic Hattic, etc.). "
            "Those predict ~5-15% basic-vocabulary retention at "
            "comparable time depths. 0/149 strongly disfavours them. "
            "But it does not pick out H_NEO specifically over H_ISO."
        ),
        partial_validity=(
            "Davis is right. 0/149 is informative against the GENETIC "
            "hypotheses but not informative for H_NEO over H_ISO. "
            "The Bayesian model should be rerun with this corrected "
            "likelihood structure. Expected effect: H_ISO posterior "
            "rises somewhat (from 0.56% perhaps to 5-10%) and H_NEO "
            "drops correspondingly."
        ),
        impact_on_project=(
            "H_NEO vs H_ISO discrimination: weakened. H_NEO 99.09% -> "
            "more like 80-90% with H_ISO at 5-10%. Genetic-Tyrsenian, "
            "Hurrian, Hattic, Anatolian-IE: still convincingly "
            "rejected by Swadesh. The headline 'H_NEO is decisive' "
            "becomes 'H_NEO is modal but H_ISO retains a non-trivial "
            "share'."
        ),
    ),
    Criticism(
        cid="DAV-4",
        severity="LETHAL",
        headline=(
            "The sound-correspondence audit was correct -- but you "
            "did not follow through. If no correspondences hold, the "
            "relationship hypothesis is dead."
        ),
        voice=(
            "You ran a sound-correspondence audit (Round 26). All 8 "
            "named sound rules failed the Ringe/Bomhard regularity "
            "bar. Zero non-trivial systematic correspondences passed. "
            "This is the OUTCOME the comparative method requires for "
            "rejecting genetic Tyrsenian. You correctly accepted that "
            "rejection.\n\n"
            "But then you retained Tyrsenian-AREAL at high confidence "
            "(97.21% Bayesian). You retained Tyrsenian-NEOLITHIC (H_NEO) "
            "at 99.09%. Both of these are still TYRSENIAN claims. They "
            "have inherited the family label even though the sound-"
            "correspondence test that would justify the family label "
            "FAILED.\n\n"
            "Logically: if sound rules fail, the GENETIC connection "
            "is dead, and 'AREAL' is just a name for 'we found "
            "morphological similarity'. The 'NEOLITHIC SUBSTRATE' "
            "version is even worse -- it claims a deep genetic "
            "ancestry while admitting that no sound rules are "
            "recoverable. That is an unfalsifiable position. You "
            "have moved from 'genetic Tyrsenian' (testable, failed) "
            "to 'Neolithic Aegean Tyrsenian-shaped substrate' "
            "(untestable). The hypothesis has been protected, not "
            "supported.\n\n"
            "The honest follow-through: when sound rules fail, "
            "withdraw the family label entirely. Keep the typological "
            "observation. Do NOT call the result 'Tyrsenian'. Call "
            "it 'agglutinative, single-stop-series, suffix-dominant, "
            "non-IE non-Semitic non-Hattic'. That is what your "
            "evidence supports."
        ),
        response=(
            "We accept this in part. The 'Tyrsenian-AREAL' label is "
            "a TYPOLOGICAL claim with the family name attached as "
            "shorthand for 'closest typological neighbour'. In "
            "publication we should prefer the typological description. "
            "The 'Tyrsenian-NEOLITHIC' label is more problematic and "
            "Davis is right that retaining 'Tyrsenian' in the name "
            "imports a family commitment we cannot defend.\n\n"
            "The defensible H_NEO is: 'Linear A is a deep Aegean-"
            "Neolithic substrate language; Tyrsenian is the closest "
            "attested typological neighbour but is not asserted as "
            "an ancestor or sister'. That framing survives the sound-"
            "correspondence failure. The family-label H_NEO needs "
            "to be retired."
        ),
        partial_validity=(
            "Davis is right. The 'Tyrsenian-X' family-label across "
            "areal, genetic, Neolithic positions is rhetorically "
            "loose and imports a family commitment not warranted "
            "by the failed sound-rules test. The honest formulation "
            "is the type-based one. The H_NEO 'Neolithic substrate' "
            "framing should be uncoupled from the Tyrsenian family "
            "name."
        ),
        impact_on_project=(
            "Headline framing: 'Linear A is Tyrsenian-areal/Neolithic-"
            "substrate' should become 'Linear A is non-IE non-Semitic "
            "non-Hattic agglutinative, with a typological profile "
            "best matched by Tyrsenian'. Confidence in the typological "
            "claim: 8/10 stands. Confidence in any Tyrsenian-FAMILY "
            "claim: 0-3/10 (genetic dead; areal/neolithic over-extends "
            "the typological observation)."
        ),
    ),
    Criticism(
        cid="DAV-5",
        severity="SEVERE",
        headline=(
            "Multiple-comparisons across 130+ analyses: you have not "
            "FDR-corrected at the project level"
        ),
        voice=(
            "You report Benjamini-Hochberg corrections within individual "
            "analyses (good). But you have run 130+ analyses, generating "
            "potentially thousands of statistical claims across the "
            "project. The PROJECT-LEVEL FDR is the relevant control. "
            "You have not computed it.\n\n"
            "If the project ran 1000 hypothesis tests at q=0.05, the "
            "expected number of false positives is 50. Your 'BH-FDR-"
            "surviving claims' tally of 16 (out of 22) tests AT THE "
            "INDIVIDUAL ANALYSIS LEVEL does not correct for the fact "
            "that those 22 tests were chosen from a larger pool. If "
            "the larger pool was, say, 200 test-runs (a fair estimate "
            "given 130+ analyses each running multiple sub-tests), "
            "the expected false-positive count among 'BH-surviving' "
            "claims is 200 * 0.05 = 10. So 16 surviving out of 22 is "
            "good -- but only 6 of them are evidence above the false-"
            "positive rate.\n\n"
            "Your 'KU-RO arithmetic at p=0.001' and 'Phaistos sign-02 "
            "at p=2e-14' survive any reasonable project-level "
            "correction (those are 12-sigma findings). But the "
            "'NA-SI double marking p=1.44e-06', the 'Pre-Greek "
            "substrate p=8.9e-08', the '*118 dry-measure 24-inscription "
            "concentration', the 'Hattic three exact hits' -- those "
            "are in the marginal zone where project-level FDR matters.\n\n"
            "I would not call any of those 'surviving' until you do "
            "the proper project-level correction."
        ),
        response=(
            "Davis is right. We do not have a project-level FDR "
            "calculation. The within-analysis BH corrections were "
            "adequate at the individual-test level but do not "
            "control the global error rate.\n\n"
            "A reasonable retrospective adjustment: count all "
            "p-value-bearing claims across the 130+ analyses (we "
            "estimate 200-400 distinct tests), apply a global BH "
            "correction at q=0.05, report which claims survive. "
            "Expected outcome: the 12-sigma findings (KU-RO, "
            "Phaistos sign-02 word-initial) survive trivially. "
            "The mid-significance findings (NA-SI, Pre-Greek, "
            "Hattic) may or may not. We commit to this rerun."
        ),
        partial_validity=(
            "Davis is right. Project-level FDR has not been computed "
            "and is the proper standard. We expect 5-8 mid-tier "
            "claims to fail under proper project-level correction "
            "but the headline-tier claims (KU-RO, logograms, place-"
            "names, Egyptian Keftiu) to survive."
        ),
        impact_on_project=(
            "Project-level FDR rerun is required. Expected effect: "
            "reduce the count of 'BH-surviving' claims from 16 to "
            "perhaps 8-10. The headline conclusions (administrative-"
            "arithmetic, logograms, place-names, typological profile) "
            "are not affected. Several mid-tier claims may need "
            "downgrading."
        ),
    ),
    Criticism(
        cid="DAV-6",
        severity="MODERATE",
        headline=(
            "The 'Bayes factor 274,770' for H_PRESERVE is implausibly "
            "large for the data quality"
        ),
        voice=(
            "Your LA->LB continuity audit returns Bayes factor 274,770 "
            "for H_PRESERVE over the runner-up H_SUBSTRATE. A Bayes "
            "factor of that magnitude is normally seen in either (a) "
            "a fundamental physical constant measurement, or (b) a "
            "calculation where one of the alternative hypotheses has "
            "been assigned a vanishingly small likelihood. Look at "
            "the lb_continuity_audit.py code -- I suspect option (b).\n\n"
            "Bayes factors of >100 are 'decisive' on the Jeffreys "
            "scale. >10000 are 'essentially impossible' otherwise. "
            "274,770 means your model is asserting that H_SUBSTRATE "
            "(Mycenaeans bringing their own onomastic substrate) is "
            "essentially impossible. That is too strong a claim for "
            "a 299-lexeme audit with PARTIAL/DRIFT classification "
            "judgements that have human-coding noise.\n\n"
            "I would expect a defensible Bayes factor in this range "
            "to be 50-500, not 274,770. The number is a red flag: "
            "either the alternative hypothesis was specified too "
            "tightly or the prior on individual matches was set too "
            "extreme. In either case, the headline 'Bayes factor "
            "274,770' is misleading and should be rerun with more "
            "robust priors."
        ),
        response=(
            "The 274,770 figure is correct in arithmetic but, Davis "
            "is right, depends on the likelihood specification for "
            "H_SUBSTRATE. Under H_SUBSTRATE, the Mycenaeans would "
            "bring their own theonyms and toponyms; the LA->LB 46% "
            "continuity in places and theonyms is essentially "
            "impossible under that model.\n\n"
            "A more robust H_SUBSTRATE would allow that some local "
            "names are inevitably borrowed (which is empirically the "
            "case: Mycenaeans took 'Athanai' from pre-Greek). With "
            "this softer alternative, the Bayes factor would drop to "
            "100-1000, still 'decisive' on the Jeffreys scale.\n\n"
            "We will rerun with the softer alternative and report "
            "the more conservative Bayes factor. The qualitative "
            "conclusion (Mycenaeans preserved names, replaced admin) "
            "stands."
        ),
        partial_validity=(
            "Davis is right. The 274,770 Bayes factor is too large "
            "to be defensible without re-examining the alternative "
            "hypothesis. The directional claim (H_PRESERVE > "
            "H_SUBSTRATE) is correct; the magnitude is overstated."
        ),
        impact_on_project=(
            "H_PRESERVE vs H_SUBSTRATE: directional finding stands. "
            "Bayes factor magnitude 274,770 -> defensible 100-1000. "
            "Headline 'Mycenaeans preserved names, replaced admin' "
            "remains 9/10."
        ),
    ),
]

davis.closing = (
    "From a purely statistical standpoint: the project has done good "
    "work on the components that admit standard tests (KU-RO arithmetic, "
    "logogram pictography, sign-distribution diagnostics, the Round "
    "22 ML phonotactic classifier as a cluster-level claim). It has "
    "overstated the global Bayesian synthesis by elicitor-specifying "
    "likelihoods without uncertainty propagation, by failing to "
    "project-level FDR-correct, by presenting Bayes factors of "
    "implausible magnitude, and by inheriting family-label assumptions "
    "(Tyrsenian) past the point where the comparative-method test "
    "(failed sound rules) would justify withdrawing them.\n\n"
    "If I were to publish this work: I would report a few high-confidence "
    "decipherment claims with proper FDR correction; report a "
    "typological profile (agglutinative, suffix-dominant, single stop "
    "series) without family commitment; report the LA->LB continuity "
    "audit with a more conservative Bayes factor; and explicitly "
    "decline to assign a global posterior to H_NEO until the likelihood "
    "uncertainty has been propagated. The honest headline is 'Linear A "
    "shares typological features with Tyrsenian; family-level "
    "classification is undetermined and the comparative-method tests "
    "that would resolve it have failed'."
)


# ----------------------------------------------------------------------
# REVIEWER 4: ESTER SALGARELLA
# ----------------------------------------------------------------------

salgarella = Reviewer(
    name="Ester Salgarella",
    role=(
        "Palaeographic expert; creator of the SigLA database "
        "(Salgarella & Castellan 2021); author of 'Aegean Linear "
        "Script(s)' (CUP 2020)"
    ),
    epigraph=(
        "I will focus on the palaeographic and graphic-system claims of "
        "the project. The SigLA database (sigla.phis.me) provides "
        "exhaustive sign-form data for Linear A and Cretan Hieroglyphic. "
        "The project's claims about sign continuity, sign values, and "
        "graphic-system relationships are testable against SigLA -- "
        "and most of them have not been so tested."
    ),
)

salgarella.criticisms = [
    Criticism(
        cid="SAL-1",
        severity="SEVERE",
        headline=(
            "Your palaeographic claims are weak; you do not engage "
            "with the sign-form data the SigLA database provides"
        ),
        voice=(
            "The project cites SigLA in passing (one mention as a "
            "data source) but does not USE it as the palaeographic "
            "evidence base. SigLA contains over 30,000 individual sign "
            "occurrences, each with date, scribe, findspot, and a "
            "structured sign-form code. Any claim about sign continuity, "
            "sign value, or graphic-system stability MUST be tested "
            "against SigLA. The project does not do this.\n\n"
            "Specifically: your 'Cretan Hieroglyphic / Linear A 82.6% "
            "logogram continuity' is computed from the CHIC-LA logogram "
            "list (Olivier-Godart and Younger). It does not engage with "
            "the FORM evidence -- whether the same logogram has the same "
            "graphic shape across CH and LA, with what variation, on what "
            "scribal hands. SigLA shows that several of the '82.6% "
            "continuous' logograms have substantially different forms "
            "in CH vs LA, suggesting parallel innovation rather than "
            "direct continuity for some.\n\n"
            "Similarly your sign value claims (especially *301 = JO, "
            "but also several A-only signs) are computed without "
            "consulting SigLA's form-distribution data, which can "
            "discriminate between (a) a single sign with stable value "
            "and (b) a sign-form bundle that may correspond to multiple "
            "phonetic targets. Your A-only signs analysis treats each "
            "sign as monolithic. SigLA shows it isn't.\n\n"
            "The Round 28 cretan_hieroglyphic_deep.py is the closest "
            "the project comes to a palaeographic engagement, but it "
            "uses Olivier-Godart-Younger sign tables, not SigLA's "
            "individual-attestation data. This is a major missed "
            "opportunity."
        ),
        response=(
            "Salgarella is right that we have not engaged with SigLA "
            "at the form-distribution level. The 82.6% CH-LA continuity "
            "is at the LOGOGRAM-INVENTORY level, not at the sign-FORM "
            "level. We agree this should be tightened.\n\n"
            "A proper SigLA-engaged audit would (a) check each "
            "claimed continuous logogram against its individual form "
            "distribution in CH and LA; (b) test the *301 = JO "
            "hypothesis against the *301 form-bundle in SigLA; (c) "
            "audit the A-only signs for form-internal variation that "
            "might suggest multiple phonetic targets.\n\n"
            "We commit to a SigLA-engaged palaeographic audit in the "
            "next round. Expected outcome: 82.6% CH-LA continuity may "
            "drop to 70-75% under form-strict criteria; *301 = JO "
            "may be further weakened or qualified."
        ),
        partial_validity=(
            "Fully right. The palaeographic dimension is the project's "
            "weakest methodological strand. SigLA-engagement should "
            "be a Round 32+ priority."
        ),
        impact_on_project=(
            "CH-LA continuity claim: 82.6% -> tentatively 70-75% under "
            "form-strict criteria, pending SigLA audit. *301 = JO: "
            "already 4/10, further weakened. A-only signs analysis: "
            "needs revision. Headline impact: moderate. The CH-LA "
            "same-language conclusion stands, but the magnitude "
            "should be more conservative."
        ),
    ),
    Criticism(
        cid="SAL-2",
        severity="LETHAL",
        headline=(
            "*301 = JO is one of MANY claimed values; all are unprovable "
            "and the project's 'best heuristic candidate' framing is "
            "rhetorically misleading"
        ),
        voice=(
            "Sign *301 has had at least seven proposed phonetic values "
            "in the literature: JO (project's), ZI, QU, WU, JU, YO, SE. "
            "Each proposal has its own arguments from distribution and "
            "context. Your project ran a 'systematic brute-force "
            "evaluation of all syllabary-gap candidates' and concluded "
            "JO is the BEST HEURISTIC candidate but not statistically "
            "significant.\n\n"
            "I respect the brute-force evaluation. But the framing "
            "'best heuristic candidate' implies privileged status that "
            "is not warranted. *301 is one of LA's most frequent signs "
            "(290 attestations, 82% standalone), and standalone "
            "frequency is the dominant feature you used to argue for "
            "JO. But standalone frequency is consistent with MANY "
            "syllable values -- it is consistent with SE, JU, YO, ZI, "
            "any high-frequency syllable. The brute-force evaluation "
            "did NOT discriminate JO from these.\n\n"
            "The honest framing: '*301 = JO is one of several plausible "
            "candidates; the brute-force evaluation does not "
            "discriminate among them; we use JO heuristically in some "
            "transcriptions but the value is unproven'. Currently you "
            "have JO at 4/10. Closer to 2-3/10 in my view, given that "
            "the brute-force evaluation actually ruled NOTHING out.\n\n"
            "And this matters because *301 appears in the libation "
            "formula (A-TA-I-*301-WA-JA). If *301 has another value, "
            "the formula reading shifts. You should not be asserting "
            "any specific reading of the formula until *301 is "
            "discriminated against alternatives, which the corpus may "
            "not be able to do."
        ),
        response=(
            "Salgarella is right that the JO assignment is heuristic "
            "and the brute-force evaluation did not statistically "
            "discriminate it from alternatives. The 4/10 confidence "
            "should arguably be 2-3/10. We commit to revising the "
            "framing.\n\n"
            "However, the claim that A-TA-I-*301-WA-JA is a stable "
            "formula does NOT depend on *301's specific value. The "
            "structural reading of the libation formula remains valid "
            "with *301 left as an unknown."
        ),
        partial_validity=(
            "Fully right on the *301 = JO downgrade. The 4/10 is too "
            "generous. 2-3/10 is more honest. The libation-formula "
            "structural reading should be presented with *301 left "
            "as an unknown."
        ),
        impact_on_project=(
            "*301 = JO: 4/10 -> 2-3/10. Libation-formula structural "
            "reading: unaffected (it does not depend on *301's value). "
            "Any presentation that uses 'JO' in transcription should "
            "be marked tentative."
        ),
    ),
    Criticism(
        cid="SAL-3",
        severity="SEVERE",
        headline=(
            "Cretan Hieroglyphic continuity isn't established with "
            "the rigor your 7-8/10 confidence claims"
        ),
        voice=(
            "Your CH-LA continuity (Round 28, 7-8/10 confidence) rests "
            "on (a) 82.6% logogram continuity, (b) decimal numerical "
            "system identity, (c) ten shared word-final positions, "
            "(d) the Arkalochori bridge artefact, (e) Davis 2018 "
            "syllabotactic equivalence at p<0.001.\n\n"
            "Each of these has issues:\n\n"
            "(a) Logogram inventory is a small sample (23 in CHIC). "
            "82.6% of 23 is a finding from a small set; the binomial "
            "confidence interval is wide.\n\n"
            "(b) Decimal numerals are SHARED ACROSS CH AND LA, fine. "
            "But decimal numerals are also independent inventions in "
            "many other scripts. Decimal continuity does not "
            "discriminate same-language from same-cultural-tradition.\n\n"
            "(c) Ten shared word-finals is interesting but the syllabary "
            "is small (~90 syllabograms in CH, ~95 in LA). Ten shared "
            "finals out of 95 is not particularly more than chance. A "
            "permutation test would tell you the actual significance.\n\n"
            "(d) The Arkalochori axes inscription (4 signs, I-DA-MA-TE) "
            "appears in BOTH CH and LA contexts but the actual "
            "transitional Arkalochori set is small. The 'bridge artefact' "
            "claim is supported by ~10-15 signs in transitional context. "
            "Over-reading.\n\n"
            "(e) Davis 2018 syllabotactic equivalence is real, p<0.001, "
            "but it is at the level of CV-pattern statistics. Two unrelated "
            "languages with similar syllabaries can produce CV-pattern "
            "agreement.\n\n"
            "Each point individually is suggestive. None is decisive. "
            "Combining them, we have STRONG CIRCUMSTANTIAL evidence that "
            "CH and LA are closely related graphic systems with shared "
            "tradition. We do NOT have decisive evidence they encode "
            "the SAME LANGUAGE. The honest reading is 'CH and LA share "
            "a graphic-system tradition; whether they encode the same "
            "language is undetermined'. 7-8/10 same-language confidence "
            "is too high; 5-6/10 is honest."
        ),
        response=(
            "Salgarella is right on this. The CH-LA continuity is "
            "graphic-system continuity, with same-language as the "
            "PARSIMONIOUS hypothesis but not a proven one. The 7-8/10 "
            "confidence overcharges the conclusion.\n\n"
            "Defensible reading: CH and LA share a graphic-system "
            "tradition (8/10). They may encode the same language or "
            "closely related dialects (5-6/10). Decoupling these "
            "is right."
        ),
        partial_validity=(
            "Fully right. The graphic-system claim is much stronger "
            "than the same-language claim. The project should "
            "decouple them."
        ),
        impact_on_project=(
            "CH-LA same-language: 7-8/10 -> 5-6/10. CH-LA graphic-"
            "system continuity: 8/10 (was bundled with same-language; "
            "unbundling makes the strong claim cleaner). H_NEO 'CH "
            "is older form of LA' framing: weakens -- CH may encode a "
            "different but typologically similar language."
        ),
    ),
    Criticism(
        cid="SAL-4",
        severity="MODERATE",
        headline=(
            "Sign network analysis ignores scribe-specific variation"
        ),
        voice=(
            "Your sign-frequency, bigram, and information-theoretic "
            "analyses treat the corpus as if it were produced by a "
            "single scribe. SigLA shows that scribes have substantially "
            "different sign repertoires and frequencies. Scribe 84 "
            "uses sign forms quite different from Scribe 10. Your "
            "aggregate sign distributions average over scribe-specific "
            "patterns and may obscure genuine signal.\n\n"
            "More importantly: when you compute 'word-final position' "
            "frequencies for morphological segmentation, you are pooling "
            "data from 102 scribes spanning 350 years and 53 sites. "
            "If morphology evolved across this period (as it almost "
            "certainly did) the aggregate signal is a smear of "
            "diachronic variation. The five-suffix case system, if real, "
            "may not have been a stable system across the entire LA "
            "corpus. It may be a snapshot-specific phenomenon.\n\n"
            "A scribe-stratified or period-stratified analysis would "
            "be a major improvement. Your project has the data (102 "
            "scribes, 12 periods identified) but does not stratify."
        ),
        response=(
            "Salgarella is right. Scribe-stratified and period-"
            "stratified analyses are not in the current pipeline. They "
            "would be a Round 32+ priority. Expected outcome: the "
            "five-suffix case system would likely be confirmed as "
            "STABLE across scribes/periods, but specific token counts "
            "would shift and some marginal claims (e.g. -KE past tense) "
            "may be even more downgraded under stratified analysis."
        ),
        partial_validity=(
            "Fully right. Scribe and period stratification are good-"
            "practice in epigraphic analysis and the project has not "
            "done it."
        ),
        impact_on_project=(
            "Five-suffix system: likely robust under stratification "
            "but should be tested. -KE past tense (already 3/10): "
            "likely further weakened. Sign-frequency claims: should "
            "be reported with scribe-stratification confidence."
        ),
    ),
    Criticism(
        cid="SAL-5",
        severity="MODERATE",
        headline=(
            "Your A-only signs analysis is shallow and misses key "
            "palaeographic distinctions"
        ),
        voice=(
            "You note that 35% of LA syllabograms are 'A-only' (no LB "
            "homomorph) and infer that their values must be reconstructed "
            "indirectly. Fine. But A-only signs are a HETEROGENEOUS "
            "category: some are LA-specific innovations, some are "
            "older signs that LB simplified out, some are scribe-"
            "specific variants that may not be 'signs' in any stable "
            "sense.\n\n"
            "SigLA distinguishes these subcategories. Your project does "
            "not. As a result, your 'A-only sign value reconstructions' "
            "are not differentiated by reconstruction-strength: an "
            "older-than-LB sign reconstruction (relatively trustworthy) "
            "is presented at the same confidence as a possible-scribal-"
            "variant (much less trustworthy).\n\n"
            "Recommendation: stratify the A-only sign list by SigLA "
            "category (innovation vs simplification vs variant) and "
            "rerun any analyses that depend on A-only sign values."
        ),
        response=(
            "Salgarella is right. The A-only category is heterogeneous "
            "and the project has not stratified. Sign value "
            "reconstructions for A-only signs (which include *301) "
            "should be revisited under stratification."
        ),
        partial_validity=(
            "Fully right. This is a methodological gap that the "
            "palaeographic specialist would naturally see."
        ),
        impact_on_project=(
            "A-only sign reconstructions: should be presented with "
            "category-stratified confidence. *301 (already affected "
            "by SAL-2): further weakened. Other A-only signs in the "
            "lexicon: stratification needed."
        ),
    ),
]

salgarella.closing = (
    "From a palaeographic and graphic-system standpoint: the project "
    "has done careful work at the corpus-level (sign frequencies, "
    "bigrams, distributional statistics) but has not engaged with "
    "the individual-attestation evidence that SigLA provides. As a "
    "result, several claims (CH-LA same-language at 7-8/10, *301 = "
    "JO at 4/10, the A-only signs as a coherent category) are "
    "presented at higher confidence than their underlying palaeographic "
    "evidence supports.\n\n"
    "The CH-LA graphic-system continuity is real and important. The "
    "Arkalochori I-DA-MA-TE finding is a genuine bridge. The fraction "
    "system shared with CH is striking. These survive my critique. "
    "But the leap from graphic-system continuity to same-language "
    "encoding is a leap, and the project does it without the "
    "palaeographic engagement that would justify the leap.\n\n"
    "Recommendation: a Round 32+ palaeographic audit using SigLA's "
    "individual-attestation data, stratified by scribe and period, "
    "with explicit handling of A-only sign heterogeneity. The "
    "decipherment claims will benefit from this discipline; the "
    "headline conclusions will likely retain their direction but "
    "lose magnitude in the right places."
)


# ----------------------------------------------------------------------
# AGGREGATE: severity counting and risk register
# ----------------------------------------------------------------------


def severity_count(reviewers: List[Reviewer]) -> dict:
    counts = {"LETHAL": 0, "SEVERE": 0, "MODERATE": 0, "SOFT": 0}
    by_voice = {r.name: dict(counts) for r in reviewers}
    for r in reviewers:
        for c in r.criticisms:
            counts[c.severity] = counts.get(c.severity, 0) + 1
            by_voice[r.name][c.severity] = (
                by_voice[r.name].get(c.severity, 0) + 1
            )
    return {"total": counts, "by_voice": by_voice}


def render_aggregate(reviewers: List[Reviewer]) -> str:
    out = []
    out.append(banner("AGGREGATE SEVERITY MATRIX"))
    counts = severity_count(reviewers)
    total = counts["total"]
    out.append("")
    out.append(
        f"  TOTAL CRITICISMS: {sum(total.values())} across {len(reviewers)} reviewers"
    )
    out.append(
        f"    LETHAL   = {total.get('LETHAL', 0)}"
        f"    SEVERE   = {total.get('SEVERE', 0)}"
        f"    MODERATE = {total.get('MODERATE', 0)}"
        f"    SOFT     = {total.get('SOFT', 0)}"
    )
    out.append("")
    out.append("  PER REVIEWER:")
    for r in reviewers:
        bv = counts["by_voice"][r.name]
        out.append(
            f"    {r.name:20s}  L={bv.get('LETHAL', 0)} "
            f"S={bv.get('SEVERE', 0)} M={bv.get('MODERATE', 0)} "
            f"X={bv.get('SOFT', 0)}"
        )
    return "\n".join(out)


# ----------------------------------------------------------------------
# CONSOLIDATED LETHAL/SEVERE LIST
# ----------------------------------------------------------------------

LETHAL_AND_SEVERE_HEADLINES = [
    # (cid, reviewer, severity, one-line)
]


def collect_top_criticisms(reviewers: List[Reviewer]) -> List[tuple]:
    rows = []
    for r in reviewers:
        for c in r.criticisms:
            if c.severity in ("LETHAL", "SEVERE"):
                rows.append((c.cid, r.name, c.severity, c.headline))
    rows.sort(key=lambda x: (x[2] != "LETHAL", x[1], x[0]))
    return rows


def render_top_criticisms(reviewers: List[Reviewer]) -> str:
    out = []
    out.append(banner("CONSOLIDATED LETHAL + SEVERE LIST"))
    out.append("")
    rows = collect_top_criticisms(reviewers)
    for cid, name, sev, head in rows:
        out.append(f"  {cid}  {severity_marker(sev)}  ({name})")
        wrapped = textwrap.fill(head, width=WIDTH - 8, subsequent_indent="        ")
        out.append("        " + wrapped)
        out.append("")
    return "\n".join(out)


# ----------------------------------------------------------------------
# PROJECT RESPONSE PLAN
# ----------------------------------------------------------------------


def render_response_plan() -> str:
    out = []
    out.append(banner("PROJECT RESPONSE PLAN -- ADDRESSING THE GAUNTLET"))
    out.append("")
    out.append(
        wrap(
            "The four scholars converge on a small set of structural "
            "issues with the project. We do not need to address each of "
            "their 23 individual criticisms separately; we need to "
            "address the underlying methodological commitments that "
            "produced the over-confident headlines. The plan below "
            "is ordered by impact-per-effort: highest-impact items first."
        )
    )
    out.append("")
    out.append("-" * WIDTH)
    out.append("PRIORITY 1 (must do; addresses LETHAL criticisms)")
    out.append("-" * WIDTH)
    out.append("")
    out.append(
        wrap(
            "1.1 BAYESIAN LIKELIHOOD UNCERTAINTY PROPAGATION (DAV-1).\n"
            "    Publish the full likelihood table P(E_i | H_j) used "
            "in final_bayesian_synthesis.py. Elicit at least three "
            "alternative likelihood specifications from team members "
            "with explicit reasoning. Rerun the synthesis under each. "
            "Report the posterior as a distribution, not a point. "
            "Expected H_NEO posterior: 70-90% range, modal H_NEO. "
            "Replace the headline '99.09%' with the honest interval. "
            "Effort: ~1 round. Impact: huge -- removes the single most "
            "damaging methodological criticism."
        )
    )
    out.append("")
    out.append(
        wrap(
            "1.2 PROJECT-LEVEL FDR CORRECTION (DAV-5).\n"
            "    Enumerate every p-value-bearing claim across the 130+ "
            "analyses (estimate 200-400). Apply BH-FDR at q=0.05 across "
            "the full register. Report which claims survive. Expected: "
            "16 within-analysis-survivors -> 8-10 project-level survivors. "
            "Headline-tier claims (KU-RO, logograms, place-names, Egyptian "
            "Keftiu) survive trivially. Mid-tier claims (NA-SI, Pre-Greek, "
            "Hattic three-exact-hits) may need downgrading. Effort: ~1 "
            "round. Impact: large -- restores statistical credibility."
        )
    )
    out.append("")
    out.append(
        wrap(
            "1.3 RETIRE TYRSENIAN AS A FAMILY-LEVEL LABEL (DAV-4, DUH-3).\n"
            "    Replace 'Tyrsenian-areal' and 'Tyrsenian-Neolithic-substrate' "
            "in all forward-facing documents with the typological "
            "description: 'agglutinative, suffix-dominant, single stop "
            "series, non-IE non-Semitic non-Hattic'. Tyrsenian remains "
            "as the closest typological neighbour, not as a family "
            "assignment. The H_NEO 'Neolithic substrate' framing is "
            "decoupled from Tyrsenian. Confidence in the typological "
            "claim: 8/10 stands. Confidence in any Tyrsenian-FAMILY "
            "claim: 0-3/10. Effort: presentational only, ~1 day. "
            "Impact: large -- removes Davis's lethal critique that "
            "the family label survived the failed sound-rules test."
        )
    )
    out.append("")
    out.append(
        wrap(
            "1.4 RECONCILE THE LB-PROJECTION ASSUMPTION (DUH-1).\n"
            "    Add an explicit appendix: 'What survives if LB sign "
            "values for LA are systematically wrong for K signs (k=3, "
            "5, 10)?' For each k, report which claims dissolve and "
            "which survive. Expected: KU-RO arithmetic, logograms, "
            "Egyptian Keftiu toponyms, decimal-and-base-60 metrology "
            "are LB-projection-resistant. Most lexical/Tyrsenian-typo "
            "claims are projection-dependent. Effort: ~1 round. "
            "Impact: large -- forces the project to be honest about "
            "which findings are robust to the deepest methodological "
            "assumption."
        )
    )
    out.append("")
    out.append("-" * WIDTH)
    out.append("PRIORITY 2 (should do; addresses SEVERE criticisms)")
    out.append("-" * WIDTH)
    out.append("")
    out.append(
        wrap(
            "2.1 SPLIT THE 59-ENTRY LEXICON (YNG-3, YNG-4).\n"
            "    Partition the tier-3 vocabulary into HIGH-CONFIDENCE "
            "(~25 items: place-names, KU-RO, KI-RO, the cult titles, "
            "the commodity logograms) and WORKING (~34 items: short-"
            "form lexical cognates, marginal interpretive readings). "
            "Apply length-control rule: any 2-syllable cognate marked "
            "chance-compatible. Effort: 1 day. Impact: medium-large -- "
            "removes Younger's confirmation-bias critique."
        )
    )
    out.append("")
    out.append(
        wrap(
            "2.2 SOFTEN ETEOCRETAN-AS-SISTER (YNG-5).\n"
            "    Eteocretan 19.4% retention has wide standard error on "
            "a 77-token corpus. Compute the bootstrap CI explicitly "
            "(estimated ~10-30%). Reframe Eteocretan as 'related at "
            "sister-or-descendant depth, undecidable on present "
            "data'. Confidence 7/10 -> 5/10. Effort: 0.5 day. Impact: "
            "medium -- removes one of Younger's specific complaints."
        )
    )
    out.append("")
    out.append(
        wrap(
            "2.3 RERUN H_PRESERVE BAYES FACTOR WITH SOFTER ALTERNATIVE "
            "(DAV-6).\n"
            "    The H_SUBSTRATE alternative was specified too tightly. "
            "Rerun with a softer model that allows some name retention "
            "by Mycenaeans. Expected Bayes factor 100-1000 instead of "
            "274,770. The directional claim ('Mycenaeans preserved "
            "names, replaced admin') stands. Effort: 1 day. Impact: "
            "medium."
        )
    )
    out.append("")
    out.append(
        wrap(
            "2.4 TIGHTEN THE LIBATION-FORMULA LANGUAGE (DUH-4).\n"
            "    Remove 'translated' and 'translation' from all "
            "formula-related text. Replace with 'structurally parsed' "
            "or 'structurally read'. State 60% structure / 20% "
            "specific-meaning explicitly. Effort: ~0.5 day. Impact: "
            "small but immediate."
        )
    )
    out.append("")
    out.append(
        wrap(
            "2.5 PALAEOGRAPHIC AUDIT VIA SIGLA (SAL-1, SAL-2, SAL-4, "
            "SAL-5).\n"
            "    Engage SigLA's individual-attestation data: (a) test "
            "each '82.6% continuous' CH-LA logogram against form "
            "distributions; (b) re-evaluate *301 against the form-"
            "bundle; (c) stratify A-only signs into innovation / "
            "simplification / variant categories; (d) report sign-"
            "frequency claims with scribe-stratified confidence. "
            "Effort: 1-2 rounds (substantial new analysis). Impact: "
            "large -- directly addresses Salgarella's critique."
        )
    )
    out.append("")
    out.append("-" * WIDTH)
    out.append("PRIORITY 3 (good to do; addresses MODERATE criticisms)")
    out.append("-" * WIDTH)
    out.append("")
    out.append(
        wrap(
            "3.1 EXCISE FORM A/B FROM THE WORKING SYNTHESIS (DUH-2).\n"
            "    Form A/B at n=4 is below the threshold for inclusion "
            "in any inference. Remove from the libation-formula "
            "structural reading. Note as 'pattern visible, n too "
            "small for statistical claim'. Effort: 1 day."
        )
    )
    out.append("")
    out.append(
        wrap(
            "3.2 SOFTEN THE PERSONNEL-PROSOPOGRAPHY FRAMING (YNG-2).\n"
            "    Remove 'tracked across the administration' framing for "
            "KU-PA3-NU and similar. State as 'recurring personal-name "
            "slot, identity uncertain'. Effort: 0.5 day."
        )
    )
    out.append("")
    out.append(
        wrap(
            "3.3 DECOUPLE CH-LA GRAPHIC AND LINGUISTIC CONTINUITY (SAL-3).\n"
            "    Present the graphic-system continuity (8/10) separately "
            "from the same-language inference (5-6/10). The Arkalochori "
            "I-DA-MA-TE finding remains a strong individual data point. "
            "Effort: 0.5 day."
        )
    )
    out.append("")
    out.append(
        wrap(
            "3.4 TIGHTEN FALSIFIABILITY NARRATIVE (DUH-6).\n"
            "    Name F1 (a bilingual) and F3 (sound rules emerge) as "
            "the two hard tests. Remove emphasis from the count of "
            "16 falsifiers. Honest framing: 'two genuinely independent "
            "hard falsifiability paths, joint probability of triggering "
            "in 25 years approximately 25-30%'. Effort: 0.5 day."
        )
    )
    out.append("")
    out.append("-" * WIDTH)
    out.append("EXPECTED POST-RESPONSE STATE OF THE PROJECT")
    out.append("-" * WIDTH)
    out.append("")
    out.append(
        wrap(
            "After implementing Priority 1 + Priority 2:\n\n"
            "HEADLINE CLAIMS (8-9/10):\n"
            "  - KU-RO arithmetic / decimal+base-60 metrology / "
            "logogram pictography (UNCHANGED)\n"
            "  - Place-name decipherments via LB orthographic identity "
            "(slight downgrade on KU-NI-SU, otherwise unchanged)\n"
            "  - LA->LB continuity audit (slight downgrade in BF "
            "magnitude; direction unchanged)\n"
            "  - Egyptian Keftiu external corroboration (slight "
            "downgrade in joint p; still significant)\n"
            "  - Cretan Hieroglyphic graphic-system continuity (8/10)\n\n"
            "MODAL TYPOLOGICAL CLAIMS (6-8/10):\n"
            "  - Linear A is non-IE, non-Semitic, non-Hurrian, non-"
            "Hattic (8/10)\n"
            "  - Linear A is agglutinative, suffix-dominant, (C)V, "
            "single-stop-series (8/10)\n"
            "  - Tyrsenian phonotactic TYPE (cluster claim) at top-3 "
            "in 7/7 ML methods (7/10, down from 8/10)\n"
            "  - Five productive suffixes with case-like distribution "
            "(7/10; functions held tentatively)\n\n"
            "SOFT/MODAL HISTORICAL CLAIMS (4-6/10):\n"
            "  - Closest typological neighbour: Etruscan (5-6/10)\n"
            "  - Aegean-Anatolian Bronze-Age substrate milieu (5/10)\n"
            "  - CH-LA same-language (5-6/10, decoupled from graphic-"
            "system continuity)\n"
            "  - Eteocretan related at sister-or-descendant depth (5/10)\n\n"
            "RETIRED FRAMINGS:\n"
            "  - 'P(H_NEO) = 99.09%' -> '70-90% modal posterior, "
            "interval reported'\n"
            "  - 'Linear A is the last direct epigraphic witness of a "
            "Neolithic Anatolian-Aegean substrate language family' -> "
            "'Linear A typologically resembles the non-IE non-Semitic "
            "Aegean-Anatolian Bronze-Age substrate milieu; Tyrsenian is "
            "the closest typological neighbour; family-level "
            "classification cannot be established by the comparative "
            "method'\n"
            "  - 'Bayes factor 274,770' -> '100-1000 (decisive on "
            "Jeffreys scale)'\n"
            "  - '*301 = JO is best heuristic' -> '*301 = unknown; "
            "JO is one of several candidates'\n"
        )
    )
    out.append("")
    out.append(
        wrap(
            "VERDICT ON THE GAUNTLET:\n"
            "  - LETHAL criticisms: 6 (Duhoux 2, Davis 3, Salgarella 1). "
            "Each can be addressed by Priority-1 / Priority-2 actions, "
            "with consequent confidence-rebalancing. None requires "
            "retraction of the project's positive contributions.\n"
            "  - SEVERE criticisms: 9. Each can be addressed by "
            "Priority-2 actions.\n"
            "  - MODERATE criticisms: 8. Each can be addressed by "
            "Priority-3 actions.\n"
            "  - The project's robust contributions (administrative-"
            "arithmetic decipherment, logogram identification, place-"
            "name decipherment, Egyptian Keftiu corroboration, "
            "typological profile, LA->LB continuity direction) survive "
            "the gauntlet.\n"
            "  - The project's overconfident headlines (P(H_NEO) = "
            "99.09%, '*Linear A is Tyrsenian-Neolithic-substrate*', "
            "Bayes factor 274,770, the 59-entry tier-3 vocabulary) "
            "do NOT survive and need rebalancing.\n"
            "  - The result of the rebalancing is a modest, defensible "
            "set of decipherment results plus a typological profile, "
            "consistent with what an established Linear-A specialist "
            "would accept in print."
        )
    )
    return "\n".join(out)


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------


def render_intro() -> str:
    out = []
    out.append(banner("LINEAR A PROJECT  --  ADVERSARIAL PEER REVIEW"))
    out.append("")
    out.append(
        wrap(
            "Format: a HARSH peer review by four skeptical established "
            "Linear-A scholars, channelling their characteristic concerns. "
            "The reviewers are Yves Duhoux (methodologist), John Younger "
            "(lexicographer), Brent Davis (statistical specialist), and "
            "Ester Salgarella (palaeographer / SigLA database creator). "
            "Each reviewer raises a numbered series of criticisms with "
            "severity ratings (LETHAL / SEVERE / MODERATE / SOFT). For "
            "each criticism we record: (a) the headline; (b) the criticism "
            "in the scholar's voice; (c) the project's strongest "
            "available response; (d) where the criticism is partially "
            "right; (e) which project claim(s) are impacted.\n\n"
            "The review closes with a PROJECT RESPONSE PLAN -- ordered "
            "by impact-per-effort -- of the concrete actions needed to "
            "address the most damaging criticisms. The plan is honest "
            "about which headlines do not survive and what the post-"
            "rebalancing project state would be.\n\n"
            "Disclaimer: the reviewer voices are constructed to channel "
            "the published methodological positions and characteristic "
            "concerns of the named scholars. They are NOT direct quotations "
            "and should not be cited as such."
        )
    )
    return "\n".join(out)


def main() -> int:
    reviewers = [duhoux, younger, davis, salgarella]
    blocks: List[str] = []
    blocks.append(render_intro())
    blocks.append("")
    blocks.append(render_aggregate(reviewers))
    blocks.append("")
    blocks.append(render_top_criticisms(reviewers))
    blocks.append("")
    for r in reviewers:
        blocks.append("")
        blocks.append(render_reviewer(r))
        blocks.append("")
    blocks.append("")
    blocks.append(render_response_plan())
    blocks.append("")
    blocks.append(banner("END OF PEER REVIEW"))

    OUTPATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPATH.write_text("\n".join(blocks), encoding="utf-8")
    print(f"Wrote peer review to: {OUTPATH}")

    counts = severity_count(reviewers)["total"]
    print(
        "Severity tally: "
        f"LETHAL={counts.get('LETHAL', 0)} "
        f"SEVERE={counts.get('SEVERE', 0)} "
        f"MODERATE={counts.get('MODERATE', 0)} "
        f"SOFT={counts.get('SOFT', 0)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
