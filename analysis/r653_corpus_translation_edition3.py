"""R653 -- CORPUS_TRANSLATION.md EDITION 4: source-trust + one adoption.

No grade moved between r617 and r652 (every round closed without
promotion), so edition 2's renderings stand verbatim.  What the
programme built in those thirty-five rounds is a SOURCE-TRUST layer the
translation did not carry: pinned upstream corrections, an independent
divergence catalogue, adjudications (HT9a, KH101), pending plate
questions, a residue quality-typing, and an anchor-candidate tier.
Edition 3 (this round's first output) = edition 2 + that annotation
layer.

Edition 4 folds in the one scientific decision of the parallel agent's
r654 consensus-edition branch: it ADOPTS into the rendering the single
correction that is independently edition-anchored -- HT119 VIR 67 -> 68
(GORILA's printed reading, r630) -- and recomputes that record's r527
closure, while every other correction stays a visible annotation.  The
27 open variants and 4 partial-consensus items remain explicit, exactly
as the branch keeps them.  The branch packaged its editions as
hash-locked compressed blobs behind a stub landing page; this round
keeps the flagship a single directly-readable file, per the repository's
readable-source convention (and the r639 payload-cleanup precedent).
Applied by this idempotent post-processor: annotations are
strip-and-reinserted; the one adoption is guarded by the presence of the
original r573 string, so re-running (or an r573 regeneration) is safe.

Annotation sources (all committed):
  - reports/r617_corpus_delta.json ........ the six upstream corrections
  - data/external/zolden/divergences.tsv .. catalogued source divergences
  - data/external/zolden/errata_lineara_v1.tsv
  - reports/queue/CURRENT_QUEUE.tsv ....... latest statuses (r652)
  - reports/r646/residue_tokens.tsv ....... residue quality classes
  - curated adjudication notes (r629-r647), cited per line.

Markers (owned by this script, stripped before re-annotation):
  "- Source status (ed.3): ..."   and   "- Candidate (ed.3): ..."

(The module filename keeps its original `edition3` slug as a stable
round-r653 citation address; the round now emits edition 4.)

Stdlib only.  Python 3.14.  Deterministic and idempotent.
FIREWALL: one edition-anchored adoption + annotation -- no grade, gloss,
or reading change; candidates stay candidate-tier.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
DOC = REPO / "CORPUS_TRANSLATION.md"
DELTA = REPO / "reports/r617_corpus_delta.json"
DIVERGENCES = REPO / "data/external/zolden/divergences.tsv"
ERRATA = REPO / "data/external/zolden/errata_lineara_v1.tsv"
RESIDUE = REPO / "reports/r646/residue_tokens.tsv"
OUT = REPO / "analysis/r653_corpus_translation_edition3_results.txt"

MARK_SRC = "- Source status (ed.3):"
MARK_CAND = "- Candidate (ed.3):"

# Curated adjudication notes (each clause cites its round).
CURATED = {
    "HT9a": ("operator word adjudicated: SigLA carries KU-RO inside an "
             "A-RU-KU-RO layout join; the SA-RO divergence row was an "
             "alignment artifact (r638). Fraction 3/4 vs GORILA 1/5 stays "
             "open for plate collation -- closure verdict-invariant "
             "(r630/r639)"),
    "HT119": ("ADOPTED into the rendering above (ed.4): VIR 67 -> 68 "
              "(r617), the one edition-anchored correction -- 68 is "
              "GORILA's printed reading (r630); the r527 closure line is "
              "recomputed to residual +1 / NEAR-MISS (r629/r632). "
              "Consensus decision after the parallel r654 branch."),
    "HT127b": ("pinned public revision corrects grand KU-RO 291 -> 292 "
               "(r617) -- exactly the r459 precomputed nest sum; the "
               "two-level nest closes EXACT under the corrected candidate "
               "(r629); provenance of the upstream change undocumented "
               "(r629 caveat)"),
    "HT107": "pinned public revision corrects TE 84 -> 86 (r617)",
    "HT131b": ("pinned public revision corrects PO-TO-KU-RO 451 1/2 -> "
               "452 1/2 (r617)"),
    "HT67": ("pinned public revision corrects KU-RO 402 -> 420 (r617) -- "
             "a damaged-numeral re-reading, the r552 undercount mode "
             "(r629)"),
    "TY2": "pinned public revision corrects VIR 82 -> 84 (r617)",
    "KH101": ("upstream duplicate adjudicated: the populated entry is "
              "source-supported; duplicate-key parsing stays fail-closed "
              "(r617/r636)"),
    "KH105": ("SigLA divergence KI-TI vs DE-KI-TI partially resolved: the "
              "three-sign baseline length is drawing-supported; exact "
              "identities await the edition (r635/r636)"),
    "PH54": ("SigLA adds DU-TI below I-SA-RI-KE; drawing-supported "
             "source-overlay candidate pending edition-level rebase "
             "(r635/r636)"),
    "KN49": ("SigLA dates the piece MM IIA -- an early Knossos tablet; "
             "fraction-level agreement (L ~ A709-family); the divider-vs-"
             "syllabogram grading difference is recorded (r647)"),
    "KN54": ("SigLA sign-for-sign consistent: *131C = AB131/VINc, the "
             "1/16 = A708; syllabogram(s) unidentified on SigLA's side "
             "(r647)"),
    "KH103": ("SigLA six-logogram sequence consistent with this commodity "
              "list; two stations unidentified; numerals live only in the "
              "baseline (r647)"),
    "KE6": ("SigLA 0 signs / 0 words on both faces and the face-a drawing "
            "is blank -- both sources empty (r647)"),
    "KH93": "SigLA catalogues no sign content for either face (r647)",
    "HT94b": ("DE-ME-TE is a contested transcription: SigLA reads "
              "RA-DE-ME-TE (ending-invariant; the corpus's one "
              "Demeter-shaped string carries this flag) (r635/r637)"),
    "HT4": "pending numeral candidate 1 -> 2 (Younger; plate collation; "
           "non-blind for P34/P36) (r636/r637/r652)",
    "HT10a": ("pending numeral candidate 14 -> 104 -- a one-stroke "
              "ten->hundred reclassification (Younger; plate collation; "
              "non-blind) (r636/r652)"),
    "HT113": ("pending numeral candidate 30 -> 2, DOWNWARD -- would break "
              "the upward-corrections streak (Younger; plate collation; "
              "non-blind) (r636/r637/r652)"),
    "HT17": "pending numeral candidate 37 -> 38 (Younger; plate "
            "collation; non-blind) (r636/r652)",
    "HT27a": ("pending GORILA erratum KU-RO 335 -> 355 -- would move the "
              "residual -13 -> -33, away from closure; pre-declared "
              "(r630/r652)"),
    "HT13": ("GORILA reads 5[]J with a lacuna where the corpus has "
             "RE-ZA 5 1/2 -- value indeterminate (r630)"),
    "HT123+124a": ("sign-identity dispute on a SA-RU-line fraction "
                   "(A701 vs A711-X, after Montecchi 2019); equations "
                   "involving it are drop-one robust (r630/r639)"),
    "APZa2": ("three editors read -NU against the baseline's -TA "
              "(I-NA-JA-RE-TA); plate collation queued (r636)"),
    "HT115a": ("SigLA's A718 row diverges from the unvalued quadruple "
               "1/5-sign cluster -- fraction-SIGN divergence, arithmetic "
               "impact zero (r639)"),
    "HT6a": ("SigLA's A717 row matches the baseline's lone DD-fraction "
             "sign -- sign-level agreement (r639)"),
    "KNZf13": ("dating conflict: baseline LM IA vs SigLA MM III (metal "
               "object; outside the admin evidence) (r641)"),
    "KH100": "dating conflict: baseline LM IIIA vs SigLA LM IB -- the "
             "'latest Linear A' tail (r641)",
    "KH102": "dating conflict: baseline LM IIIA vs SigLA LM I (r641)",
    "KHWc2117": "dating conflict: baseline LM IIIA vs SigLA LM IB (r641)",
}

CANDIDATES = {
    "TA-NA-TI": (["HT7a", "HT10b", "HT49a", "HT98a"],
                 "TA-NA-TI is an LB name-slot homograph anchor-candidate "
                 "(strengthened: counted entry on four HT tablets; LB "
                 "ta-na-ti = KN Uf name-slot hapax) -- candidate tier, no "
                 "reading (r644/r645)"),
    "KI-DA-RO": (["HT47a", "HT117a"],
                 "KI-DA-RO is an LB name-slot homograph anchor-candidate "
                 "(strengthened: dual-index LB hapax, KN E) -- candidate "
                 "tier, no reading (r644/r645)"),
    "DA-I-PI-TA": (["ZA8", "ZA10a"],
                   "DA-I-PI-TA is an LB name-slot homograph "
                   "anchor-candidate (KN B personnel hapax; the one "
                   "non-HT candidate) -- candidate tier, no reading "
                   "(r644/r645)"),
    "A-KA-TA": (["KN32a"],
                "A-KA-TA is an LB homograph candidate, downgraded to "
                "NAME-OR-PLACE-AMBIGUOUS (single damaged occurrence; the "
                "LB derivative key cannot separate ethnic from "
                "patronymic) (r644/r645)"),
}

EDITION4_GENLINE = (
    "**Generated by `analysis/r573_corpus_translation_v3.py` (seed 573, "
    "deterministic, stdlib only) and annotated by "
    "`analysis/r653_corpus_translation_edition3.py` (idempotent). Do not "
    "edit by hand — rerun r573, then r653.** **EDITION 4** — edition 2's "
    "renderings are unchanged except one adopted, independently "
    "edition-anchored correction (HT119 VIR 67→68), plus the "
    "external-evidence programme's source-trust layer as per-record "
    "`Source status (ed.3)` / `Candidate (ed.3)` bullets. **EDITION 2** — "
    "regenerated under the coverage-v3 tiers (r572) after the "
    "final-target assault (r564–r571); it supersedes edition 1's (r560) "
    "tier accounting. The r560 script and its results file stay untouched "
    "in `analysis/` as the edition-1 record.")

# Prior generation lines this post-processor may encounter (ed.2 base
# from r573, or an already-annotated ed.3 state).  Each is replaced by
# EDITION4_GENLINE.
PRIOR_GENLINES = (
    # ed.2 (fresh r573 output)
    "**Generated by `analysis/r573_corpus_translation_v3.py` (seed 573, "
    "deterministic, stdlib only). Do not edit by hand — rerun the "
    "script.** **EDITION 2** — regenerated under the coverage-v3 tiers "
    "(r572) after the final-target assault (r564–r571); it supersedes "
    "edition 1's (r560) tier accounting. The r560 script and its results "
    "file stay untouched in `analysis/` as the edition-1 record.",
    # ed.3 (this round's earlier output)
    "**Generated by `analysis/r573_corpus_translation_v3.py` (seed 573, "
    "deterministic, stdlib only) and annotated by "
    "`analysis/r653_corpus_translation_edition3.py` (idempotent). Do not "
    "edit by hand — rerun r573, then r653.** **EDITION 3** — edition 2's "
    "renderings are unchanged (no grade moved anywhere in r617–r652), "
    "plus the external-evidence programme's source-trust layer as "
    "per-record `Source status (ed.3)` / `Candidate (ed.3)` bullets. "
    "**EDITION 2** — regenerated under the coverage-v3 tiers (r572) "
    "after the final-target assault (r564–r571); it supersedes edition "
    "1's (r560) tier accounting. The r560 script and its results file "
    "stay untouched in `analysis/` as the edition-1 record.",
)

EDITION4_PARA = (
    "**WHAT CHANGED IN EDITION 4 (the external-evidence programme, "
    "r617–r653).** One rendered correction, and a source-trust layer. "
    "Thirty-five rounds of external-evidence testing ended without a "
    "single grade promotion, so the READ/FUNCTION/OPAQUE renderings are "
    "edition 2's. The **one adopted transcription change** is HT119 line "
    "2, VIR 67→68 — the sole correction that is independently "
    "edition-anchored (68 is GORILA's printed reading, r630) — adopted "
    "inline with an `⟨ed.4 …⟩` marker and its r527 closure recomputed "
    "(residual +2 → +1, NEAR-MISS; r629/r632). Every other correction "
    "stays a **source-trust annotation**: the pinned public revision's "
    "remaining five numeral corrections (r617; HT9a's apparent operator "
    "divergence retired as an alignment artifact, r638), the catalogued "
    "SigLA-derived divergences (r635/r637; every 2026 SigLA document "
    "reconciled by r647), the pending plate questions (r636/r652), and "
    "the r644/r645 anchor-candidates (candidate tier — no readings). "
    "Records carrying any of this show a `Source status (ed.3)` or "
    "`Candidate (ed.3)` bullet; the full queue is "
    "`reports/queue/CURRENT_QUEUE.tsv`. Calibration context (r646): of "
    "the 210-token open-and-opaque residue, 36.2% sits on "
    "source-contested documents and 18.1% on damage-bearing records — "
    "the clean hard core is 93 tokens ≈ 1.77% of everything written. "
    "The 27 open variants and 4 partial-consensus items are kept "
    "explicit, never silently selected — the consensus policy shared "
    "with the parallel r654 branch, here in a single directly-readable "
    "file rather than a compressed artifact.")

# The one adopted correction: guarded, idempotent literal substitutions
# on the r573-generated HT119 block.  Each (old, new) applies only when
# `old` is present, so re-runs are no-ops and an r573 regeneration
# re-adopts cleanly.
MARK4 = "⟨ed.4: r617 VIR 67→68, edition-anchored r630⟩"
ADOPTIONS = {
    "HT119": [
        ("- Closure (r527): does NOT close — KU-RO 160 vs sum 158 "
         "(residual +2)",
         "- Closure (r527): NEAR-MISS — KU-RO 160 vs sum 159 (residual "
         "+1) " + MARK4),
        ("- Summary: Named-allocation roster; 9 quantified entry-line(s); "
         "commodities: PERSONNEL; total does NOT close (KU-RO 160, "
         "residual +2).",
         "- Summary: Named-allocation roster; 9 quantified entry-line(s); "
         "commodities: PERSONNEL; total NEAR-MISS (KU-RO 160, sum 159, "
         "residual +1). " + MARK4),
        ("   2 │ PERSONNEL(+unread-adjunct) 67",
         "   2 │ PERSONNEL(+unread-adjunct) 68  " + MARK4),
    ],
}


def load_tsv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main() -> None:
    text = DOC.read_text(encoding="utf-8")
    lines = text.split("\n")

    # ------------------------------------------------------------------
    # idempotency: strip prior annotation bullets and any prior edition
    # paragraph (ed.3 or ed.4), leaving the ed.2 base paragraph intact.
    # ------------------------------------------------------------------
    lines = [ln for ln in lines
             if not ln.startswith(MARK_SRC)
             and not ln.startswith(MARK_CAND)]
    text = "\n".join(lines)
    for para_prefix in ("**WHAT CHANGED IN EDITION 4",
                        "**WHAT CHANGED IN EDITION 3 (the external-evidence"):
        p = text.find(para_prefix)
        if p >= 0:
            end = text.find("\n\n", p)
            if end >= 0:
                text = text[:p] + text[end + 2:]

    # header: swap whichever prior generation line is present -> ed.4
    swapped = False
    for prior in PRIOR_GENLINES:
        if prior in text:
            text = text.replace(prior, EDITION4_GENLINE, 1)
            swapped = True
            break
    if not swapped and EDITION4_GENLINE not in text:
        raise SystemExit("ABORT: generation line not found; header "
                         "format drifted.")

    # insert the edition-4 paragraph before "**WHAT CHANGED IN EDITION 2"
    anchor = "**WHAT CHANGED IN EDITION 2"
    idx = text.find(anchor)
    if idx < 0:
        raise SystemExit("ABORT: edition-2 paragraph anchor not found.")
    text = text[:idx] + EDITION4_PARA + "\n\n" + text[idx:]

    # ------------------------------------------------------------------
    # the one adopted correction (guarded literal substitutions)
    # ------------------------------------------------------------------
    n_adopt = 0
    adopted_recs = []
    for rec, subs in ADOPTIONS.items():
        applied = 0
        for old, new in subs:
            if old in text:
                text = text.replace(old, new, 1)
                applied += 1
            elif new not in text:
                raise SystemExit(
                    "ABORT: adoption target for %s not found (neither the "
                    "original r573 string nor the adopted form): %r"
                    % (rec, old[:50]))
        if applied:
            adopted_recs.append(rec)
        n_adopt += applied

    # ------------------------------------------------------------------
    # build the annotation map
    # ------------------------------------------------------------------
    notes: dict[str, list[str]] = defaultdict(list)
    for rec, note in CURATED.items():
        notes[rec].append(note)

    div_docs = sorted({r["doc"] for r in load_tsv(DIVERGENCES)})
    err_docs = {r["doc"] for r in load_tsv(ERRATA)}
    for d in div_docs:
        if d not in CURATED and d not in err_docs:
            notes[d].append("in the SigLA source-divergence catalogue "
                            "(word-level; r635/r637)")

    residue_by_rec = defaultdict(list)
    for r in load_tsv(RESIDUE):
        residue_by_rec[r["record"]].append((r["type"], r["class"]))
    for rec, toks in residue_by_rec.items():
        clean = [t for t, c in toks if c == "CLEAN"]
        if clean:
            notes[rec].append(
                "hosts %d clean open-and-opaque residue token(s): %s "
                "(the corpus's hard linguistic frontier; r646)"
                % (len(clean), ", ".join(sorted(clean))))

    cand_notes: dict[str, list[str]] = defaultdict(list)
    for form, (recs, note) in CANDIDATES.items():
        for rec in recs:
            cand_notes[rec].append(note)

    # ------------------------------------------------------------------
    # inject per-record bullets.  Anchor: before the record's code fence;
    # for fence-less records (empty renderings), before the next header.
    # Note keys resolve through a "(?)"-stripped alias map (the document
    # heads sided Phaistos records as PH(?)31a etc.).
    # ------------------------------------------------------------------
    lines = text.split("\n")
    header_ids = [m.group(1) for ln in lines
                  if (m := re.match(r"^### (\S+)\s*$", ln))]
    alias = {}
    for h in header_ids:
        alias[h] = h
        stripped = h.replace("(?)", "")
        if stripped != h and stripped not in alias:
            alias[stripped] = h
    resolved_notes: dict[str, list[str]] = defaultdict(list)
    resolved_cands: dict[str, list[str]] = defaultdict(list)
    unresolved = []
    for src, dst in ((notes, resolved_notes), (cand_notes, resolved_cands)):
        for k, v in src.items():
            h = alias.get(k)
            if h is None:
                unresolved.append(k)
            else:
                dst[h].extend(v)

    out_lines = []
    n_src = n_cand = n_recs = 0
    annotated_recs = set()
    cur_rec = None
    injected = False

    def make_adds(rec):
        nonlocal n_src, n_cand
        adds = []
        for note in resolved_notes.get(rec, []):
            adds.append(f"{MARK_SRC} {note}")
            n_src += 1
        for note in resolved_cands.get(rec, []):
            adds.append(f"{MARK_CAND} {note}")
            n_cand += 1
        return adds

    def flush_before_boundary():
        """Inject pending notes for a fence-less record at its end."""
        nonlocal n_recs, injected
        if cur_rec and not injected:
            adds = make_adds(cur_rec)
            if adds:
                trailing = []
                while out_lines and out_lines[-1].strip() == "":
                    trailing.append(out_lines.pop())
                out_lines.extend(adds)
                out_lines.extend(reversed(trailing))
                annotated_recs.add(cur_rec)
                n_recs += 1
            injected = True

    i = 0
    while i < len(lines):
        ln = lines[i]
        m = re.match(r"^### (\S+)\s*$", ln)
        if m:
            flush_before_boundary()
            cur_rec = m.group(1)
            injected = False
        if (ln.startswith("```") and cur_rec and not injected):
            adds = make_adds(cur_rec)
            if adds:
                if out_lines and out_lines[-1].strip() == "":
                    blank = out_lines.pop()
                    out_lines.extend(adds)
                    out_lines.append(blank)
                else:
                    out_lines.extend(adds)
                annotated_recs.add(cur_rec)
                n_recs += 1
            injected = True
        out_lines.append(ln)
        i += 1
    flush_before_boundary()

    DOC.write_text("\n".join(out_lines), encoding="utf-8", newline="\n")

    # ------------------------------------------------------------------
    # results
    # ------------------------------------------------------------------
    missing = sorted(set(unresolved)
                     | ((set(resolved_notes) | set(resolved_cands))
                        - annotated_recs))
    L = []
    add = L.append
    bar = "=" * 78
    add(bar)
    add("R653 -- CORPUS_TRANSLATION.md EDITION 4 (source-trust + 1 adoption)")
    add(bar)
    add("")
    add("Renderings edition-2's except one adopted, edition-anchored")
    add("correction (no grade moved anywhere in r617-r653).")
    add("")
    add("Adopted transcription change(s): %d line(s) on %d record(s): %s"
        % (n_adopt, len(adopted_recs), ", ".join(adopted_recs) or "-"))
    add("  HT119 VIR 67 -> 68 (r617; edition-anchored r630); closure")
    add("  recomputed residual +2 -> +1 (NEAR-MISS, r629/r632); every other")
    add("  correction stays a source-trust annotation.")
    add("")
    add("Annotation census:")
    add("  records annotated : %d" % n_recs)
    add("  source-status bullets: %d" % n_src)
    add("  candidate bullets : %d" % n_cand)
    add("  divergence-catalogue flags: %d records"
        % sum(1 for d in div_docs if d not in CURATED and d not in err_docs))
    add("  clean-residue host notes: %d records"
        % sum(1 for rec, toks in residue_by_rec.items()
              if any(c == "CLEAN" for _, c in toks)))
    if missing:
        add("  WARNING -- notes for records not found in the document: %s"
            % ", ".join(missing))
    add("")
    add("Idempotency: marked bullets and the edition paragraph are")
    add("strip-and-reinserted; the adoption is guarded by the presence of")
    add("the original r573 string, so running r653 twice is a no-op.")
    add("Regeneration order: r573 (renderings) then r653 (edition 4).")
    add("")
    add("Consensus policy shared with the parallel r654 branch (adopt only")
    add("the edition-anchored correction; keep the 27 open variants and 4")
    add("partial-consensus items explicit) -- delivered here as a single")
    add("directly-readable file rather than compressed artifacts.")
    add("")
    add("FIREWALL: one edition-anchored adoption + annotation; no grade,")
    add("gloss, or reading change; candidates stay candidate-tier.")
    add("")
    add(bar)
    add("END OF R653 RESULTS")
    add(bar)
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    sys.stdout.write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
