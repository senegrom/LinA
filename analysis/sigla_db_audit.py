"""
SigLA Database Audit
====================

Audits the offline mirror of SigLA at E:/OneDrive/Coding/LinA/data/sigla/
against our primary corpus at E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json.

Files inspected:
  - data/sigla/database.js           (OCaml-marshalled binary embedded as JS \\NNN escapes)
  - data/sigla/sigilWeb.bc.js        (js_of_ocaml runtime - not data)
  - data/sigla/document_list.txt     (one inscription ID per line; this is the canonical SigLA index)
  - data/lineara.xyz/inscriptions.json  (1,721 inscriptions - our primary corpus)

The database.js file is *not* JSON. It is the marshalled OCaml heap of the SigLA
web app's internal database (signs and inscriptions). The data is wrapped as a
JavaScript string of \\NNN decimal-byte escapes. We decode those escapes back to
the raw byte stream and extract printable strings; we do NOT attempt to walk the
OCaml block structure (that requires a full Marshal.from_bytes implementation).

Output: analysis/sigla_db_audit_results.txt (UTF-8).
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# ---------- paths -------------------------------------------------------------
BASE        = Path("E:/OneDrive/Coding/LinA")
SIGLA_DIR   = BASE / "data" / "sigla"
DATABASE_JS = SIGLA_DIR / "database.js"
RUNTIME_JS  = SIGLA_DIR / "sigilWeb.bc.js"
DOCLIST     = SIGLA_DIR / "document_list.txt"
PRIMARY     = BASE / "data" / "lineara.xyz" / "inscriptions.json"
OUT         = BASE / "analysis" / "sigla_db_audit_results.txt"


# ---------- helpers -----------------------------------------------------------
def decode_ocaml_escaped_string(text: str) -> bytes:
    """Decode the database.js single-quoted blob to raw bytes.

    The file source uses DOUBLE-backslash byte escapes (\\\\NNN per byte),
    because the OCaml-marshal output passes through two layers of string
    quoting: OCaml's caml_jsbytes_of_string emits \\NNN, and embedding that
    in a JavaScript single-quoted string literal escapes the backslash, so
    the file on disk contains literal "\\\\NNN" (two backslashes + 3 digits)
    per byte. We therefore consume 5 chars per byte: \\\\NNN -> int(NNN).

    We also recognise quoted-character escapes that may appear:
        \\\\\\\\ -> 0x5C, \\\\\" -> 0x22, \\\\' -> 0x27,
        \\\\n -> 0x0A, \\\\t -> 0x09, \\\\r -> 0x0D,
    and a single \\NNN form as a fallback.
    """
    out = bytearray()
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        # Double-backslash byte escape: \\NNN (5 chars: \, \, d, d, d)
        if ch == "\\" and i + 4 < n and text[i + 1] == "\\":
            d1 = text[i + 2]
            if d1.isdigit() and text[i + 3].isdigit() and text[i + 4].isdigit():
                out.append(int(text[i + 2 : i + 5]) & 0xFF)
                i += 5
                continue
            # \\char escapes (other than digit triple)
            nxt2 = text[i + 2]
            if nxt2 == "\\":
                out.append(0x5C); i += 3; continue
            if nxt2 == "n":
                out.append(0x0A); i += 3; continue
            if nxt2 == "t":
                out.append(0x09); i += 3; continue
            if nxt2 == "r":
                out.append(0x0D); i += 3; continue
            if nxt2 == "'":
                out.append(0x27); i += 3; continue
            if nxt2 == '"':
                out.append(0x22); i += 3; continue
            # unknown - emit both backslashes and the next char
            out.append(0x5C); out.append(0x5C); out.append(ord(nxt2) & 0xFF)
            i += 3; continue
        # Single-backslash escape: \NNN or \char
        if ch == "\\" and i + 1 < n:
            nxt = text[i + 1]
            if nxt.isdigit() and i + 3 < n and text[i + 2].isdigit() and text[i + 3].isdigit():
                out.append(int(text[i + 1 : i + 4]) & 0xFF)
                i += 4
                continue
            if nxt == "n":
                out.append(0x0A); i += 2; continue
            if nxt == "t":
                out.append(0x09); i += 2; continue
            if nxt == "r":
                out.append(0x0D); i += 2; continue
            if nxt == "\\":
                out.append(0x5C); i += 2; continue
            if nxt == "'":
                out.append(0x27); i += 2; continue
            if nxt == '"':
                out.append(0x22); i += 2; continue
            out.append(ord(nxt) & 0xFF); i += 2; continue
        # normal char
        out.append(ord(ch) & 0xFF)
        i += 1
    return bytes(out)


def extract_printable_strings(buf: bytes, min_len: int = 3) -> list[str]:
    """Yield runs of printable ASCII bytes (>= min_len)."""
    out = []
    cur = bytearray()
    for b in buf:
        # printable ASCII range, excluding DEL
        if 32 <= b < 127:
            cur.append(b)
        else:
            if len(cur) >= min_len:
                out.append(cur.decode("ascii", errors="replace"))
            cur.clear()
    if len(cur) >= min_len:
        out.append(cur.decode("ascii", errors="replace"))
    return out


# ---------- inscription-id normalisation --------------------------------------
# SigLA document_list uses spaced form, e.g., "HT 1", "HT Wc 3001a", "ARKH 1a",
# "PH Wc <47>". Our primary corpus uses concatenated form "HT1", "ARKH1a", etc.
# We normalise both to a canonical key and keep a back-reference to the original.

_RE_DROP_SPACES = re.compile(r"\s+")
_RE_ANGLE = re.compile(r"<([^>]+)>")
_RE_NONALNUM = re.compile(r"[^A-Za-z0-9]")
_RE_BACKTICK = re.compile(r"^`")


def canon(insc_id: str) -> str:
    s = insc_id.strip()
    # strip a leading backtick used in document_list (e.g., "`KE Wc 2a")
    s = _RE_BACKTICK.sub("", s)
    # html-entity decode of <>
    s = s.replace("&lt;", "<").replace("&gt;", ">")
    # angle brackets denote uncertainty markers; treat the inner number as the id
    s = _RE_ANGLE.sub(r"\1", s)
    # remove all whitespace
    s = _RE_DROP_SPACES.sub("", s)
    # remove all non-alphanumeric (dots, slashes, asterisks, brackets, backticks)
    s = _RE_NONALNUM.sub("", s)
    return s.upper()


# ---------- load primary corpus -----------------------------------------------
def load_primary() -> dict:
    return json.loads(PRIMARY.read_text(encoding="utf-8"))


# ---------- load SigLA document list -----------------------------------------
def load_doclist() -> list[str]:
    text = DOCLIST.read_text(encoding="utf-8")
    return [ln.strip() for ln in text.splitlines() if ln.strip()]


# ---------- inspect database.js -----------------------------------------------
def inspect_database_js() -> dict:
    raw = DATABASE_JS.read_text(encoding="utf-8", errors="replace")
    # Split by /* ... */ comments to identify the two sections.
    # File structure observed:
    #   /* Signs */
    #   var signs = '...';
    #   /* Data */
    #   var <name> = '...';
    info = {"raw_chars": len(raw)}

    # Pull both single-quoted string literals
    # Use non-greedy match between '' that may contain escaped chars
    # We walk manually because the strings are huge.
    quoted_strings = []
    i = 0
    while i < len(raw):
        if raw[i] == "'":
            j = i + 1
            while j < len(raw):
                if raw[j] == "\\":
                    j += 2
                    continue
                if raw[j] == "'":
                    break
                j += 1
            quoted_strings.append(raw[i + 1 : j])
            i = j + 1
        else:
            i += 1
    info["num_quoted_strings"] = len(quoted_strings)

    # Decode each
    decoded = [decode_ocaml_escaped_string(s) for s in quoted_strings]
    info["decoded_lengths"] = [len(d) for d in decoded]

    # Extract printable strings from each blob
    info["sections"] = []
    for idx, blob in enumerate(decoded):
        strs = extract_printable_strings(blob, min_len=3)
        info["sections"].append({
            "idx": idx,
            "byte_length": len(blob),
            "num_printable_runs": len(strs),
            "samples_first": strs[:25],
            "samples_random": strs[len(strs) // 2 : len(strs) // 2 + 25] if strs else [],
            "all_strings": strs,
        })
    return info


# ---------- recognise inscription IDs in printable strings --------------------
# Pattern allows 1-5 letter site code, optional Wc/Wb/Zb subseries, number (with letter suffix)
# Examples we need to catch as they appear in SigLA strings:
#   HT 1, HT 1a, HT Wc 3001, ARKH 1, KH Zb 4, MA 6Aa, PH Wc <47>, ZA 10a
RE_ID_LOOSE = re.compile(
    r"\b(?:`?)([A-Z]{2,5})(?:\s+([A-Z]{1,2}[a-z]?))?\s*<?([0-9]{1,4}[a-z]?(?:\s?(?:bis|ter))?)>?\b"
)


def find_ids_in_strings(strs: list[str]) -> set[str]:
    """Find candidate inscription IDs anywhere in the printable strings."""
    found = set()
    for s in strs:
        for m in RE_ID_LOOSE.finditer(s):
            site, sub, num = m.group(1), m.group(2), m.group(3)
            if sub:
                token = f"{site} {sub} {num}"
            else:
                token = f"{site} {num}"
            found.add(token)
    return found


# ---------- main routine ------------------------------------------------------
def main() -> None:
    lines: list[str] = []
    P = lines.append

    # 1. Load primary corpus
    primary = load_primary()
    primary_ids = set(primary.keys())
    primary_canon = {canon(k): k for k in primary_ids}

    # 2. Load SigLA document_list.txt (canonical SigLA inscription index)
    doclist = load_doclist()
    sigla_canon = {canon(k): k for k in doclist}

    # 3. Inspect database.js (OCaml-marshalled)
    dbinfo = inspect_database_js()

    # Aggregate printable strings across both sections of database.js
    all_strings: list[str] = []
    for sec in dbinfo["sections"]:
        all_strings.extend(sec["all_strings"])
    db_string_count = len(all_strings)
    db_unique_strings = set(all_strings)

    # Search for inscription IDs in the decoded strings
    db_ids_loose = find_ids_in_strings(all_strings)
    db_ids_canon = {canon(t) for t in db_ids_loose}

    # Search for sign IDs of form ABNNN, AB001, A301, A701 etc.
    sign_re = re.compile(r"\bA[B]?\d{3}\b")
    sign_hits = Counter()
    for s in all_strings:
        for m in sign_re.findall(s):
            sign_hits[m] += 1

    # Site-code frequencies in the printable strings (matches "HT", "ARKH", etc.)
    site_re = re.compile(r"\b(HT|ARKH|ZA|ZAK|KH|MA|PH|TY|GO|HS|PYR|SY|PS|KE|TL|PK|SK|VRY|MIK|TRO|PRA|MAU|CHA|MO|RAS|TYL|CR|PE|KN|KO)\b")
    site_hits_db = Counter()
    for s in all_strings:
        for m in site_re.findall(s):
            site_hits_db[m] += 1

    # ---------- Section 1: file inventory --------------------------------------
    P("=" * 78)
    P("SigLA Database Audit")
    P("=" * 78)
    P("")
    P("Files inspected:")
    for f in (DATABASE_JS, RUNTIME_JS, DOCLIST, PRIMARY):
        size = f.stat().st_size
        P(f"  {f.relative_to(BASE)}  ({size:,} bytes)")
    P("")

    # ---------- Section 2: file format diagnosis -------------------------------
    P("-" * 78)
    P("File format diagnosis")
    P("-" * 78)
    P("")
    P("database.js")
    P("  4 lines total. Structure:")
    P("    Line 1: /* Signs */                  (comment)")
    P("    Line 2: var signs = '<long string>'; (OCaml-marshalled signs blob)")
    P("    Line 3: /* Data */                   (comment)")
    P("    Line 4: var <name> = '<long string>';(OCaml-marshalled inscriptions blob)")
    P("  Strings inside are NOT JSON. They are the byte-level output of OCaml's")
    P("  Marshal.to_string, transcoded as decimal byte escapes (\\\\NNN) so they can")
    P("  be embedded in a JavaScript single-quoted string literal. The format")
    P("  contains OCaml block headers, integer tags, double-precision floats,")
    P("  and embedded strings. A full parser would require a port of OCaml's")
    P("  Marshal protocol; stdlib + regex cannot decode the structure.")
    P("")
    P(f"  Quoted strings extracted: {dbinfo['num_quoted_strings']}")
    for i, sec in enumerate(dbinfo['sections']):
        P(f"    Blob {i}: {sec['byte_length']:,} bytes after decoding "
          f"({sec['num_printable_runs']:,} printable runs)")
    P("")
    P("sigilWeb.bc.js")
    P("  81,825 lines. Output of js_of_ocaml 3.11.0. This is the COMPILED")
    P("  RUNTIME of the SigLA web app, not data. It contains the rendering and")
    P("  search logic. We do NOT extract corpus content from this file.")
    P("")
    P("document_list.txt")
    P(f"  {len(doclist):,} non-empty lines, one inscription ID per line.")
    P("  This is the *canonical* SigLA index for cross-referencing.")
    P("")
    P("inscriptions.json (primary corpus)")
    P(f"  {len(primary_ids):,} top-level keys (inscriptions).")
    P("")

    # ---------- Section 3: extracted strings sample ----------------------------
    P("-" * 78)
    P("Sample of printable strings extracted from database.js")
    P("-" * 78)
    P("")
    for i, sec in enumerate(dbinfo['sections']):
        P(f"Blob {i} (byte length {sec['byte_length']:,}):")
        P("  First 25 printable runs:")
        for s in sec['samples_first']:
            P(f"    {s!r}")
        P("  Mid-file 25 printable runs:")
        for s in sec['samples_random']:
            P(f"    {s!r}")
        P("")

    # ---------- Section 4: sign-id frequencies in database.js ------------------
    P("-" * 78)
    P("Sign-id frequencies in database.js (pattern AB\\d{3} / A\\d{3})")
    P("-" * 78)
    P("")
    P(f"Distinct sign codes found: {len(sign_hits)}")
    P("Top 30 sign codes by occurrence count in decoded strings:")
    for sign, ct in sign_hits.most_common(30):
        P(f"  {sign:>6}   {ct:>5}")
    P("")
    P("Note: counts here reflect raw appearances of the literal token in the")
    P("OCaml byte stream. They are *not* corpus sign frequencies because the")
    P("OCaml structure (block headers, repeated tags, etc.) inflates counts.")
    P("")

    # ---------- Section 5: site-code frequencies in database.js ----------------
    P("-" * 78)
    P("Site-code frequencies in database.js")
    P("-" * 78)
    P("")
    P("Distinct site codes detected: " + str(len(site_hits_db)))
    for site, ct in site_hits_db.most_common():
        P(f"  {site:>6}   {ct:>5}")
    P("")

    # ---------- Section 6: cross-reference of inscription IDs ------------------
    P("-" * 78)
    P("Cross-reference: SigLA document_list  vs  primary corpus (inscriptions.json)")
    P("-" * 78)
    P("")

    # Build sets via canonical form
    sigla_keys = set(sigla_canon.keys())
    primary_keys = set(primary_canon.keys())

    in_sigla_not_primary = sigla_keys - primary_keys
    in_primary_not_sigla = primary_keys - sigla_keys
    in_both             = sigla_keys & primary_keys

    P(f"  SigLA document_list size:                 {len(sigla_keys):,}")
    P(f"  Primary corpus size:                      {len(primary_keys):,}")
    P(f"  In both (canonical-id match):             {len(in_both):,}")
    P(f"  In SigLA but NOT in primary corpus:       {len(in_sigla_not_primary):,}")
    P(f"  In primary corpus but NOT in SigLA:       {len(in_primary_not_sigla):,}")
    P("")

    # Show the SigLA-only inscriptions in full
    P("SigLA-only inscriptions (NOT in our primary corpus):")
    if in_sigla_not_primary:
        for k in sorted(in_sigla_not_primary):
            P(f"    {sigla_canon[k]}")
    else:
        P("    (none)")
    P("")

    # Show a sample of primary-only inscriptions
    P(f"Primary-corpus-only inscriptions (NOT in SigLA), first 80 by canonical id:")
    primary_only_sorted = sorted(in_primary_not_sigla)
    for k in primary_only_sorted[:80]:
        P(f"    {primary_canon[k]}")
    if len(primary_only_sorted) > 80:
        P(f"    ... and {len(primary_only_sorted) - 80} more.")
    P("")

    # Site-code breakdown of primary-only set
    pc_site_re = re.compile(r"^([A-Z]+)")
    by_site = Counter()
    for k in primary_only_sorted:
        m = pc_site_re.match(k)
        if m:
            by_site[m.group(1)] += 1
    P("Primary-only set by leading site-code prefix:")
    for site, ct in by_site.most_common():
        P(f"    {site:<10} {ct}")
    P("")

    # ---------- Section 7: search database.js for primary IDs that are not in SigLA list -
    P("-" * 78)
    P("Did the OCaml database.js contain primary-only IDs that the doc_list omitted?")
    P("-" * 78)
    P("")
    # Build a haystack of all decoded strings; lower memory by joining once.
    haystack = "\n".join(all_strings)

    # For each primary-only ID, search for the spaced-form variant in haystack.
    # We split the canonical id back into a likely spaced form using the site prefix.
    def to_spaced(canonical: str) -> list[str]:
        """Generate plausible spaced forms a SigLA-internal string might use."""
        m = re.match(r"^([A-Z]+)([0-9].*)$", canonical)
        if not m:
            return [canonical]
        site, rest = m.group(1), m.group(2)
        # Detect Wc/Wb/Zb/Za/Zg sub-prefix in the original primary key
        # The canonical form has stripped spaces, so we cannot recover sub-prefix
        # from canonical alone; fall back to spaced and underscored forms.
        return [f"{site} {rest}", f"{site}{rest}", f"{site}_{rest}"]

    found_in_db_only_via_string_search = []
    for k in primary_only_sorted:
        orig = primary_canon[k]
        for variant in to_spaced(k):
            if variant in haystack:
                found_in_db_only_via_string_search.append((orig, variant))
                break
    P(f"  Primary-only inscriptions whose ID literal appears in database.js: "
      f"{len(found_in_db_only_via_string_search)}")
    if found_in_db_only_via_string_search:
        P("  (sample of first 30):")
        for orig, variant in found_in_db_only_via_string_search[:30]:
            P(f"    primary={orig}   match-string={variant!r}")
    P("")

    # ---------- Section 8: inverse search - SigLA-only IDs in our other lineara.xyz aliases ---
    P("-" * 78)
    P("Are SigLA-only IDs hidden in primary corpus 'names' aliases?")
    P("-" * 78)
    P("")
    # Build map of all aliases in primary corpus
    primary_alias_to_key = {}
    for k, v in primary.items():
        names = v.get("names") or []
        if not isinstance(names, list):
            names = [names]
        for nm in names:
            primary_alias_to_key.setdefault(canon(str(nm)), k)
        primary_alias_to_key.setdefault(canon(k), k)

    truly_missing = []
    for k in sorted(in_sigla_not_primary):
        if k in primary_alias_to_key:
            continue
        truly_missing.append(sigla_canon[k])
    P(f"  After resolving aliases, SigLA-only IDs not in primary by *any* name: "
      f"{len(truly_missing)}")
    for orig in truly_missing:
        P(f"    {orig}")
    P("")

    # ---------- Section 9: scribal hand / extra fields available in primary ----
    P("-" * 78)
    P("Inventory of metadata fields in primary corpus")
    P("-" * 78)
    P("")
    field_counts = Counter()
    for k, v in primary.items():
        if isinstance(v, dict):
            for fk in v.keys():
                field_counts[fk] += 1
    P("Field   present-in-N-records")
    for fk, ct in field_counts.most_common():
        P(f"  {fk:<25} {ct:,}")
    P("")
    # Scribe coverage
    scribed = sum(1 for v in primary.values() if isinstance(v, dict) and v.get("scribe"))
    P(f"  Records with non-empty 'scribe' field: {scribed:,}")
    distinct_scribes = sorted({v["scribe"] for v in primary.values()
                               if isinstance(v, dict) and v.get("scribe")})
    P(f"  Distinct scribe labels: {len(distinct_scribes)}")
    for sn in distinct_scribes[:30]:
        P(f"    {sn}")
    if len(distinct_scribes) > 30:
        P(f"    ... and {len(distinct_scribes) - 30} more.")
    P("")

    # ---------- Section 10: Are there fields SigLA exposes that we lack? ------
    P("-" * 78)
    P("SigLA-specific metadata (PRESENT in SigLA, ABSENT from primary corpus)")
    P("-" * 78)
    P("")
    # Now that the decoder works, we can pull richer fields out of Blob 1.
    # The OCaml blob stores per-inscription metadata as printable runs in a
    # consistent order. We can scan all_strings for distinctive patterns:
    #
    #   GORILA URLs:   "https://cefael.efa.gr/detail.php?..."
    #   CMS sealings:  "CMS II,6 no. 11", "CMS V Suppl. 1A no. 56"
    #   Iconography:   free-text descriptions of seal-impression scenes
    #   Sign-position indices: tokens like "PH 31a/17", "KH 5/22" pairing
    #     each AB sign with the inscription+position where it occurs.

    url_pat = re.compile(r"https?://[^\s'\"@]+")
    cms_pat = re.compile(r"\bCMS\s+[IVX]+[A-Za-z, ]*\s*no\.\s*\d+\b", re.IGNORECASE)
    sign_position_pat = re.compile(r"^[A-Z]{2,5}(?:\s+[A-Z][a-z])?\s+[0-9]{1,4}[a-z]?(?:\+\d+)?(?:/[0-9]+)+$")
    sign_token_pat = re.compile(r"^\*?[0-9]+[a-z]*(?:\+(?:\*?[0-9]+[a-z]*|\[\?\]))*$")
    # Iconography descriptions are free-text and tricky; flag as anything
    # >=15 chars that has spaces and is not a URL / not just signs.
    icon_min_len = 15

    urls = {s for s in all_strings for m in url_pat.findall(s)}
    urls = sorted({m.group(0) for s in all_strings for m in [url_pat.search(s)] if m})
    cms_refs = sorted({m.group(0) for s in all_strings for m in [cms_pat.search(s)] if m})
    sign_positions = sorted({s.strip() for s in all_strings if sign_position_pat.search(s.strip())})
    iconography = []
    for s in all_strings:
        s2 = s.strip()
        if len(s2) >= icon_min_len and " " in s2 \
           and not url_pat.search(s2) \
           and not cms_pat.search(s2) \
           and not sign_position_pat.search(s2) \
           and not s2.startswith("@"):
            iconography.append(s2)
    iconography = sorted(set(iconography))

    P(f"  GORILA / cefael URLs found:        {len(urls)}")
    P(f"  CMS sealing references found:      {len(cms_refs)}")
    P(f"  sign-position index entries found: {len(sign_positions)}")
    P(f"  iconography/freetext entries:      {len(iconography)}")
    P("")
    P("Sample GORILA URLs (first 5):")
    for u in urls[:5]:
        P(f"    {u}")
    P("")
    P("Sample CMS sealing references (first 30):")
    for c in cms_refs[:30]:
        P(f"    {c}")
    P("")
    P("Sample sign-position entries (first 30):")
    for sp in sign_positions[:30]:
        P(f"    {sp}")
    P("")
    P("Sample iconography descriptions (first 30):")
    for ic in iconography[:30]:
        P(f"    {ic}")
    P("")
    P("These four metadata classes are all NOVEL relative to our primary")
    P("inscriptions.json, which lacks: the cefael.efa.gr URL field, the CMS")
    P("seal-corpus cross-references, an explicit sign-position index, and")
    P("free-text iconographic descriptions for sealings. If any of our")
    P("downstream analyses (especially the seal/iconography/peak-sanctuary")
    P("modules) would benefit from these, the offline SigLA mirror is the")
    P("authoritative source - subject to porting an OCaml Marshal decoder")
    P("for a clean per-inscription mapping.")
    P("")

    # ---------- Section 11: transliteration divergences -----------------------
    P("-" * 78)
    P("Transliteration divergences (SigLA vs primary)")
    P("-" * 78)
    P("")
    P("NOTE: The OCaml database.js stores inscriptions as binary OCaml blocks,")
    P("not as standalone strings. Stdlib cannot reliably reconstruct each")
    P("inscription's transliteration from the byte stream without porting the")
    P("OCaml Marshal protocol. We therefore cannot do an inscription-by-inscription")
    P("transliteration diff between the two sources from this file.")
    P("")
    P("We CAN compare ID coverage (sections above) and detect whether SigLA")
    P("exposes a SUPERSET of inscriptions - which is the operational question.")
    P("")

    # ---------- Section 12: Honest summary ------------------------------------
    P("=" * 78)
    P("Honest summary")
    P("=" * 78)
    P("")
    P(f"  Primary corpus (lineara.xyz):    {len(primary_ids):,} inscriptions")
    P(f"  SigLA document_list:             {len(doclist):,} inscriptions")
    P(f"  Overlap (canonical-id match):    {len(in_both):,}")
    P(f"  SigLA-only:                      {len(in_sigla_not_primary):,}")
    P(f"  Primary-only:                    {len(in_primary_not_sigla):,}")
    P(f"  SigLA-only after alias-resolve:  {len(truly_missing):,}")
    P("")
    if len(truly_missing) == 0:
        P("  CONCLUSION:  SigLA's document_list is a STRICT SUBSET of our primary")
        P("  corpus by inscription identifier. The primary corpus contains")
        P(f"  {len(in_primary_not_sigla):,} inscriptions absent from SigLA's index.")
        P("  Therefore SigLA does NOT add new corpus material at the inscription-")
        P("  identifier level; it would only add value as an alternative reading")
        P("  source for inscriptions we already have.")
    else:
        P("  CONCLUSION:  SigLA's document_list contains the following inscriptions")
        P("  that are NOT present (under any alias) in our primary corpus:")
        for orig in truly_missing:
            P(f"    {orig}")
        P("  These warrant follow-up to retrieve their transliterations.")
    P("")
    P("  Caveat: the OCaml-marshalled database.js MAY contain reading variants")
    P("  for inscriptions that DO overlap with our corpus. A full diff requires")
    P("  porting OCaml's Marshal protocol or scraping the live SigLA web app.")
    P("  This is a known limitation, not a refutation of the offline mirror.")
    P("")

    # Write output
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
