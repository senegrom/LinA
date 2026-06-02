#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
R498 -- CHARACTERISING THE ANOMALOUS / UNCLASSIFIABLE DOCUMENTS
==============================================================================

R476's whole-corpus genre classifier left 154 inscriptions (8.9% of 1721)
UNCLASSIFIABLE: matching no genre, no entry-template, no register cue.  A large
opaque residual is EXPECTED in a fragmentary corpus -- R476 deliberately does
not force-fit.  This round asks the obvious follow-up: WHAT is actually in that
residual?  Is it all damage, or do some genuinely anomalous documents hide there
that the typology should account for (a missing document type, an off-island
oddity, an unusual support)?

WHAT R498 DOES
  1. RE-DERIVES the residual set FRESH.  We import R476's own classify()/
     features() so the residual is EXACTLY the committed classifier's
     UNCLASSIFIABLE bucket (no re-implementation drift), then characterise it.
     CRITERION (R476's, restated): a document is UNCLASSIFIABLE iff it triggers
     NO strong genre signature -- i.e. it is empty / fully damaged, OR a tiny
     opaque token set with no commodity+numeral entry, no KU-RO/KI-RO control
     word, no >=2-name quantified roster, no VIR muster, no libation token, and
     no sealing-support tag.
  2. PARTITIONS the residual into honest buckets:
       A_empty       n_tok==0  -- no legible content (pure damage / blank cell)
       B_single      n_tok==1  -- one lone sign / numeral / commodity logogram
       C_shortfrag   n_tok==2  -- a two-token scrap that is NOT a clean entry
       D_anomalous   a REAL multi-element document the typology misses:
            D1_microentry  a clean single ENTRY  (one head + one numeral) that
                           fails LEDGER only on the >=3-token / >=2-line size gate
            D2_namelist    >=2 distinct personal-NAME tokens, NO numerals -- a
                           quantity-less roster / name list
            D3_signlist    >=3 content heads, NO numerals, not a pure name list
                           (mixed sign / commodity / name inventory w/o amounts)
            D4_other       a numeral-bearing multi-token scrap with no head
                           (damaged ledger remnant: numbers survive, labels lost)
  3. For every D-class item, prints the tokens and CROSS-CHECKS which R476 gate
     it failed (the missing feature), and flags OFF-ISLAND (non-Crete) finds.
  4. Reports honestly: most of the 154 are fragments; only the small D2/D3 set
     points at a candidate UNRECOGNISED type (a quantity-less LIST), and D1 at a
     size-threshold artifact (single-entry micro-accounts).

DISCIPLINE (post-R410-audit)
  Purely DESCRIPTIVE / structural, separate from the ~16% substrate-affiliation
  track.  NO phonetic claims: "personal-name-shaped" means the R476 conservative
  AB-syllabic shape filter, NOT a reading.  The R464 numeral pitfall is guarded
  by REUSING R476's safe is_numeral (isdecimal + '*'/alpha rejection), so neither
  a subscript '2' in I-RA2 nor an ASCII digit in *301 is mistaken for a quantity.
  We explicitly SELF-CORRECT the temptation to read damage as a new format: a
  numbers-only or heads-only scrap on a damaged tablet is a damaged LEDGER
  remnant, not a new genre (D4), and an off-island findspot does not by itself
  make a one-token fragment "anomalous".

Corpus     : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json (dict)
Interpreter: D:/PyEnv/p14/Scripts/python.exe  (Python 3.14, stdlib only)
Reuses     : analysis/r476_document_genre_typology.py  (classify/features import)
Output     : analysis/r498_anomalous_documents_results.txt
==============================================================================
"""
from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter, OrderedDict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
R476_PATH = "E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py"
OUT = "E:/OneDrive/Coding/LinA/analysis/r498_anomalous_documents_results.txt"

# Non-Crete Aegean / overseas findspots (for the "off-island oddity" check).
# Full site census confirms these are the only non-Crete sites in the corpus;
# Miletos/Mycenae/Troy/Tiryns/Margiana/Tel Haror also occur but none land in
# the residual, so the residual's off-island set is exactly the islands below.
OFF_ISLAND = {"Thera", "Kea", "Keos", "Samothrace", "Milos", "Melos",
              "Kythera", "Naxos", "Mycenae", "Miletos", "Troy", "Tiryns",
              "Margiana", "Tel Haror"}

# Literal data-artifact token: lineara.xyz stores empty sub-records of a
# multi-fragment tablet (HTW231d/e/f) as the string "None" with empty
# transcription -- effectively a blank cell, not content.
NONE_ARTIFACT = "None"


# ---------------------------------------------------------------------------
# Load R476's classifier so the residual is the committed bucket, not a re-impl.
# ---------------------------------------------------------------------------
def load_r476():
    spec = importlib.util.spec_from_file_location("r476", R476_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = load_r476()


# ---------------------------------------------------------------------------
# Residual partition predicates (built ON TOP of R476 features; reuse its safe
# numeral/commodity/PN tests so the R464 pitfall stays guarded).
# ---------------------------------------------------------------------------
def is_none_artifact(f):
    return f["n_tok"] >= 1 and all(t == NONE_ARTIFACT for t in f["toks"])


def heads(f):
    """Content tokens that are NOT genuine numerals (the would-be entry heads)."""
    return [t for t in f["toks"] if not R.is_numeral(t)]


def is_single_entry(f):
    """A clean single ledger ENTRY: exactly one numeral and exactly one head that
    is a recognised commodity / sign-unit / personal-name (i.e. 'X = n').  This
    is a real account line that fails LEDGER ONLY on the size gate (needs >=3
    tokens or >=2 lines)."""
    if f["n_num"] != 1:
        return False
    h = heads(f)
    if len(h) != 1:
        return False
    t = h[0]
    return (R.is_real_commodity(t) or R.is_sign_unit(t) or R.is_pn_like(t)
            or R.commodity_base(t) is not None)


def is_namelist(f):
    """>=2 DISTINCT personal-name-shaped tokens and NO numerals: a quantity-less
    roster / name list (a candidate type the genre map lacks)."""
    return f["distinct_pn"] >= 2 and f["n_num"] == 0


def is_signlist(f):
    """>=3 content heads, NO numerals, not a pure name list: a mixed
    sign/commodity/name inventory without amounts."""
    return f["n_num"] == 0 and len(heads(f)) >= 3


def partition_residual(unc):
    part = OrderedDict((k, []) for k in (
        "A_empty", "B_single", "C_shortfrag",
        "D1_microentry", "D2_namelist", "D3_signlist", "D4_other"))
    for rid, rec, f, reason in unc:
        n = f["n_tok"]
        if n == 0:
            part["A_empty"].append((rid, rec, f, reason))
        elif n == 1:
            part["B_single"].append((rid, rec, f, reason))
        elif is_single_entry(f):
            part["D1_microentry"].append((rid, rec, f, reason))
        elif is_namelist(f):
            part["D2_namelist"].append((rid, rec, f, reason))
        elif n == 2:
            part["C_shortfrag"].append((rid, rec, f, reason))
        elif is_signlist(f):
            part["D3_signlist"].append((rid, rec, f, reason))
        else:
            part["D4_other"].append((rid, rec, f, reason))
    return part


# ---------------------------------------------------------------------------
# Per-document gate diagnosis: which R476 genre gate(s) failed.
# ---------------------------------------------------------------------------
def failed_gates(f):
    out = []
    led = (f["has_numeral"] and (f["n_tok"] >= 3 or f["n_lines"] >= 2)
           and (f["has_real_commodity"] or f["n_pn"] >= 1 or f["n_sign_units"] >= 1))
    if not led:
        bits = []
        if not f["has_numeral"]:
            bits.append("no numeral")
        if not (f["n_tok"] >= 3 or f["n_lines"] >= 2):
            bits.append("below size gate (<3 tok & <2 lines)")
        if not (f["has_real_commodity"] or f["n_pn"] >= 1 or f["n_sign_units"] >= 1):
            bits.append("no commodity/PN/sign-unit head")
        out.append("LEDGER(" + "; ".join(bits) + ")")
    if f["distinct_pn"] < 2:
        out.append("NAMED_ALLOC(distinct_pn<2)")
    elif not (f["has_real_commodity"] or f["has_vir"]):
        out.append("NAMED_ALLOC(no commodity/VIR)")
    elif not f["has_numeral"]:
        out.append("NAMED_ALLOC(no numeral)")
    elif f["n_num"] < f["distinct_pn"]:
        out.append("NAMED_ALLOC(n_num<distinct_pn)")
    miss = []
    if not f["has_kiro"]:
        miss.append("KI-RO")
    if not f["has_vir"]:
        miss.append("VIR")
    if not f["has_total"]:
        miss.append("KU-RO/total")
    if not f["has_libation"]:
        miss.append("libation")
    out.append("absent:[" + ",".join(miss) + "]")
    return "  ".join(out)


# ===========================================================================
# MAIN
# ===========================================================================
def main():
    with open(CORPUS, encoding="utf-8") as fh:
        raw = json.load(fh)

    N = sum(1 for r in raw.values() if isinstance(r, dict))

    # ---- re-derive residual via R476's own classifier ----
    feats = {}
    unc = []
    genre_counts = Counter()
    for rid, rec in raw.items():
        if not isinstance(rec, dict):
            continue
        f = R.features(rid, rec)
        g, mix, reason = R.classify(f)
        feats[rid] = f
        genre_counts[g] += 1
        if g == "UNCLASSIFIABLE":
            unc.append((rid, rec, f, reason))

    n_unc = len(unc)
    part = partition_residual(unc)

    # ---- aggregate descriptive cuts ----
    sup_ctr = Counter(f["support"] for _, _, f, _ in unc)
    site_ctr = Counter(f["site"] for _, _, f, _ in unc)
    reason_ctr = Counter(reason for _, _, _, reason in unc)
    off_island = [(rid, f) for rid, _, f, _ in unc if f["site"] in OFF_ISLAND]
    none_recs = [rid for rid, _, f, _ in unc if is_none_artifact(f)]

    dmg_in = lambda key: sum(1 for _, _, f, _ in part[key] if f["has_damage"])

    D_KEYS = ("D1_microentry", "D2_namelist", "D3_signlist", "D4_other")
    n_D = sum(len(part[k]) for k in D_KEYS)
    n_frag = n_unc - n_D                     # A + B + C = the fragment bulk

    # ---- build report ----
    L = []
    add = L.append
    BAR = "=" * 78

    add(BAR)
    add("R498 -- CHARACTERISING THE ANOMALOUS / UNCLASSIFIABLE DOCUMENTS")
    add(BAR)
    add("")
    add("Corpus: lineara.xyz inscriptions.json (%d records).  R476's genre" % N)
    add("classifier (imported here, not re-implemented) leaves %d documents"
        % n_unc)
    add("UNCLASSIFIABLE (%.1f%%).  This round characterises that residual:"
        % (100 * n_unc / N))
    add("what is genuinely anomalous vs simply fragmentary?")
    add("")
    add("RESIDUAL CRITERION (R476's own, restated).  A document is")
    add("UNCLASSIFIABLE iff it fires NO strong genre signature: it is empty /")
    add("fully damaged, OR a tiny opaque token set lacking every cue -- no")
    add("commodity+numeral entry that clears the ledger size gate, no KU-RO /")
    add("KI-RO / SA-RA2 / A-DU control word, no >=2 quantified named recipients,")
    add("no VIR muster, no libation-formula token, and not a sealing-support tag.")
    add("It is the honest opaque bucket; R476 does NOT force-fit fragments.")
    add("")
    add("NUMERAL GUARD (R464): the numeral / commodity / personal-name tests are")
    add("R476's, reused verbatim -- a quantity must be a bare decimal / slash- or")
    add("Aegean-fraction with NO letters and NO '*', so a subscript '2' in I-RA2")
    add("or an ASCII digit in *301 is NOT a count.  DESCRIPTIVE only; 'name-")
    add("shaped' = the conservative AB-syllabic shape filter, NOT a reading.")
    add("")

    # -----------------------------------------------------------------------
    add(BAR)
    add("1.  THE PARTITION  (N=%d residual documents)" % n_unc)
    add(BAR)
    add("")
    add("  bucket          N      %resid   what it is")
    add("  " + "-" * 72)
    LABELS = OrderedDict([
        ("A_empty", "empty / fully damaged -- no legible content token"),
        ("B_single", "one lone sign / numeral / commodity logogram"),
        ("C_shortfrag", "two-token scrap, not a clean head+number entry"),
        ("D1_microentry", "single ENTRY (head+numeral); fails ledger SIZE gate only"),
        ("D2_namelist", ">=2 name-shaped tokens, NO numerals -- quantity-less list"),
        ("D3_signlist", ">=3 heads, NO numerals -- mixed inventory w/o amounts"),
        ("D4_other", "numeral-bearing scrap, no head -- damaged ledger remnant"),
    ])
    for k, desc in LABELS.items():
        n = len(part[k])
        add("  %-15s %4d %7.1f%%   %s" % (k, n, 100 * n / n_unc, desc))
    add("  " + "-" * 72)
    add("  %-15s %4d %7.1f%%" % ("TOTAL", n_unc, 100.0))
    add("")
    add("  HEADLINE SPLIT:")
    add("    FRAGMENTS (A+B+C, expected/uninteresting) : %d  (%.1f%% of residual,"
        % (n_frag, 100 * n_frag / n_unc))
    add("                                                 %.1f%% of corpus)"
        % (100 * n_frag / N))
    add("    GENUINELY ANOMALOUS formats (D1-D4)       : %d  (%.1f%% of residual,"
        % (n_D, 100 * n_D / n_unc))
    add("                                                 %.1f%% of corpus)"
        % (100 * n_D / N))
    add("")
    add("  Within the D-classes, the SUBSTANTIVE finds are D2 (quantity-less name")
    add("  lists, N=%d) + D3 (heads-only inventories, N=%d) -- a candidate"
        % (len(part["D2_namelist"]), len(part["D3_signlist"])))
    add("  UNRECOGNISED 'LIST WITHOUT AMOUNTS' type -- and D1 (single-entry micro-")
    add("  accounts, N=%d) which is a genre-RULE size-threshold artifact, not a"
        % len(part["D1_microentry"]))
    add("  new document type.  D4 (N=%d) are damaged ledgers, NOT anomalous."
        % len(part["D4_other"]))
    add("")

    # -----------------------------------------------------------------------
    add(BAR)
    add("2.  THE FRAGMENT BULK  (A+B+C = %d) -- why it is uninteresting" % n_frag)
    add(BAR)
    add("")
    nblank = sum(1 for _, rec, _, _ in part["A_empty"]
                 if not (rec.get("transcription") or "").strip())
    ndmgline = len(part["A_empty"]) - nblank
    add("  A_empty (N=%d): no content token survives.  %d are truly BLANK (empty"
        % (len(part["A_empty"]), nblank))
    add("     transcription -- empty tw or a lone damage glyph); the other %d are"
        % ndmgline)
    add("     multi-damage-siglum lines (e.g. HT142 = five damage glyphs).")
    add("  B_single (N=%d): a single token -- damaged %d / clean %d.  The clean"
        % (len(part["B_single"]), dmg_in("B_single"),
           len(part["B_single"]) - dmg_in("B_single")))
    add("     ones are isolated commodity logograms (GRA, OLE, OLIV, VIN) or lone")
    add("     signs/*NNN on broken tablets -- a label or a snapped-off entry, no")
    add("     internal structure to classify.")
    add("  C_shortfrag (N=%d): two tokens -- damaged %d / clean %d.  Not a clean"
        % (len(part["C_shortfrag"]), dmg_in("C_shortfrag"),
           len(part["C_shortfrag"]) - dmg_in("C_shortfrag")))
    add("     'head+number' (those went to D1); these are head+head or")
    add("     head+damage pairs with no quantity.")
    add("")
    add("  DATA-ARTIFACT NOTE: %d 'records' (%s) are not real fragments at all --"
        % (len(none_recs), ", ".join(none_recs)))
    add("  they are empty sub-cells of one multi-fragment HT tablet stored by the")
    add("  source as the literal string 'None' (empty transcription).  Counted in")
    add("  B_single by token count but semantically EMPTY.")
    add("")

    # -----------------------------------------------------------------------
    add(BAR)
    add("3.  GENUINELY-ANOMALOUS DETAIL  (D1-D4, N=%d) -- each item + failed gate"
        % n_D)
    add(BAR)
    add("")
    DDESC = {
        "D1_microentry": ("SINGLE-ENTRY MICRO-ACCOUNTS -- a clean 'head + one "
                          "numeral' line.\n     These ARE ledger entries; they "
                          "fail only R476's ledger SIZE gate\n     (>=3 tokens "
                          "or >=2 lines).  A 'single-line account/commodity-tag'\n"
                          "     refinement would absorb them.  None damaged."),
        "D2_namelist": ("QUANTITY-LESS NAME LISTS -- >=2 personal-name-shaped "
                        "tokens, NO\n     numerals, no commodity.  The strongest "
                        "candidate for an\n     UNRECOGNISED type: a roster / "
                        "name-register that books people\n     WITHOUT amounts "
                        "(unlike NAMED_ALLOC, which requires quantities)."),
        "D3_signlist": ("HEADS-ONLY INVENTORIES -- >=3 content heads (mixed "
                        "signs /\n     commodities / names), NO numerals.  A "
                        "list/label of items with\n     no quantity column; "
                        "kin to D2 but not a pure name list."),
        "D4_other": ("DAMAGED LEDGER REMNANTS -- numerals survive but the "
                     "head/label\n     tokens are lost to damage.  SELF-CORRECTION: "
                     "these are NOT a new\n     format, they are mutilated "
                     "accounts; listed for completeness."),
    }
    for k in D_KEYS:
        items = part[k]
        add("  %s  (N=%d)" % (k, len(items)))
        add("     " + DDESC[k])
        add("")
        for rid, rec, f, reason in items:
            off = "  [OFF-ISLAND:%s]" % f["site"] if f["site"] in OFF_ISLAND else ""
            add("     %-11s site=%-14s sup=%-26s dmg=%s%s"
                % (rid, f["site"], f["support"], f["has_damage"], off))
            add("         toks = %s" % (f["toks"],))
            add("         gate : %s" % failed_gates(f))
        add("")

    # -----------------------------------------------------------------------
    add(BAR)
    add("4.  OFF-ISLAND (non-Crete) RESIDUALS  -- are the oddities geographic?")
    add(BAR)
    add("")
    add("  Off-island findspots in the corpus: Thera, Kea, Milos, Samothrace,")
    add("  Kythera (+ Miletos/Mycenae/Troy/Tiryns/Margiana/Tel Haror, none of")
    add("  which fall in the residual).  Off-island UNCLASSIFIABLE: %d / %d."
        % (len(off_island), n_unc))
    add("")
    for rid, f in sorted(off_island, key=lambda x: x[1]["site"]):
        klass = next(k for k in part if rid in {r for r, _, _, _ in part[k]})
        add("    %-11s site=%-12s n_tok=%d  %-13s toks=%s"
            % (rid, f["site"], f["n_tok"], "(%s)" % klass, f["toks"]))
    add("")
    add("  FINDING: every off-island residual is a single token or short scrap")
    add("  (lone OLE/KI/*800, one name TE-ME-DA-I, the broken MI2 sign list) --")
    add("  i.e. they are unclassifiable because they are FRAGMENTARY, not because")
    add("  the off-island documents use an alien format.  Off-island != anomalous.")
    add("")

    # -----------------------------------------------------------------------
    add(BAR)
    add("5.  RESIDUAL BY SUPPORT and SITE  (context for the fragment reading)")
    add(BAR)
    add("")
    add("  SUPPORT of the %d residual documents:" % n_unc)
    for s, c in sup_ctr.most_common():
        add("     %-30s %4d" % (s, c))
    add("")
    add("  SITE of the %d residual documents:" % n_unc)
    for s, c in site_ctr.most_common():
        add("     %-22s %4d" % (s, c))
    add("")
    add("  READING: %d/%d (%.0f%%) sit on Tablet/Lames/bar ACCOUNT supports -- the"
        % (sum(c for s, c in sup_ctr.items()
               if s.lower() in R.ACCOUNT_SUPPORTS),
           n_unc,
           100 * sum(c for s, c in sup_ctr.items()
                     if s.lower() in R.ACCOUNT_SUPPORTS) / n_unc))
    add("  residual is overwhelmingly BROKEN ACCOUNT tablets, exactly where")
    add("  fragmentation bites hardest.  The sealing supports (Nodule/Roundel/")
    add("  Sealing) contribute few residuals because the support alone types")
    add("  them; those that remain are blank/over-damaged seal blanks.")
    add("")

    # -----------------------------------------------------------------------
    add(BAR)
    add("6.  WHY-IT-FELL-THROUGH  (residual reason tally, from R476)")
    add(BAR)
    add("")
    for r, c in reason_ctr.most_common():
        add("     %-48s %4d" % (r, c))
    add("")
    add("  These collapse to two causes: (i) nothing legible survives (empty /")
    add("  damaged), and (ii) something survives but it is below every genre's")
    add("  evidential threshold -- a sub-entry scrap.  Only the D2/D3 lists")
    add("  represent content the genre VOCABULARY itself does not cover.")
    add("")

    # -----------------------------------------------------------------------
    add(BAR)
    add("BOTTOM LINE")
    add(BAR)
    add("")
    n_d2 = len(part["D2_namelist"])
    n_d3 = len(part["D3_signlist"])
    n_d1 = len(part["D1_microentry"])
    n_d4 = len(part["D4_other"])
    add("Of R476's %d UNCLASSIFIABLE inscriptions (%.1f%% of the %d-record corpus),"
        % (n_unc, 100 * n_unc / N, N))
    add("the overwhelming majority -- %d (%.0f%%) -- are simply FRAGMENTS: %d empty/"
        % (n_frag, 100 * n_frag / n_unc, len(part["A_empty"])))
    add("fully-damaged, %d lone single tokens (incl. 3 'None' blank-cell artifacts),"
        % len(part["B_single"]))
    add("and %d two-token scraps with no quantity -- almost all on broken HT/Khania/"
        % len(part["C_shortfrag"]))
    add("Phaistos account tablets.  Only %d (%.0f%%) are GENUINELY ANOMALOUS real"
        % (n_D, 100 * n_D / n_unc))
    add("documents, and they fall into just three shapes: %d single-ENTRY micro-"
        % n_d1)
    add("accounts (head+numeral) that fail R476's ledger SIZE gate only -- a rule")
    add("artifact, not a new type; %d quantity-less NAME LISTS (D2) and %d heads-"
        % (n_d2, n_d3))
    add("only inventories (D3) that ARE a candidate UNRECOGNISED type -- a roster /")
    add("register that books names or items WITHOUT amounts (e.g. PH6, PH7a, PH28a,")
    add("KH79+89, KN32b at Phaistos/Khania/Knossos); and %d numeral-only damaged-" % n_d4)
    add("ledger remnants (D4) that are mutilated accounts, NOT a new format.  The 8")
    add("off-island residuals (Thera/Kea/Milos/Samothrace) are unclassifiable")
    add("because they are FRAGMENTARY, not because they use an alien format --")
    add("off-island does NOT mean anomalous.  RECOMMENDATION to the genre map: add")
    add("a 'single-line account' refinement (absorbs D1) and consider a 'LIST /")
    add("ROSTER (no amounts)' genre for the ~%d D2+D3 name/sign lists; everything"
        % (n_d2 + n_d3))
    add("else is honest damage.  ENTIRELY descriptive -- NO phonetic or affiliation")
    add("claim.")
    add("")
    add(BAR)
    add("END OF R498 RESULTS")
    add(BAR)

    text = "\n".join(L) + "\n"
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)

    sys.stdout.write(text)
    sys.stdout.write("\n[WROTE] %s\n" % OUT)
    sys.stdout.write("[SUMMARY] residual=%d  fragments(A+B+C)=%d  anomalous(D)=%d "
                     "(D1=%d D2=%d D3=%d D4=%d)\n"
                     % (n_unc, n_frag, n_D, n_d1, n_d2, n_d3, n_d4))
    sys.stdout.write("[SUMMARY] off-island residual=%d  none-artifacts=%d\n"
                     % (len(off_island), len(none_recs)))


if __name__ == "__main__":
    main()
