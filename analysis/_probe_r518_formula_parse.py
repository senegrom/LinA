#!/usr/bin/env python3
r"""Probe for R518: how does R421's parser/matcher handle the LIBATION formula
words?  In particular:
  - which formula words are FULLY READABLE under the LB transfer (so a phonetic
    theonym/liturgical reading CAN even be proposed), and which contain a
    NON-SHARED sign (*301, *307, *321, *325) or a TRANSFER-UNCERTAIN sign
    (PU2/PA3/RA2) -- the *301/subscript guard the brief demands;
  - the corpus frequency + sites of each (attestation);
  - the proposed LB reading + CV-skeleton where readable.
Reuse R421 verbatim.  Stdlib only.
"""
import io
import sys
import importlib.util

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

spec = importlib.util.spec_from_file_location(
    "r421", "E:/OneDrive/Coding/LinA/analysis/r421_linb_value_transfer_audit.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

corpus = m.load_corpus()
freq, sites, supports = m.extract_tokens(corpus)

# The libation-formula words + their attested variants (from R462 SLOTS /
# the _probe_libation_set enumeration).
FORMULA = [
    # deity vocative (JA-SA-SA-RA-ME family) -- the classic theonym candidate
    "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME", "JA-SA-SA-RA-MA",
    "JA-SA-SA-RA", "A-SA-SA-RA",
    # opener / invocation (carries *301 -- NON-SHARED)
    "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E", "A-NA-TI-*301-WA-JA",
    "JA-TA-I-*301-U-JA", "TA-NA-I-*301-U-TI-NU", "TA-NA-I-*301-TI", "*301-WA",
    # toponym/theonym dedicand (Dikte/Ida)
    "JA-DI-KI-TU", "JA-DI-KI-TE", "A-DI-KI-TE", "I-DA-A", "I-DA-MI",
    "I-DA-MA-TE", "DA-MA-TE",
    # predicate
    "U-NA-KA-NA-SI", "U-NA-KA-NA", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-NA-TI",
    # petition
    "I-PI-NA-MA", "I-PI-NA-MI-NA",
    # close
    "SI-RU-TE", "SI-RU", "TA-NA-RA-TE-U-TI-NU",
    # PU2-bearing dedicand variants (subscript guard)
    "DU-PU2-RE", "PU2-RE", "JA-DI-KI-TE-TE-DU-PU2-RE",
]

print("=== libation formula words: parse status under the LB transfer ===")
print(f"{'token':32s} {'parse':6s} {'status':8s} {'freq':>4s} {'nsite':>5s}  reading")
for tok in FORMULA:
    norm = m.normalize_token(tok)
    signs = m.split_signs(norm)
    f = freq.get("-".join(signs) if signs else tok, 0)
    # try the token both as raw and as normalised key
    fkey = freq.get(tok, 0)
    if signs is None:
        print(f"{tok:32s} {'NONE':6s} {'PARTIAL*':8s} {fkey:>4d} {'-':>5s}  "
              f"(contains * logogram or non-syllabic sign -> NOT readable)")
        continue
    st = m.token_signs_status(signs)
    rdg = m.read_token(signs)
    key = "-".join(signs)
    f = freq.get(key, 0)
    nsite = len(sites.get(key, []))
    print(f"{tok:32s} {'ok':6s} {st:8s} {f:>4d} {nsite:>5d}  /{rdg}/")

print("\n=== exact corpus keys + freq + sites for the readable formula words ===")
for tok in FORMULA:
    signs = m.split_signs(m.normalize_token(tok))
    if signs is None:
        continue
    key = "-".join(signs)
    if key in freq:
        print(f"  {key:24s} f={freq[key]:2d} sites={sorted(sites.get(key,[]))}")

print("\n=== which signs in each formula word are NON-SHARED / UNCERTAIN? ===")
for tok in FORMULA:
    # split on hyphens manually to see EACH sign even if split_signs rejects
    norm = m.normalize_token(tok)
    parts = [p for p in norm.split("-") if p]
    tags = []
    for p in parts:
        if p.startswith("*"):
            tags.append(f"{p}=LOGOGRAM/NON-SHARED")
        elif p in m.STRICT_SECURE:
            tags.append(f"{p}=secure")
        elif p in m.UNCERTAIN_VALUES:
            tags.append(f"{p}=UNCERTAIN")
        elif p in m.SHARED_SIGNS:
            tags.append(f"{p}=shared")
        else:
            tags.append(f"{p}=NON-SHARED")
    print(f"  {tok:32s} {tags}")
