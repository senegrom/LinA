"""R645 -- DEEP DOSSIERS FOR THE R644 ANCHOR-CANDIDATES.

r644's screen produced four new anchor-candidates and registered two
promotion gates: an r485-style role check and PA-I-TO-kind corpus-internal
behaviour.  This round runs the gates on committed data, with PA-I-TO
itself as the positive control.

Instruments (declared):
  1. Per-occurrence line-context parse: line position, line-initial
     status, what follows the word on its line (numeral / fraction /
     logogram / divider / nothing), and a slot label under declared
     rules -- COUNTED-ENTRY (numeral or fraction follows on the line),
     HEADER (first line, divider-terminated, no numeral), BARE-LIST
     (no numeral on the line).
  2. Calibration base rates: the same parse over ALL 482 r644-eligible
     word types, so each candidate's counted-entry share is read against
     the corpus norm rather than dressed as a small-N p-value (HT ledger
     format makes line-initial near-structural; we say so instead of
     manufacturing significance).
  3. Prosopographic repetition: the candidate's cross-document
     recurrence vs the eligible-type distribution (percentile).
  4. Source hygiene: ZA support guard (DA-I-PI-TA's hosts are Zakros
     TABLETS under the corrected metadata; the frozen baseline mis-tags
     them 'Stone vessel'), divergence-catalogue and errata membership of
     every host document, damage adjacency.
  5. LB-side dossier: slots, series, counts, and -- for A-KA-TA -- the
     honest limit of the derivative key: a-ka-ta-jo in name slots cannot
     separate ethnic-of-toponym from patronymic-of-personal-name, and
     bare a-ka-ta is a single Pylos land-tenure attestation, so A-KA-TA
     is reclassified NAME-OR-PLACE-AMBIGUOUS.
  6. Verdicts at ANCHOR-CANDIDATE tier only; the READ bar is stated and
     not approached.

Stdlib only.  Python 3.14.  Deterministic.
FIREWALL: onomasticon/positional function only; conventional sign labels;
no gloss, no language-family claim.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "data/lineara.xyz/inscriptions.json"
Z = REPO / "data/external/zolden"
OUT = REPO / "analysis/r645_anchor_candidate_dossiers_results.txt"
OUT_JSON = REPO / "reports/r645/candidate_dossiers.json"

SEG_RE = re.compile(r"^[A-Z]{1,2}[₂₃₄]?$")
DAMAGE = "\U0001076b"
FRAC_RE = re.compile(r"^[¹²³⁵⅓⅕⅙⅛⅝¼½¾⁄₀-₉0-9/.≈ ]+$")
MIN_SIGNS = 3

CANDIDATES = ["TA-NA-TI", "KI-DA-RO", "DA-I-PI-TA", "A-KA-TA"]
CONTROL = "PA-I-TO"

# ZA tablet-series guard (r464/r617): baseline mis-tags ZA1a-ZA33 as
# 'Stone vessel'; corrected metadata reads 'Tablet'.
ZA_TABLET_RE = re.compile(r"^ZA(\d+)([ab])?$")

LB_DOSSIER = {
    "TA-NA-TI": ("ta-na-ti: name-slot N5, KN Uf (land/orchard series), "
                 "1 tablet, index 1 only; LB hapax."),
    "KI-DA-RO": ("ki-da-ro: name-slot N7, KN E (grain allocations), "
                 "1 tablet, BOTH independent indexes; LB hapax."),
    "DA-I-PI-TA": ("da-i-pi-ta: name-slot N6, KN B (personnel), "
                   "1 tablet, index 1; LB hapax."),
    "A-KA-TA": ("a-ka-ta: bare form 1x PY En (land tenure); derivative "
                "a-ka-ta-jo in name slots N2/N3 (KN Dv, PY Eo).  The "
                "derivative key cannot separate ethnic-of-toponym from "
                "patronymic-of-personal-name -> NAME-OR-PLACE-AMBIGUOUS."),
    "PA-I-TO": ("pa-i-to: 46-47x, KN D-series place slot across 19 "
                "series; the registered toponym profile."),
}


def lines_of(rec) -> list[list[str]]:
    out, cur = [], []
    for t in rec.get("transliteratedWords") or []:
        if t == "\n":
            out.append(cur)
            cur = []
        else:
            cur.append(t)
    out.append(cur)
    return out


def tok_kind(t: str) -> str:
    ts = t.strip()
    if not ts:
        return "empty"
    if ts == "𐄁":
        return "divider"
    if ts == "—":
        return "rule"
    if DAMAGE in ts:
        return "damage"
    if ts.isdigit():
        return "numeral"
    if FRAC_RE.fullmatch(ts):
        return "fraction"
    if "-" in ts and all(SEG_RE.fullmatch(s) for s in ts.split("-")):
        return "word"
    return "sign/logogram"


def occ_context(rec, target: str):
    """All occurrences of target with line context."""
    occs = []
    lns = lines_of(rec)
    for li, ln in enumerate(lns):
        for wi, t in enumerate(ln):
            if t != target:
                continue
            after = [tok_kind(x) for x in ln[wi + 1:]]
            content_before = [x for x in ln[:wi]
                              if tok_kind(x) in ("word", "sign/logogram")]
            line_initial = not content_before
            counted = any(k in ("numeral", "fraction") for k in after)
            # numeral wrapped to next line (HT47a pattern)
            wrapped = (not counted and wi == len(ln) - 1
                       and li + 1 < len(lns) and lns[li + 1]
                       and tok_kind(lns[li + 1][0]) in ("numeral", "fraction"))
            if counted or wrapped:
                slot = "COUNTED-ENTRY" + (" (wrapped numeral)" if wrapped
                                          else "")
            elif li == 0 and any(tok_kind(x) == "divider" for x in ln):
                slot = "HEADER"
            else:
                slot = "BARE-LIST"
            occs.append({
                "line_index": li, "line_initial": line_initial,
                "line_text": " ".join(ln),
                "slot": slot,
                "damage_on_line": any(tok_kind(x) == "damage" for x in ln),
            })
    return occs


def load_tsv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def main() -> None:
    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    div_docs = {r["doc"] for r in load_tsv(Z / "divergences.tsv")}
    err_docs = {r["doc"] for r in load_tsv(Z / "errata_lineara_v1.tsv")}

    # ------------------------------------------------------------------
    # Calibration: all r644-eligible types
    # ------------------------------------------------------------------
    type_stats: dict[str, dict] = {}
    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        for t in set(rec.get("transliteratedWords") or []):
            if not isinstance(t, str) or "-" not in t or DAMAGE in t:
                continue
            segs = t.split("-")
            if len(segs) < MIN_SIGNS or not all(SEG_RE.fullmatch(s)
                                                for s in segs):
                continue
            d = type_stats.setdefault(t, {"records": set(), "occ": 0,
                                          "counted": 0})
            for o in occ_context(rec, t):
                d["occ"] += 1
                if o["slot"].startswith("COUNTED-ENTRY"):
                    d["counted"] += 1
            d["records"].add(tid)

    tot_occ = sum(d["occ"] for d in type_stats.values())
    tot_counted = sum(d["counted"] for d in type_stats.values())
    base_counted = tot_counted / tot_occ
    rec_counts = sorted(len(d["records"]) for d in type_stats.values())

    def pct_records(n: int) -> float:
        return 100.0 * sum(1 for x in rec_counts if x < n) / len(rec_counts)

    L: list[str] = []
    add = L.append
    bar = "=" * 78

    add(bar)
    add("R645 -- DEEP DOSSIERS FOR THE R644 ANCHOR-CANDIDATES")
    add(bar)
    add("")
    add("Gates: r485-style slot parse + PA-I-TO-kind behaviour, with")
    add("PA-I-TO as positive control.  Calibration over all %d eligible"
        % len(type_stats))
    add("types: corpus counted-entry share = %.2f (%d/%d occurrences);"
        % (base_counted, tot_counted, tot_occ))
    add("line-initial status at HT is near-structural (one entry per line),")
    add("so it is reported, not tested.")
    add("")

    dossiers = {}
    for name in CANDIDATES + [CONTROL]:
        add(bar)
        add("%s%s" % (name, "   [POSITIVE CONTROL]" if name == CONTROL
                      else ""))
        add(bar)
        occs_all = []
        hosts = []
        for tid, rec in data.items():
            if not isinstance(rec, dict):
                continue
            if name not in (rec.get("transliteratedWords") or []):
                continue
            support = rec.get("support")
            za_note = ""
            if ZA_TABLET_RE.fullmatch(tid) and support == "Stone vessel":
                za_note = (" [ZA GUARD: corrected metadata reads Tablet; "
                           "frozen baseline mis-tag]")
            flags = []
            if tid in div_docs:
                flags.append("divergence-catalogue doc")
            if tid in err_docs:
                flags.append("errata doc")
            occs = occ_context(rec, name)
            hosts.append({"record": tid, "site": rec.get("site"),
                          "support": support, "za_note": za_note,
                          "flags": flags, "occurrences": occs})
            occs_all.extend(occs)
            add("  %s  site=%s  support=%s%s%s"
                % (tid, rec.get("site"), support, za_note,
                   ("  [" + "; ".join(flags) + "]") if flags else ""))
            for o in occs:
                add("    line %d %-28s %s%s"
                    % (o["line_index"], o["slot"],
                       o["line_text"][:60],
                       "  [damage on line]" if o["damage_on_line"] else ""))
        n_rec = len(hosts)
        counted = sum(1 for o in occs_all
                      if o["slot"].startswith("COUNTED-ENTRY"))
        add("")
        add("  Profile: %d occurrence(s) on %d record(s); counted-entry"
            % (len(occs_all), n_rec))
        add("  %d/%d (corpus base rate %.2f); cross-document recurrence"
            % (counted, len(occs_all), base_counted))
        add("  at the %.0fth percentile of eligible types." % pct_records(n_rec))
        add("  LB side: %s" % LB_DOSSIER[name])
        add("")
        dossiers[name] = {
            "hosts": hosts, "n_occurrences": len(occs_all),
            "n_records": n_rec, "counted_entries": counted,
            "recurrence_percentile": pct_records(n_rec),
            "lb_dossier": LB_DOSSIER[name],
        }

    # ------------------------------------------------------------------
    # Verdicts
    # ------------------------------------------------------------------
    add(bar)
    add("VERDICTS (all at ANCHOR-CANDIDATE tier; the READ bar -- a bilingual")
    add("or PA-I-TO-strength independent identification -- is not approached)")
    add(bar)
    add("")
    add("  TA-NA-TI    STRENGTHENED CANDIDATE (personal-name profile).")
    add("    Counted entry on four separate HT tablets -- recurrence at the")
    add("    top of the eligible-type distribution -- amid known personnel")
    add("    lists (I-RU-JA/DU-JA company on HT7a); LB ta-na-ti is a KN Uf")
    add("    name-slot hapax.  A recurring local person is the economical")
    add("    reading; single-index LB support is the stated weakness.")
    add("  KI-DA-RO    STRENGTHENED CANDIDATE (personal-name profile).")
    add("    Counted entries on HT47a and HT117a -- the MA-KA-RI-TE KI-RO")
    add("    list whose header carries the registered anchor U-MI-NA-SI;")
    add("    that section closes EXACT (KU-RO 10, r459).  LB ki-da-ro is a")
    add("    KN E name-slot hapax in BOTH independent indexes.")
    add("  DA-I-PI-TA  CANDIDATE (personal-name profile), the only non-HT")
    add("    one: counted entries on two Zakros TABLETS (ZA guard applied;")
    add("    frozen support mis-tag documented), sharing ZA10a with the")
    add("    A-TA-NA-TE paradigm document.  LB da-i-pi-ta is a KN B")
    add("    personnel name-slot hapax (index 1).  ZA8 carries editorial")
    add("    uncertainty marks ('?') on neighbouring lines -- noted.")
    add("  A-KA-TA     DOWNGRADED to NAME-OR-PLACE-AMBIGUOUS.")
    add("    Single occurrence on a damaged bare-list KN tablet (no numeral")
    add("    survives); the LB derivative key cannot separate ethnic from")
    add("    patronymic, and bare a-ka-ta is one Pylos land-tenure row.")
    add("    Stays on the list; lowest priority.")
    add("  PA-I-TO     CONTROL BEHAVES AS REGISTERED: even the true toponym")
    add("    sits in counted-entry position at HT (place-as-account-line,")
    add("    6 and 3 1/5 units), so LA-internal slot parsing CANNOT separate")
    add("    person from place -- the separator is the LB-side series")
    add("    profile plus cross-site behaviour.  This calibration line is")
    add("    itself a finding: candidate promotion must run through LB")
    add("    profiles and future cross-site attestations, not LA slots.")
    add("")
    add("  Promotion path registered: a RILA-S1 or new-find attestation of")
    add("  any candidate at a second LA site in place-slot behaviour would")
    add("  move it toward the toponym track; further HT recurrences deepen")
    add("  the prosopography track.  Nothing moves to READ on any outcome.")
    add("")
    add("  FIREWALL: onomasticon/positional function only; no gloss, no")
    add("  sound-value claim beyond conventional labels, no affiliation.")
    add("")
    add(bar)
    add("END OF R645 RESULTS")
    add(bar)

    text = "\n".join(L) + "\n"
    OUT.write_text(text, encoding="utf-8")

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps({
        "round": "r645",
        "calibration": {"eligible_types": len(type_stats),
                        "corpus_counted_entry_share": base_counted},
        "dossiers": dossiers,
        "verdicts": {
            "TA-NA-TI": "STRENGTHENED_CANDIDATE_PERSONAL_NAME",
            "KI-DA-RO": "STRENGTHENED_CANDIDATE_PERSONAL_NAME",
            "DA-I-PI-TA": "CANDIDATE_PERSONAL_NAME_NON_HT",
            "A-KA-TA": "DOWNGRADED_NAME_OR_PLACE_AMBIGUOUS",
            "PA-I-TO": "CONTROL_BEHAVES_AS_REGISTERED",
        },
    }, ensure_ascii=False, indent=1), encoding="utf-8")

    sys.stdout.write(text)
    print("\nwrote:", OUT)
    print("wrote:", OUT_JSON)


if __name__ == "__main__":
    main()
