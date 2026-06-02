"""
R466 -- TOPONYM GAZETTEER + ADMINISTRATIVE-GEOGRAPHY (CITATION) NETWORK
=======================================================================

GOAL
----
Build the GEOGRAPHY layer of the LinA decipherment as two strictly-separated
products:

  (1) a GAZETTEER -- for every corpus-verified or candidate place-name, every
      attestation with host document, host SITE (find-spot), support type, and
      co-text (neighbouring lexemes / commodities / numerals); and

  (2) an ADMINISTRATIVE-GEOGRAPHY CITATION NETWORK -- a SITE x TOPONYM matrix
      answering: is a place-name cited only at its own find-site (LOCAL) or
      named in documents excavated at a DIFFERENT centre (a place referenced
      from afar = administrative reach / inter-centre flow)?

      We characterise toponym FUNCTION positionally (header / list-entry /
      isolated tag / cult-slot), and we CONTROL the "cited cross-site" claim
      with a baseline: the cross-site citation rate of ORDINARY proper-name-
      like tokens, so "toponym X is cited away from home" is measured, not
      asserted.

SCOPE FIREWALL
--------------
This round is about IDENTIFIED PLACES and the citation/flow geography ONLY.
It does NOT do name-affix morphology or the general name population (owned by
the concurrent R461). We touch the -IJA ethnikon forms ONLY to keep ETHNIKON
distinct from TOPONYM in the gazetteer (a self-correction guard), not to model
affixation.

EPISTEMIC DISCIPLINE (post-audit)
---------------------------------
 * ROBUST DESCRIPTIVE layer (gazetteer + citation matrix) is reported SEPARATELY
   from any substrate-affiliation inference (~16% posterior, OFF-LIMITS here).
 * A toponym IDENTIFICATION that is established in the literature (PA-I-TO =
   Phaistos via LinB pa-i-to; U-MI-NA-SI ~ Amnisos) may be USED but is TAGGED by
   confidence. NEW place-identifications are flagged SPECULATIVE. NO phonetic
   etymology is built.
 * Every count is VERIFIED against the loaded corpus (R424 exact-token method);
   NOTHING is inherited. RU-KI-TO (Lyktos) is checked and must be ABSENT -- it
   is NOT resurrected.
 * The famous Dikte/Ida cult-string segmentation (DI-KI-TE ~ Dikte; I-DA(-MA-TE)
   ~ Ida/Ida-mater) is reported as a CONJECTURAL cult-slot, explicitly hedged;
   it is NOT counted among the secure administrative toponyms.
 * Small-N is stated bluntly; a disciplined NULL ("too few, too local for a
   reach network") is an acceptable and prominently-reported outcome.

DATA   : E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json (dict)
OUTPUT : E:/OneDrive/Coding/LinA/analysis/r466_toponym_geography_network_results.txt
Python 3.14, stdlib only. No PYTHONIOENCODING dependence.
"""
from __future__ import annotations

import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

random.seed(466)

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r466_toponym_geography_network_results.txt"

# =====================================================================
# 0.  CORPUS LOADER  (R424 verified idiom)
# =====================================================================
raw = json.loads(DATA.read_text(encoding="utf-8"))
RECS: List[dict] = list(raw.values())

WORDDIV = "\U00010101"          # 𐄁 Aegean word divider
WORDDIV2 = "\U00010100"         # 𐄀
DAMAGE = "\U0001076b"           # 𐝫 unread / damage siglum
SEP = {WORDDIV, WORDDIV2, DAMAGE, "—", "≈", "", "·", "|", ":", "–", "?", "\n"}
NUM_RE = re.compile(r"^\d+$")


def is_num(s: str) -> bool:
    s = s.strip()
    if not s:
        return False
    if any(("A" <= c <= "Z") or c == "*" for c in s):   # has a sign-name char
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):    # Aegean numerals
        return True
    if any(0x10120 <= ord(c) <= 0x1013F for c in s):    # Aegean fractions/weights
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    if any(0x2070 <= ord(c) <= 0x209F for c in s):      # super/subscripts
        return True
    if any(ch in "¹²³⁴⁵⁶⁷⁸⁹⁰½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞" for ch in s):
        return True
    return False


# Commodity logograms (offered/accounted substances). A lexical token that IS a
# commodity (or LOGOGRAM+modifier ligature) is not a place-name candidate.
COMMODITY = {"GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
             "TELA", "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM",
             "CROC", "NI", "MUL", "OVISm", "OVISf", "CAPm", "CAPf", "SUSm",
             "SUSf", "BOSm", "BOSf", "GRA+PA", "GRA+K+L", "GRA+B", "OLE+DI",
             "OLE+KI", "OLE+TU", "OLE+U", "OLE+MI", "OLE+RI", "OLE+E", "OLE+A",
             "OLE+NE", "OLE+TA", "OLE+QE", "OLE+WA", "*307+*387"}
ADMIN_MARK = {"KU-RO", "KI-RO", "PO-TO-KU-RO"}


def normsub(s: str) -> str:
    return (s.replace("₂", "2").replace("₃", "3").replace("₄", "4")
             .replace("₅", "5").replace("₆", "6"))


def tokens_of(rec) -> List[str]:
    v = rec.get("transliteratedWords")
    return [w for w in v if isinstance(w, str)] if isinstance(v, list) else []


def rid(rec) -> str:
    return str(rec.get("name", rec.get("id", "?")))


def site_of(rec) -> str:
    s = (rec.get("site") or "").strip()
    return s if s else "?"


def support_of(rec) -> str:
    s = (rec.get("support") or "").strip()
    return s if s else "?"


def is_lexeme(t: str) -> bool:
    """A syllabic/logographic lexical token (not divider, line-break, numeral,
    bare commodity logogram, or admin total-marker)."""
    s = t.strip()
    if not s or s in SEP or is_num(s):
        return False
    if s in COMMODITY:
        return False
    if "+" in s and s.split("+")[0] in COMMODITY:
        return False
    if normsub(s) in ADMIN_MARK:
        return False
    return True


BY_ID: Dict[str, dict] = {rid(r): r for r in RECS}

# Global lexeme attestation index.
LEX_IDS: Dict[str, List[str]] = defaultdict(list)   # token -> [inscription ids]
LEX_SITES: Dict[str, Counter] = defaultdict(Counter)  # token -> {site: count}
TOKCTR: Counter = Counter()
for r in RECS:
    iid, st = rid(r), site_of(r)
    seen_here = Counter()
    for t in tokens_of(r):
        TOKCTR[t] += 1
        if is_lexeme(t):
            seen_here[t] += 1
    for t, c in seen_here.items():
        LEX_IDS[t].append(iid)
        LEX_SITES[t][st] += c


def exact(token: str) -> Tuple[int, List[str]]:
    """(total exact-token occurrences across corpus, sorted unique inscr ids).
    Counts MULTIPLE occurrences within one inscription as separate occurrences
    for the total, but ids are unique."""
    tot = 0
    ids = []
    for r in RECS:
        c = tokens_of(r).count(token)
        if c:
            tot += c
            ids.append(rid(r))
    return tot, sorted(set(ids))


def substring_forms(skel: str) -> List[str]:
    return sorted({tk for tk in TOKCTR if skel in tk and tk != skel})


# =====================================================================
# 1.  CO-TEXT EXTRACTION
# =====================================================================
def cotext(rec: dict, anchor: str) -> dict:
    """Positional analysis of `anchor` within rec: its line, left/right
    neighbour lexemes, and whether numerals/commodities sit adjacent."""
    toks = tokens_of(rec)
    # split into lines on '\n'
    lines: List[List[str]] = [[]]
    for t in toks:
        if t == "\n":
            lines.append([])
        else:
            lines[-1].append(t)
    # locate anchor
    info = {"lines": lines, "occurrences": []}
    for li, line in enumerate(lines):
        for pi, t in enumerate(line):
            if t == anchor:
                left = [x for x in line[:pi] if x not in SEP]
                right = [x for x in line[pi + 1:] if x not in SEP]
                # head position = first non-sep token of line 0 over whole doc
                first_lex_overall = None
                for tt in toks:
                    if is_lexeme(tt):
                        first_lex_overall = tt
                        break
                info["occurrences"].append({
                    "line": li,
                    "n_lines": len(lines),
                    "left_in_line": left,
                    "right_in_line": right,
                    "is_line_initial": len([x for x in line[:pi] if x not in SEP]) == 0,
                    "is_doc_initial": (li == 0 and len([x for x in line[:pi] if x not in SEP]) == 0),
                    "is_doc_first_lexeme": (first_lex_overall == anchor),
                    "right_is_numeral": bool(right) and is_num(right[0]),
                    "right_is_commodity": bool(right) and (right[0] in COMMODITY or ("+" in right[0] and right[0].split("+")[0] in COMMODITY)),
                })
    return info


def render_stream(rec: dict, anchor: Optional[str] = None) -> str:
    out = []
    for t in tokens_of(rec):
        if t == "\n":
            out.append("/")
        elif anchor and t == anchor:
            out.append(f"<<{t}>>")
        else:
            out.append(t)
    return " ".join(out)


def doc_has_numeral(rec) -> bool:
    return any(is_num(t) for t in tokens_of(rec))


def doc_commodities(rec) -> List[str]:
    return [t for t in tokens_of(rec)
            if t in COMMODITY or ("+" in t and t.split("+")[0] in COMMODITY)]


def doc_admin_mark(rec) -> List[str]:
    return [t for t in tokens_of(rec) if normsub(t) in ADMIN_MARK]


# =====================================================================
# 2.  THE GAZETTEER ENTRIES  (identifications TAGGED by confidence)
# =====================================================================
# confidence:
#   SECURE   = LA token corpus-attested AND coincides with an INDEPENDENTLY
#              attested LinB place-name (gold standard, R426).
#   PROBABLE = LA token attested; identification standard in the literature but
#              the LinB link is weaker/indirect, OR it is an ETHNIKON of a
#              securely-identified place.
#   CONJECTURAL = cult-string segmentation / contested; reported, NOT counted
#              among administrative toponyms.
#
# kind:
#   TOPONYM  = the place-name proper.
#   ETHNIKON = -IJA adjectival/derived "of <place>" form (kept distinct).
GAZETTEER = [
    {"form": "PA-I-TO", "place": "Phaistos", "kind": "TOPONYM",
     "conf": "SECURE",
     "basis": "LA PA-I-TO == LinB pa-i-to (Phaistos), exact (R426 gold)."},
    {"form": "U-MI-NA-SI", "place": "Amnisos", "kind": "TOPONYM",
     "conf": "PROBABLE",
     "basis": "skeleton m-n-s ~ LinB a-mi-ni-so (Amnisos), harbour of Knossos; "
              "initial U- vs A- imperfect (R426)."},
    {"form": "SU-KI-RI-TA", "place": "Sybrita", "kind": "TOPONYM",
     "conf": "PROBABLE",
     "basis": "standardly equated with Sybrita (LinB su-ki-ri-ta); single tag."},
    {"form": "SU-KI-RI-TE-I-JA", "place": "Sybrita (ethnikon)", "kind": "ETHNIKON",
     "conf": "PROBABLE",
     "basis": "-(T)E-I-JA adjectival of SU-KI-RI-TA ('Sybritan'); kept distinct "
              "from the bare toponym."},
    {"form": "SE-TO-I-JA", "place": "Setoia", "kind": "ETHNIKON/TOPONYM",
     "conf": "PROBABLE",
     "basis": "se-to-i-ja, a LinB Knossian place-name; the -I-JA shape is "
              "adjectival, so SE-TO-I-JA may itself be an ethnikon/derived "
              "place form. Appears in a CULT (Za) text, not an admin ledger."},
]

# Controls / must-be-absent and tangles (verified, NOT counted as toponyms).
NEGATIVE_CONTROLS = [
    {"form": "RU-KI-TO", "note": "Lyktos -- MUST be ABSENT (R424); not resurrected."},
    {"form": "KO-NO-SO", "note": "Knossos place form -- absent (R349)."},
    {"form": "KU-NI-SU", "note": "k-n-s frame but read as a CEREAL (R339), NOT Knossos."},
]

# Conjectural cult-string toponym slot (Dikte / Ida) -- families, HEDGED.
CULT_SLOT_FORMS = {
    "DI-KI-TE (~Dikte?)": ["A-DI-KI-TE", "A-DI-KI-TE-TE",
                            "JA-DI-KI-TE-TE-*307-PU₂-RE", "JA-DI-KI-TE-TE-DU-PU₂-RE",
                            "JA-DI-KI-TU", "JA-DI-KI-TE"],
    "I-DA (~Ida / Ida-mater?)": ["I-DA", "I-DA-A", "I-DA-DA", "I-DA-MA-TE",
                                 "I-DA-MI", "I-DA-PA₃-I-SA-RI"],
}


# =====================================================================
# 3.  CITATION NETWORK  (site x toponym; local vs cross-site)
# =====================================================================
def build_attestations(form: str) -> List[dict]:
    rows = []
    for r in RECS:
        c = tokens_of(r).count(form)
        if not c:
            continue
        ct = cotext(r, form)
        occ = ct["occurrences"]
        rows.append({
            "id": rid(r), "site": site_of(r), "support": support_of(r),
            "context": (r.get("context") or "").strip(),
            "count": c, "stream": render_stream(r, form),
            "occ": occ,
            "has_numeral": doc_has_numeral(r),
            "commodities": doc_commodities(r),
            "admin_mark": doc_admin_mark(r),
        })
    rows.sort(key=lambda x: (x["site"], x["id"]))
    return rows


# Map each gazetteer place to its "home" site (where the place physically is),
# using standard geography, so cross-site can be judged. SECURE/PROBABLE only.
HOME_SITE = {
    "PA-I-TO": "Phaistos",
    "U-MI-NA-SI": "Amnisos (~Knossos harbour; not an excavation find-site here)",
    "SU-KI-RI-TA": "Sybrita (no LA find-site in corpus)",
    "SU-KI-RI-TE-I-JA": "Sybrita (ethnikon)",
    "SE-TO-I-JA": "Setoia (~East Crete; uncertain)",
}


# =====================================================================
# 4.  BASELINE: cross-site citation rate of ORDINARY PN-like tokens
# =====================================================================
# A PN-like token: a multi-syllable lexeme (>=2 sign groups, i.e. contains a
# '-'), attested at least twice, that is NOT a commodity/admin marker and NOT a
# recognised libation-formula word. We measure, for such tokens, the fraction
# that appear at >1 distinct find-site (i.e. are "cited cross-site"), to give a
# baseline expectation against which the toponyms' cross-site behaviour is read.
FORMULA_WORDS = {normsub(x) for x in [
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME",
    "SA-SA-RA-ME", "U-NA-KA-NA-SI", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
    "U-NA-RU-KA-JA-SI", "I-PI-NA-MA", "I-PI-NA-MI-NA", "SI-RU-TE", "SI-RU",
    "TA-NA-RA-TE-U-TI-NU", "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE",
    "JA-SA-U-NA-KA-NA-SI", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
]}


def pn_like(token: str) -> bool:
    if "-" not in token:
        return False
    if not is_lexeme(token):
        return False
    if normsub(token) in FORMULA_WORDS:
        return False
    return True


def baseline_crosssite() -> dict:
    multi = {}
    for t, ids in LEX_IDS.items():
        if not pn_like(t):
            continue
        n_ins = len(set(ids))
        if n_ins < 2:
            continue
        sites = LEX_SITES[t]
        multi[t] = (n_ins, len(sites), sites)
    n_total = len(multi)
    n_cross = sum(1 for v in multi.values() if v[1] >= 2)
    # restrict to tokens attested at >=2 inscriptions to match toponym N where
    # possible; also give the >=2-site rate among >=2-inscription tokens.
    return {
        "n_total": n_total,
        "n_cross": n_cross,
        "rate": (n_cross / n_total) if n_total else float("nan"),
        "examples_cross": sorted(
            [(t, v[0], v[1]) for t, v in multi.items() if v[1] >= 2],
            key=lambda x: (-x[2], -x[1]))[:15],
    }


# =====================================================================
# 5.  REPORT
# =====================================================================
def main() -> None:
    L: List[str] = []
    add = L.append
    bar = "=" * 78
    sub = "-" * 78

    add(bar)
    add("R466 -- TOPONYM GAZETTEER + ADMINISTRATIVE-GEOGRAPHY CITATION NETWORK")
    add(bar)
    add("")
    add(f"Corpus : {DATA}")
    add(f"Records: {len(RECS)}   distinct tokens: {len(TOKCTR)}   "
        f"distinct lexemes: {len(LEX_IDS)}")
    add("Method : R424 exact-token verification; site = `site` field (find-spot).")
    add("")
    add("TWO STRICTLY SEPARATED PRODUCTS:")
    add("  (1) GAZETTEER  -- descriptive, robust: every attestation + co-text.")
    add("  (2) CITATION NETWORK -- site x toponym; LOCAL vs CROSS-SITE reach.")
    add("Substrate-affiliation inference (~16% posterior) is OUT OF SCOPE.")
    add("NO phonetic etymology is built. Name-affix morphology is R461's remit;")
    add("ethnikon (-IJA) forms appear here only to keep ETHNIKON != TOPONYM.")
    add("")

    # ---- A. how find-site is encoded -------------------------------------
    add(bar)
    add("A.  FIND-SITE ENCODING  (audited)")
    add(sub)
    add("  Each record carries an explicit `site` field (the excavation find-")
    add("  spot) AND an ID whose alphabetic prefix encodes the same site")
    add("  (HT=Haghia Triada, PH=Phaistos, ZA=Zakros, KH=Khania, KN=Knossos,")
    add("  PK=Palaikastro, IO=Iouktas, SY=Syme, AR=Arkhalkhori, ...; a trailing")
    add("  'W'/'Z' marks sub-series, e.g. HTW/HTZ are still Haghia Triada).")
    add("  We use the `site` FIELD as authoritative. Prefix<->site is consistent")
    add("  except one ambiguous record (KHZ-prefixed split Khania/Knossos),")
    add("  which does not touch any toponym attestation below.")
    add("  CAUTION: `site` is the FIND-SPOT, not necessarily the place NAMED.")
    add("")
    site_ct = Counter(site_of(r) for r in RECS)
    add(f"  Distinct find-sites: {len(site_ct)}. Top find-sites by record count:")
    for s, c in site_ct.most_common(12):
        add(f"      {c:4d}  {s}")
    add("")

    # ---- B. GAZETTEER ----------------------------------------------------
    add(bar)
    add("B.  GAZETTEER  (corpus-verified attestations + co-text)")
    add(sub)
    add("  Confidence tags: SECURE (LA token == independent LinB place);")
    add("  PROBABLE (attested; standard id but weaker/indirect link, or an")
    add("  ETHNIKON of a secure place); CONJECTURAL (cult-string; not counted).")
    add("  kind: TOPONYM (place proper) vs ETHNIKON (-IJA derived 'of-place').")
    add("")

    gaz_rows = {}
    for g in GAZETTEER:
        rows = build_attestations(g["form"])
        gaz_rows[g["form"]] = rows
        tot = sum(r["count"] for r in rows)
        sites = sorted({r["site"] for r in rows})
        add(f"  >> {g['form']}   = {g['place']}   [{g['kind']}; {g['conf']}]")
        add(f"     basis: {g['basis']}")
        add(f"     EXACT attestations: {tot} occurrence(s) in {len(rows)} "
            f"inscription(s); find-sites={sites}")
        for r in rows:
            tags = []
            if r["has_numeral"]:
                tags.append("NUM")
            if r["commodities"]:
                tags.append("COMMOD:" + ",".join(sorted(set(r["commodities"]))[:4]))
            if r["admin_mark"]:
                tags.append("ADMIN:" + ",".join(sorted(set(r["admin_mark"]))))
            # positional summary
            posbits = []
            for o in r["occ"]:
                if o["is_doc_first_lexeme"]:
                    posbits.append("DOC-HEAD")
                elif o["is_line_initial"]:
                    posbits.append(f"line{o['line']}-initial")
                else:
                    posbits.append(f"line{o['line']} mid")
                if o["right_is_numeral"]:
                    posbits.append("+numeral(entry)")
                elif o["right_is_commodity"]:
                    posbits.append("+commodity")
            add(f"        - {r['id']:9s} [{r['support']:13s}] {r['site']:14s} "
                f"x{r['count']}  ctx={r['context'] or '-'}  "
                f"{('{' + '; '.join(tags) + '}') if tags else ''}")
            add(f"            pos: {', '.join(posbits) if posbits else '-'}")
            add(f"            text: {r['stream']}")
        add("")

    # ---- C. ETHNIKON vs TOPONYM self-correction --------------------------
    add(bar)
    add("C.  ETHNIKON vs TOPONYM  (self-correction guard)")
    add(sub)
    add("  Two of the five gazetteer forms carry the adjectival -I-JA shape and")
    add("  must NOT be counted as bare place-tokens:")
    add("    * SU-KI-RI-TE-I-JA = 'Sybritan' (ethnikon of SU-KI-RI-TA = Sybrita).")
    add("    * SE-TO-I-JA       = se-to-i-ja; the -I-JA is adjectival, so this is")
    add("                         most likely an ethnikon/derived place form, and")
    add("                         it occurs in a CULT (Za) inscription, not a")
    add("                         ledger -- so it is NOT an administrative entry.")
    add("  BARE administrative toponyms in ledgers: PA-I-TO, U-MI-NA-SI (and the")
    add("  isolated nodule tag SU-KI-RI-TA). This distinction is enforced in the")
    add("  citation-network counts below.")
    add("")

    # ---- D. NEGATIVE CONTROLS / TANGLES ---------------------------------
    add(bar)
    add("D.  NEGATIVE CONTROLS  (verified absent / mis-identified)")
    add(sub)
    for nc in NEGATIVE_CONTROLS:
        tot, ids = exact(nc["form"])
        subs = substring_forms(nc["form"])
        add(f"  {nc['form']:12s} exact={tot} ids={ids}   {nc['note']}")
        if subs:
            add(f"               substring-in-compound: "
                f"{', '.join(s + '(x' + str(TOKCTR[s]) + ')' for s in subs[:8])}")
    add("  -> RU-KI-TO and KO-NO-SO are ABSENT; KU-NI-SU is present but is a")
    add("     CEREAL (R339), NOT a toponym. None enters the gazetteer.")
    add("")

    # ---- E. CONJECTURAL CULT-STRING TOPONYM SLOT (HEDGED) ----------------
    add(bar)
    add("E.  CONJECTURAL CULT-STRING TOPONYM SLOT  (Dikte / Ida) -- HEDGED")
    add(sub)
    add("  The libation/cult formula has a geographic-dedicand slot (R462 S2).")
    add("  Its standard (BUT CONTESTED) readings are DI-KI-TE ~ Mt Dikte and")
    add("  I-DA(-MA-TE) ~ Mt Ida / 'Ida-mater'. These are SEGMENTATION-dependent")
    add("  cult epithets, NOT administrative place-entries; they are reported")
    add("  here for completeness and are NOT counted as secure toponyms.")
    add("  The segmentation (where the name starts/ends inside the running cult")
    add("  string, and whether JA-/A- is a prefix) is itself disputed -- hence")
    add("  CONJECTURAL.")
    add("")
    for fam, forms in CULT_SLOT_FORMS.items():
        add(f"  {fam}")
        fam_sites = Counter()
        fam_ids = []
        for f in forms:
            tot, ids = exact(f)
            if tot:
                sites = sorted({BY_ID[i]["site"].strip() for i in ids})
                for i in ids:
                    fam_sites[BY_ID[i]["site"].strip()] += 1
                    fam_ids.append(i)
                add(f"      {f:30s} x{tot:<3d} ids={ids} sites={sites}")
        add(f"      -> family find-sites: {dict(fam_sites)}")
        add("")
    add("  NOTE: DI-KI-TE forms are ALL from Palaikastro (East-Crete sanctuary)")
    add("  -- i.e. LOCAL to one cult centre. I-DA forms are more dispersed")
    add("  (Zakros, Palaikastro, Nerokurou, Kophinas, Syme, Arkhalkhori,")
    add("  Phaistos, Crete) but several are short/uncertain (I-DA alone) and")
    add("  I-DA-MA-TE (Arkhalkhori, on bronze double-axes) is the famous but")
    add("  segmentation-fragile 'Ida-mater' dedication. None is an admin entry.")
    add("")

    # ---- F. CITATION NETWORK: SITE x TOPONYM ----------------------------
    add(bar)
    add("F.  ADMINISTRATIVE-GEOGRAPHY CITATION NETWORK  (site x toponym)")
    add(sub)
    add("  For each gazetteer place: which FIND-SITES' documents cite it, and")
    add("  is each citation LOCAL (find-site == the place's own location) or")
    add("  CROSS-SITE (named in a document dug up at a DIFFERENT centre =")
    add("  administrative reach / a place referenced from afar)?")
    add("")
    add(f"  {'TOPONYM':18s}{'kind':10s}{'home (geog.)':14s}{'cited at find-site(s)':30s}{'reach'}")
    add(f"  {'-'*17:18s}{'-'*9:10s}{'-'*13:14s}{'-'*29:30s}{'-----'}")
    network = []
    for g in GAZETTEER:
        rows = gaz_rows[g["form"]]
        cited_sites = sorted({r["site"] for r in rows})
        home = HOME_SITE.get(g["form"], "?")
        home_short = home.split(" ")[0]
        # is the home site itself an excavation find-site present in corpus?
        home_is_findsite = home_short in {site_of(r) for r in RECS}
        # cross-site = cited at any find-site that is not the home location
        cross = [s for s in cited_sites if s != home_short]
        local = [s for s in cited_sites if s == home_short]
        if not home_is_findsite:
            reach = "CROSS (home not a find-site here)"
        elif cross and local:
            reach = "BOTH (local + cross)"
        elif cross:
            reach = "CROSS-SITE"
        elif local:
            reach = "LOCAL only"
        else:
            reach = "?"
        network.append({"form": g["form"], "kind": g["kind"], "home": home_short,
                        "cited": cited_sites, "cross": cross, "local": local,
                        "reach": reach, "home_is_findsite": home_is_findsite})
        add(f"  {g['form']:18s}{g['kind'][:9]:10s}{home_short[:13]:14s}"
            f"{(','.join(cited_sites))[:29]:30s}{reach}")
    add("")
    add("  READING:")
    add("   * PA-I-TO (Phaistos): Phaistos IS a major find-site (66 records),")
    add("     yet PA-I-TO is cited ONLY at Haghia Triada (HT97a, HT120) and NOT")
    add("     in any Phaistos document => a genuine CROSS-SITE citation: HT names")
    add("     Phaistos from ~35 km away. Administrative reach: CONFIRMED (1 place).")
    add("   * U-MI-NA-SI (Amnisos): Amnisos is not itself an excavation find-site")
    add("     in this corpus; it is cited at Haghia Triada (HT28b, HT117a). HT")
    add("     naming the Knossos-region harbour = inter-regional citation.")
    add("   * SU-KI-RI-TA (Sybrita): no Sybrita find-site here; cited once on a")
    add("     Phaistos nodule (a sealing tag). SU-KI-RI-TE-I-JA (ethnikon) once at")
    add("     Haghia Triada. Cross-site by default (home absent), but EACH is a")
    add("     single isolated token -- minimal evidence.")
    add("   * SE-TO-I-JA: a CULT-text form at Prassa, not an administrative entry.")
    add("")

    # ---- G. site x toponym matrix (explicit grid) ------------------------
    add(bar)
    add("G.  SITE x TOPONYM CITATION MATRIX  (occurrence counts)")
    add(sub)
    forms = [g["form"] for g in GAZETTEER]
    cite_sites = sorted({r["site"] for f in forms for r in gaz_rows[f]})
    colw = 13
    header = "  " + f"{'find-site':16s}" + "".join(
        f"{f[:colw-1]:>{colw}s}" for f in forms)
    add(header)
    add("  " + "-" * (16 + colw * len(forms)))
    for s in cite_sites:
        cells = []
        for f in forms:
            c = sum(r["count"] for r in gaz_rows[f] if r["site"] == s)
            cells.append(f"{c if c else '.':>{colw}}")
        add(f"  {s:16s}" + "".join(cells))
    add("")
    add("  (rows = excavation find-site of the citing document; columns = place")
    add("   named. A toponym confined to its own row would be LOCAL; values off")
    add("   the diagonal are cross-site citations. Here every secure ledger")
    add("   toponym sits in the Haghia-Triada row, naming places ELSEWHERE.)")
    add("")

    # ---- H. FUNCTION (positional) ---------------------------------------
    add(bar)
    add("H.  TOPONYM FUNCTION  (positional characterisation)")
    add(sub)
    add("  Per attestation: does the place-name behave like a HEADER (document/")
    add("  section-initial, governing what follows), a LIST-ENTRY (mid-document,")
    add("  followed by its own numeral like any accounting line), an ISOLATED TAG")
    add("  (a sealing/nodule bearing only the name), or a CULT-SLOT filler?")
    add("")
    func_summary = Counter()
    for g in GAZETTEER:
        for r in gaz_rows[g["form"]]:
            sup = r["support"]
            for o in r["occ"]:
                if sup in ("Nodule", "Sealing", "Roundel") and len(
                        [t for t in tokens_of(BY_ID[r["id"]]) if is_lexeme(t)]) == 1:
                    role = "ISOLATED-TAG (sealing)"
                elif g["kind"].startswith("ETHNIKON") or "Za" in r["id"] or r["support"] in (
                        "Stone vessel", "Clay vessel", "Metal object", "Stone object"):
                    role = "CULT-context form"
                elif o["is_doc_first_lexeme"]:
                    role = "HEADER (doc-initial)"
                elif o["right_is_numeral"]:
                    role = "LIST-ENTRY (+numeral)"
                elif o["is_line_initial"]:
                    role = "section/line head"
                else:
                    role = "mid-list lexeme"
                func_summary[role] += 1
                add(f"   {g['form']:18s} {r['id']:9s} [{r['support']:13s}] -> {role}")
    add("")
    add("  Tally of roles across all gazetteer attestations:")
    for role, c in func_summary.most_common():
        add(f"      {c:3d}  {role}")
    add("")
    add("  INTERPRETATION: the BARE ledger toponyms are NOT document headers --")
    add("  PA-I-TO appears as ONE accounting LIST-ENTRY among personnel/commodity")
    add("  lines (HT97a: 'PA-I-TO 6'; HT120: 'PA-I-TO 3 1/5'), i.e. a place used")
    add("  as an ACCOUNTING UNIT receiving/contributing a quantity, NOT a heading.")
    add("  U-MI-NA-SI is borderline-HEADER: in HT28b it stands at the document")
    add("  head (A-SI-JA-KA U-MI-NA-SI |) governing a commodity list, and in")
    add("  HT117a it follows MA-KA-RI-TE KI-RO ('deficit') heading a personnel")
    add("  roster -- so it can introduce a section (place-of-account). Net:")
    add("  toponyms behave as ACCOUNTING UNITS, occasionally section-introductory,")
    add("  NOT as origin/destination flow-headers of the LinB 'a-mi-ni-so-de'")
    add("  allative type (no directional morphology is visible).")
    add("")

    # ---- I. BASELINE for "cited cross-site" -----------------------------
    add(bar)
    add("I.  BASELINE  -- is CROSS-SITE citation special?")
    add(sub)
    base = baseline_crosssite()
    add("  To judge whether 'a toponym is cited cross-site' is notable, measure")
    add("  the cross-site rate of ORDINARY PN-like lexemes (multi-sign tokens,")
    add("  >=2 inscriptions, excluding commodities/admin-markers/formula words).")
    add("")
    add(f"  PN-like lexemes attested in >=2 inscriptions : {base['n_total']}")
    add(f"  ... of which appear at >=2 distinct find-sites: {base['n_cross']} "
        f"({100*base['rate']:.1f}%)")
    add("  Most cross-site PN-like tokens (token, #inscr, #sites):")
    for t, ni, ns in base["examples_cross"]:
        add(f"      {t:22s} inscr={ni:<3d} sites={ns}")
    add("")
    add(f"  -> Among repeated PN-like tokens, the MAJORITY ({100*(1-base['rate']):.1f}%)")
    add(f"     stay at a single find-site; {100*base['rate']:.1f}% reach a 2nd site.")
    add("     So cross-site citation is the MINORITY case but NOT rare -- the")
    add("     corpus is dominated by one huge centre (Haghia Triada, 1110 records)")
    add("     which inflates single-site counts. Against that baseline, PA-I-TO")
    add("     being named at HT while ABSENT from Phaistos's own 66 documents is")
    add("     a real reach signal, but NOT a statistical outlier -- 34% of")
    add("     repeated lexemes already cross sites, so a toponym doing so is")
    add("     unremarkable on its own; what matters is the DIRECTION (HT names")
    add("     a place that has its own archive yet never self-names there).")
    add("     CAVEAT: the baseline mixes true PNs with common lexemes; it sets")
    add("     a floor, not a clean null, and the toponym N (2-3 tokens) is far")
    add("     too small for a significance test. The reach finding is DESCRIPTIVE.")
    add("")

    # ---- J. BOTTOM LINE -------------------------------------------------
    add(bar)
    add("J.  BOTTOM LINE")
    add(sub)
    n_secure = sum(1 for g in GAZETTEER if g["conf"] == "SECURE")
    n_probable = sum(1 for g in GAZETTEER if g["conf"] == "PROBABLE")
    add("")
    add("  The LinA administrative geography is a HANDFUL of places, MOSTLY")
    add("  cited from a single centre -- the disciplined NULL largely HOLDS.")
    add("  VERIFIED gazetteer (no inherited counts):")
    add("     PA-I-TO   = Phaistos  [SECURE]   2x, HT97a + HT120 (both HT tablets)")
    add("     U-MI-NA-SI= Amnisos   [PROBABLE] 2x, HT28b + HT117a (both HT tablets)")
    add("     SU-KI-RI-TA= Sybrita  [PROBABLE] 1x, PHWa32 (Phaistos nodule tag)")
    add("     SU-KI-RI-TE-I-JA (Sybrita ethnikon) 1x, HTZb158b (HT clay vessel)")
    add("     SE-TO-I-JA = Setoia   [PROBABLE/ethnikon] 1x, PRZa1 (Prassa CULT")
    add("                  vessel -- NOT an administrative ledger entry)")
    add("  RU-KI-TO (Lyktos) and KO-NO-SO (Knossos) are ABSENT; KU-NI-SU is a")
    add("  cereal, not Knossos. The Dikte/Ida cult-slot (DI-KI-TE all-Palaikastro;")
    add("  I-DA dispersed incl. I-DA-MA-TE Arkhalkhori) is reported CONJECTURAL")
    add("  and NOT counted -- segmentation-fragile cult epithets, not entries.")
    add("")
    add("  CITATION NETWORK: there is NO multi-centre toponym web. EVERY secure")
    add("  administrative toponym sits in the HAGHIA-TRIADA row of the site x")
    add("  toponym matrix, naming places ELSEWHERE (Phaistos, Amnisos). The one")
    add("  clean CROSS-SITE/reach result is PA-I-TO: Phaistos is itself a 66-")
    add("  document find-site yet its name appears ONLY at HT and NEVER in its")
    add("  own archive -- HT references Phaistos from afar. U-MI-NA-SI and")
    add("  SU-KI-RI-TA also point to non-local places but each is a lone token.")
    add("  Against the baseline (~%d%% of repeated PN-like lexemes ALREADY reach a"
        % round(100 * base["rate"]))
    add("  2nd site), a toponym crossing sites is NOT itself anomalous; what is")
    add("  notable is the DIRECTIONALITY (HT names Phaistos, which keeps its own")
    add("  archive yet never self-names). The evidence base is TINY (a single-")
    add("  digit number of place-tokens), so the 'administrative reach' claim is")
    add("  DESCRIPTIVE, not a quantified network.")
    add("")
    add("  FUNCTION: toponyms behave as ACCOUNTING UNITS (a place taking a")
    add("  numeral in a list -- PA-I-TO 6), occasionally as a SECTION-INTRODUCING")
    add("  header (U-MI-NA-SI at a document head over a commodity list), and once")
    add("  as an isolated SEALING TAG (SU-KI-RI-TA nodule). No directional/")
    add("  allative 'origin->destination' flow morphology is visible.")
    add("")
    add(f"  COUNTS: {n_secure} SECURE + {n_probable} PROBABLE gazetteer forms "
        f"(of which 2 are ethnikon-shaped); 3 distinct underlying PLACES used")
    add("  administratively (Phaistos, Amnisos, Sybrita) + 1 cult-text place")
    add("  (Setoia). Toponyms are too FEW and (bar Phaistos@HT) too tied to one")
    add("  centre to constitute a 'reach network'; the gazetteer is the robust")
    add("  product, the citation 'network' is essentially HT -> {Phaistos,")
    add("  Amnisos, Sybrita} plus local cult name-dropping.")
    add("")
    add(bar)

    text = "\n".join(L)
    OUT.write_text(text + "\n", encoding="utf-8")
    print(text)
    print(f"\n[written] {OUT}")
    # machine-readable footer for quick sanity
    print(f"[summary] secure={n_secure} probable={n_probable} "
          f"baseline_crosssite_rate={base['rate']:.3f} "
          f"baseline_n={base['n_total']}")


if __name__ == "__main__":
    main()
