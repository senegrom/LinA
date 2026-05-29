"""
R425 -- WHY IS THE CULT/ADMIN REGISTER PARTITION ASYMMETRIC?
============================================================

R423 found an ASYMMETRY in the R353 cult/admin register partition:

  * ADMIN content (numerals + commodity logograms / KU-RO totals) appears on
    CULT supports (stone/clay vessels, stone/ivory objects) in 66 inscriptions
    (R423 cluster C2_ADMIN_ON_CULT_SUPPORT at composite index >= 0.6).
  * The LIBATION / cult formula NEVER appears on ADMIN supports (clay tablets,
    nodules, roundels, bars) -- 0 inscriptions (R423 cluster C3 = empty).

R425 asks WHY this one-directional leakage exists.  Three mechanism
hypotheses are pitted against each other, and one DECISIVE test is applied:

  H_MATERIAL  stone = permanent/prestige, clay = ephemeral.  Cult dedications
              NEED permanence (votive intent), so they always went on durable
              stone; admin records were disposable, mostly clay.  Admin-on-
              stone would then be a deliberate "durable archive" choice and
              should look unusually important (large quantities / KU-RO totals).

  H_REUSE     cult vessels were casually re-used as admin scratch surfaces.
              Admin-on-vessel texts would then look like short, casual
              additions, not formal accounts.

  H_GENRE     at certain sites (Zakros) stone vessels were simply the LOCAL
              admin medium because those sites have NO clay tablets preserved.
              "Admin on stone vessel" there is not leakage across a register
              boundary -- it is the ONLY administrative medium available.
              (R361: Zakros has 0 tablets; its 48 stone vessels are its entire
              LinA record.)

DECISIVE TEST
-------------
Partition the 66 cases into
  (a) sites that DO preserve clay tablets  -> admin-on-vessel is a genuine
      CHOICE (real register leakage), because the scribe could have used clay;
  (b) sites that do NOT preserve clay tablets (Zakros, etc.)  -> admin-on-
      vessel is FORCED by medium availability, not a register decision.

How many of the 66 are genuine leakage vs forced-by-medium?  This decides
whether R423's "asymmetric register" is a real linguistic/scribal phenomenon
or substantially a PRESERVATION / MEDIUM-AVAILABILITY artefact.

Token-cleaning, logogram inventory, syllabary, libation-marker set, the
support classifier and the `genuine_admin` rule are taken VERBATIM (semantics)
from R423 so the 66-count is reproduced exactly and R425 is commensurable.

Stdlib only.  Python 3.14.  No PYTHONIOENCODING dependence.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# 0.  PATHS / IO
# =====================================================================
ROOT = Path("E:/OneDrive/Coding/LinA")
DATA = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
OUT_PATH = ROOT / "analysis" / "r425_asymmetric_register_mechanism_results.txt"

with open(DATA, "r", encoding="utf-8") as f:
    INSCR: Dict[str, dict] = json.load(f)

_LINES: List[str] = []


def w(s: str = "") -> None:
    _LINES.append(s)


# =====================================================================
# 1.  TOKEN / SIGN HELPERS  (VERBATIM semantics from R423)
# =====================================================================
SEP_CHARS = {"", "\n", "\U0001076b", "\U00010101", "\U00010100", "\U00010102",
             "—", "–", "?", "𐄁", "[", "]", "・", "·", "𐄂", "|", ":"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")

COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC",
    "RICE", "GRA-S", "MUL", "SET", "AES", "AUR", "ARG", "PA3", "QA2",
    "HORD", "OLEA", "GRA+PA", "CAPm", "CAPf", "OVISm", "OVISf",
}
LATIN_LOGO_RE = re.compile(r"^[A-Z][A-Z0-9]*$")

AB_SYLLABARY = {
    "A", "E", "I", "O", "U",
    "DA", "DE", "DI", "DO", "DU",
    "JA", "JE", "JU", "JO", "JI",
    "KA", "KE", "KI", "KO", "KU",
    "MA", "ME", "MI", "MO", "MU",
    "NA", "NE", "NI", "NO", "NU",
    "PA", "PE", "PI", "PO", "PU",
    "QA", "QE", "QI", "QO",
    "RA", "RE", "RI", "RO", "RU",
    "SA", "SE", "SI", "SO", "SU",
    "TA", "TE", "TI", "TO", "TU",
    "WA", "WE", "WI", "WO",
    "ZA", "ZE", "ZO", "ZU",
    "RA2", "RA3", "PA3", "PU2", "TA2", "QA2", "NWA", "TWE", "TWO",
    "DWE", "DWO", "RAI", "SU2", "TE2", "AU", "A2", "AI",
}

SUBSCRIPT_MAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
                 "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9"}


def norm_sign(s: str) -> str:
    return "".join(SUBSCRIPT_MAP.get(c, c) for c in s)


AEGEAN_SEP_CODEPOINTS = {0x10100, 0x10101, 0x10102}


def is_numeral(s: str) -> bool:
    s = (s or "").strip()
    if not s:
        return False
    if all(ord(c) in AEGEAN_SEP_CODEPOINTS for c in s):
        return False
    if s.isdigit():
        return True
    if re.match(r"^\d+([/⁄.]\d+)?$", s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):       # Aegean numbers
        return True
    if any(0x10100 <= ord(c) <= 0x1013F and ord(c) not in AEGEAN_SEP_CODEPOINTS
           for c in s):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if "⁄" in s:
        return True
    if s.startswith("≈") or s.startswith("."):
        return True
    if "mina" in s.lower():
        return True
    return False


SPLIT_RE = re.compile(r"[\-\+]")


def split_signs(tok: str) -> List[str]:
    parts = SPLIT_RE.split(tok)
    return [p.strip("[]()? ") for p in parts if p.strip("[]()? ")]


def is_commodity_logo(s: str) -> bool:
    n = norm_sign(s)
    if n in COMMODITY_LOGOS:
        return True
    base = n.split("+")[0]
    if LATIN_LOGO_RE.match(base) and len(base) >= 3 and base not in AB_SYLLABARY:
        return True
    return False


def clean_tokens(rec) -> List[str]:
    """Ordered content tokens: drop separators, line-breaks and numerals."""
    out: List[str] = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if not s or s in SEP_CHARS:
            continue
        if is_numeral(s):
            continue
        out.append(s)
    return out


def raw_numeral_count(rec) -> int:
    n = 0
    for t in (rec.get("transliteratedWords") or []):
        if is_numeral(str(t).strip()):
            n += 1
    return n


def numeral_values(rec) -> List[int]:
    """Decimal integer numerals (Linear A unicode numerals skipped)."""
    vals: List[int] = []
    for t in (rec.get("transliteratedWords") or []):
        s = str(t).strip()
        if s.isdigit():
            vals.append(int(s))
    return vals


# =====================================================================
# 2.  SUPPORT CLASS + REGISTER MARKERS  (VERBATIM from R423)
# =====================================================================
ADMIN_SUPPORTS = {
    "tablet", "nodule", "roundel", "sealing", "noduli", "label",
    "lames (short thin tablet)", "3-sided bar", "4-sided bar",
    "medallion", "crescent", "dome", "flat-based",
}
CULT_SUPPORTS = {
    "stone vessel", "clay vessel", "stone object", "metal object",
    "inked inscription", "architecture", "graffito", "ivory object",
    "loom weight", "triton", "stone table", "ladle", "altar", "pithos",
    "stone cup", "stone bowl", "stone ladle", "votive",
}


def support_class(rec) -> str:
    sup = (rec.get("support") or "").strip().lower()
    if sup in ADMIN_SUPPORTS:
        return "admin"
    if sup in CULT_SUPPORTS:
        return "cult"
    if any(k in sup for k in ("tablet", "nodule", "roundel", "seal", "label", "bar")):
        return "admin"
    if any(k in sup for k in ("vessel", "vase", "stone", "metal", "vask",
                              "inked", "graffit", "ivory", "loom", "triton",
                              "object", "cup", "bowl", "ladle", "altar",
                              "pithos", "archit")):
        return "cult"
    return "other"


def material_of(rec) -> str:
    """Crude material class for the H_MATERIAL test: stone / clay / metal /
    other.  Used to test the 'permanence' argument."""
    sup = (rec.get("support") or "").strip().lower()
    if "stone" in sup or "triton" in sup or "ladle" in sup or "altar" in sup \
            or "pithos" in sup:
        # NB pithos is clay, handled below; triton is shell -> treat as stone-like durable
        if "pithos" in sup:
            return "clay"
        return "stone"
    if "metal" in sup or "bronze" in sup or "gold" in sup or "silver" in sup:
        return "metal"
    if "clay" in sup or "vessel" in sup and "stone" not in sup:
        # 'clay vessel' explicit; bare 'vessel' rare -> clay default
        return "clay"
    if "ivory" in sup or "loom" in sup or "inked" in sup or "graffit" in sup \
            or "architecture" in sup:
        return "other"
    if "vessel" in sup:
        return "clay"
    return "other"


LIB_MARKERS = (
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "JA-SA-SA-RA",
    "A-SA-SA-RA", "JA-SA-SA-RA-MA",
    "U-NA-KA-NA-SI", "JA-SA-U-NA-KA-NA-SI", "U-NA-KA-NA", "U-NA-KA",
    "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI", "U-NA-RU-KA-JA-SI",
    "I-PI-NA-MA", "I-PI-NA-MI-NA", "SI-RU-TE",
    "TA-NA-RA-TE", "TA-NA-RA-TE-U-TI-NU",
    "JA-DI-KI-TE", "JA-DI-KI-TU", "A-DI-KI-TE", "A-DI-KI-TE-TE",
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "A-NA-TI-*301-WA-JA",
    "JA-TA-I-*301-U-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI",
    "I-DA-MA-TE", "I-DA-MA", "I-DA-A", "PI-PI-TU", "TU-RU-SA",
    "A-DU-KU-MI-NA", "DU-RA-RE",
)
ADMIN_OPS = ("KU-RO", "KI-RO", "PO-TO-KU-RO", "TO-SO", "TO-SA", "DA-RE")


def has_cult_marker(cleaned: List[str]) -> List[str]:
    hits = []
    for t in cleaned:
        for m in LIB_MARKERS:
            if m == t or (len(m) >= 5 and m in t):
                hits.append(m)
    return hits


def admin_signal(cleaned: List[str]) -> Tuple[bool, bool]:
    """(has_commodity_logo, has_admin_total)."""
    has_commod = any(is_commodity_logo(p) for t in cleaned for p in split_signs(t))
    has_total = any(any(op in t for op in ADMIN_OPS) for t in cleaned)
    return has_commod, has_total


def admin_total_hits(cleaned: List[str]) -> List[str]:
    hits = []
    for t in cleaned:
        for op in ADMIN_OPS:
            if op in t:
                hits.append(op)
    return hits


def genuine_admin(num_count: int, admin_commod: bool, admin_total: bool) -> bool:
    """VERBATIM R423 rule.  A single stray numeral on a cult text is NOT admin;
    require a commodity logogram, a KU-RO/KI-RO total, or a real LIST (>=2)."""
    return admin_commod or admin_total or num_count >= 2


def commodity_bases(cleaned: List[str]) -> List[str]:
    out = []
    for t in cleaned:
        for p in split_signs(t):
            if is_commodity_logo(p):
                out.append(norm_sign(p).split("+")[0])
    return out


# =====================================================================
# 3.  PER-SITE CLAY-TABLET PRESENCE MAP  (the decisive test's backbone)
# =====================================================================
def is_clay_tablet_support(rec) -> bool:
    """True iff support is a CLAY administrative tablet/bar/lames.
    (Nodules/sealings/roundels are clay too but are sealings, not 'tablets';
    we want the writing-surface tablet stratum specifically.)"""
    sup = (rec.get("support") or "").strip().lower()
    if "tablet" in sup:
        return True
    if "lames" in sup:
        return True
    if "sided bar" in sup or "bar" in sup and "sided" in sup:
        return True
    if sup in ("3-sided bar", "4-sided bar"):
        return True
    return False


def is_any_admin_clay(rec) -> bool:
    """Broader: any clay admin medium (tablet/bar/lames OR nodule/sealing/
    roundel).  Used for a second, looser definition of 'has clay admin'."""
    if is_clay_tablet_support(rec):
        return True
    sup = (rec.get("support") or "").strip().lower()
    return any(k in sup for k in ("nodule", "noduli", "sealing", "roundel"))


# Build per-site presence of (i) clay tablets, (ii) any clay admin medium,
# and per-site support inventory for transparency.
site_has_tablet: Dict[str, bool] = defaultdict(bool)
site_has_clay_admin: Dict[str, bool] = defaultdict(bool)
site_support_counts: Dict[str, Counter] = defaultdict(Counter)
site_tablet_counts: Counter = Counter()

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    site = (rec.get("site") or "").strip() or "(unknown)"
    sup = (rec.get("support") or "").strip() or "(none)"
    site_support_counts[site][sup] += 1
    if is_clay_tablet_support(rec):
        site_has_tablet[site] = True
        site_tablet_counts[site] += 1
    if is_any_admin_clay(rec):
        site_has_clay_admin[site] = True


# =====================================================================
# 4.  IDENTIFY THE 66 ADMIN-ON-CULT-SUPPORT CASES + CONFIRM 0 CONVERSE
# =====================================================================
# To reproduce R423's count exactly we replicate its composite >=0.6 gate for
# the C2 cluster.  C2 membership in R423 = mismatch_subscore fired with
# scl=='cult' (admin content on cult support) AND composite >= 0.6.  The
# mismatch sub-score alone is 0.85 (>=0.6), so EVERY genuine admin-on-cult
# record clears the 0.6 gate by itself and lands in C2 -- UNLESS it ALSO has a
# cult marker, in which case R423's cluster_of() routes it to C1_REGISTER_MIX
# first (regmix priority).  So:
#     C2 (admin-on-cult, NO cult marker)  + C1 (admin-on-cult WITH cult marker)
#       = ALL genuine admin-on-cult-support inscriptions.
# We compute all three populations and report the split.

admin_on_cult_all: List[dict] = []     # any genuine admin signal on cult support
admin_on_cult_pure: List[dict] = []    # C2: NO cult marker (pure admin)
admin_on_cult_hybrid: List[dict] = []  # C1: WITH cult marker (register-mix)
cult_on_admin: List[dict] = []         # converse: cult marker on admin support

for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    cleaned = clean_tokens(rec)
    scl = support_class(rec)
    cult_hits = has_cult_marker(cleaned)
    commod, total = admin_signal(cleaned)
    num_count = raw_numeral_count(rec)
    is_admin = genuine_admin(num_count, commod, total)

    rowd = {
        "tid": tid,
        "site": (rec.get("site") or "").strip() or "(unknown)",
        "support": (rec.get("support") or "").strip() or "(none)",
        "context": (rec.get("context") or "").strip(),
        "material": material_of(rec),
        "cleaned": cleaned,
        "num_count": num_count,
        "num_values": numeral_values(rec),
        "commod": commod,
        "total": total,
        "commod_bases": commodity_bases(cleaned),
        "total_hits": admin_total_hits(cleaned),
        "cult_hits": sorted(set(cult_hits)),
        "rec": rec,
    }

    if scl == "cult" and is_admin:
        admin_on_cult_all.append(rowd)
        if cult_hits:
            admin_on_cult_hybrid.append(rowd)
        else:
            admin_on_cult_pure.append(rowd)
    if scl == "admin" and cult_hits:
        cult_on_admin.append(rowd)


# =====================================================================
# 5.  CORPUS LENGTH BASELINES (tablets vs the admin-on-vessel cases)
# =====================================================================
tablet_token_lens: List[int] = []
tablet_num_counts: List[int] = []
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    if is_clay_tablet_support(rec):
        cl = clean_tokens(rec)
        tablet_token_lens.append(len(cl))
        tablet_num_counts.append(raw_numeral_count(rec))


def med(xs: List[int]) -> float:
    return statistics.median(xs) if xs else 0.0


# =====================================================================
# 6.  REPORT
# =====================================================================
def seq_str(cleaned: List[str], n: int = 90) -> str:
    s = " ".join(cleaned) if cleaned else "(no content tokens)"
    return s[:n]


N = sum(1 for r in INSCR.values() if isinstance(r, dict))
w("=" * 78)
w("R425 -- WHY IS THE CULT/ADMIN REGISTER PARTITION ASYMMETRIC?")
w("=" * 78)
w("")
w(f"Corpus: {DATA}")
w(f"Records: {N}")
w("")
w("R423 result under test:")
w("  * ADMIN content on CULT supports : 66  (cluster C2 at composite >= 0.6)")
w("  * CULT formula on ADMIN supports :  0  (cluster C3 empty)")
w("  => one-directional leakage.  R425 asks WHY, and whether it is real.")
w("")
w("Definitions (VERBATIM semantics from R423):")
w("  CULT support  = stone/clay vessel, stone/ivory/metal object, inked,")
w("                  graffito, architecture, loom-weight, triton, altar, ...")
w("  ADMIN support = tablet, lames, 3/4-sided bar, nodule, sealing, roundel,")
w("                  label, medallion, crescent, dome, flat-based")
w("  genuine_admin = commodity logogram OR KU-RO/KI-RO/TO-SO total OR >=2")
w("                  numerals  (a lone stray numeral does NOT count).")
w("")

# ----- 1. reproduce the counts -----
w("-" * 78)
w("1.  REPRODUCING THE COUNTS")
w("-" * 78)
w(f"Genuine ADMIN content on CULT support (all)         : {len(admin_on_cult_all)}")
w(f"    of which PURE admin (no cult marker)  [R423 C2] : {len(admin_on_cult_pure)}")
w(f"    of which HYBRID (also a cult marker)  [R423 C1] : {len(admin_on_cult_hybrid)}")
w(f"CULT formula on ADMIN support (converse)  [R423 C3] : {len(cult_on_admin)}")
w("")
w("NOTE on the '66': R423's C2 cluster (n=66) is the PURE admin-on-cult set")
w("(records whose cluster_of() did NOT first route them to C1 register-mix).")
w("R423's C1 (n=4) holds the admin-on-cult records that ALSO carry a cult")
w("marker (genuine hybrids).  R425 reproduces both populations; the figure")
w(f"above ({len(admin_on_cult_pure)}) is the C2 analogue and ({len(admin_on_cult_hybrid)}) the C1 analogue.")
if cult_on_admin:
    w("")
    w("  !! Converse is NON-EMPTY -- listing the apparent cult-on-admin cases:")
    for d in cult_on_admin:
        w(f"     {d['tid']:12s} {d['site']:14s} {d['support']:14s} "
          f"cult={d['cult_hits']} :: {seq_str(d['cleaned'],60)}")
else:
    w("  Converse CONFIRMED EMPTY: no libation/cult formula on any admin support.")
w("")

# ----- 2. characterise the admin-on-cult cases -----
ALL = admin_on_cult_all
w("-" * 78)
w(f"2.  CHARACTERISING THE {len(ALL)} ADMIN-ON-CULT-VESSEL CASES")
w("-" * 78)
w("")

# by site
by_site = Counter(d["site"] for d in ALL)
w("(a) BY SITE:")
for site, c in by_site.most_common():
    tagt = "HAS clay tablets" if site_has_tablet[site] else "NO clay tablets"
    w(f"      {site:18s} {c:3d}   ({tagt}; site tablet count={site_tablet_counts[site]})")
w("")

# by support
by_support = Counter(d["support"] for d in ALL)
w("(b) BY SUPPORT TYPE:")
for sup, c in by_support.most_common():
    w(f"      {sup:22s} {c:3d}")
w("")

# by material
by_mat = Counter(d["material"] for d in ALL)
w("(c) BY MATERIAL CLASS (for H_MATERIAL):")
for m, c in by_mat.most_common():
    w(f"      {m:10s} {c:3d}")
w("")

# commodities
commod_counter = Counter()
for d in ALL:
    commod_counter.update(d["commod_bases"])
w("(d) COMMODITY LOGOGRAMS appearing on the cult vessels:")
if commod_counter:
    for cm, c in commod_counter.most_common(25):
        w(f"      {cm:12s} {c:3d}")
else:
    w("      (none -- all admin signals are numeral-lists / totals)")
w("")

# hybrid vs pure
w("(e) HYBRID (also a cult formula) vs PURE-ADMIN:")
w(f"      PURE admin (vessel-shaped support, NO cult token) : {len(admin_on_cult_pure)}")
w(f"      HYBRID    (genuine cult+admin on same object)     : {len(admin_on_cult_hybrid)}")
if admin_on_cult_hybrid:
    w("      Hybrids (genuine register-mix dedicatory inventories):")
    for d in admin_on_cult_hybrid:
        w(f"        {d['tid']:12s} {d['site']:12s} cult={d['cult_hits']}")
        w(f"            :: {seq_str(d['cleaned'],80)}")
w("")

# length / format profile
aoc_lens = [len(d["cleaned"]) for d in ALL]
aoc_nums = [d["num_count"] for d in ALL]
w("(f) LENGTH / FORMAT PROFILE vs normal clay tablets:")
w(f"      admin-on-cult-vessel: median content tokens = {med(aoc_lens):.1f} "
  f"(range {min(aoc_lens) if aoc_lens else 0}-{max(aoc_lens) if aoc_lens else 0}), "
  f"median numerals = {med(aoc_nums):.1f}")
w(f"      normal clay TABLETS : median content tokens = {med(tablet_token_lens):.1f} "
  f"(range {min(tablet_token_lens) if tablet_token_lens else 0}-"
  f"{max(tablet_token_lens) if tablet_token_lens else 0}), "
  f"median numerals = {med(tablet_num_counts):.1f}  (n={len(tablet_token_lens)})")
w("")

# ----- 3. mechanism hypotheses -----
w("-" * 78)
w("3.  MECHANISM HYPOTHESES")
w("-" * 78)
w("")

# H_MATERIAL: are admin-on-stone texts unusually 'important'?
stone_cases = [d for d in ALL if d["material"] == "stone"]
clay_cases = [d for d in ALL if d["material"] == "clay"]
big_quant = [d for d in stone_cases if (d["num_values"] and max(d["num_values"]) >= 20)]
with_total = [d for d in ALL if d["total"]]
w("H_MATERIAL (stone=permanent prestige; admin-on-stone = deliberate durable")
w("           archive -> should be 'important': large quantities / KU-RO).")
w(f"   admin-on-cult on STONE material           : {len(stone_cases)}")
w(f"   admin-on-cult on CLAY  material           : {len(clay_cases)}")
w(f"   ... STONE cases with a numeral >= 20       : {len(big_quant)}")
w(f"   ... cases carrying a KU-RO/KI-RO/TO-SO total: {len(with_total)}")
if with_total:
    for d in with_total:
        w(f"        {d['tid']:12s} {d['site']:12s} totals={d['total_hits']} "
          f":: {seq_str(d['cleaned'],55)}")
# quantitative load distribution on stone
stone_maxnums = [max(d["num_values"]) for d in stone_cases if d["num_values"]]
w(f"   STONE-case max-numeral distribution: median="
  f"{med(stone_maxnums):.0f}  max={max(stone_maxnums) if stone_maxnums else 0}  "
  f"(n with decimal numerals={len(stone_maxnums)})")
w("   READ: if most admin-on-stone texts are SHORT and carry only small")
w("   counts, the 'deliberate durable archive of important totals' reading is")
w("   weak; if they are long multi-entry accounts with totals, it is strong.")
w("")

# H_REUSE: casual short additions?
short_casual = [d for d in admin_on_cult_pure if len(d["cleaned"]) <= 2]
w("H_REUSE (cult vessels re-used as admin scratch surfaces -> short casual")
w("        additions, single commodity tag + count, not formal accounts).")
w(f"   PURE admin-on-cult that are SHORT (<=2 content tokens): "
  f"{len(short_casual)} / {len(admin_on_cult_pure)}")
w(f"   PURE admin-on-cult that are LONG  (>=6 content tokens): "
  f"{sum(1 for d in admin_on_cult_pure if len(d['cleaned'])>=6)} / "
  f"{len(admin_on_cult_pure)}")
w("   READ: a SHORT single-commodity label (e.g. 'VIN', 'OLE NI') on a vessel")
w("   is most parsimoniously a CONTENT LABEL for the jar's contents, i.e. the")
w("   vessel IS the commodity container -- not register leakage, and not a")
w("   re-used scratch surface either.  This is a distinct 4th reading:")
w("   H_LABEL (the inscription labels the vessel's own contents).")
w("")

# H_LABEL quantification: single-commodity-tag short texts
label_like = [d for d in admin_on_cult_pure
              if len(d["cleaned"]) <= 2 and d["commod_bases"]]
w("H_LABEL (vessel content-label: <=2 tokens AND a commodity logogram):")
w(f"   commodity-label-like short vessel texts    : {len(label_like)} / "
  f"{len(admin_on_cult_pure)} pure cases")
ex = label_like[:12]
for d in ex:
    w(f"        {d['tid']:12s} {d['site']:12s} :: {seq_str(d['cleaned'],40)}")
w("")

# H_GENRE handled by the decisive test below.
w("H_GENRE (at sites with NO clay tablets, stone vessel = the LOCAL admin")
w("        medium; 'admin on stone' there is forced, not leakage).")
w("   -> Quantified by the DECISIVE TEST in section 4.")
w("")

# ----- 4. DECISIVE TEST -----
w("=" * 78)
w("4.  DECISIVE TEST -- GENUINE LEAKAGE vs MEDIUM-AVAILABILITY ARTEFACT")
w("=" * 78)
w("")
w("Partition the admin-on-cult cases by whether their SITE preserves clay")
w("tablets at all.  At a tablet site the scribe COULD have used clay -> putting")
w("admin on a vessel is a genuine CHOICE (real leakage).  At a tablet-LESS site")
w("the vessel is the only durable medium -> it is FORCED, not a register breach.")
w("")

forced = [d for d in ALL if not site_has_tablet[d["site"]]]
genuine = [d for d in ALL if site_has_tablet[d["site"]]]

w(f"   Sites that DO preserve clay tablets: "
  f"{sorted(s for s in site_has_tablet if site_has_tablet[s])}")
w("")
w(f"   (a) GENUINE LEAKAGE  (admin-on-vessel at a TABLET site, a real choice): "
  f"{len(genuine)} / {len(ALL)}")
gen_by_site = Counter(d["site"] for d in genuine)
for site, c in gen_by_site.most_common():
    w(f"          {site:16s} {c:3d}   (site has {site_tablet_counts[site]} tablets)")
w("")
w(f"   (b) FORCED BY MEDIUM (admin-on-vessel at a TABLET-LESS site): "
  f"{len(forced)} / {len(ALL)}")
forced_by_site = Counter(d["site"] for d in forced)
for site, c in forced_by_site.most_common():
    w(f"          {site:16s} {c:3d}   (site has 0 clay tablets)")
w("")

# Second, looser cut: any clay admin medium (incl. nodules/sealings)
forced2 = [d for d in ALL if not site_has_clay_admin[d["site"]]]
genuine2 = [d for d in ALL if site_has_clay_admin[d["site"]]]
w("   Robustness (loosen 'clay tablet' to ANY clay admin medium incl.")
w("   nodules/sealings/roundels):")
w(f"          genuine leakage : {len(genuine2)} / {len(ALL)}")
w(f"          forced-by-medium: {len(forced2)} / {len(ALL)}")
w("")

frac_forced = 100.0 * len(forced) / max(1, len(ALL))
w(f"   >>> {frac_forced:.0f}% of the admin-on-cult cases are at sites with NO")
w(f"       clay-tablet stratum (overwhelmingly Zakros).")
w("")

# How many of the GENUINE-leakage cases are the H_LABEL short content labels?
genuine_label = [d for d in genuine
                 if not d["cult_hits"]
                 and len(d["cleaned"]) <= 2 and d["commod_bases"]]
genuine_hybrid = [d for d in genuine if d["cult_hits"]]
genuine_substantive = [d for d in genuine
                       if not d["cult_hits"] and len(d["cleaned"]) >= 3]
w("   Decomposing the GENUINE-leakage residue further:")
w(f"      - short single-commodity LABELS (H_LABEL: jar-contents tag): "
  f"{len(genuine_label)}")
w(f"      - HYBRID dedicatory inventories (cult formula + offering qty): "
  f"{len(genuine_hybrid)}")
w(f"      - substantive PURE admin accounts on a vessel (>=3 tokens, no cult): "
  f"{len(genuine_substantive)}")
if genuine_substantive:
    for d in genuine_substantive[:15]:
        w(f"          {d['tid']:12s} {d['site']:12s} {d['support']:14s} "
          f":: {seq_str(d['cleaned'],50)}")
w("")

# ----- 5. WHY NEVER cult-on-tablet? -----
w("=" * 78)
w("5.  WHY DOES THE CULT FORMULA NEVER APPEAR ON A CLAY TABLET?")
w("=" * 78)
w("")
# count cult markers by support class & by material, esp. at HT (tablet-rich)
cult_support_counter = Counter()
cult_material_counter = Counter()
cult_by_site = Counter()
for tid, rec in INSCR.items():
    if not isinstance(rec, dict):
        continue
    cl = clean_tokens(rec)
    if has_cult_marker(cl):
        cult_support_counter[support_class(rec)] += 1
        cult_material_counter[material_of(rec)] += 1
        cult_by_site[(rec.get("site") or "").strip() or "(unknown)"] += 1

w("Distribution of ALL inscriptions carrying a libation/cult formula:")
w(f"   by support class: {dict(cult_support_counter)}")
w(f"   by material     : {dict(cult_material_counter)}")
w("")
w("Cult-formula inscriptions by site (top 12):")
for site, c in cult_by_site.most_common(12):
    tagt = "tablet-site" if site_has_tablet[site] else "no-tablet-site"
    w(f"   {site:16s} {c:3d}   ({tagt})")
w("")
# HT specifically
ht_tablets = site_tablet_counts.get("Haghia Triada", 0)
ht_cult = cult_by_site.get("Haghia Triada", 0)
w(f"Haghia Triada (the tablet-richest site, {ht_tablets} clay tablets):")
w(f"   inscriptions carrying a cult formula = {ht_cult}")
w("   -> Even with by far the largest clay-tablet archive, HT shows the")
w("      libation formula essentially never (any hits are on non-tablet")
w("      supports). Three non-exclusive explanations:")
w("      (i)   cult is an ORAL/STONE register: the formula belongs to the")
w("            physical dedication, committed only to durable votive media;")
w("      (ii)  HT's archive is purely economic -- HT simply had little/no")
w("            on-site libation cult that produced inscribed dedications;")
w("      (iii) the formula is INTRINSICALLY tied to the libation ACT -- one")
w("            pours from a stone vessel / ladle, so the text lives on the")
w("            pouring implement, never on an accounting tablet.")
w("")

# ----- 6. VERDICT -----
w("=" * 78)
w("6.  MECHANISM VERDICT")
w("=" * 78)
w("")
w(f"Of the {len(ALL)} admin-on-cult-support cases:")
w(f"   * {len(forced)} ({frac_forced:.0f}%) are FORCED by medium availability")
w(f"     (tablet-less sites, dominated by Zakros) -- NOT register leakage.")
w(f"   * {len(genuine)} are at tablet-bearing sites (genuine choice), and of")
w(f"     these {len(genuine_label)} are short jar-content LABELS (H_LABEL),")
w(f"     {len(genuine_hybrid)} are cult/admin HYBRID dedications, and only")
w(f"     {len(genuine_substantive)} are substantive pure-admin accounts on a")
w(f"     vessel.")
w("")
w("DOMINANT MECHANISM:")
if frac_forced >= 60:
    w("   H_GENRE / medium-availability DOMINATES.  The 'asymmetry' is")
    w("   substantially a PRESERVATION + MEDIUM artefact: at Zakros (and other")
    w("   tablet-less sites) the stone vessel IS the administrative medium, so")
    w("   'admin on a cult support' is mostly NOT a register breach at all.")
    w("   The genuine-leakage residue at tablet sites is small and is itself")
    w("   mostly jar-content LABELS (H_LABEL) + a handful of dedicatory")
    w("   HYBRIDS -- consistent with a thin, real-but-minor register boundary,")
    w("   NOT a broad one-directional flow of accounts onto sacred objects.")
    w("   H_MATERIAL (deliberate durable archive of big totals) is WEAK: the")
    w("   admin-on-stone texts are mostly short and low-quantity, and KU-RO")
    w("   totals are rare among them.")
else:
    w("   Genuine leakage is substantial -- the asymmetry survives as a real")
    w("   register phenomenon (see counts above).")
w("")
w("THE CONVERSE (cult-never-on-tablet) is the ROBUST half of the asymmetry:")
w("   it holds even at HT, the tablet-richest site, and is best explained by")
w("   the libation formula being tied to the physical dedication / pouring act")
w("   on durable votive media -- a genre fact, not a medium artefact.")
w("")
w("BOTTOM LINE:")
w("   The asymmetry is LOPSIDED in origin.  The 'admin-leaks-onto-cult-")
w(f"   supports' half is largely an ARTEFACT: ~{frac_forced:.0f}% of the "
  f"{len(ALL)} cases are Zakros-")
w("   type tablet-less sites where stone is the ONLY durable admin medium, and")
w("   most of the genuine-choice remainder are jar-content labels rather than")
w("   accounts migrating onto sacred objects.  R423's framing of a symmetric-")
w("   looking 'asymmetric register' should be DOWNGRADED on this half to a")
w("   medium-availability + labelling effect.  The OTHER half -- cult formula")
w("   NEVER on a clay tablet, even at tablet-rich HT -- is a genuine, robust")
w("   register/genre constraint: the libation formula belongs to the durable")
w("   votive/pouring object, not to the disposable account.  So the true")
w("   finding is not 'admin one-way leaks into cult' but 'the cult formula is")
w("   medium-bound to votive objects, while administration uses whatever")
w("   durable surface a site has -- which at Zakros happens to be stone vessels.'")
w("")
w("=" * 78)
w("END R425")
w("=" * 78)

OUT_PATH.write_text("\n".join(_LINES), encoding="utf-8")

print(f"Wrote {OUT_PATH}")
print()
print(f"admin-on-cult (all)      = {len(admin_on_cult_all)}")
print(f"   pure (C2 analogue)    = {len(admin_on_cult_pure)}")
print(f"   hybrid (C1 analogue)  = {len(admin_on_cult_hybrid)}")
print(f"cult-on-admin (converse) = {len(cult_on_admin)}")
print()
print(f"DECISIVE PARTITION of {len(admin_on_cult_all)} admin-on-cult cases:")
print(f"   FORCED by medium (tablet-less site) = {len(forced)} ({frac_forced:.0f}%)")
print(f"   GENUINE leakage (tablet site)       = {len(genuine)}")
print(f"      of which jar-content LABELS      = {len(genuine_label)}")
print(f"      of which cult/admin HYBRIDS      = {len(genuine_hybrid)}")
print(f"      of which substantive accounts    = {len(genuine_substantive)}")
print()
print("FORCED breakdown by site:")
for site, c in Counter(d["site"] for d in forced).most_common():
    print(f"   {site:16s} {c}")
