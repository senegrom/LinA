"""R546 -- LIGATURE PRODUCTIVITY BY SITE: is ligature formation the site-local
layer of a shared logographic system?

BACKGROUND.  R534 noticed that Zakros's VIN ligature family (VIN+RA, VIN+KA) is
DISJOINT from Haghia Triada's (VIN+WA, VIN+SA).  If that generalises across
bases, ligature formation would be a SITE-LOCAL productive practice sitting on
top of the pan-Cretan base-logogram layer.  R465 built the corpus-GLOBAL
ligature grammar (no site dimension); R511/R514 tested adjunct denotations;
R530 classified ligatures inside the logography index.  R546 is the FIRST
site-conditioned pass over the ligature system:

  (a) full BASE x ADJUNCT-FORM x SITE inventory (reference table);
  (b) per-base sharedness: multi-site vs site-exclusive adjunct types against
      a site-label permutation null preserving site token counts;
  (c) the ZA-vs-HT VIN disjointness formalised (hypergeometric + permutation),
      extended to every base x site-pair with >=2 types on both sides;
  (d) per-site productivity: type-token ratio + corpus-hapax share,
      size-matched across sites;
  (e) adjunct-sign PALETTE: reuse of the same adjunct signs across bases
      within and across sites (shared palette vs local combination);
  (f) verdict: SHARED-INVENTORY / LOCAL-PRODUCTIVE / TWO-LAYER / UNDERPOWERED.

PARSING = R465 conventions verbatim: '+' is the ligature marker; '-' is
syllabic concatenation (never a ligature); a token is split on '-' first and
only LOGOGRAM-headed '+' chunks are read (syllabogram-headed '+' tokens are
word ligatures, excluded); '[?]'/'[ ]' adjuncts become the single label '?'
(unknown, never invented).  R464 numeral guard irrelevant here except that
*NNN ids and subscript digits are sign names, never numerals.  Zakros gate =
R529 ID-series rule (ZA<number>[ab] = ledger tablet regardless of the
mistagged 'Stone vessel' support).

FIREWALL: script-practice claims only.  No adjunct is read phonetically; no
denotations beyond the established R511/R513 classes are proposed; nothing
here bears on the language behind the script.

Stdlib only.  Python 3.12+.  Writes its own results file.
"""
from __future__ import annotations

import collections
import io
import json
import math
import random
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r546_ligature_productivity_results.txt"

SEED = 546
B_TOK = 4000      # token-level site-label permutations (>=2000 required)
B_DOC = 4000      # document-level (cluster-safe) permutations
B_SUB = 2000      # size-matched subsampling draws

data = json.loads(DATA.read_text(encoding="utf-8"))

# =====================================================================
# R465 TOKEN HELPERS (verbatim conventions)
# =====================================================================
SUB_TO_PLAIN = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
DAMAGE = "\U0001076b"
WORD_DIV = {"\U00010101", "\U00010100", "\U00010102"}
SEP = {"", "\n", "—", "–", "𐄁", "·", "・", "[", "]", "?", " ", "≈"} | WORD_DIV
STAR_RE = re.compile(r"^\*\d+[A-Za-z]?$")

AB_SYLLABARY = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU", "JA", "JE", "JU", "JO", "JI",
    "KA", "KE", "KI", "KO", "KU", "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU", "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI", "QO", "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU", "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO", "ZA", "ZE", "ZO", "ZU",
    "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "NWA", "TWE", "TWO",
    "DWE", "DWO", "RAI", "SU2", "TE2", "AU", "A2", "AI",
}
COMMODITY_LOGOS = {
    "GRA", "VIN", "VINb", "OLE", "CYP", "OLIV", "OLIVb", "VIR", "MUL", "FIC",
    "FIG", "VAS", "TEL", "TELA", "LANA", "AROM", "CROC", "HIDE",
    "BOS", "BOSm", "BOSf", "OVIS", "OVISm", "OVISf", "SUS", "SUSm", "SUSf",
    "CAP", "CAPm", "CAPf", "EQU", "FAR", "HORD", "OLEA", "AES", "AUR", "ARG",
    "NI",
}
BASE_CLASS = {
    "GRA": "grain", "FAR": "grain", "HORD": "grain",
    "OLE": "oil", "OLEA": "oil",
    "OLIV": "olive", "OLIVb": "olive",
    "VIN": "wine", "VINb": "wine",
    "NI": "fig", "FIC": "fig", "FIG": "fig",
    "CYP": "aromatic", "AROM": "aromatic", "CROC": "aromatic",
    "VIR": "personnel", "MUL": "personnel",
    "HIDE": "hide",
    "TELA": "textile", "TEL": "textile", "LANA": "textile",
    "BOS": "livestock", "BOSm": "livestock", "BOSf": "livestock",
    "OVIS": "livestock", "OVISm": "livestock", "OVISf": "livestock",
    "SUS": "livestock", "SUSm": "livestock", "SUSf": "livestock",
    "CAP": "livestock", "CAPm": "livestock", "CAPf": "livestock",
    "EQU": "livestock",
    "AES": "metal", "AUR": "metal", "ARG": "metal",
    "VAS": "vessel",
}
BRACKET_RE = re.compile(r"[\[\]\(\)'\"]")


def norm_sub(t: str) -> str:
    return "".join(SUB_TO_PLAIN.get(c, c) for c in t)


def is_syllabogram(s: str) -> bool:
    return norm_sub(s) in AB_SYLLABARY


def is_star(s: str) -> bool:
    return bool(STAR_RE.match(norm_sub(s)))


def is_commodity_logo(s: str) -> bool:
    n = norm_sub(s)
    if n in AB_SYLLABARY:
        return False
    if n in COMMODITY_LOGOS:
        return True
    if re.fullmatch(r"[A-Z][A-Za-z0-9]*", n) and len(re.sub(r"[a-z0-9]", "", n)) >= 3:
        return True
    return False


def is_logogram_base(s: str) -> bool:
    return is_commodity_logo(s) or is_star(s)


def clean_part(p: str) -> str:
    return BRACKET_RE.sub("", p).strip()


def ligature_segments(token: str):
    """Yield (base, adjuncts_list, raw_chunk) for each LOGOGRAM-headed '+'
    segment (R465 parser verbatim)."""
    norm = norm_sub(token)
    for chunk in norm.split("-"):
        if "+" not in chunk:
            continue
        raw_parts = [clean_part(p) for p in chunk.split("+")]
        base = None
        bi = 0
        for i, p in enumerate(raw_parts):
            if p != "":
                base = p
                bi = i
                break
        if base is None or not is_logogram_base(base):
            continue
        adjs = [(a if a not in ("", "?") else "?") for a in raw_parts[bi + 1:]]
        yield base, adjs, chunk


def adjunct_type(adj: str) -> str:
    a = norm_sub(adj)
    if a in ("?", ""):
        return "unknown"
    if is_star(a):
        return "star-sign"
    if is_syllabogram(a):
        return "syllabogram"
    if is_commodity_logo(a):
        return "fused-logogram"
    if re.fullmatch(r"[A-Z][0-9]?", a):
        return "sub-type-letter"
    if re.fullmatch(r"L\d+", a):
        return "sub-type-letter"
    if a == "Ω":
        return "sub-type-letter"
    return "other"


# =====================================================================
# SITE SHORT CODES + ZAKROS ID-SERIES GATE (R529)
# =====================================================================
SITE_SHORT_MAP = {
    "Haghia Triada": "HT", "Khania": "KH", "Zakros": "ZA", "Phaistos": "PH",
    "Malia": "MA", "Mallia": "MA", "Knossos": "KN", "Petras": "PE",
    "Palaikastro": "PK", "Tylissos": "TY", "Arkhanes": "AR", "Archanes": "AR",
    "Kea": "KEA", "Kythera": "KY", "Thera": "TH", "Mochlos": "MO",
    "Gournia": "GO", "Pyrgos": "PY", "Apodoulou": "AP", "Iouktas": "IO",
    "Syme": "SY", "Troullos": "TR", "Vrysinas": "VR", "Mycenae": "MY",
    "Miletos": "MIL", "Samothrace": "SAM", "Tiryns": "TIR", "Larani": "LAR",
    "Psykhro": "PS", "Prassa": "PR", "Sitia": "SIT", "Skhoinias": "SKH",
}


def site_short(name) -> str:
    s = str(name or "?").strip()
    if s in SITE_SHORT_MAP:
        return SITE_SHORT_MAP[s]
    if s.lower().startswith("crete") or s in ("?", "", "None", "unknown"):
        return "CR?"
    return "".join(c for c in s.upper() if c.isalpha())[:3] or "CR?"


def za_series(tid: str) -> str:
    if re.match(r"^ZA\d+[ab]?$", tid):
        return "LEDGER tablet (corrected gate r529)"
    if re.match(r"^ZAW", tid):
        return "sealing-series (Wa/Wb/Wc)"
    if re.match(r"^ZAZ", tid):
        return "vessel/other (Zb/Zg)"
    return "other"


# =====================================================================
# SCAN 1 -- LIGATURE CENSUS (the BASE x FORM x SITE tensor) + words-stream
#           reconciliation
# =====================================================================
# inv[(base, form)] -> {site_short: [tok_count, set(docs)]}
inv = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, set()]))
tokens_by_base = collections.defaultdict(list)   # base -> [(site, form, tid)]
form_total = collections.Counter()               # (base, form) -> corpus tokens
base_module = {}                                 # base -> 'COM'/'STAR'
raw_site_names = collections.Counter()           # raw site values of lig docs
za_lig_rows = []                                 # (tid, series, token-form)
gra_pa_rows = []                                 # (site, tid, series-or-support)

# words-stream reconciliation
recon = collections.Counter()                    # 'single-cp'/'multi-cp'/'no-cp'
recon_examples = collections.defaultdict(list)
cp_translit = collections.defaultdict(collections.Counter)  # 1-cp words tok -> translits
len_mismatch_with_plus = 0
len_mismatch = 0

# fused-sign census: GORILA composite signs are numbered *5xx/*6xx -- a
# ligature can hide there as a single star-id WITHOUT '+'.  Scan them.
FUSED_STAR_RE = re.compile(r"^\*[5-9]\d\d[a-z]?$")
fused_star_occ = collections.defaultdict(list)   # star-id -> [(site, tid)]

for tid, rec in data.items():
    if not isinstance(rec, dict):
        continue
    tw = [str(t) for t in (rec.get("transliteratedWords") or [])]
    ww = [str(t) for t in (rec.get("words") or [])]
    site_raw = rec.get("site")
    s_site = site_short(site_raw)
    aligned = len(tw) == len(ww)
    if not aligned:
        len_mismatch += 1
        if any("+" in t for t in tw):
            len_mismatch_with_plus += 1
    for i, tok in enumerate(tw):
        s = tok.strip()
        if not s or s in SEP:
            continue
        segs = list(ligature_segments(s))
        # --- words-stream reconciliation (every '+'-bearing token; damage
        #     marker U+1076B is NOT a sign codepoint) ---
        if aligned and "+" in s:
            wt = ww[i]
            sign_cps = [c for c in wt
                        if 0x10600 <= ord(c) <= 0x1077F and c != DAMAGE]
            key = ("single-cp" if len(sign_cps) == 1 else
                   ("multi-cp" if len(sign_cps) > 1 else "no-cp"))
            recon[key] += 1
            if len(recon_examples[key]) < 12 and \
                    s not in {e[0] for e in recon_examples[key]}:
                recon_examples[key].append((s, wt, len(sign_cps), tid))
        if aligned:
            wt = "".join(c for c in ww[i].strip() if c != DAMAGE)
            if len(wt) == 1 and 0x10600 <= ord(wt) <= 0x1077F:
                cp_translit[wt][s] += 1
        # --- fused-sign census: whole-token composite star-ids (*5xx/*6xx) ---
        cand = clean_part(norm_sub(s))
        if FUSED_STAR_RE.match(cand):
            fused_star_occ[cand].append((s_site, tid))
        if not segs:
            continue
        # --- the census ---
        raw_site_names[str(site_raw)] += 1
        for base, adjs, chunk in segs:
            form = "+".join(adjs) if adjs else "?"
            base_module[base] = "STAR" if is_star(base) else "COM"
            cell = inv[(base, form)][s_site]
            cell[0] += 1
            cell[1].add(tid)
            form_total[(base, form)] += 1
            tokens_by_base[base].append((s_site, form, tid))
            if s_site == "ZA":
                za_lig_rows.append((tid, za_series(tid), base + "+" + form))
            if base == "GRA" and form == "PA":
                tag = za_series(tid) if s_site == "ZA" else str(rec.get("support"))
                gra_pa_rows.append((s_site, tid, tag))

# single-codepoint words tokens whose transliterations disagree on '+'
# (the same composed glyph written either as BASE+ADJ or as a composite
# star-id) -> ALIAS decompositions for the fused-sign census
cp_inconsistent = []
star_alias = collections.defaultdict(list)   # star-id -> [(base, form), ...]
for cp, ctr in cp_translit.items():
    plus = [t for t in ctr if "+" in t]
    plain = [t for t in ctr if "+" not in t]
    if plus and plain:
        cp_inconsistent.append((cp, dict(ctr)))
        idents = []
        for bp in sorted(plus, key=lambda t: -ctr[t]):
            segs = list(ligature_segments(bp))
            if segs:
                b0, adjs0, _ = segs[0]
                ident = (b0, "+".join(adjs0) if adjs0 else "?")
                if ident not in idents:
                    idents.append(ident)
        for t in plain:
            tt = clean_part(norm_sub(t))
            if FUSED_STAR_RE.match(tt):
                for ident in idents:
                    if ident not in star_alias[tt]:
                        star_alias[tt].append(ident)

# impact analysis: would folding the alias star-id tokens into the census
# change any site x type SET (the objects every test runs on)?  An alias cp
# can be AMBIGUOUS between several '+' identities -- every reading is listed.
alias_impact = []
for sid, idents in sorted(star_alias.items()):
    for s, tid in fused_star_occ.get(sid, []):
        for (b0, f0) in idents:
            already = s in inv.get((b0, f0), {})
            alias_impact.append((sid, s, tid, b0, f0, already, len(idents) > 1))

# sanity vs R465 published counts
R465_EXPECT = {"OLE": 107, "GRA": 51, "CYP": 38, "VIN": 10, "VIR": 58,
               "HIDE": 17, "TELA": 2, "CAPm": 2, "VINb": 1}
base_lig_n = collections.Counter()
for b, toks in tokens_by_base.items():
    base_lig_n[b] = len(toks)

# =====================================================================
# TEST STRUCTURES  ('?'-forms EXCLUDED from all statistics: an unread
# adjunct at two sites is neither the same nor a different type)
# =====================================================================
def eligible(form: str) -> bool:
    return "?" not in form.split("+")

test_tokens = {}      # base -> [(site, form, tid)] eligible only
for b, toks in tokens_by_base.items():
    el = [t for t in toks if eligible(t[1])]
    if el:
        test_tokens[b] = el

base_types = {b: sorted({f for _, f, _ in toks}) for b, toks in test_tokens.items()}
base_sites = {b: sorted({s for s, _, _ in toks}) for b, toks in test_tokens.items()}
type_tok_n = {b: collections.Counter(f for _, f, _ in toks)
              for b, toks in test_tokens.items()}

MULTI_SITE_BASES = sorted(b for b in test_tokens if len(base_sites[b]) >= 2)
EXCL_BASES = [b for b in MULTI_SITE_BASES if len(base_types[b]) >= 2]

def site_type_sets(toks):
    d = collections.defaultdict(set)
    for s, f, _ in toks:
        d[s].add(f)
    return d

obs_sets = {b: site_type_sets(test_tokens[b]) for b in test_tokens}

# qualifying pair cells: both sites >=2 OBSERVED types of the base
PAIR_CELLS = []
ALLPAIR_CELLS = []
for b in MULTI_SITE_BASES:
    ss = base_sites[b]
    for i in range(len(ss)):
        for j in range(i + 1, len(ss)):
            A, Bs = ss[i], ss[j]
            ALLPAIR_CELLS.append((b, A, Bs))
            if len(obs_sets[b][A]) >= 2 and len(obs_sets[b][Bs]) >= 2:
                PAIR_CELLS.append((b, A, Bs))

# per-base exclusivity among types with >=2 tokens (singleton types are
# site-exclusive by construction -- zero information; stated in the report)
def excl_stats(toks, types2):
    sets = collections.defaultdict(set)
    for s, f, _ in toks:
        if f in types2:
            sets[f].add(s)
    excl = sum(1 for f in types2 if len(sets[f]) == 1)
    multi = sum(1 for f in types2 if len(sets[f]) >= 2)
    return excl, multi

types2_of = {b: {f for f, n in type_tok_n[b].items() if n >= 2} for b in test_tokens}
obs_excl = {}
obs_multi = {}
for b in EXCL_BASES:
    obs_excl[b], obs_multi[b] = excl_stats(test_tokens[b], types2_of[b])
G_excl_obs = sum(obs_excl[b] for b in EXCL_BASES)
G_excl_max = sum(len(types2_of[b]) for b in EXCL_BASES)

obs_ov = {}
for (b, A, Bs) in ALLPAIR_CELLS:
    obs_ov[(b, A, Bs)] = len(obs_sets[b][A] & obs_sets[b][Bs])
G_ov_obs = sum(obs_ov[c] for c in PAIR_CELLS)
G_ov_all_obs = sum(obs_ov[c] for c in ALLPAIR_CELLS)

# palette structures (adjunct SIGNS = individual '+' parts of eligible forms)
def form_signs(form):
    return [p for p in form.split("+") if p and p != "?"]

PAL_SITES = sorted({s for b in test_tokens for s in base_sites[b]
                    if sum(1 for t in test_tokens[b] if t[0] == s) > 0})
def palette_maps(assign):  # assign: base -> list of sites aligned to test_tokens[base]
    site_signs = collections.defaultdict(set)
    site_combos = collections.defaultdict(set)
    site_base_sign = collections.defaultdict(set)   # (site) -> {(base, sign)}
    for b, toks in test_tokens.items():
        sites = assign.get(b) or [t[0] for t in toks]
        for (s0, f, _), s in zip(toks, sites):
            site_combos[s].add((b, f))
            for g in form_signs(f):
                site_signs[s].add(g)
                site_base_sign[s].add((b, g))
    return site_signs, site_combos, site_base_sign

obs_site_signs, obs_site_combos, obs_site_base_sign = palette_maps({})

# sites with >=2 eligible types overall -> palette pair tests
site_test_types = collections.defaultdict(set)
site_test_tokens = collections.Counter()
for b, toks in test_tokens.items():
    for s, f, _ in toks:
        site_test_types[s].add((b, f))
        site_test_tokens[s] += 1
PALPAIR_SITES = sorted([s for s in site_test_types if len(site_test_types[s]) >= 2],
                       key=lambda s: -site_test_tokens[s])
PAL_PAIRS = [(PALPAIR_SITES[i], PALPAIR_SITES[j])
             for i in range(len(PALPAIR_SITES))
             for j in range(i + 1, len(PALPAIR_SITES))]
obs_pal_sign = {(a, c): len(obs_site_signs[a] & obs_site_signs[c]) for a, c in PAL_PAIRS}
obs_pal_combo = {(a, c): len(obs_site_combos[a] & obs_site_combos[c]) for a, c in PAL_PAIRS}
G_pal_sign_obs = sum(obs_pal_sign.values())
G_pal_combo_obs = sum(obs_pal_combo.values())

# =====================================================================
# PERMUTATION ENGINE
# =====================================================================
rng = random.Random(SEED)

def run_token_perms(B):
    null = {
        "excl": {b: [] for b in EXCL_BASES},
        "ov": {c: [] for c in PAIR_CELLS},
        "G_excl": [], "G_ov": [], "G_ov_all": [],
        "pal_sign": {p: [] for p in PAL_PAIRS},
        "pal_combo": {p: [] for p in PAL_PAIRS},
        "G_pal_sign": [], "G_pal_combo": [],
    }
    base_site_labels = {b: [t[0] for t in test_tokens[b]] for b in test_tokens}
    for _ in range(B):
        assign = {}
        for b in MULTI_SITE_BASES:
            lab = base_site_labels[b][:]
            rng.shuffle(lab)
            assign[b] = lab
        # per-base stats
        g_excl = 0
        g_ov = 0
        g_ov_all = 0
        perm_sets = {}
        for b in MULTI_SITE_BASES:
            sets = collections.defaultdict(set)
            sets2 = collections.defaultdict(set)
            for (s0, f, _), s in zip(test_tokens[b], assign[b]):
                sets[s].add(f)
                if f in types2_of[b]:
                    sets2[f].add(s)
            perm_sets[b] = sets
            if b in EXCL_BASES:
                e = sum(1 for f in types2_of[b] if len(sets2[f]) == 1)
                null["excl"][b].append(e)
                g_excl += e
        for c in ALLPAIR_CELLS:
            b, A, Bs = c
            ov = len(perm_sets[b][A] & perm_sets[b][Bs])
            g_ov_all += ov
            if c in null["ov"]:
                null["ov"][c].append(ov)
                g_ov += ov
        null["G_excl"].append(g_excl)
        null["G_ov"].append(g_ov)
        null["G_ov_all"].append(g_ov_all)
        # palette
        ss, sc, _ = palette_maps(assign)
        gs = 0
        gc = 0
        for p in PAL_PAIRS:
            a, ccc = p
            vs = len(ss[a] & ss[ccc])
            vc = len(sc[a] & sc[ccc])
            null["pal_sign"][p].append(vs)
            null["pal_combo"][p].append(vc)
            gs += vs
            gc += vc
        null["G_pal_sign"].append(gs)
        null["G_pal_combo"].append(gc)
    return null


def run_doc_perms(B):
    """Cluster-safe: permute DOC site labels within base (preserving site doc
    counts); a doc carries its observed bundle of eligible forms."""
    base_docs = {}
    for b in test_tokens:
        dd = collections.defaultdict(lambda: [None, set()])
        for s, f, tid in test_tokens[b]:
            dd[tid][0] = s
            dd[tid][1].add(f)
        base_docs[b] = [(v[0], frozenset(v[1])) for v in dd.values()]
    null = {
        "excl": {b: [] for b in EXCL_BASES},
        "ov": {c: [] for c in PAIR_CELLS},
        "G_excl": [], "G_ov": [],
    }
    for _ in range(B):
        g_excl = 0
        g_ov = 0
        perm_sets = {}
        for b in MULTI_SITE_BASES:
            docs = base_docs[b]
            lab = [d[0] for d in docs]
            rng.shuffle(lab)
            sets = collections.defaultdict(set)
            sets2 = collections.defaultdict(set)
            for (s0, fs), s in zip(docs, lab):
                for f in fs:
                    sets[s].add(f)
                    if f in types2_of[b]:
                        sets2[f].add(s)
            perm_sets[b] = sets
            if b in EXCL_BASES:
                e = sum(1 for f in types2_of[b] if len(sets2[f]) == 1)
                null["excl"][b].append(e)
                g_excl += e
        for c in PAIR_CELLS:
            b, A, Bs = c
            ov = len(perm_sets[b][A] & perm_sets[b][Bs])
            null["ov"][c].append(ov)
            g_ov += ov
        null["G_excl"].append(g_excl)
        null["G_ov"].append(g_ov)
    return null


def p_le(nulls, obs):
    return (1 + sum(1 for x in nulls if x <= obs)) / (len(nulls) + 1)


def p_ge(nulls, obs):
    return (1 + sum(1 for x in nulls if x >= obs)) / (len(nulls) + 1)


def mean(xs):
    return sum(xs) / len(xs) if xs else float("nan")

null_tok = run_token_perms(B_TOK)
null_doc = run_doc_perms(B_DOC)

# hypergeometric closed forms for pair cells
def hyper_p_le(K, a, b, obs):
    """P(|A^B| <= obs) for independent uniform a-/b-subsets of K types."""
    tot = math.comb(K, b)
    acc = 0
    for j in range(0, min(obs, a, b) + 1):
        if b - j <= K - a:
            acc += math.comb(a, j) * math.comb(K - a, b - j)
    return acc / tot


# =====================================================================
# (d) PER-SITE PRODUCTIVITY -- TTR + corpus-hapax share, size-matched
# =====================================================================
site_tok_forms = collections.defaultdict(list)   # site -> [(base, form)]
for b, toks in test_tokens.items():
    for s, f, _ in toks:
        site_tok_forms[s].append((b, f))
hapax_types = {bf for bf, n in form_total.items() if n == 1 and eligible(bf[1])}

site_rows = []
for s, lst in sorted(site_tok_forms.items(), key=lambda kv: -len(kv[1])):
    types = set(lst)
    n = len(lst)
    hap = sum(1 for t in types if t in hapax_types)
    excl_site = sum(1 for t in types
                    if all(ss == s for b2, f2 in [t]
                           for ss, f3, _ in test_tokens[t[0]] if f3 == t[1]))
    site_rows.append(dict(site=s, n=n, types=len(types), ttr=len(types) / n,
                          hapax=hap, hapax_share=hap / len(types),
                          excl=excl_site, excl_share=excl_site / len(types)))

D_SITES = [r["site"] for r in site_rows if r["n"] >= 5]
match_rows = []
for i in range(len(D_SITES)):
    for j in range(len(D_SITES)):
        if i == j:
            continue
        L, S = D_SITES[i], D_SITES[j]
        nL, nS = len(site_tok_forms[L]), len(site_tok_forms[S])
        if nL <= nS:
            continue
        pool = site_tok_forms[L]
        obs_t = len(set(site_tok_forms[S]))
        obs_h = sum(1 for t in set(site_tok_forms[S]) if t in hapax_types) / max(1, obs_t)
        nt, nh = [], []
        for _ in range(B_SUB):
            sub = rng.sample(pool, nS)
            ts = set(sub)
            nt.append(len(ts))
            nh.append(sum(1 for t in ts if t in hapax_types) / len(ts))
        match_rows.append(dict(
            big=L, small=S, n=nS, obs_types=obs_t,
            null_types=mean(nt), p_ge_t=p_ge(nt, obs_t), p_le_t=p_le(nt, obs_t),
            obs_hap=obs_h, null_hap=mean(nh),
            p_ge_h=p_ge(nh, obs_h), p_le_h=p_le(nh, obs_h)))

# =====================================================================
# (e) PALETTE -- descriptive enumeration
# =====================================================================
sign_site_bases = collections.defaultdict(lambda: collections.defaultdict(set))
for b, toks in test_tokens.items():
    for s, f, _ in toks:
        for g in form_signs(f):
            sign_site_bases[g][s].add(b)

within_site_reuse = collections.defaultdict(list)   # site -> [(sign, bases)]
for g, sm in sign_site_bases.items():
    for s, bs in sm.items():
        if len(bs) >= 2:
            within_site_reuse[s].append((g, sorted(bs)))

cross_site_signs = {g: sm for g, sm in sign_site_bases.items() if len(sm) >= 2}
cross_base_cross_site = []     # (sign, siteA, basesA, siteB, basesB)
same_base_cross_site = []
for g, sm in cross_site_signs.items():
    ss = sorted(sm)
    for i in range(len(ss)):
        for j in range(i + 1, len(ss)):
            A, Bs = ss[i], ss[j]
            if sm[A] & sm[Bs]:
                same_base_cross_site.append((g, A, sorted(sm[A]), Bs, sorted(sm[Bs])))
            if (sm[A] - sm[Bs]) and (sm[Bs] - sm[A]):
                cross_base_cross_site.append((g, A, sorted(sm[A]), Bs, sorted(sm[Bs])))

# =====================================================================
# VERDICT LOGIC (pre-registered)
# =====================================================================
pG_ov_tok = p_le(null_tok["G_ov"], G_ov_obs)
pG_ov_doc = p_le(null_doc["G_ov"], G_ov_obs)
pG_ov_all_tok = p_le(null_tok["G_ov_all"], G_ov_all_obs)
pG_excl_tok = p_ge(null_tok["G_excl"], G_excl_obs)
pG_excl_doc = p_ge(null_doc["G_excl"], G_excl_obs)
# structural power: could TOTAL disjointness / TOTAL exclusivity even reach 0.05?
p_min_ov = p_le(null_tok["G_ov"], 0)
p_min_excl = p_ge(null_tok["G_excl"], G_excl_max)
pG_pal_sign_lo = p_le(null_tok["G_pal_sign"], G_pal_sign_obs)
pG_pal_sign_hi = p_ge(null_tok["G_pal_sign"], G_pal_sign_obs)
pG_pal_combo_lo = p_le(null_tok["G_pal_combo"], G_pal_combo_obs)
pG_pal_combo_hi = p_ge(null_tok["G_pal_combo"], G_pal_combo_obs)

# CORRECTED two-layer diagnostic.  Raw sign-overlap MECHANICALLY inherits the
# combination depression (every shared combination contributes its signs), so
# 'sign layer not depressed' must be read on the PALETTE-ONLY component:
# diff = sign-overlap - combination-overlap (cross-base sign sharing).
G_pal_diff_obs = G_pal_sign_obs - G_pal_combo_obs
null_pal_diff = [a - b for a, b in zip(null_tok["G_pal_sign"], null_tok["G_pal_combo"])]
pG_pal_diff_lo = p_le(null_pal_diff, G_pal_diff_obs)
pG_pal_diff_hi = p_ge(null_pal_diff, G_pal_diff_obs)

local_signal = (pG_ov_tok <= 0.05 and pG_ov_doc <= 0.10) or \
               (pG_excl_tok <= 0.05 and pG_excl_doc <= 0.10)
powered = (p_min_ov <= 0.05) or (p_min_excl <= 0.05)
# pre-registered raw rule (kept for the record; see correction note above)
two_layer_raw = local_signal and pG_pal_sign_lo > 0.20 and len(cross_base_cross_site) >= 2
# corrected rule: palette-ONLY layer not depressed below its null
two_layer_corr = local_signal and pG_pal_diff_lo > 0.05 and len(cross_base_cross_site) >= 2

if local_signal and two_layer_corr:
    VERDICT = ("LOCAL-PRODUCTIVE at the combination layer; the corrected palette "
               "diagnostic supports TWO-LAYER (shared palette, local combination)")
elif local_signal:
    VERDICT = "LOCAL-PRODUCTIVE (site-local combination formation beyond sampling)"
elif powered:
    VERDICT = "SHARED-INVENTORY-compatible (adequately powered; no site-locality beyond sampling)"
else:
    VERDICT = "UNDERPOWERED (no signal, and none was detectable at these Ns)"

# =====================================================================
# REPORT
# =====================================================================
buf = io.StringIO()
def w(s=""):
    buf.write(s + "\n")

BAR = "=" * 78
SUB = "-" * 78

w(BAR)
w("R546 -- LIGATURE PRODUCTIVITY BY SITE")
w("       (is ligature formation the site-local layer of a shared logography?)")
w(BAR)
w()
w(f"Corpus : {DATA}  ({sum(1 for r in data.values() if isinstance(r, dict))} records)")
w(f"Seed={SEED}; token-perm B={B_TOK}; doc-perm B={B_DOC}; subsample B={B_SUB}.")
w()
w("WHAT IS NEW vs prior rounds: R465 built the corpus-GLOBAL ligature grammar")
w("(productivity, base-specificity) with NO site dimension; R511/R514 tested")
w("adjunct denotations (site used only as a covariate); R534 NOTICED the")
w("ZA-vs-HT VIN disjointness descriptively, for one base and one site pair.")
w("R546 is the first systematic SITE-conditioned pass over the whole ligature")
w("system: the BASE x ADJUNCT x SITE tensor, exclusivity/disjointness against")
w("volume-preserving site-permutation nulls, size-matched per-site")
w("productivity, and the palette-vs-combination two-layer test.")
w()
w("FIREWALL: script-practice claims only; no adjunct readings beyond the")
w("established R511/R513 denotation classes; no phonetic values (R441).")
w()

# ---- 0. encoding + reconciliation ----
w(BAR)
w("0.  ENCODING, STREAM RECONCILIATION, AND THE ZAKROS GATE")
w(SUB)
w()
w("  Parser = R465 verbatim: '+' marks a ligature; '-' is syllabic")
w("  concatenation; tokens are split on '-' and only LOGOGRAM-headed '+'")
w("  chunks enter the census (syllabogram-headed '+' word-ligatures excluded);")
w("  '[?]'/'[ ]' adjuncts -> the single unknown label '?'.")
w()
w("  transliteratedWords vs words (Unicode) RECONCILIATION for ALL '+'-tokens")
w("  (incl. syllabogram-headed word-ligatures; aligned records; damage U+1076B")
w("  not counted as a sign codepoint):")
tot_recon = sum(recon.values())
for k in ("single-cp", "multi-cp", "no-cp"):
    w(f"    words-stream encoding {k:<10}: {recon.get(k, 0):>4} of {tot_recon} '+' tokens")
for k in ("single-cp", "multi-cp"):
    for s, wt, ncp, tid in recon_examples[k][:4]:
        w(f"      e.g. {s:<18} -> {wt!r}  ({ncp} LinA codepoints)  [{tid}]")
w("    => a '+' ligature is written EITHER as one composed Unicode glyph OR as")
w("       a codepoint sequence; the '+' transliteration is the authoritative,")
w("       lossless record and is what the census parses (R465).")
w(f"    records with len(words)!=len(transliteratedWords): {len_mismatch}"
  f" (of which {len_mismatch_with_plus} contain '+' tokens; skipped in the")
w("     reconciliation tally only -- their transliteratedWords still feed the census)")
w()
w("  FUSED-SIGN SWEEP -- can a ligature hide as a high-numbered star-id")
w("  WITHOUT '+'?  (scanned: *5xx-*9xx; the GORILA composite-sign series")
w("  proper is *5xx/*6xx; *8xx/*9xx ids are swept for completeness)")
w(f"    composite star-id tokens (*[5-9]xx) in the corpus: "
  f"{sum(len(v) for v in fused_star_occ.values())} tokens, {len(fused_star_occ)} ids")
for sid, occ in sorted(fused_star_occ.items(), key=lambda kv: -len(kv[1])):
    sites_c = collections.Counter(s for s, _ in occ)
    w(f"      {sid:<7} x{len(occ):<3} " +
      "  ".join(f"{s}:{n}" for s, n in sites_c.most_common()) +
      "   docs: " + ", ".join(sorted({t for _, t in occ})[:6]))
w("    single-codepoint words tokens transliterated BOTH ways ('+' and star-id):")
if cp_inconsistent:
    for cp, ctr in cp_inconsistent[:8]:
        w(f"      U+{ord(cp):05X} {cp!r}: {ctr}")
else:
    w("      NONE")
if alias_impact:
    w("    ALIAS DECOMPOSITIONS recovered (star-id == BASE+FORM; ambiguous cps")
    w("    list every reading) and their impact if folded into the census:")
    n_new = 0
    for sid, s, tid, b0, f0, already, ambig in alias_impact:
        eff = ("cell already attested at this site -- token count only"
               if already else "would add a NEW SITE for this type")
        amb = " [ambiguous cp]" if ambig else ""
        if not already:
            n_new += 1
        w(f"      {sid} ({s}, {tid}) == {b0}+{f0}{amb}: {eff}")
    w(f"    => {n_new} candidate reading(s) would add a new site x type cell.")
    alias_bases = sorted({b0 for _, _, _, b0, _, _, _ in alias_impact})
    all_shared = all(obs_excl.get(b, 1) == 0 for b in alias_bases)
    w(f"       DIRECTION CHECK: the aliases resolve to base(s) {alias_bases};")
    if all_shared:
        w("       these are already FULLY-SHARED multi-site bases (Section 2) --")
        w("       folding aliases in could only INCREASE cross-site sharing, so")
        w("       the locality signal below is CONSERVATIVE to this gap.")
    else:
        w("       at least one target base is not fully shared -- the affected")
        w("       Section 2/3 rows should be read with this gap in mind.")
else:
    w("    no alias decompositions recoverable; remaining composite star-ids are")
    w("    counted as opaque single signs (coverage limit, see caveats).")
w("    NB the remaining composite ids stay OUTSIDE the census as opaque signs;")
w("    the widest-spread one, *516 (HT:3, KH:3, ZA:3), would itself be a")
w("    cross-site SHARED composite if it decomposes.")
w()
w("  SANITY vs R465 published ligature-token counts (same parser):")
ok_all = True
for b, exp in R465_EXPECT.items():
    got = base_lig_n.get(b, 0)
    flag = "OK" if got == exp else f"MISMATCH (r465={exp})"
    ok_all &= (got == exp)
    w(f"    {b:<6} lig tokens = {got:>4}   {flag}")
w(f"    => {'ALL MATCH R465' if ok_all else 'CHECK MISMATCHES ABOVE'}")
w()
w("  Raw site values carried by ligature-bearing records (verbatim):")
for s, n in raw_site_names.most_common():
    w(f"    {s:<28} {n:>4} lig tokens   -> short '{site_short(s)}'")
w()
w("  ZAKROS GATE (R529 ID-series rule; support tags for ZA tablets are wrong):")
za_ser = collections.Counter(ser for _, ser, _ in za_lig_rows)
for ser, n in za_ser.most_common():
    w(f"    ZA ligature tokens on {ser}: {n}")
for tid, ser, frm in za_lig_rows:
    w(f"      {tid:<8} {frm:<14} {ser}")
w()
w("  GRA+PA occurrences (site, doc, register) -- NOTE the r511 reframe:")
w("  r511 (pre-r529-audit) read the ZA GRA+PA entries as 'stone-vessel")
w("  libation' material from the support tag; under the corrected ID-series")
w("  gate those documents are:")
for s, tid, tag in sorted(gra_pa_rows):
    w(f"    {s:<4} {tid:<10} {tag}")
w()

# ---- 1. inventory ----
w(BAR)
w("1.  THE INVENTORY -- BASE x ADJUNCT-FORM x SITE  (reference table)")
w(SUB)
w()
n_tok_all = sum(len(v) for v in tokens_by_base.values())
n_types_all = len(form_total)
n_tok_test = sum(len(v) for v in test_tokens.values())
n_types_test = sum(len(v) for v in base_types.values())
sites_any_lig = {s for toks in tokens_by_base.values() for s, _, _ in toks}
w(f"  Ligature tokens (logogram-headed '+'): {n_tok_all}   distinct (base,form) types: {n_types_all}")
w(f"  Test-eligible ('?'-free) tokens      : {n_tok_test}   types: {n_types_test}")
w(f"  Bases: {len(tokens_by_base)} ({sum(1 for b in base_module if base_module[b]=='COM')} commodity, "
  f"{sum(1 for b in base_module if base_module[b]=='STAR')} *NNN)   sites with >=1 lig token: {len(sites_any_lig)}")
w()
w("  TYPE = the full adjunct form after the base (multi-adjunct forms like")
w("  KI+U are one type; this is R465's 'form', finer than its adjunct-label")
w("  count).  tok(doc) per site; '?' = GORILA unread adjunct (inventory only,")
w("  excluded from every statistic).")
w()
w(f"  {'base':<7}{'form':<10}{'class':<16}{'tot':>4}  per-site tok(doc)")
order = sorted(inv.keys(),
               key=lambda bf: (base_module.get(bf[0], "ZZZ"),
                               -base_lig_n[bf[0]], bf[0],
                               -form_total[bf], bf[1]))
cur = None
for (b, f) in order:
    if b != cur:
        cur = b
        mod = base_module[b]
        cls = BASE_CLASS.get(b, "*NNN" if mod == "STAR" else "other")
        w(f"  -- {b}  [{mod}; {cls}; lig tokens={base_lig_n[b]}] " + "-" * 30)
    cells = inv[(b, f)]
    parts = [f"{s}:{c[0]}({len(c[1])})" for s, c in
             sorted(cells.items(), key=lambda kv: -kv[1][0])]
    aclass = "/".join(sorted({adjunct_type(p) for p in f.split("+")}))
    w(f"  {b:<7}{f:<10}{aclass:<16}{form_total[(b, f)]:>4}  " + "  ".join(parts))
w()
w("  PER-SITE TOTALS (test-eligible material):")
w(f"  {'site':<6}{'tokens':>7}{'types':>7}{'bases':>7}{'docs':>6}")
for s in sorted(site_test_tokens, key=lambda x: -site_test_tokens[x]):
    bs = {b for b, f in site_test_types[s]}
    docs = {tid for b in test_tokens for ss, f, tid in test_tokens[b] if ss == s}
    w(f"  {s:<6}{site_test_tokens[s]:>7}{len(site_test_types[s]):>7}{len(bs):>7}{len(docs):>6}")
w()

# ---- 2. per-base sharedness ----
w(BAR)
w("2.  SHAREDNESS PER BASE -- multi-site vs site-exclusive adjunct types")
w(SUB)
w()
w("  Statistic: among a base's types with >=2 tokens (singleton types are")
w("  site-exclusive BY CONSTRUCTION and carry zero information -- excluded),")
w("  how many are attested at exactly ONE site?  Null: site labels of the")
w(f"  base's tokens permuted preserving site token counts ({B_TOK} perms);")
w("  doc-level variant permutes whole-document labels (cluster-safe).")
w("  p = P(null exclusivity >= observed); small p = MORE site-exclusive than")
w("  volume-preserving sampling = local-formation signal.")
w()
w(f"  {'base':<7}{'sites':>6}{'toks':>6}{'types':>6}{'ty>=2':>6}{'mlt':>5}{'exc':>5}"
  f"{'null':>7}{'p.tok':>8}{'p.doc':>8}  power-note")
for b in EXCL_BASES:
    nt = null_tok["excl"][b]
    ndd = null_doc["excl"][b]
    n2 = len(types2_of[b])
    note = ""
    if n2 == 0:
        note = "no >=2-tok types: UNINFORMATIVE"
        w(f"  {b:<7}{len(base_sites[b]):>6}{len(test_tokens[b]):>6}"
          f"{len(base_types[b]):>6}{n2:>6}{'--':>5}{'--':>5}{'--':>7}{'--':>8}{'--':>8}  {note}")
        continue
    pmax = p_ge(nt, n2)
    if pmax > 0.05:
        note = f"max-detect p={pmax:.2f}: UNDERPOWERED"
    elif obs_excl[b] == 0 and obs_multi[b] == n2:
        note = "FULLY SHARED (every >=2-tok type is multi-site)"
    ptok = p_ge(nt, obs_excl[b])
    pdoc = p_ge(ndd, obs_excl[b])
    w(f"  {b:<7}{len(base_sites[b]):>6}{len(test_tokens[b]):>6}"
      f"{len(base_types[b]):>6}{n2:>6}{obs_multi[b]:>5}{obs_excl[b]:>5}"
      f"{mean(nt):>7.2f}{ptok:>8.4f}{pdoc:>8.4f}  {note}")
single_site = sorted(b for b in test_tokens if len(base_sites[b]) == 1)
w()
w(f"  Single-site bases (no cross-site question possible): ")
for b in single_site:
    w(f"    {b:<8} {base_sites[b][0]:<5} toks={len(test_tokens[b]):>3} types={len(base_types[b])}")
w()
w(f"  GLOBAL site-exclusivity (sum over the {len(EXCL_BASES)} multi-site bases):")
w(f"    observed {G_excl_obs} of max {G_excl_max}; null mean {mean(null_tok['G_excl']):.2f}")
w(f"    token-perm p (>=obs) = {pG_excl_tok:.4f}   doc-perm p = {pG_excl_doc:.4f}")
w(f"    structural power: P(null >= max possible {G_excl_max}) = {p_min_excl:.4f}"
  f"  -> {'a full-exclusivity outcome WOULD be detectable' if p_min_excl<=0.05 else 'even FULL exclusivity would NOT reach 0.05: weak cell'}")
w()
w("  READING: the table is NOT uniform -- it splits into a SHARED CORE and")
w("  LOCAL CLUSTERS.  CYP (D/E at both KH and HT) and *401 (RU/RO/*304 over")
w("  KH/KN/MIL/HT) are FULLY SHARED, exclusivity at floor (p=1).  GRA is the")
w("  strongest local cell (4 of 7 repeated types are HT-only -- KU/QE/B/K+L,")
w("  the r514 'HT-centred lexical sub-typers' -- while PA/F/E travel; p.tok=")
w("  .03, p.doc=.05).  OLE/VIN/VIR sit between (n.s.); the doc-level global")
w("  p=0.06 says the corpus-wide exclusivity excess is REAL at token level")
w("  but only marginal once whole documents are the unit.")
w()

# ---- 3. pairwise disjointness ----
w(BAR)
w("3.  PAIRWISE DISJOINTNESS -- the R534 VIN case formalised and extended")
w(SUB)
w()
w("  For every base x site-pair with >=2 observed types on BOTH sides:")
w("  obs = |types(A) & types(B)|.  Two nulls: (i) hypergeometric -- A and B")
w("  draw their type sets independently and uniformly from the base's")
w("  corpus-wide type inventory K (a fixed-shared-inventory null, frequency-")
w("  blind); (ii) the token/doc site-label permutation (frequency-preserving).")
w("  p(<=obs) small = more disjoint than a shared inventory predicts.")
w("  P0 columns = probability of ZERO overlap under each null -- if P0 > 0.05")
w("  the cell CANNOT yield a significant disjointness verdict (no power).")
w("  NB the permutation statistic registers both inventory DISJOINTNESS and")
w("  within-site type CONCENTRATION (a site repeating one type); the Section-1")
w("  rows show which is operative per cell.")
w()
w(f"  {'base':<7}{'pair':<10}{'a':>3}{'b':>3}{'K':>4}{'obs':>4}{'null':>6}"
  f"{'hyp.p<=':>9}{'hyp.P0':>8}{'tok.p<=':>9}{'tok.P0':>8}{'doc.p<=':>9}")
for c in PAIR_CELLS:
    b, A, Bs = c
    a_n = len(obs_sets[b][A])
    b_n = len(obs_sets[b][Bs])
    K = len(base_types[b])
    obs = obs_ov[c]
    hp = hyper_p_le(K, a_n, b_n, obs)
    hp0 = hyper_p_le(K, a_n, b_n, 0)
    nt = null_tok["ov"][c]
    nd = null_doc["ov"][c]
    ptok = p_le(nt, obs)
    p0tok = p_le(nt, 0)
    pdoc = p_le(nd, obs)
    mark = "  <-- the R534 VIN cell" if (b == "VIN" and {A, Bs} == {"ZA", "HT"}) else ""
    w(f"  {b:<7}{A+'-'+Bs:<10}{a_n:>3}{b_n:>3}{K:>4}{obs:>4}{mean(nt):>6.2f}"
      f"{hp:>9.4f}{hp0:>8.4f}{ptok:>9.4f}{p0tok:>8.4f}{pdoc:>9.4f}{mark}")
w()
w("  All-pairs sensitivity (every multi-site base, every site pair with >=1")
w(f"  type each; {len(ALLPAIR_CELLS)} cells): total shared types obs={G_ov_all_obs}, "
  f"null mean={mean(null_tok['G_ov_all']):.2f}, p(<=obs)={pG_ov_all_tok:.4f}")
w()
w(f"  GLOBAL disjointness over the {len(PAIR_CELLS)} qualifying cells:")
w(f"    observed total overlap = {G_ov_obs}; null mean = {mean(null_tok['G_ov']):.2f}"
  f" (empirical null range {min(null_tok['G_ov'])}-{max(null_tok['G_ov'])})")
w(f"    token-perm p(<=obs) = {pG_ov_tok:.4f}   doc-perm p(<=obs) = {pG_ov_doc:.4f}")
w(f"    structural power: P(null total = 0) = {p_min_ov:.4f}"
  f"  -> {'TOTAL disjointness WOULD be detectable' if p_min_ov<=0.05 else 'even TOTAL disjointness would NOT reach 0.05: the qualifying cells are too small'}")
w()
w("  READING: (i) the R534 VIN cell is UNDERPOWERED on its own -- with 2 types")
w("  a side from a 5-type inventory, ZERO overlap has hypergeometric P0=0.30")
w("  and permutation P0=0.17: the observed disjointness CANNOT be distinguished")
w("  from sampling at this N.  (ii) What IS significant: OLE KH-TY -- Khania's")
w("  oil sub-typing ({OLE+TA, OLE+RI}) is fully disjoint from Tylissos's")
w("  HT-like paradigm (U/KI/MI/NE/TU/QIf/KI+U/KI+ME), doc-perm p=0.03; and")
w("  OLE HT-KH (doc p=0.0005), where KH concentrates 6 tokens on just 2 types")
w("  (both inside HT's superset) -- site-clustered USAGE of a shared oil")
w("  paradigm.  (iii) The GLOBAL aggregation is what detects the locality:")
w("  total overlap 13 vs null 22.6, token p=0.0002, doc p=0.0125; the all-")
w("  pairs sensitivity agrees (p=0.0002).  (iv) NB for the satellite sites the")
w("  attested types sit almost wholly INSIDE the HT-attested union, so 'local")
w("  formation' and 'local SELECTION from a shared union' are not separable;")
w("  the cleanest formation residue is the handful of site-novel forms")
w("  (TY OLE+KI+U/KI+ME/QIf, MA HIDE+SA+B/SA+L, ZA VIN+KA, KH CYP+K, VINb+WI).")
w()

# ---- 4. per-site productivity ----
w(BAR)
w("4.  PER-SITE PRODUCTIVITY -- type-token ratio and corpus-hapax share")
w(SUB)
w()
w("  Test-eligible ligature material only.  hapax = (base,form) type with")
w("  exactly ONE token corpus-wide; excl = type attested at this site only.")
w()
w(f"  {'site':<6}{'toks':>6}{'types':>7}{'TTR':>7}{'hapax':>7}{'hap%':>7}{'excl':>6}{'excl%':>7}")
for r in site_rows:
    w(f"  {r['site']:<6}{r['n']:>6}{r['types']:>7}{r['ttr']:>7.2f}"
      f"{r['hapax']:>7}{100*r['hapax_share']:>6.0f}%{r['excl']:>6}{100*r['excl_share']:>6.0f}%")
w()
w(f"  SIZE-MATCHED comparisons (sites with >=5 tokens: {', '.join(D_SITES)}).")
w("  Null: subsample the LARGER site's token stream to the smaller site's N")
w(f"  ({B_SUB} draws); compare type count and hapax share.  p(>=obs) small =")
w("  the smaller site is MORE type-diverse (per token) than the larger one.")
w()
w(f"  {'pair (L vs S)':<14}{'n':>4}{'S.types':>8}{'L.null':>8}{'p(L>=S)':>9}{'p(L<=S)':>9}"
  f"{'S.hap%':>8}{'L.hap%':>8}{'p.hap>=':>9}")
for r in match_rows:
    w(f"  {r['big']+' vs '+r['small']:<14}{r['n']:>4}{r['obs_types']:>8}"
      f"{r['null_types']:>8.2f}{r['p_ge_t']:>9.4f}{r['p_le_t']:>9.4f}"
      f"{100*r['obs_hap']:>7.0f}%{100*r['null_hap']:>7.0f}%{r['p_ge_h']:>9.4f}")
w()

def _mr(L, S):
    for r in match_rows:
        if r["big"] == L and r["small"] == S:
            return r
    return None

r_kh, r_za, r_ty, r_ma = _mr("HT", "KH"), _mr("HT", "ZA"), _mr("HT", "TY"), _mr("HT", "MA")
w("  READING: against size-matched HT draws the satellite sites are NARROWER,")
w("  not more inventive, per token:")
if r_kh:
    w(f"    KH {r_kh['obs_types']} types vs {r_kh['null_types']:.1f} expected (p(L<=S)={r_kh['p_le_t']:.4f});"
      f"  ZA {r_za['obs_types']} vs {r_za['null_types']:.1f} (p={r_za['p_le_t']:.4f});"
      f"  TY {r_ty['obs_types']} vs {r_ty['null_types']:.1f} (p={r_ty['p_le_t']:.4f}).")
if r_ma:
    w(f"    MA is the exception: {r_ma['obs_types']} types vs {r_ma['null_types']:.1f} (n.s.) with a")
    w(f"    {100*r_ma['obs_hap']:.0f}% corpus-hapax share vs {100*r_ma['null_hap']:.0f}% expected"
      f" (p(>=)={r_ma['p_ge_h']:.4f}) -- its material")
    w("    (the HIDE family + scattered *NNN singletons) is one-off-heavy.")
w("  So 'site-local' here does NOT mean each site spawning many novel types; it")
w("  means each site works a NARROW, site-typical slice of the combination")
w("  space (KH repeats CYP+D/E and OLE+TA; ZA repeats GRA+PA), narrower than")
w("  a random same-size draw from HT's stream.")
w()

# ---- 5. palette ----
w(BAR)
w("5.  THE ADJUNCT PALETTE -- shared signs, local combinations?")
w(SUB)
w()
w("  Adjunct SIGNS = the individual '+' parts of eligible forms (KI+U -> KI,U).")
w()
w("  (i) WITHIN-SITE reuse (same sign on >=2 bases at one site):")
any_reuse = False
for s in sorted(within_site_reuse, key=lambda x: -site_test_tokens[x]):
    for g, bs in sorted(within_site_reuse[s]):
        any_reuse = True
        w(f"    {s:<5} {g:<6} on " + ", ".join(bs))
if not any_reuse:
    w("    NONE -- no site reuses an adjunct sign across two of its own bases.")
w()
w("  (ii) CROSS-SITE sign sharing (sign attested at >=2 sites), with the")
w("       bases it serves at each site:")
for g in sorted(cross_site_signs, key=lambda g: -sum(len(v) for v in sign_site_bases[g].values())):
    parts = [f"{s}:{'/'.join(sorted(bs))}" for s, bs in sorted(cross_site_signs[g].items())]
    w(f"    {g:<6}({adjunct_type(g)[:12]:<12}) " + "  ".join(parts))
w()
w(f"  SAME-base cross-site sharings (shared COMBINATION): {len(same_base_cross_site)}")
for g, A, ba, Bs, bb in same_base_cross_site:
    w(f"    {g:<6} {A}({'/'.join(ba)})  ~  {Bs}({'/'.join(bb)})")
w(f"  CROSS-base cross-site sharings (shared PALETTE, different combination): "
  f"{len(cross_base_cross_site)}")
for g, A, ba, Bs, bb in cross_base_cross_site:
    w(f"    {g:<6} {A}({'/'.join(ba)})  vs  {Bs}({'/'.join(bb)})")
w()
w("  (iii) PERMUTATION test per site pair (same within-base token-perm null):")
w("  sign-overlap vs combination-overlap.  CORRECTION (documented): the raw")
w("  sign overlap MECHANICALLY inherits any combination-layer depression,")
w("  because every shared combination contributes its signs; the palette-ONLY")
w("  component is the DIFFERENCE sign-minus-combo (cross-base sign sharing).")
w("  A TWO-LAYER system = combination layer BELOW its null while the")
w("  palette-only difference is AT/ABOVE its null.")
w()
w(f"  {'pair':<8}{'sign':>5}{'null':>7}{'p<=':>7}"
  f"{'comb':>6}{'null':>7}{'p<=':>7}"
  f"{'diff':>6}{'null':>7}{'p<=':>7}{'p>=':>7}")
for p in PAL_PAIRS:
    a, c = p
    ns = null_tok["pal_sign"][p]
    nc = null_tok["pal_combo"][p]
    ndf = [x - y for x, y in zip(ns, nc)]
    dobs = obs_pal_sign[p] - obs_pal_combo[p]
    w(f"  {a+'-'+c:<8}{obs_pal_sign[p]:>5}{mean(ns):>7.2f}"
      f"{p_le(ns, obs_pal_sign[p]):>7.3f}"
      f"{obs_pal_combo[p]:>6}{mean(nc):>7.2f}"
      f"{p_le(nc, obs_pal_combo[p]):>7.3f}"
      f"{dobs:>6}{mean(ndf):>7.2f}{p_le(ndf, dobs):>7.3f}{p_ge(ndf, dobs):>7.3f}")
w()
w(f"  GLOBAL (sum over {len(PAL_PAIRS)} pairs):")
w(f"    sign layer        : obs={G_pal_sign_obs}  null={mean(null_tok['G_pal_sign']):.2f}"
  f"  p<= {pG_pal_sign_lo:.4f}  p>= {pG_pal_sign_hi:.4f}")
w(f"    combo layer       : obs={G_pal_combo_obs}  null={mean(null_tok['G_pal_combo']):.2f}"
  f"  p<= {pG_pal_combo_lo:.4f}  p>= {pG_pal_combo_hi:.4f}")
w(f"    palette-only DIFF : obs={G_pal_diff_obs}  null={mean(null_pal_diff):.2f}"
  f"  p<= {pG_pal_diff_lo:.4f}  p>= {pG_pal_diff_hi:.4f}")
w()
diff_word = ("NOT depressed -- it sits at its null"
             if pG_pal_diff_lo > 0.05 else "ALSO depressed below its null")
w("  READING: the COMBINATION layer is depressed below its null (obs"
  f" {G_pal_combo_obs}")
w(f"  vs {mean(null_tok['G_pal_combo']):.1f}, p={pG_pal_combo_lo:.4f}) -- sites share fewer base+adjunct")
w("  combinations than volume-matched sampling predicts.  The raw sign layer")
w("  tracks it mechanically; the palette-ONLY difference (obs"
  f" {G_pal_diff_obs} vs null {mean(null_pal_diff):.2f},")
w(f"  p<= {pG_pal_diff_lo:.2f}) is {diff_word}.  Concrete cross-base")
w(f"  cross-site reuses ({len(cross_base_cross_site)} enumerated above): ZA attaches the pan-Cretan")
w("  signs RA (OLE+RA at HT) and KA (VIR+KA at HT/KH/KN) to ITS commodity")
w("  VIN; KY/MA attach E (CYP+E at KH/HT) to GRA/*412; MA attaches B/L (GRA")
w("  letter-grades at HT) to HIDE.  Shared sign stock, locally recombined --")
w("  but note the sign stock shows no POSITIVE cross-site excess either, so")
w("  the 'shared palette' half of the two-layer claim rests on the")
w("  non-depression plus the descriptive enumeration, not on a positive test.")
w()

# ---- 6. verdict ----
w(BAR)
w("6.  VERDICT")
w(SUB)
w()
w("  Rules (the two-layer rule carries a DOCUMENTED correction):")
w("    LOCAL-PRODUCTIVE : global disjointness OR exclusivity beats the")
w("                       volume-preserving null (token p<=0.05, doc p<=0.10)")
w("    TWO-LAYER (as first registered): LOCAL-PRODUCTIVE and the RAW sign")
w("                       layer not depressed (p<= > 0.20) with >=2 cross-base")
w("                       cross-site reuses.  MIS-SPECIFIED: the raw sign")
w("                       overlap contains the combination overlap, so it")
w("                       fails MECHANICALLY whenever combinations are local.")
w("    TWO-LAYER (corrected): LOCAL-PRODUCTIVE and the palette-ONLY layer")
w("                       (sign-minus-combo) not depressed (p<= > 0.05) with")
w("                       >=2 cross-base cross-site reuses.")
w("    SHARED-INVENTORY-compatible : no signal AND the test had structural")
w("                       power (a maximal outcome would have reached 0.05)")
w("    UNDERPOWERED     : no signal and no power")
w()
w(f"  global exclusivity : obs {G_excl_obs}/{G_excl_max}, p.tok={pG_excl_tok:.4f}, p.doc={pG_excl_doc:.4f}")
w(f"  global disjointness: obs overlap {G_ov_obs}, p.tok={pG_ov_tok:.4f}, p.doc={pG_ov_doc:.4f}")
w(f"  structural power   : P(null ov=0)={p_min_ov:.4f}; P(null excl=max)={p_min_excl:.4f}")
w(f"  palette            : raw sign p<= {pG_pal_sign_lo:.4f}; combo p<= {pG_pal_combo_lo:.4f};"
  f" palette-only diff p<= {pG_pal_diff_lo:.4f}")
w(f"  cross-base cross-site sign reuses = {len(cross_base_cross_site)}")
w(f"  two-layer rule     : first-registered={'PASS' if two_layer_raw else 'fail'}"
  f" (mis-specified); corrected={'PASS' if two_layer_corr else 'fail'}")
w()
w(f"  >>> VERDICT: {VERDICT}")
w()
w("  Scope notes on the verdict: (1) 'local' is established for the")
w("  COMBINATION layer as USAGE -- which base+adjunct types a site writes --")
w("  robust at token AND document level for disjointness (p=0.0002 / 0.0125);")
w("  exclusivity is marginal at doc level (p=0.06).  (2) The headline R534")
w("  VIN ZA-vs-HT cell is itself UNDERPOWERED (best achievable p: 0.17 perm /")
w("  0.30 hypergeometric) -- the corpus-level aggregation, not that cell,")
w("  carries the result.  (3) Because the satellite type sets sit largely")
w("  inside the HT-attested union, site-local FORMATION (new coinages) versus")
w("  site-local SELECTION (a narrow habitual slice of a shared inventory)")
w("  cannot be fully separated; the site-novel forms (TY OLE+KI+U/KI+ME,")
w("  ZA VIN+KA, MA HIDE+SA+B/SA+L) are the formation-like residue.  (4) The")
w("  shared-core cells are equally real: CYP+D/E and the *401/*418 star")
w("  combinations recur ACROSS sites (fully-shared rows, p=1), and GRA+PA is")
w("  a four-site ledger combination under the corrected ZA gate -- so the")
w("  system is a pan-Cretan COMBINATION CORE plus site-local practice, with")
w("  the adjunct sign stock showing no site structure of its own.")
w()

# ---- 7. caveats ----
w(BAR)
w("7.  CAVEATS / SELF-AUDIT")
w(SUB)
w()
w("  (a) '?'-forms (GORILA unread adjuncts; 38/58 of VIR's ligatures, 11/17 of")
w("      HIDE's) are EXCLUDED from every statistic -- an unread adjunct at two")
w("      sites is neither provably the same type nor provably different.  This")
w("      removes most of VIR and HIDE from the tests; their rows say so.")
w("  (b) TYPE = full adjunct form (R465's 'form'), not R465's adjunct-label")
w("      count -- so OLE shows 15 types here vs '14 distinct adjuncts' there.")
w("  (c) Site-exclusivity is computed on >=2-token types only; singleton types")
w("      are exclusive by construction and would inflate the statistic in obs")
w("      and null alike (they are reported descriptively in Section 4 hapax).")
w("  (d) The permutation null preserves each site's token (or doc) count per")
w("      base, so HT's volume dominance is controlled; what is tested is the")
w("      ASSIGNMENT of types to sites, i.e. exactly the shared-inventory")
w("      hypothesis with site-exchangeable tokens.")
w("  (e) The hypergeometric null uses the base's OBSERVED corpus-wide type")
w("      count as the inventory K; if the true shared inventory were larger,")
w("      zero overlap would be LESS surprising -- so even these P0 values are")
w("      anti-conservative for the disjointness claim.  Most cells cannot")
w("      reach significance at all (P0 > 0.05): stated per cell.")
w("  (f) Qualifying cells/pairs were fixed from the observed data (standard,")
w("      but stated); the all-pairs sensitivity row guards the choice.")
w("  (g) Survival bias: a site's absent combination may be unexcavated, not")
w("      unwritten; every negative cell is a statement about the CORPUS.")
w("  (h) The ZA register of ligature tokens uses the R529 ID-series gate; the")
w("      GRA+PA reframe (ledger tablets, not libation vessels) follows from")
w("      that gate, not from any new reading.")
w("  (i) Doc-level permutations are the cluster-honest companion; where token")
w("      and doc p diverge, the doc value is the safer one.")
w("  (j) The pairwise/global overlap statistic registers BOTH inventory")
w("      disjointness AND within-site type concentration (a site repeating")
w("      one type while the null spreads its tokens); both are site-locality")
w("      of PRACTICE, but they are not the same claim -- Section 3's reading")
w("      separates them per cell (e.g. OLE HT-KH is concentration, OLE KH-TY")
w("      is genuine disjointness).")
w("  (k) FUSED-SIGN COVERAGE: composite star-ids (*5xx/*6xx) can encode a")
w("      ligature without '+'; the words-stream sweep recovered the aliases")
w("      listed in Section 0 (impact stated there) -- any OTHER composite ids")
w("      remain opaque single signs outside the census.")
w("  (l) The two-layer rule was CORRECTED after first registration (raw sign")
w("      overlap -> palette-only difference); both rules and both outcomes are")
w("      printed in Section 6.  The first-registered rule fails mechanically")
w("      whenever the combination layer is local; the corrected rule is the")
w("      meaningful one, but it is post-hoc and is labelled as such.")
w("  (m) HT contributes ~half of all eligible tokens; the union of attested")
w("      types therefore resembles HT's inventory by construction, which is")
w("      why 'local formation' vs 'local selection' is left OPEN (verdict")
w("      scope note 3).")
w()
w(BAR)
w("END OF R546")
w(BAR)

out_text = buf.getvalue()
OUT_PATH.write_text(out_text, encoding="utf-8")
sys.stdout.write(out_text)
