"""Static editorial decisions and inline variants for R654.

Separated from the deterministic renderer so both source files stay reviewable
through constrained repository connectors.  No I/O occurs in this module.
"""
from __future__ import annotations

from dataclasses import dataclass

VALID_CLASSES = {"ADOPTED", "BASELINE_RETAINED", "OPEN_VARIANT", "PARTIAL_CONSENSUS", "METADATA_ONLY"}

@dataclass(frozen=True)
class Decision:
    decision_id: str
    record_id: str
    locus: str
    kind: str
    baseline: str
    alternative: str
    selected: str
    decision_class: str
    status: str
    source: str
    action_or_unlock: str
    interpretation_effect: str
    note: str


@dataclass(frozen=True)
class LineVariant:
    decision_id: str
    record_id: str
    line_no: int
    old_fragment: str
    replacement: str
    alternative_note: str


# ---------------------------------------------------------------------------
# Adopted support metadata corrections from the pinned R617 delta.
# These change the displayed support only; frozen R573 analytical labels stay.
# ---------------------------------------------------------------------------
ZA_TABLETS = [
    "ZA1a", "ZA1b", "ZA4a", "ZA4b", "ZA5a", "ZA5b", "ZA6a", "ZA6b",
    "ZA7a", "ZA7b", "ZA8", "ZA9", "ZA10a", "ZA10b", "ZA11a", "ZA11b",
    "ZA12a", "ZA12b", "ZA13", "ZA14", "ZA15a", "ZA15b", "ZA16", "ZA17",
    "ZA18a", "ZA18b", "ZA19", "ZA20", "ZA21a", "ZA21b", "ZA22", "ZA23",
    "ZA24a", "ZA24b", "ZA25", "ZA26a", "ZA26b", "ZA27", "ZA28", "ZA29",
    "ZA30", "ZA31", "ZA32", "ZA33",
]
METADATA_CHANGES: dict[str, tuple[str, str, str]] = {
    "HTWd1617": ("Tablet", "Nodule", "support reclassification"),
    "HTWd1663": ("Tablet", "Nodule", "support reclassification"),
    "PH10": ("Label", "Tablet", "support reclassification"),
    "PH25": ("Label", "Tablet", "support reclassification"),
    "PHWg45": ("Tablet", "Nodule", "support reclassification"),
    "SAMWe4": ("Tablet", "Nodule", "support reclassification"),
    "ZAZb3": ("Stone vessel", "Clay vessel", "support material correction"),
    "ZAZb34": ("Stone vessel", "Clay vessel", "support material correction"),
    "ZAZb39": ("Stone vessel", "Clay vessel", "support material correction"),
}
for _rid in ZA_TABLETS:
    METADATA_CHANGES[_rid] = ("Stone vessel", "Tablet", "ZA-series support correction")
assert len(METADATA_CHANGES) == 53


# ---------------------------------------------------------------------------
# Decisions.  The only selected transcription change is HT119 67 -> 68.
# Everything else is retained, paired, or limited to metadata/partial status.
# ---------------------------------------------------------------------------
DECISIONS: list[Decision] = [
    Decision(
        "R617-HT119", "HT119", "line 2 numeral", "numeral",
        "67", "68", "68", "ADOPTED", "EDITION_ANCHORED",
        "r617; independently anchored to GORILA's printed reading in r630",
        "closed", "closure moves from residual +2 to +1; no tier/grade change",
        "The one upstream transcription revision independently anchored to the printed edition.",
    ),
    Decision(
        "R617-HT107", "HT107", "line 4 numeral", "numeral",
        "84", "86", "84", "OPEN_VARIANT", "OPEN_EDITION_COLLATION",
        "r617/r629", "edition page or plate", "none selected; ledger reading remains uncertain",
        "Pinned public revision, but its upstream provenance is not independently adjudicated.",
    ),
    Decision(
        "R617-HT127B", "HT127b", "line 10 grand total", "numeral",
        "291", "292", "291", "OPEN_VARIANT", "OPEN_EDITION_COLLATION",
        "r617/r629/r632", "edition page or plate", "292 would make the nested total exact; this is sensitivity, not confirmation",
        "The arithmetic attraction of 292 is explicitly not used as palaeographic evidence.",
    ),
    Decision(
        "R617-HT131B", "HT131b", "line 6 grand total", "numeral",
        "451 1/2", "452 1/2", "451 1/2", "OPEN_VARIANT", "OPEN_EDITION_COLLATION",
        "r617/r629", "edition page or plate", "headline-invariant",
        "Pinned public revision without an independent edition anchor.",
    ),
    Decision(
        "R617-HT67", "HT67", "line 3 total", "numeral",
        "402", "420", "402", "OPEN_VARIANT", "OPEN_EDITION_COLLATION",
        "r617/r629", "edition page or plate", "damaged-numeral undercount sensitivity only",
        "Pinned public revision without an independent edition anchor.",
    ),
    Decision(
        "R617-TY2", "TY2", "line 8 personnel numeral", "numeral",
        "82", "84", "82", "OPEN_VARIANT", "OPEN_EDITION_COLLATION",
        "r617/r629", "edition page or plate", "muster subtotal changes by two if adopted",
        "Pinned public revision without an independent edition anchor.",
    ),
    Decision(
        "R638-HT9A-OPERATOR", "HT9a", "line 8/9 layout join", "segmentation",
        "A-RU · KU-RO", "A-RU-KU-RO / apparent SA-RO alignment", "A-RU · KU-RO",
        "BASELINE_RETAINED", "RESOLVED_ALIGNMENT_ARTIFACT", "r635/r638",
        "closed", "retains KU-RO operator; no translation change",
        "SigLA carries KU-RO inside the A-RU-KU-RO join; the apparent operator conflict was alignment error.",
    ),
    Decision(
        "R630-HT9A-FRACTION", "HT9a", "line 9 total fraction", "fraction",
        "3/4 (JE editorial value)", "1/5 (GORILA erratum)", "3/4 (JE editorial value)",
        "OPEN_VARIANT", "OPEN_PLATE_COLLATION", "r630/r639",
        "GORILA plate collation", "closure verdict and registered fraction pins remain unchanged",
        "Neither reading is used to move a fraction pin.",
    ),
    Decision(
        "R636-KH101", "KH101", "duplicate catalogue key", "duplicate adjudication",
        "duplicate-key ambiguity", "populated final entry", "populated final entry",
        "BASELINE_RETAINED", "RESOLVED_POPULATED_LAST_ENTRY", "r617/r636",
        "closed", "no translation change",
        "The populated entry is source-supported; duplicate parsing remains fail-closed.",
    ),
    Decision(
        "R636-KH105", "KH105", "line 1 word", "word identity/length",
        "DE-KI-TI", "KI-TI", "DE-KI-TI",
        "PARTIAL_CONSENSUS", "PARTIALLY_RESOLVED_BASELINE_LENGTH", "r635/r636",
        "edition or plate", "three-sign length retained; exact sign identities remain open",
        "The drawing supports three positions but does not yet settle every sign identity.",
    ),
    Decision(
        "R647-KE6", "KE6", "catalogued content", "extraction gap",
        "empty", "empty", "empty", "BASELINE_RETAINED", "RESOLVED_BOTH_SOURCES_EMPTY",
        "r647", "closed", "no linguistic evidence added", "SigLA and the baseline both carry no signs; the drawing is blank.",
    ),
    Decision(
        "R647-KH93", "KH93", "catalogued content", "extraction gap",
        "empty/damage siglum only", "no catalogued sign content", "empty/damage siglum only",
        "BASELINE_RETAINED", "RESOLVED_BOTH_SOURCES_EMPTY", "r647", "closed",
        "no linguistic evidence added", "The apparent extraction gap reflects catalogue reality.",
    ),
    Decision(
        "R647-KH103", "KH103", "six commodity stations", "partial sign sequence",
        "baseline commodity list and numerals", "six SigLA logogram stations; two unidentified",
        "baseline commodity list and numerals", "PARTIAL_CONSENSUS", "RESOLVED_CONSISTENT_PARTIAL",
        "r647", "closed unless a future edition identifies the two stations",
        "identified sequence is compatible; numerals remain baseline-only", "No conflict is promoted from extraction conventions.",
    ),
    Decision(
        "R647-KN49", "KN49", "support/date and fraction sign", "metadata/sign",
        "no period stamp; divider + L", "MM IIA; unidentified syllabogram + A709-family fraction",
        "baseline transcription; MM IIA shown as overlay", "PARTIAL_CONSENSUS", "RESOLVED_PARTIAL_AGREEMENT_PLUS_DATING_ADDITION",
        "r647", "edition for divider-vs-syllabogram grading", "adds an early-date overlay; no grade moves",
        "The dot-formed fraction agrees at family level; the initial mark remains differently graded.",
    ),
    Decision(
        "R647-KN54", "KN54", "sign sequence", "sign identity",
        "*131C and 1/16", "AB131/VINc and A708", "*131C and 1/16",
        "PARTIAL_CONSENSUS", "RESOLVED_CONSISTENT", "r647", "closed",
        "sign-level agreement; no reading promotion", "Unidentified syllabogram(s) on SigLA's side are not treated as disagreement.",
    ),
    Decision(
        "R635-PE1", "PE1", "line 1 segmentation", "segmentation",
        "U-KA-RE-A-SE-SI-NA", "U-KA-RE · A-SE-SI-NA", "U-KA-RE-A-SE-SI-NA",
        "OPEN_VARIANT", "OPEN_ADJUDICATION", "r635/r636", "SigLA drawing or edition page",
        "may change one heading into two; no reading assigned", "The joined and split parses remain parallel.",
    ),
    Decision(
        "R635-PE2", "PE2", "whole surviving sequence", "word/sign sequence",
        "RU-PI-*305-MI; A-*325-ZA; ...; TO-*49-RE",
        "RU-PI; SA-A305-MI; A-A325-ZA; A-RI-PA; QA-QA-DA; TO-ME; TO-AB49-RE",
        "baseline sequence", "OPEN_VARIANT", "OPEN_ADJUDICATION", "r635/r636",
        "SigLA drawing or edition page", "several sign boundaries/identities; interpretation remains provisional",
        "The full alternative is preserved in the apparatus rather than spliced piecemeal.",
    ),
    Decision(
        "R635-PK1", "PK1", "whole list sequence", "word/sign sequence",
        "SI; NE-TI; ... TA2 forms; O-KA-MI-ZA-SI-I-NA",
        "A-NE-TI; ... TA forms; O-KA-MI-ZA-I-NA; ... SI",
        "baseline sequence", "OPEN_VARIANT", "OPEN_ADJUDICATION", "r635/r636",
        "SigLA drawing or edition page", "list ordering and several sign identities remain source-dependent",
        "The full alternative is preserved in the apparatus.",
    ),
    Decision(
        "R635-GO2", "GO2r/GO2v", "recto/verso sequence", "word/sign sequence",
        "SI; KA; SI; DA; SI-DA-RO; SE; DA; RE; SE-SI",
        "SI-TE; RO; KA; SI-RO-PA; KU-SE; DA; SE-SI; RE",
        "baseline sequence", "OPEN_VARIANT", "OPEN_ADJUDICATION", "r635/r636",
        "SigLA drawing or edition page", "document parsing remains source-dependent",
        "Both faces are covered by one unresolved source-sequence decision.",
    ),
    Decision(
        "R635-KH104", "KH104", "surviving sequence", "word/sign sequence",
        "GRA; DA-RE; GRA", "PA-AB47; SE; DA-RE", "baseline sequence",
        "OPEN_VARIANT", "OPEN_ADJUDICATION", "r635/r636", "SigLA drawing or edition page",
        "commodity interpretation is source-dependent", "No source is silently preferred.",
    ),
    Decision(
        "R635-KNZA10", "KNZa10", "whole formula sequence", "segmentation/order",
        "TA-NU-MU-TI; JA-SA-SA-RA-MA; NA; DA-WA; DU-WA-TO; I-JA",
        "JA-SA-SA-RA-MA; TA-NU-MU-TI; DA-WA-DU-WA-TO; I-JA; NA",
        "baseline sequence", "OPEN_VARIANT", "OPEN_ADJUDICATION", "r635/r637",
        "SigLA drawing or edition page", "formula tokens unaffected; dedicant segmentation remains open",
        "The alternative reorders the displayed extraction and joins DA-WA-DU-WA-TO.",
    ),
    Decision(
        "R636-PH54", "PH54", "below line 1", "source overlay candidate",
        "I-SA-RI-KE only", "I-SA-RI-KE; DU-TI", "I-SA-RI-KE only",
        "OPEN_VARIANT", "SOURCE_OVERLAY_CANDIDATE", "r635/r636", "edition-level rebase",
        "would add one word without licensing a gloss", "DU-TI is drawing-supported but not yet adopted.",
    ),
    Decision(
        "R636-APZA2", "APZa2", "line 2 final sign", "sign identity",
        "I-NA-JA-RE-TA", "I-NA-JA-RE-NU", "I-NA-JA-RE-TA",
        "OPEN_VARIANT", "OPEN_PLATE_COLLATION", "r636", "GORILA plate collation",
        "dedicant-shaped string changes final sign; no gloss changes", "Three editors support -NU against the baseline -TA.",
    ),
    Decision(
        "R635-HT94B", "HT94b", "line 9 segmentation/word", "word divergence",
        "RA · DE-ME-TE", "RA-DE-ME-TE", "RA · DE-ME-TE",
        "OPEN_VARIANT", "OPEN_FLAGGED_CONTESTED", "r635/r637", "edition or plate",
        "ending-level analyses are invariant; the Demeter-shaped string remains contested",
        "The alternative is not promoted into a theonym reading.",
    ),
    Decision(
        "R637-HT130", "HT130", "KU-RO row exposure", "extraction absence",
        "baseline KU-RO row", "no aligned SigLA reading", "baseline KU-RO row",
        "BASELINE_RETAINED", "NO_ALIGNED_READING", "r637", "none; absence is not counter-evidence",
        "section remains NO-TOTAL [DMG]", "A missing aligned extraction is not an absence claim.",
    ),
    Decision(
        "R637-HT28A", "HT28a", "SA-RA2 row exposure", "extraction absence",
        "baseline SA-RA2 row", "no aligned SigLA reading", "baseline SA-RA2 row",
        "BASELINE_RETAINED", "NO_ALIGNED_READING", "r637", "none; absence is not counter-evidence",
        "disbursement-header analysis is not rescored", "A missing aligned extraction is not an absence claim.",
    ),
    Decision(
        "R639-HT115A", "HT115a", "line 7 fraction sign", "fraction sign",
        "quadruple D (1/5-sign) cluster", "A718", "quadruple D cluster",
        "OPEN_VARIANT", "OPEN_DRAWING_ADJUDICATION", "r639", "drawing/plate adjudication",
        "arithmetic impact zero because the cluster is unvalued", "The source disagreement is at sign identity, not a licensed value.",
    ),
    Decision(
        "R641-KH100", "KH100", "period metadata", "dating",
        "LM IIIA", "LM IB", "LM IIIA", "OPEN_VARIANT", "OPEN_EDITION_ADJUDICATION",
        "r641", "edition adjudication", "affects the latest-Linear-A tail only; no headline rests on it", "Date remains a parallel metadata reading.",
    ),
    Decision(
        "R641-KH102", "KH102", "period metadata", "dating",
        "LM IIIA", "LM I", "LM IIIA", "OPEN_VARIANT", "OPEN_EDITION_ADJUDICATION",
        "r641", "edition adjudication", "affects the latest-Linear-A tail only", "Date remains a parallel metadata reading.",
    ),
    Decision(
        "R641-KHWC2117", "KHWc2117", "period metadata", "dating",
        "LM IIIA", "LM IB", "LM IIIA", "OPEN_VARIANT", "OPEN_EDITION_ADJUDICATION",
        "r641", "edition adjudication", "affects the latest-Linear-A tail only", "Date remains a parallel metadata reading.",
    ),
    Decision(
        "R641-KNZF13", "KNZf13", "period metadata", "dating",
        "LM IA", "MM III", "LM IA", "OPEN_VARIANT", "OPEN_OBJECT_CLASS_DISPUTE",
        "r641", "object-class/edition adjudication", "metal object lies outside the administrative strata", "Date remains a parallel metadata reading.",
    ),
    Decision(
        "R652-HT4", "HT4", "line 5 numeral", "numeral",
        "1", "2", "1", "OPEN_VARIANT", "OPEN_PLATE_COLLATION", "r636/r637/r652",
        "plate collation", "non-blind for P34/P36; ADD_UNITS(1)", "Known candidate, excluded from future blind scoring.",
    ),
    Decision(
        "R652-HT10A", "HT10a", "line 7 numeral", "numeral",
        "14", "104", "14", "OPEN_VARIANT", "OPEN_PLATE_COLLATION", "r636/r637/r652",
        "plate collation", "non-blind; RECLASSIFY_1(tens<->hundreds)", "Known candidate, excluded from future blind scoring.",
    ),
    Decision(
        "R652-HT113", "HT113", "line 4 leading numeral", "numeral",
        "30", "2", "30", "OPEN_VARIANT", "OPEN_PLATE_COLLATION", "r636/r637/r652",
        "plate collation", "downward edit would break the upward-corrections streak",
        "Known counter-instance, pre-declared and excluded from future blind scoring.",
    ),
    Decision(
        "R652-HT17", "HT17", "line 1 numeral", "numeral",
        "37", "38", "37", "OPEN_VARIANT", "OPEN_PLATE_COLLATION", "r636/r637/r652",
        "plate collation", "non-blind; ADD_UNITS(1)", "Known candidate, excluded from future blind scoring.",
    ),
    Decision(
        "R652-HT27A", "HT27a", "line 12 total", "numeral",
        "335", "355", "335", "OPEN_VARIANT", "OPEN_PLATE_COLLATION", "r630/r637/r652",
        "plate collation", "residual would move +13 to +33, away from closure",
        "The adverse arithmetic consequence was pre-declared before adjudication.",
    ),
    Decision(
        "R630-HT13", "HT13", "line 2 quantity", "fraction/lacuna",
        "5 1/2", "5[]J", "5 1/2", "OPEN_VARIANT", "OPEN_PLATE_COLLATION", "r630",
        "edition/plate", "value becomes indeterminate under the alternative", "The lacuna is displayed rather than converted into a numeric claim.",
    ),
    Decision(
        "R630-HT123124A", "HT123+124a", "SA-RU-line fraction", "fraction sign identity",
        "A701-family reading", "A711-X after Montecchi 2019", "baseline sign",
        "OPEN_VARIANT", "OPEN_PLATE_COLLATION", "r630/r639", "RILA-S1 table or plate",
        "registered fraction equations are drop-one robust", "No arithmetic pin depends on resolving this sign.",
    ),
    Decision(
        "R639-HT6A", "HT6a", "fraction sign", "sign agreement",
        "DD fraction sign", "A717", "DD fraction sign", "BASELINE_RETAINED", "RESOLVED_SIGN_LEVEL_AGREEMENT",
        "r620/r639", "closed", "crosswalk agreement; no value promotion", "The independent sign catalogue supports the baseline identity.",
    ),
]

# Add the 53 metadata decisions after the curated transcription decisions.
for _rid, (_old, _new, _kind) in sorted(METADATA_CHANGES.items()):
    DECISIONS.append(Decision(
        f"R617-META-{_rid.upper()}", _rid, "document support", "metadata",
        _old, _new, _new, "METADATA_ONLY", "ADOPTED_SUPPORT_METADATA",
        "r617; ZA-series gate r529/r534 where applicable", "closed",
        "displayed support changes; frozen R573 analytical labels are retained",
        _kind,
    ))

assert all(d.decision_class in VALID_CLASSES for d in DECISIONS)
assert sum(d.decision_class == "METADATA_ONLY" for d in DECISIONS) == 53
assert sum(d.decision_class == "ADOPTED" for d in DECISIONS) == 1

# Inline variants are the simple alternatives that can be displayed without
# inventing a new line order.  Complex whole-sequence disagreements stay in
# the apparatus, with the baseline main text retained.
LINE_VARIANTS: list[LineVariant] = [
    LineVariant("R617-HT107", "HT107", 4, "{commodity-class*: TE} 84", "{commodity-class*: TE} ⟦84 | 86⟧", "alternative source numeral 86"),
    LineVariant("R617-HT127B", "HT127b", 10, "TOTAL 291", "TOTAL ⟦291 | 292⟧", "alternative total 292 (arithmetically exact, not palaeographically confirmed)"),
    LineVariant("R617-HT131B", "HT131b", 6, "GRAND-TOTAL 451 1/2", "GRAND-TOTAL ⟦451 1/2 | 452 1/2⟧", "alternative grand total 452 1/2"),
    LineVariant("R617-HT67", "HT67", 3, "TOTAL 402", "TOTAL ⟦402 | 420⟧", "alternative total 420"),
    LineVariant("R617-TY2", "TY2", 8, "PERSONNEL(+unread-adjunct) 82", "PERSONNEL(+unread-adjunct) ⟦82 | 84⟧", "alternative personnel count 84"),
    LineVariant("R630-HT9A-FRACTION", "HT9a", 9, "TOTAL 31 JE[ed.3/4?]", "TOTAL 31 ⟦JE[ed.3/4?] | 1/5 (GORILA)⟧", "alternative total fraction 1/5"),
    LineVariant("R636-KH105", "KH105", 1, "{PN?: DE-KI-TI}", "{PN?: ⟦DE-KI-TI | KI-TI⟧}", "three-position baseline versus two-sign SigLA extraction"),
    LineVariant("R635-PE1", "PE1", 1, "{PN: U-KA-RE-A-SE-SI-NA}", "{PN: ⟦U-KA-RE-A-SE-SI-NA | U-KA-RE · A-SE-SI-NA⟧}", "joined versus split heading"),
    LineVariant("R636-PH54", "PH54", 1, "{PN?: I-SA-RI-KE}", "{PN?: I-SA-RI-KE} · ⟦[no further reading] | DU-TI⟧", "drawing-supported DU-TI overlay candidate"),
    LineVariant("R636-APZA2", "APZa2", 2, "I-NA-JA-RE-TA", "I-NA-JA-RE-⟦TA | NU⟧", "three editors read final -NU"),
    LineVariant("R635-HT94B", "HT94b", 9, "[[RA]] · {PN: DE-ME-TE} 1", "⟦[[RA]] · {PN: DE-ME-TE} | {PN: RA-DE-ME-TE}⟧ 1", "separate RA plus DE-ME-TE versus joined RA-DE-ME-TE"),
    LineVariant("R639-HT115A", "HT115a", 7, "{PN: A-SE-JA} D+D+D+D[fraction]", "{PN: A-SE-JA} ⟦D+D+D+D[fraction] | A718[fraction sign]⟧", "quadruple fraction-sign cluster versus A718"),
    LineVariant("R652-HT4", "HT4", 5, "{PN: TA-PI-SI-DI} 1", "{PN: TA-PI-SI-DI} ⟦1 | 2⟧", "alternative numeral 2"),
    LineVariant("R652-HT10A", "HT10a", 7, "[[U-*325-ZA]] 14", "[[U-*325-ZA]] ⟦14 | 104⟧", "alternative numeral 104"),
    LineVariant("R652-HT113", "HT113", 4, "30 {commodity-class**: O} 2 1/2 <...>", "⟦30 | 2⟧ {commodity-class**: O} 2 1/2 <...>", "alternative leading numeral 2"),
    LineVariant("R652-HT17", "HT17", 1, "WINE 37", "WINE ⟦37 | 38⟧", "alternative numeral 38"),
    LineVariant("R652-HT27A", "HT27a", 12, "TOTAL 335", "TOTAL ⟦335 | 355⟧", "alternative total 355"),
    LineVariant("R630-HT13", "HT13", 2, "{PN: RE-ZA} 5 1/2", "{PN: RE-ZA} ⟦5 1/2 | 5[]J⟧", "alternative preserves a lacuna and unvalued J sign"),
]

# Exact raw alternatives for complex sequence conflicts.
COMPLEX_ALTERNATIVES = {
    "PE2": "SigLA: RU-PI; SA-A305-MI; A-A325-ZA; A-RI-PA; QA-QA-DA; TO-ME; TO-AB49-RE.",
    "PK1": "SigLA: A-NE-TI; KA-QA; A-DU-ZA; TA-TA-RE; TA-TI-TE; O-KA-MI-ZA-I-NA; O-TE-JA; RA-NA-TU-SU; NI-MI; TU-SU; MA-TI-ZA-I-TE; MA-TE-TI; MA-KA-I-TA; SI.",
    "GO2r": "SigLA whole-document sequence (GO2r/v): SI-TE; RO; KA; SI-RO-PA; KU-SE; DA; SE-SI; RE.",
    "GO2v": "SigLA whole-document sequence (GO2r/v): SI-TE; RO; KA; SI-RO-PA; KU-SE; DA; SE-SI; RE.",
    "KH104": "SigLA: PA-AB47; SE; DA-RE (baseline: GRA; DA-RE; GRA).",
    "KNZa10": "SigLA: JA-SA-SA-RA-MA; TA-NU-MU-TI; DA-WA-DU-WA-TO; I-JA; NA.",
}

CANDIDATE_NOTES = {
    "HT7a": "TA-NA-TI — strengthened LB name-slot homograph anchor-candidate; candidate tier only, no reading (r644/r645).",
    "HT10b": "TA-NA-TI — strengthened LB name-slot homograph anchor-candidate; candidate tier only, no reading (r644/r645).",
    "HT49a": "TA-NA-TI — strengthened LB name-slot homograph anchor-candidate; candidate tier only, no reading (r644/r645).",
    "HT98a": "TA-NA-TI — strengthened LB name-slot homograph anchor-candidate; candidate tier only, no reading (r644/r645).",
    "HT47a": "KI-DA-RO — strengthened dual-index LB name-slot homograph anchor-candidate; no reading (r644/r645).",
    "HT117a": "KI-DA-RO — strengthened dual-index LB name-slot homograph anchor-candidate; no reading (r644/r645).",
    "ZA8": "DA-I-PI-TA — LB personnel-slot homograph anchor-candidate; no reading (r644/r645).",
    "ZA10a": "DA-I-PI-TA — LB personnel-slot homograph anchor-candidate; no reading (r644/r645).",
    "KN32a": "A-KA-TA — downgraded to NAME-OR-PLACE-AMBIGUOUS; no reading (r644/r645).",
}


