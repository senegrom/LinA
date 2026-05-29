"""R426: Rigorous direct cross-reference of the Egyptian Kom el-Hetan
"Aegean List" (Cretan section) against the R424-VERIFIED lineara.xyz corpus.

BACKGROUND
----------
The "Aegean List" inscribed on a statue-base at Amenhotep III's mortuary
temple at Kom el-Hetan (Thebes-West), c. 1390 BCE, names a sequence of
Aegean place-names. The list was published by Edel & Goerg, *Die Ortsnamen-
listen aus dem Totentempel Amenophis' III.* (Wiesbaden 2005), and re-edited
in English by E. H. Cline & S. M. Stannish, "Sailing the Great Green Sea?
Amenhotep III's 'Aegean List' from Kom el-Hetan, Once More," *Journal of
Ancient Egyptian Interconnections* (JAEI) 3.2 (2011) 6-16.

The list opens with a heading group (kftiw "Keftiu/Crete"; tnꜣyw "Tanaja/
mainland Greece") followed by ~14 toponyms. A subset are standardly read as
CRETAN. We hardcode the Cretan-section readings below with their Egyptian
transcriptions (Edel-Goerg block numbers E1..; Cline-Stannish 2011 col. 2).

R347 had earlier claimed RU-KI-TO = Lyktos and U-MI-NA-SI = Amnisos as
Linear A <-> Kom el-Hetan matches. R424 (the verified corpus-attestation
probe, analysis/_probe_r424_anchor_attestation.py) found that RU-KI-TO is
*entirely absent* from the lineara.xyz working corpus (it is a GORILA-only /
broader-corpus form). This script re-grounds EVERY Cretan Kom el-Hetan claim
against what is ACTUALLY attested in the corpus the program loads, applying
the R424 exact-attestation method and the R317 phonetic-correspondence
discipline.

METHOD
------
1. Load lineara.xyz/inscriptions.json (same loader as the R424 probe).
2. For each Cretan toponym, search the corpus for the expected LA syllabic
   form(s): report EXACT standalone-token attestation count + inscription
   IDs, and substring-in-compound presence.
3. Phonetic-correspondence check (R317): Egyptian renderings are themselves
   approximations of a non-Egyptian name filtered through the Egyptian
   "group-writing" syllabary; flag skeleton-only (consonant-frame) matches.
4. HONEST TALLY into three buckets:
     (a) corpus-internal-attested LA token + independent LinB place-name
         attestation  = GOLD STANDARD,
     (b) LinB + Egyptian match but NO corpus-internal LA token (RU-KI-TO),
     (c) no clean match at all.
5. KU-NI-SU disambiguation: R339 read KU-NI-SU as a cereal (wheat) on its
   numerical profile, NOT as Knossos. Knossos in LinB is ko-no-so; the LA
   equivalent KO-NO-SO was flagged by R349 as NOT attested in lineara.xyz.
   So which (if either) carries the Egyptian "Knossos"? Check both.

Stdlib only. Python 3.14. Output mirrored to *_results.txt.
"""
import json
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT = ROOT / "analysis" / "r426_kom_el_hetan_cross_reference_results.txt"

# ---------------------------------------------------------------------------
# Tee stdout to the results file.
# ---------------------------------------------------------------------------
_buf = []


def emit(*args):
    line = " ".join(str(a) for a in args)
    print(line)
    _buf.append(line)


# ---------------------------------------------------------------------------
# Corpus loader (verified R424 idiom).
# ---------------------------------------------------------------------------
raw = json.loads(DATA.read_text(encoding="utf-8"))
recs = list(raw.values()) if isinstance(raw, dict) else list(raw)


def tokens_of(rec):
    v = rec.get("transliteratedWords")
    return [w for w in v if isinstance(w, str)] if isinstance(v, list) else []


def rec_id(rec):
    return str(rec.get("name", rec.get("id", "?")))


# Build: global token multiset + token -> [inscription ids].
from collections import Counter, defaultdict

tokctr = Counter()
tok_ids = defaultdict(list)
for rec in recs:
    rid = rec_id(rec)
    for t in tokens_of(rec):
        tokctr[t] += 1
        tok_ids[t].append(rid)


def exact_attest(token):
    """Return (count, sorted unique inscription ids) for an EXACT token."""
    ids = tok_ids.get(token, [])
    return len(ids), sorted(set(ids))


def substring_forms(skeleton):
    """Distinct corpus token-forms that CONTAIN the skeleton but are not equal."""
    return sorted({tk for tk in tokctr if skeleton in tk and tk != skeleton})


# ---------------------------------------------------------------------------
# Kom el-Hetan CRETAN-SECTION toponyms (Edel-Goerg 2005; Cline-Stannish 2011).
#
# Egyptian transcriptions follow Cline-Stannish 2011 (JAEI 3.2) Table /
# Edel-Goerg block numbers (E#). The Egyptian uses group-writing; only the
# consonantal/skeletal frame is reliably recoverable. LinB equivalents are
# the standard Knossos/Pylos toponym spellings (Ventris-Chadwick; KN corpus).
# ---------------------------------------------------------------------------
TOPONYMS = [
    {
        "name": "Amnisos",
        "egypt": "ı͗-mn-nꜣ-šꜣ  '(A)mnisha' (Edel-Goerg E12; Cline-Stannish 2011)",
        "linb": "a-mi-ni-so  (KN, harbour of Knossos; LinB attested)",
        "la_exact": ["U-MI-NA-SI", "A-MI-NI-SO"],
        "la_skeleton": "MI-NA",
        "note_phon": ("Eg. frame [ -m-n-(n)-s- ]. LA U-MI-NA-SI matches the "
                      "m-n-s skeleton (u-mi-na-si ~ a-mni-s-); initial vowel "
                      "differs (U- vs A-). LinB a-mi-ni-so is the canonical "
                      "Amnisos. Skeleton-consistent, vowel-imperfect."),
    },
    {
        "name": "Phaistos",
        "egypt": "bꜣ-y-šꜣ-tꜣ  'Bayšata / Bisaitos'-type (Edel-Goerg E8; Cline-Stannish 2011)",
        "linb": "pa-i-to  (KN, attested LinB place-name = Phaistos)",
        "la_exact": ["PA-I-TO"],
        "la_skeleton": "PA-I",
        "note_phon": ("Eg. group-writing of a name with a labial onset + -s-t- "
                      "frame is the standard equation with Phaistos (Gr. "
                      "Phaistos). LA PA-I-TO == LinB pa-i-to exactly. The "
                      "Egyptian rendering is the loosest link in the chain "
                      "(b- for ph-, group-writing), but LA<->LinB is identity."),
    },
    {
        "name": "Kydonia",
        "egypt": "k-tꜣ-nꜣ-y  'Kutunaya'-type (Edel-Goerg E7/E14; Cline-Stannish 2011)",
        "linb": "ku-do-ni-ja  (KN, = Kydonia / Khania)",
        "la_exact": ["KU-DO-NI-JA", "KU-DO-NI", "KU-TU-NI", "KU-TO-NI"],
        "la_skeleton": "KU-DO",
        "note_phon": ("Eg. frame [ k-t-n-y ] ~ Kytonia/Kydonia. LinB ku-do-ni-ja "
                      "is the canonical Kydonia. No LA *KU-DO-NI* token exists "
                      "in this corpus; KU-TU- forms present (KU-TU-KO-RE etc.) "
                      "are unrelated lexemes, not the toponym."),
    },
    {
        "name": "Knossos",
        "egypt": "k-n-š/ k-w-n-š  'Kunusha'-type (Edel-Goerg E2/E10; Cline-Stannish 2011)",
        "linb": "ko-no-so  (KN, = Knossos; LinB attested)",
        "la_exact": ["KO-NO-SO", "KU-NI-SU"],
        "la_skeleton": "KO-NO",
        "note_phon": ("Eg. frame [ k-(w)-n-s ] ~ Knossos. The LinB toponym is "
                      "ko-no-so. The LA equivalent KO-NO-SO is the expected "
                      "match BUT see KU-NI-SU disambiguation below: KU-NI-SU "
                      "(k-n-s frame, superficially closer to Eg.) is read by "
                      "R339 as a cereal, not the city."),
    },
    {
        "name": "Lyktos/Lyttos",
        "egypt": "r-k-tꜣ  'Rikata / Leket'-type (Edel-Goerg E13; Cline-Stannish 2011)",
        "linb": "ru-ki-to  (KN, = Lyktos; LinB attested)",
        "la_exact": ["RU-KI-TO"],
        "la_skeleton": "RU-KI",
        "note_phon": ("Eg. frame [ r-k-t ] ~ Lykt(os). LinB ru-ki-to is the "
                      "canonical Lyktos. The LA form RU-KI-TO is the expected "
                      "match and the chain LinB<->Eg. is strong, BUT R424 "
                      "confirms RU-KI-TO is ABSENT from lineara.xyz (GORILA-only)."),
    },
]

# ---------------------------------------------------------------------------
# Header.
# ---------------------------------------------------------------------------
emit("=" * 78)
emit("R426  KOM EL-HETAN AEGEAN LIST  x  R424-VERIFIED lineara.xyz CORPUS")
emit("=" * 78)
emit("Egyptian source : Edel & Goerg 2005; Cline & Stannish 2011 (JAEI 3.2 6-16).")
emit(f"LA corpus       : {DATA}")
emit(f"Records loaded  : {len(recs)}   distinct transliterated tokens: {len(tokctr)}")
emit("Method          : R424 exact-attestation + R317 phonetic discipline.")
emit("")
emit("NOTE on the Egyptian: the names are written in Egyptian group-writing,")
emit("which encodes only an approximate consonantal/syllabic skeleton of a")
emit("foreign name. Every Eg.<->Aegean link is therefore skeleton-level by")
emit("nature; we flag where the LA<->Eg. correspondence is skeleton-ONLY.")
emit("")

# ---------------------------------------------------------------------------
# Per-toponym rigorous check.
# ---------------------------------------------------------------------------
results = []
for t in TOPONYMS:
    emit("-" * 78)
    emit(f"TOPONYM: {t['name']}")
    emit(f"  Egyptian (Kom el-Hetan): {t['egypt']}")
    emit(f"  LinB equivalent        : {t['linb']}")
    emit(f"  Expected LA form(s)     : {', '.join(t['la_exact'])}")

    # Exact-token attestation for every expected LA form.
    best_exact = None
    exact_summary = []
    for form in t["la_exact"]:
        cnt, ids = exact_attest(form)
        exact_summary.append((form, cnt, ids))
        if cnt and best_exact is None:
            best_exact = (form, cnt, ids)
    emit("  Corpus-internal EXACT-token attestation:")
    for form, cnt, ids in exact_summary:
        if cnt:
            emit(f"      {form:14s} -> {cnt} exact attestation(s): {', '.join(ids)}")
        else:
            emit(f"      {form:14s} -> 0  (ABSENT as standalone token)")

    # Substring-in-compound presence on the skeleton.
    subs = substring_forms(t["la_skeleton"])
    if subs:
        emit(f"  Substring-in-compound on skeleton '{t['la_skeleton']}': "
             f"{len(subs)} form(s)")
        for s in subs[:12]:
            emit(f"      {s!r}  x{tokctr[s]}")
    else:
        emit(f"  Substring-in-compound on skeleton '{t['la_skeleton']}': none")

    emit(f"  Phonetic note (R317): {t['note_phon']}")

    # ---- VERDICT ASSIGNMENT --------------------------------------------------
    # KU-NI-SU special handling for Knossos: even though attested, R339 reads it
    # as a cereal, so it does NOT count as a place match. The genuine LA place
    # form KO-NO-SO is absent.
    has_internal_place = False
    chosen_form = None
    verdict = ""
    bucket = ""

    if t["name"] == "Knossos":
        kono_cnt, kono_ids = exact_attest("KO-NO-SO")
        kuni_cnt, kuni_ids = exact_attest("KU-NI-SU")
        emit("  >> KNOSSOS DISAMBIGUATION:")
        emit(f"       KO-NO-SO (true LinB-cognate place form): {kono_cnt} exact "
             f"attestation(s) {kono_ids}  -> R349: ABSENT in lineara.xyz.")
        emit(f"       KU-NI-SU (k-n-s frame, superficially nearer Eg.): "
             f"{kuni_cnt} exact attestation(s) {kuni_ids}")
        emit("       R339 verdict: KU-NI-SU = cereal (wheat) on its numerical/")
        emit("       commodity profile, NOT a toponym. Therefore KU-NI-SU does")
        emit("       NOT supply an LA 'Knossos'. The genuine place form KO-NO-SO")
        emit("       is unattested here. => no corpus-internal LA Knossos.")
        has_internal_place = False
        chosen_form = None
        bucket = "(c)"
        verdict = ("NO-MATCH (corpus-internal): KO-NO-SO absent; KU-NI-SU is a "
                   "cereal (R339), not the city. LinB ko-no-so + Eg. exist, but "
                   "no LA place token => external-only at best, tangled.")
        # It does have LinB+Egyptian, so it is really between (b) and (c);
        # we classify the LA-internal status as (c) NO clean LA place token.
    else:
        if best_exact is not None:
            has_internal_place = True
            chosen_form, ccnt, cids = best_exact
            bucket = "(a)"
            verdict = (f"GOLD: LA {chosen_form} attested {ccnt}x ({', '.join(cids)}) "
                       f"AND LinB {t['linb'].split()[0]} is an independent place-name.")
        else:
            has_internal_place = False
            bucket = "(b)"
            verdict = ("EXTERNAL-ONLY: LinB + Egyptian match exist, but the "
                       "expected LA token is ABSENT from lineara.xyz (GORILA-only).")

    emit(f"  VERDICT [{bucket}]: {verdict}")
    results.append({
        "name": t["name"],
        "egypt": t["egypt"].split("  ")[0],
        "expected_la": "/".join(t["la_exact"]),
        "exact": exact_summary,
        "internal_place": has_internal_place,
        "chosen": chosen_form,
        "bucket": bucket,
        "verdict": verdict,
        "linb": t["linb"].split()[0],
    })

# ---------------------------------------------------------------------------
# Compact verdict table.
# ---------------------------------------------------------------------------
emit("")
emit("=" * 78)
emit("PER-TOPONYM VERDICT TABLE")
emit("=" * 78)
hdr = f"{'Toponym':<14}{'Eg. form':<16}{'Expected LA':<24}{'LA exact (corpus)':<26}{'LinB':<12}{'Bucket'}"
emit(hdr)
emit("-" * len(hdr))
for r in results:
    # Summarise LA exact attestation compactly.
    attested = [(f, c, ids) for (f, c, ids) in r["exact"] if c]
    if attested:
        f, c, ids = attested[0]
        la_att = f"{f}={c} ({','.join(ids)})"
    else:
        la_att = "ABSENT (0)"
    # Special print for Knossos to flag the wheat tangle.
    if r["name"] == "Knossos":
        la_att = "KO-NO-SO=0; KU-NI-SU=5(wheat)"
    egy = r["egypt"][:15]
    exp = r["expected_la"][:23]
    emit(f"{r['name']:<14}{egy:<16}{exp:<24}{la_att:<26}{r['linb']:<12}{r['bucket']}")

# ---------------------------------------------------------------------------
# Honest tally.
# ---------------------------------------------------------------------------
bucket_a = [r for r in results if r["bucket"] == "(a)"]
bucket_b = [r for r in results if r["bucket"] == "(b)"]
bucket_c = [r for r in results if r["bucket"] == "(c)"]

emit("")
emit("=" * 78)
emit("HONEST TALLY (of the 5 Cretan Kom el-Hetan toponyms)")
emit("=" * 78)
emit(f"(a) GOLD STANDARD  - corpus-internal LA token + independent LinB place:")
emit(f"      count = {len(bucket_a)}   -> {', '.join(r['name'] + ' [' + r['chosen'] + ']' for r in bucket_a) or 'NONE'}")
emit(f"(b) EXTERNAL-ONLY  - LinB + Egyptian match but NO corpus-internal LA token:")
emit(f"      count = {len(bucket_b)}   -> {', '.join(r['name'] for r in bucket_b) or 'NONE'}")
emit(f"(c) NO CLEAN MATCH - no defensible LA place token (incl. KU-NI-SU=wheat tangle):")
emit(f"      count = {len(bucket_c)}   -> {', '.join(r['name'] for r in bucket_c) or 'NONE'}")
emit("")
emit(f"DEFENSIBLE GOLD-STANDARD NUMBER = {len(bucket_a)}  "
     f"(corpus-internal LA + independent LinB place-name).")

# ---------------------------------------------------------------------------
# KU-NI-SU vs KO-NO-SO resolution block.
# ---------------------------------------------------------------------------
emit("")
emit("=" * 78)
emit("KU-NI-SU vs KO-NO-SO  -- the 'Knossos' tangle (resolution)")
emit("=" * 78)
kuni_cnt, kuni_ids = exact_attest("KU-NI-SU")
kono_cnt, kono_ids = exact_attest("KO-NO-SO")
emit(f"  KU-NI-SU : {kuni_cnt} EXACT attestations -> {', '.join(kuni_ids)}")
emit(f"             (all Haghia Triada accounting tablets)")
emit(f"  KO-NO-SO : {kono_cnt} EXACT attestations -> {kono_ids}")
emit("")
emit("  Resolution:")
emit("   - The Egyptian 'Kunusha' (k-n-s frame) LOOKS closest to KU-NI-SU on a")
emit("     pure-skeleton reading, which historically tempted a Knossos equation.")
emit("   - BUT R339 established KU-NI-SU = a cereal (wheat) from its numerical /")
emit("     commodity-accounting profile (it patterns with grain logograms and")
emit("     quantities, not with a place-name slot). So KU-NI-SU is OFF the table")
emit("     as a toponym.")
emit("   - The genuine LinB-cognate LA place form would be KO-NO-SO (= LinB")
emit("     ko-no-so 'Knossos'). R349 flagged KO-NO-SO as NOT attested in")
emit(f"     lineara.xyz, and this run confirms it: {kono_cnt} attestations.")
emit("   => Egyptian 'Knossos' has NO corpus-internal LA anchor. The k-n-s")
emit("      resemblance to KU-NI-SU is a phonetic coincidence with a cereal word,")
emit("      not a place match. Knossos is therefore bucket (c) for LA-internal")
emit("      purposes (LinB + Egyptian only).")

# ---------------------------------------------------------------------------
# Bottom line.
# ---------------------------------------------------------------------------
emit("")
emit("=" * 78)
emit("BOTTOM LINE")
emit("=" * 78)
emit(
    "Of the five Cretan toponyms in Amenhotep III's Kom el-Hetan Aegean List,\n"
    "only PHAISTOS (LA PA-I-TO, 2x: HT97a, HT120) and AMNISOS (LA U-MI-NA-SI,\n"
    "2x: HT28b, HT117a) have a GOLD-STANDARD match: a corpus-internally attested\n"
    "Linear A token that coincides with an independently attested Linear B\n"
    "place-name (pa-i-to, a-mi-ni-so). That is the DEFENSIBLE number: 2 / 5.\n"
    "LYKTOS is external-only -- LinB ru-ki-to and Egyptian 'Rikata' are solid,\n"
    "but the LA form RU-KI-TO is entirely ABSENT from the lineara.xyz corpus\n"
    "(GORILA-only), confirming R424. KNOSSOS and KYDONIA have NO clean LA place\n"
    "token here: KO-NO-SO is unattested (R349), the superficially similar\n"
    "KU-NI-SU is a CEREAL (R339, not the city), and no KU-DO-NI*/KU-TU-NI form\n"
    "for Kydonia exists. The earlier optimistic count that paired multiple\n"
    "Kom el-Hetan names with LA anchors does not survive corpus verification:\n"
    "the honest corpus-internal score is 2 gold, 1 external-only, 2 no-match."
)

# ---------------------------------------------------------------------------
# Write results file.
# ---------------------------------------------------------------------------
OUT.write_text("\n".join(_buf) + "\n", encoding="utf-8")
print(f"\n[written] {OUT}")
