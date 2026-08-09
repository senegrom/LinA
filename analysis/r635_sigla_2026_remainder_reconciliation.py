"""R635 -- SIGLA 2026 REMAINDER RECONCILIATION AND THE CORRECTION QUEUE.

R631 reconciled the Theran subset (THE 7-12) of SigLA's 2026-06-26 release.
The same release also added PE 1, PE 2, PK 1, GO 2, KE 6, KH 93, KH 101,
KH 102, KH 103, KH 104, KH 105, KN 49, KN 54 and PH 54, and the 2026-05-21
release added HT Zb 161, KN Za 10(a/b), KN Za 17 and KN Za 18 (SigLA
"Updates and news", sigla.phis.me/about.html).  The committed external layer
(`data/external/zolden/`, CC BY-NC-SA 4.0 SigLA derivation) already carries
document and sign rows for most of these, so the remainder can be reconciled
from committed data alone.

This round:

  1. reconciles each remaining 2026 target against the frozen baseline at
     word level (SigLA sign rows carry word signs only -- numerals never
     appear in the extraction, so numeral corrections CANNOT come from this
     layer; that path stays with GORILA/RILA/errata sources);
  2. attempts the registered KH 101 duplicate adjudication (r617 fingerprinted
     two conflicting upstream values for one record);
  3. triages the full committed divergence catalogue (88 documents) for hits
     on headline-relevant lexica (chancery operators, libation-formula slot
     words, terminal -JE/-TE forms); and
  4. emits a prioritized correction-candidate queue
     (`reports/r635/correction_candidate_queue.tsv`).

Classification discipline: the sign extraction is drawing-based and may be
incomplete per document, so a SigLA word list SHORTER than the baseline is
classified as PARTIAL_EXTRACTION (absence is not inferred) unless the
committed divergence catalogue itself flags the difference.  Nothing here
rewrites the frozen baseline; every output is an overlay/queue artefact.

Stdlib only.  Python 3.14.  Deterministic.
FIREWALL: source reconciliation only; sign readings are conventional
catalogue labels; no phonetic value, gloss, grammatical function, or
language-family claim is promoted.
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
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
SIGLA_DOCS = REPO / "data/external/zolden/sigla_docs.tsv"
SIGLA_SIGNS = REPO / "data/external/zolden/sigla_signs.tsv"
DIVERGENCES = REPO / "data/external/zolden/divergences.tsv"
DUPKEYS = REPO / "reports/r617_upstream_duplicate_keys.json"
OUT = REPO / "analysis/r635_sigla_2026_remainder_reconciliation_results.txt"
OUT_JSON = REPO / "reports/r635/remainder_reconciliation.json"
OUT_QUEUE = REPO / "reports/r635/correction_candidate_queue.tsv"

# The 2026 SigLA additions NOT covered by r631 (r631 = THE 7-12).
# face map: SigLA face id -> baseline record id(s) sharing that physical doc.
TARGETS = [
    # (physical id, release, sigla face ids, baseline record ids)
    ("PE 1", "2026-06-26", ["PE 1"], ["PE1"]),
    ("PE 2", "2026-06-26", ["PE 2"], ["PE2"]),
    ("PK 1", "2026-06-26", ["PK 1a", "PK 1b"], ["PK1"]),
    ("GO 2", "2026-06-26", ["GO 2a", "GO 2b"], ["GO2r", "GO2v"]),
    ("KE 6", "2026-06-26", ["KE 6a", "KE 6b"], ["KE6"]),
    ("KH 93", "2026-06-26", ["KH 93a", "KH 93b"], ["KH93"]),
    ("KH 101", "2026-06-26", ["KH 101"], ["KH101"]),
    ("KH 102", "2026-06-26", ["KH 102"], ["KH102"]),
    ("KH 103", "2026-06-26", ["KH 103"], ["KH103"]),
    ("KH 104", "2026-06-26", ["KH 104"], ["KH104"]),
    ("KH 105", "2026-06-26", ["KH 105"], ["KH105"]),
    ("KN 49", "2026-06-26", ["KN 49"], ["KN49"]),
    ("KN 54", "2026-06-26", ["KN 54"], ["KN54"]),
    ("PH 54", "2026-06-26", ["PH 54"], ["PH54"]),
    ("HT Zb 161", "2026-05-21", ["HT Zb 161"], ["HTZb161"]),
    ("KN Za 10", "2026-05-21", ["KN Za 10a", "KN Za 10b"], ["KNZa10"]),
    ("KN Za 17", "2026-05-21", ["KN Za 17"], ["KNZa17"]),
    ("KN Za 18", "2026-05-21", ["KN Za 18"], ["KNZa18"]),
]

# Headline-relevant lexica for the divergence triage (conventional labels).
OPERATORS = {"KU-RO", "PO-TO-KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "A-DU"}
FORMULA = {"A-TA-I-*301-WA-JA", "JA-SA-SA-RA-ME", "JA-SA-SA-RA-MA",
           "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-TI", "I-PI-NA-MA", "SI-RU-TE",
           "TA-NA-RA-TE-U-TI-NU", "TA-NA-I-*301-U-TI-NU"}

SEPARATORS = {"\n", "\U00010100", "\U00010101", "\U00010102", "—", "–",
              "|", ":", "·", "", "?", "\U0001076b", "𐄁"}
FRACTION_RE = re.compile(r"^[¹²³⁵⅓⅕⅙⅛⅝¼½¾⁄₀-₉0-9/.≈ ]+$")

# Comparison folding: editorial subscripts (TA₂ -> TA) are collapsed because
# SigLA's `reading` strings collapse them too while its CODES preserve the
# distinction (AB66 = ta₂) -- a subscript difference is a rendering artefact,
# not a source divergence.  Bare sign codes (A305, AB49) fold to the
# baseline's *NNN form.
_SUBSCRIPT_FOLD = str.maketrans("", "", "₂₃₄")
_CODE_SEG_RE = re.compile(r"^A?B?(\d{2,3}[a-z]?)$")


def canon_word(word: str) -> str:
    segs = []
    for seg in word.translate(_SUBSCRIPT_FOLD).split("-"):
        m = _CODE_SEG_RE.fullmatch(seg)
        if m and seg[:1] == "A" and any(ch.isdigit() for ch in seg):
            segs.append("*" + m.group(1))
        else:
            segs.append(seg)
    return "-".join(segs).upper()


def norm_id(s: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", s.upper())


def load_tsv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def is_word_token(t: str) -> bool:
    """True for lexical/sign-group tokens; false for separators, numerals,
    fractions, and damage sigla (SigLA's extraction carries no numerals)."""
    if not isinstance(t, str):
        return False
    ts = t.strip()
    if not ts or ts in SEPARATORS:
        return False
    if ts.isdigit():
        return False
    if FRACTION_RE.fullmatch(ts):
        return False
    return True


def sigla_words(signs: list[dict], face: str) -> list[tuple[str, str]]:
    """[(word, codes)] for one SigLA face, in (line, word_idx, pos) order.
    Empty readings (pure logograms inside words) are rendered by their code."""
    grouped: dict[tuple[int, int], list[tuple[int, str, str]]] = defaultdict(list)
    for r in signs:
        if r["doc"] != face:
            continue
        grouped[(int(r["line"]), int(r["word_idx"]))].append(
            (int(r["pos"]), r["reading"].strip(), r["code"].strip()))
    out = []
    for key in sorted(grouped):
        parts = sorted(grouped[key])
        word = "-".join((rd.upper() if rd else cd) for _, rd, cd in parts)
        codes = ";".join(cd for _, rd, cd in parts)
        out.append((word, codes))
    return out


def main() -> None:
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    signs = load_tsv(SIGLA_SIGNS)
    divergences = load_tsv(DIVERGENCES)
    dup = json.loads(DUPKEYS.read_text(encoding="utf-8"))

    div_by_doc: dict[str, list[dict]] = defaultdict(list)
    for r in divergences:
        div_by_doc[norm_id(r["doc"])].append(r)

    L: list[str] = []
    add = L.append
    bar = "=" * 78

    add(bar)
    add("R635 -- SIGLA 2026 REMAINDER RECONCILIATION AND THE CORRECTION QUEUE")
    add(bar)
    add("")
    add("Scope   : the 18 non-Theran documents of the SigLA 2026-05-21 and")
    add("          2026-06-26 releases (r631 covered THE 7-12).")
    add("Sources : committed layers only -- data/external/zolden/ (SigLA")
    add("          derivation, CC BY-NC-SA 4.0) + the frozen baseline.")
    add("          Several June targets cite the EFA RILA-S1 publication page")
    add("          as their source edition: this release is RILA-S1 content")
    add("          surfacing through SigLA's licensed public encoding.")
    add("Numerals: the SigLA sign extraction carries NO numeral tokens, so")
    add("          this layer can adjudicate WORDS only; numeral corrections")
    add("          continue to flow through the GORILA/RILA/errata path")
    add("          (r617/r629/r630).")
    add("")

    # ------------------------------------------------------------------
    # 1. Per-target reconciliation
    # ------------------------------------------------------------------
    add(bar)
    add("1.  PER-TARGET RECONCILIATION (word level)")
    add(bar)

    queue_rows: list[dict] = []
    recon = []
    n_exact = n_conflict = n_partial = n_gap = 0

    for phys, release, faces, base_ids in TARGETS:
        sw: list[tuple[str, str, str]] = []
        for f in faces:
            for w, c in sigla_words(signs, f):
                sw.append((f, w, c))
        bwords: list[tuple[str, str]] = []
        missing_base = []
        for b in base_ids:
            rec = base.get(b)
            if rec is None:
                missing_base.append(b)
                continue
            for t in rec.get("transliteratedWords") or []:
                if is_word_token(t):
                    bwords.append((b, t.strip()))

        div_rows = []
        for b in base_ids + [phys]:
            div_rows.extend(div_by_doc.get(norm_id(b), []))

        sig_set = {canon_word(w) for _, w, _ in sw}
        base_set = {canon_word(w) for _, w in bwords}
        exact_seq = ([canon_word(w) for _, w, _ in sw]
                     == [canon_word(w) for _, w in bwords])
        common = sig_set & base_set

        if not sw:
            verdict = "EXTRACTION_MISSING"
            n_gap += 1
        elif phys == "KH 101":
            # Single extracted logogram under a different label scheme
            # (A303 code vs the baseline's CYP gloss); no in-layer
            # concordance can equate or distinguish them.
            verdict = "UNADJUDICABLE_LABEL_SCHEME"
            n_partial += 1
        elif exact_seq or (sig_set == base_set and len(sig_set) > 0):
            verdict = "EXACT_WORD_AGREEMENT"
            n_exact += 1
        else:
            sig_only = sig_set - base_set
            base_only = base_set - sig_set
            if sig_only:
                verdict = ("CONFLICT_CATALOGUED" if div_rows
                           else "CONFLICT_OBSERVED_UNCATALOGUED")
                n_conflict += 1
            else:
                verdict = "PARTIAL_EXTRACTION"
                n_partial += 1

        add("")
        add("%-10s release=%s  faces=%s  baseline=%s%s"
            % (phys, release, ",".join(faces), ",".join(base_ids),
               ("  [baseline ids MISSING: %s]" % ",".join(missing_base))
               if missing_base else ""))
        add("  SigLA words   : %s"
            % ("; ".join(f"{w}" for _, w, _ in sw) if sw else "(none extracted)"))
        add("  baseline words: %s"
            % ("; ".join(w for _, w in bwords) if bwords else "(none)"))
        add("  catalogued divergence rows: %d" % len(div_rows))
        add("  verdict: %s" % verdict)

        recon.append({
            "physical_id": phys, "release": release, "faces": faces,
            "baseline_ids": base_ids,
            "sigla_words": [{"face": f, "word": w, "codes": c}
                            for f, w, c in sw],
            "baseline_words": [w for _, w in bwords],
            "divergence_rows_catalogued": len(div_rows),
            "verdict": verdict,
        })
        if verdict.startswith("CONFLICT"):
            queue_rows.append({
                "doc": phys, "kind": "word_conflict",
                "sigla_reading": " ; ".join(w for _, w, _ in sw),
                "baseline_reading": " ; ".join(w for _, w in bwords),
                "catalogued": str(bool(div_rows)).lower(),
                "release": release,
                "blocking": "adjudication vs SigLA drawing / edition page",
                "priority": "high" if common else "medium",
            })
        elif verdict == "EXTRACTION_MISSING":
            queue_rows.append({
                "doc": phys, "kind": "extraction_gap",
                "sigla_reading": "(no committed sign rows)",
                "baseline_reading": " ; ".join(w for _, w in bwords),
                "catalogued": "false", "release": release,
                "blocking": "fetch SigLA document page (CC BY-NC-SA 4.0): "
                            "https://sigla.phis.me/document/"
                            + faces[0].replace(" ", "%20") + "/",
                "priority": "medium",
            })

    add("")
    add("  Tally: %d exact, %d conflict, %d partial/label-scheme, %d extraction-missing"
        % (n_exact, n_conflict, n_partial, n_gap))
    add("")
    add("  Method notes: comparison folds editorial subscripts (TA₂ -> TA;")
    add("  the distinction is carried by SigLA sign CODES, e.g. AB66 = ta₂,")
    add("  so a subscript difference alone is a rendering artefact) and")
    add("  renders bare sign codes in the baseline's *NNN form (A305 -> *305).")
    add("  A SigLA word list SHORTER than the baseline is never read as an")
    add("  omission claim (the drawing-based extraction can be partial).")
    add("")

    # ------------------------------------------------------------------
    # 2. KH 101 duplicate adjudication attempt
    # ------------------------------------------------------------------
    add(bar)
    add("2.  KH 101 -- REGISTERED DUPLICATE ADJUDICATION ATTEMPT")
    add(bar)
    add("")
    kh101_rows = [r for r in signs if r["doc"] == "KH 101"]
    dupinfo = dup["duplicates"][0]
    add("  r617 fingerprinted two conflicting upstream KH101 values")
    add("  (sha256 %s... vs %s...);" % (dupinfo["first_value_sha256"][:8],
                                        dupinfo["duplicate_value_sha256"][:8]))
    add("  differing fields include transcription and transliteratedWords.")
    add("  The committed SigLA extraction for KH 101 contains %d sign row(s):"
        % len(kh101_rows))
    for r in kh101_rows:
        add("    line=%s word=%s pos=%s code=%s reading=%r"
            % (r["line"], r["word_idx"], r["pos"], r["code"], r["reading"]))
    add("  Baseline KH101 word/numeral stream: %s"
        % " | ".join(repr(t) for t in
                     (base["KH101"].get("transliteratedWords") or [])))
    add("")
    add("  VERDICT: UNDERPOWERED.  One extracted logogram (A303) is consistent")
    add("  with the commodity sign both duplicate variants carry; the variants")
    add("  differ in their numeral content, which this layer never encodes.")
    add("  The duplicate stays open; its adjudication needs the SigLA drawing")
    add("  or an edition page with the numeral strokes.")
    add("")
    queue_rows.append({
        "doc": "KH 101", "kind": "duplicate_adjudication",
        "sigla_reading": "A303 (single extracted sign)",
        "baseline_reading": "two conflicting upstream variants (r617)",
        "catalogued": "true", "release": "2026-06-26",
        "blocking": "numeral surface needed: SigLA drawing or edition page",
        "priority": "high",
    })

    # ------------------------------------------------------------------
    # 3. Divergence-catalogue triage (88 documents)
    # ------------------------------------------------------------------
    add(bar)
    add("3.  COMMITTED DIVERGENCE CATALOGUE -- HEADLINE-RELEVANT TRIAGE")
    add(bar)
    add("")
    docs_all = sorted({r["doc"] for r in divergences})
    add("  Catalogue size: %d rows across %d documents (lineara.xyz vs SigLA,"
        % (len(divergences), len(docs_all)))
    add("  compiled in the committed external layer; r631/r635 cover only the")
    add("  2026 additions -- the rest is the standing correction queue).")
    add("")
    hits = []
    for r in divergences:
        w = (r.get("word") or "").strip()
        wu = w.upper()
        tag = None
        if wu in OPERATORS:
            tag = "OPERATOR"
        elif wu in FORMULA:
            tag = "LIBATION_FORMULA"
        elif wu.endswith("-JE"):
            tag = "TERMINAL_JE"
        elif wu.endswith("-TE"):
            tag = "TERMINAL_TE"
        if tag:
            hits.append((tag, r))
    add("  Headline-relevant divergence rows: %d" % len(hits))
    for tag, r in sorted(hits, key=lambda x: (x[0], x[1]["doc"])):
        add("    [%-16s] %-8s side=%-6s word=%-22s class=%s match=%s"
            % (tag, r["doc"], r["side"], r["word"], r["class"], r["match"]))
        queue_rows.append({
            "doc": r["doc"], "kind": "headline_word_divergence:" + tag,
            "sigla_reading": r["match"] if r["side"] == "SigLA" else "",
            "baseline_reading": r["word"] if r["side"] == "corpus" else r["word"],
            "catalogued": "true", "release": "zolden layer",
            "blocking": "adjudication vs SigLA drawing / edition page",
            "priority": "high" if tag in ("OPERATOR", "LIBATION_FORMULA")
                        else "medium",
        })
    add("")
    add("  NOTE the operator hit: the catalogue records SigLA reading SA-RO")
    add("  where the baseline reads HT9a's KU-RO -- the same tablet whose")
    add("  KU-RO fraction is a pending GORILA erratum (r630).  HT9a is now")
    add("  flagged from two independent directions and is the single most")
    add("  correction-exposed total line in the corpus.  Its closure verdict")
    add("  is NEAR-FRAC either way (r630 impact table), so no headline moves.")
    add("")

    # ------------------------------------------------------------------
    # 4. The published-corrections landscape (answers the standing question)
    # ------------------------------------------------------------------
    add(bar)
    add("4.  PUBLISHED-CORRECTIONS LANDSCAPE (what else exists, 2024-2026)")
    add(bar)
    add("")
    add("  a. SigLA changelog (sigla.phis.me/about.html) -- the live public")
    add("     correction feed.  2026-05-21 and 2026-06-26 releases: Thera")
    add("     reconciled in r631, the 18-document remainder here.  License")
    add("     CC BY-NC-SA 4.0; overlays only, baseline frozen.")
    add("  b. RILA-S1 (Del Freo & Zurbach 2024) -- the authoritative 107-")
    add("     document supplement; acquisition pending (r629 provenance).")
    add("     Several June SigLA targets cite the EFA RILA-S1 page as their")
    add("     edition, so part of RILA-S1's content is now legitimately")
    add("     reaching the project through SigLA's licensed encoding.")
    add("  c. Younger, corpus of transliterated Linear A texts -- revised")
    add("     PDF editions (2024-, Academia) after the KU server retired;")
    add("     the author posts corrections in subsequent revisions.  A")
    add("     candidate comparison source; not yet registered in")
    add("     corpus_sources.tsv; factual reading comparisons only.")
    add("  d. Zolden GORILA errata (committed) -- two pending corrections")
    add("     pre-declared with impact in r630 (HT27a 335->355, HT9a 3/4->1/5).")
    add("  e. Web sweep for further 2025-2026 print re-editions (Kadmos/SMEA")
    add("     class): nothing new surfaced beyond the sources above.")
    add("")

    # ------------------------------------------------------------------
    # Bottom line
    # ------------------------------------------------------------------
    add(bar)
    add("BOTTOM LINE")
    add(bar)
    add("")
    add("  1. The 2026 SigLA remainder is reconciled from committed data:")
    add("     %d exact, %d word-level conflicts, %d partial, %d extraction gaps."
        % (n_exact, n_conflict, n_partial, n_gap))
    add("  2. Substantive word-level correction candidates include PE1")
    add("     (segmentation split), PE2 (segmentation + sign identity), PH54")
    add("     (SigLA adds DU-TI), KH105 (KI-TI vs DE-KI-TI), PK1 (face split;")
    add("     A- vs SI- onset; sign-count), KN Za 10 (face split; DA-WA-DU-WA-TO")
    add("     join -- libation-adjacent, JA-SA-SA-RA-MA itself sign-identical).")
    add("  3. KH 101's registered duplicate stays open (no numeral surface).")
    add("  4. The committed divergence catalogue holds the standing queue")
    add("     (88 documents), including one operator-level divergence (HT9a")
    add("     KU-RO vs SA-RO) now flagged from two independent directions.")
    add("  5. Every item is an overlay/queue artefact.  The frozen baseline is")
    add("     unchanged; adoption follows the intake procedure (adjudicate")
    add("     against drawings/edition pages, then rebase).")
    add("")
    add("  FIREWALL: conventional sign labels throughout; no phonetic value,")
    add("  no gloss, no grammatical function, no language-family claim.")
    add("")
    add(bar)
    add("END OF R635 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "round": "r635",
        "scope": "SigLA 2026-05-21 + 2026-06-26 releases minus THE 7-12 (r631)",
        "sources": ["data/external/zolden/ (CC BY-NC-SA 4.0)",
                    "data/lineara.xyz/inscriptions.json (frozen)"],
        "tally": {"exact": n_exact, "conflict": n_conflict,
                  "partial_extraction": n_partial,
                  "extraction_missing": n_gap},
        "reconciliation": recon,
        "kh101_duplicate": "UNDERPOWERED (no numeral surface in this layer)",
        "divergence_catalogue": {"rows": len(divergences),
                                 "documents": len(docs_all),
                                 "headline_relevant_rows": len(hits)},
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    fields = ["doc", "kind", "sigla_reading", "baseline_reading",
              "catalogued", "release", "blocking", "priority"]
    with open(OUT_QUEUE, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for row in sorted(queue_rows,
                          key=lambda r: (r["priority"] != "high", r["doc"])):
            w.writerow(row)

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)
    print("wrote:", OUT_QUEUE)


if __name__ == "__main__":
    main()
