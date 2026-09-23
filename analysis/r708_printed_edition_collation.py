"""
R708 -- COLLATION AGAINST THE PRINTED EDITION: THE R703 L1 FALSIFIER (HT 95b .2) AND TWO EDITION-ANCHORED ERRATA
=================================================================================================================

Why. R703 registered one lead from the full reading of the corpus: QA-RA2-WA
(HT 86a) and QE-RA2-U (HT 95a/b) fill the one non-shared slot of the same
six-recipient grain roster, so they may be one recipient written two ways. It
also registered the falsifier, before any collation: "HT 95b line 2 is damaged
([?] | [?]); a collation reading QA-RA2-WA there refutes the identity". This
round carries out that collation against the printed edition, the authority
behind the digital baseline, and records what else the pages show.

Sources consulted (read for collation; NOT redistributed and NOT committed):
  GORILA I = L. Godart and J.-P. Olivier, Recueil des inscriptions en lineaire A,
    vol. 1 (Etudes cretoises 21.1, Paris 1976), (c) Ecole francaise d'Athenes,
    as the PDF served by lineara.xyz (papers/GORILA-Vol1.pdf, sha256 below):
    pp. 134-135 (HT 86: photographs, drawings, transliteration, apparatus) and
    pp. 154-155 (HT 95: the same).
  lineara.xyz images of HT 95a, HT 95b and HT 86a (facsimile and photograph;
    URLs and sha256 below), which reproduce GORILA's plates.
Method: visual collation of GORILA's photographs, drawings, transliterations and
apparatus against the frozen digital baseline (data/lineara.xyz/inscriptions.json).
The printed readings are recorded below as dated facts with page and line, in
words, without reproducing the edition's drawings. The script checks every
baseline-side statement mechanically and derives the consequences.

Outcome labels (fixed by R703 before collation):
  L1 falsifier  TRIGGERED       GORILA reads QA-RA2-WA, or any word with a quantity
                                 that could be it, in HT 95b .2;
                NOT_TRIGGERED   GORILA reads something that cannot be that entry;
                UNRESOLVED      GORILA leaves it undecidable.
  Errata        EDITION_ANCHORED where the printed edition contradicts the
                digital baseline (the R630 vocabulary); the baseline is not
                rebased -- the errata are an overlay for future loaders and the
                reading edition.

Claim ceiling. Collation facts and their bookkeeping consequences. A lead that
survives its registered falsifier is still a lead: no identity of persons or
places, no reading, no value, no affiliation. Standard library only;
deterministic.
"""
from __future__ import annotations

import collections
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r692 = _load("r692", "analysis/r692_language_typology_probes.py")

CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_DIR = ROOT / "reports" / "r708"
OUT_JSON = OUT_DIR / "collation.json"
OUT_TSV = OUT_DIR / "collation.tsv"
OUT_RESULTS = ROOT / "analysis" / "r708_printed_edition_collation_results.txt"
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"
COLLATED_ON = "2026-09-23"

CONSULTED = [
    {"source": "GORILA I (PDF served by lineara.xyz)", "url": "https://lineara.xyz/papers/GORILA-Vol1.pdf",
     "sha256": "89a38b7174893b47cf250d89f9b10bab556170d367653c44389dc6966c9b01e4",
     "pages": "134-135 (PDF 170-171: HT 86), 154-155 (PDF 190-191: HT 95)", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
    {"source": "lineara.xyz image HT95b-Facsimile.jpg", "url": "https://lineara.xyz/images/HT95b-Facsimile.jpg",
     "sha256": "03f00591442ea7594ce88972f5155240ee2855fda6a3546609378f9976622773", "pages": "", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
    {"source": "lineara.xyz image HT95b-Inscription.jpg", "url": "https://lineara.xyz/images/HT95b-Inscription.jpg",
     "sha256": "233c9281910319c36ab92d478b5ed28600a99603e42edcc21f77cd3aa9f2fb3a", "pages": "", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
    {"source": "lineara.xyz image HT95a-Facsimile.jpg", "url": "https://lineara.xyz/images/HT95a-Facsimile.jpg",
     "sha256": "fd66197882db4cb07b213c035875ad3ef192a53231c4548b80430699a978e2fd", "pages": "", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
    {"source": "lineara.xyz image HT95a-Inscription.jpg", "url": "https://lineara.xyz/images/HT95a-Inscription.jpg",
     "sha256": "c83a32aa089b72d3d39b2772bb2ec15d78e7ce5b4b0fd67e8843797fb583e7a9", "pages": "", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
    {"source": "lineara.xyz image HT86a-Facsimile.jpg", "url": "https://lineara.xyz/images/HT86a-Facsimile.jpg",
     "sha256": "64b5b716d16a19f555073c017a6c32b89c19032529e90919ea1183f330c8eeda", "pages": "", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
    {"source": "lineara.xyz image HT86a-Inscription.jpg", "url": "https://lineara.xyz/images/HT86a-Inscription.jpg",
     "sha256": "802d8fdf03aab3e55920fcc522898737eae4aebd26eb42954b10b506e438c18b", "pages": "", "rights": "(c) Ecole francaise d'Athenes; not redistributed"},
]

# The printed readings, recorded in words (collated 2026-09-23).
COLLATION = [
    {"id": "C1", "record": "HT95b", "locus": ".2 (start of the second physical line)", "kind": "ERRATUM_SPURIOUS_DIVIDER",
     "status": "EDITION_ANCHORED", "ref": "GORILA I 155 (transliteration, apparatus); 154 (photograph, drawing)",
     "baseline": "lacuna, word divider, lacuna",
     "printed": "one hardly legible sign, printed as a dot in square brackets; the apparatus calls it 'difficilement "
                "lisible' and offers three identifications, the first drawn like the GRA sign that ends the heading of "
                "HT 95a .1, the last a circle-with-cross form; no quantity follows, and GORILA's normalised list gives it a "
                "row of its own without a numeral",
     "consequence": "the word divider is an artefact of GORILA's one-illegible-sign notation; the stretch cannot hold a "
                    "three-sign name with a quantity"},
    {"id": "C2", "record": "HT86b", "locus": "whole face", "kind": "ERRATUM_ERASED_TEXT", "status": "EDITION_ANCHORED",
     "ref": "GORILA I 135 (transliteration, note); 134 (photograph, drawing)",
     "baseline": "ordinary text: A-KA-RU | KU-NI-SU GRA+K+L 20 | SA-RU 20 | DI-DE",
     "printed": "lines .1-.3 printed between erasure brackets, lines .4-6 as an erased blank, with the note 'texte actuel "
                "sur premier palimpseste'; photograph and drawing show the opening of HT 86a's list followed by scattered "
                "erased strokes",
     "consequence": "the face is an erased first draft of HT 86a's opening; its words are not independent attestations"},
    {"id": "C3", "record": "HT95a", "locus": ".4-.5", "kind": "OBSERVATION_OVERWRITTEN", "status": "EDITION_ANCHORED",
     "ref": "GORILA I 155 (apparatus)", "baseline": "DI-DE-RU 10 | QE-RA2-U 7 (no erasure marked)",
     "printed": "apparatus: lines .4-5 written over an erasure (also .3, one sign over an erasure)",
     "consequence": "the QE-RA2-U entry of HT 95a stands on an erased stretch"},
    {"id": "C4", "record": "HT86a", "locus": ".5", "kind": "OBSERVATION_OVERWRITTEN", "status": "EDITION_ANCHORED",
     "ref": "GORILA I 135 (apparatus)", "baseline": "MI-NU-TE 20",
     "printed": "apparatus: the last sign of MI-NU-TE is written over an erased sign, perhaps SA",
     "consequence": "a correction inside the roster's MI-NU-TE entry"},
    {"id": "C5", "record": "HT95b", "locus": ".2, word after the illegible sign", "kind": "SOURCE_DIVERGENCE_NOTE",
     "status": "PRINTED_EDITION_SUPPORTS_BASELINE", "ref": "GORILA I 154-155; r664 event R664-E003280 (SigLA: DA-ZA)",
     "baseline": "DA-ME", "printed": "the second sign is drawn and printed with the same form as the ME of HT 95a .2",
     "consequence": "the printed edition supports DA-ME, the roster's reading, against SigLA's DA-ZA"},
    {"id": "C6", "record": "HT86a", "locus": ".3", "kind": "CONFIRMATION", "status": "CONFIRMED",
     "ref": "GORILA I 135", "baseline": "QA-RA2-WA 10", "printed": "QA-RA2-WA 10, without apparatus note",
     "consequence": "the HT 86 member of the pair is securely read"},
    {"id": "C7", "record": "HT95a/HT95b", "locus": ".4-.5 on both faces", "kind": "CONFIRMATION", "status": "CONFIRMED",
     "ref": "GORILA I 155", "baseline": "QE-RA2-U 7 / QE-RA2-U 10", "printed": "QE-RA2-U 7 / QE-RA2-U 10",
     "consequence": "the HT 95 member of the pair is securely read on both faces"},
]

EDITION_NOTES = {
    "HT95b": ["Collation (R708; GORILA I 154-155): line 3 is a single hardly legible sign without a quantity, printed as a "
              "dot in brackets; the word divider in this transcription is an artefact of that notation. The printed "
              "edition supports DA-ME in line 4 (SigLA reads DA-ZA)."],
    "HT95a": ["Collation (R708; GORILA I 155): the tablet's last two written lines (the end of KU-NI-SU's entry, DI-DE-RU 10 "
              "and QE-RA₂-U 7) are written over an erasure.",
              "Lead (R703, R708): QE-RA₂-U may be the recipient written QA-RA₂-WA on HT 86a -- the two tablets list the same "
              "six grain recipients, five identical and the sixth complementary; the check against HT 95b's damaged line did "
              "not refute it. A lead, not a reading."],
    "HT86a": ["Lead (R703, R708): QA-RA₂-WA may be the recipient written QE-RA₂-U on HT 95 -- the two tablets list the same "
              "six grain recipients, five identical and the sixth complementary; the check against HT 95b's damaged line "
              "(GORILA I 155) did not refute it. A lead, not a reading.",
              "Collation (R708; GORILA I 135): the last sign of MI-NU-TE is written over an erased sign."],
    "HT86b": ["Collation (R708; GORILA I 134-135): this face carries an erased first draft of HT 86a's opening (printed "
              "between erasure brackets, 'texte actuel sur premier palimpseste'); its words are not independent attestations."],
}

_out: list[str] = []


def w(line: str = "") -> None:
    _out.append(line)
    print(line)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> dict:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    d = json.loads(CORPUS.read_text(encoding="utf-8"))
    w("=" * 78)
    w("R708 -- COLLATION AGAINST THE PRINTED EDITION: THE R703 L1 FALSIFIER AND TWO EDITION-ANCHORED ERRATA")
    w("=" * 78)
    w()
    w("CLAIM CEILING: collation facts and bookkeeping; a lead that survives its falsifier is still a lead.")
    w(f"Collated {COLLATED_ON} from GORILA I pp. 134-135 and 154-155 and lineara.xyz images; nothing redistributed.")
    w()

    # --- baseline-side checks (mechanical)
    def tw(rid):
        return d[rid]["transliteratedWords"]

    checks = {}
    b95 = tw("HT95b")
    i = b95.index("SA-RU")
    checks["HT95b line 2 digital = lacuna, divider, lacuna after SA-RU 10"] = b95[i + 1:i + 6] == ["10", "\n", LACUNA, DIVIDER, LACUNA]
    checks["HT86b digital = ordinary text A-KA-RU / KU-NI-SU / SA-RU / DI-DE"] = [t for t in tw("HT86b") if "-" in t] == ["A-KA-RU", "KU-NI-SU", "SA-RU", "DI-DE"]
    a86 = tw("HT86a")
    checks["HT86a digital QA-RA₂-WA 10"] = a86[a86.index("QA-RA₂-WA") + 1] == "10"
    checks["HT95a digital QE-RA₂-U 7"] = tw("HT95a")[tw("HT95a").index("QE-RA₂-U") + 1] == "7"
    checks["HT95b digital QE-RA₂-U 10"] = b95[b95.index("QE-RA₂-U") + 1] == "10"
    layout = {rec["id"]: rec for rec in r692.load_la_layout()}
    rosters = {rid: sorted(set(layout[rid]["entries"])) for rid in ("HT86a", "HT95a", "HT95b")}
    checks["each of HT86a, HT95a, HT95b has exactly six quantified name-slot entries"] = all(len(v) == 6 for v in rosters.values())
    shared = sorted(set(rosters["HT86a"]) & set(rosters["HT95a"]) & set(rosters["HT95b"]))
    checks["five recipients shared by all three faces"] = len(shared) == 5
    w("BASELINE-SIDE CHECKS")
    for k, v in checks.items():
        w(f"  [{'ok' if v else 'FAIL'}] {k}")
    if not all(checks.values()):
        raise AssertionError("a baseline-side statement does not hold")
    w(f"  shared recipients: {', '.join(shared)}; complementary: "
      f"{', '.join(sorted(set(rosters['HT86a']) - set(shared)))} (HT 86a) / {', '.join(sorted(set(rosters['HT95a']) - set(shared)))} (HT 95)")
    w()

    w("COLLATION (printed edition vs digital baseline)")
    for c in COLLATION:
        w(f"  {c['id']} {c['record']} {c['locus']} -- {c['kind']} [{c['status']}] ({c['ref']})")
        w(f"      baseline: {c['baseline']}")
        w(f"      printed:  {c['printed']}")
        w(f"      so:       {c['consequence']}")
    w()

    falsifier = "NOT_TRIGGERED"
    w("R703 L1 FALSIFIER")
    w(f"  {falsifier}: the damaged stretch of HT 95b .2 is one illegible sign without a quantity (C1), not QA-RA₂-WA;")
    w("  both members of the pair are securely read (C6, C7); every face carries exactly six quantified recipients.")
    w("  L1 status: POST_HOC_LEAD that survived its registered falsifier. The alternative (a different recipient")
    w("  replacing QE-RA₂-U in HT 86) is not excluded; the erasure under HT 95a's QE-RA₂-U entry (C3) is noted, not read.")
    w()

    # --- consequence of C2: erased-draft attestations
    counts = collections.Counter()
    counts_wo = collections.Counter()
    for rid, r in d.items():
        for t in r.get("transliteratedWords") or []:
            if "-" in t:
                counts[t] += 1
                if rid != "HT86b":
                    counts_wo[t] += 1
    erased = {t: {"tokens_baseline": counts[t], "tokens_without_erased_draft": counts_wo[t]}
              for t in ("A-KA-RU", "KU-NI-SU", "SA-RU", "DI-DE")}
    w("CONSEQUENCE OF C2 (erased draft): token counts with / without HT 86b")
    for t, v in erased.items():
        w(f"  {t:<10} {v['tokens_baseline']} -> {v['tokens_without_erased_draft']}")
    w()

    with OUT_TSV.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("id\trecord\tlocus\tkind\tstatus\tref\tbaseline\tprinted\tconsequence\n")
        for c in COLLATION:
            fh.write("\t".join(c[k] for k in ("id", "record", "locus", "kind", "status", "ref", "baseline", "printed", "consequence")) + "\n")
    hashes = {"corpus": sha256(CORPUS)}
    w("INPUT HASH")
    w(f"  corpus: {hashes['corpus']}")
    w("CONSULTED (not committed)")
    for s in CONSULTED:
        w(f"  {s['source']}: {s['url']} sha256 {s['sha256']}" + (f" pp. {s['pages']}" if s["pages"] else ""))
    w()
    w("Outputs:")
    for p in (OUT_JSON, OUT_TSV):
        w(f"  {p.relative_to(ROOT).as_posix()}")
    out = {"round": "r708", "collated_on": COLLATED_ON, "consulted": CONSULTED, "baseline_checks": checks,
           "rosters": rosters, "shared": shared, "collation": COLLATION, "l1_falsifier": falsifier,
           "l1_status": "POST_HOC_LEAD_SURVIVED_FALSIFIER", "erased_draft_attestations": erased,
           "errata_edition_anchored": [c["id"] for c in COLLATION if c["status"] == "EDITION_ANCHORED" and c["kind"].startswith("ERRATUM")],
           "edition_notes": EDITION_NOTES, "input_hashes": hashes}
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    OUT_RESULTS.write_text("\n".join(_out) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
