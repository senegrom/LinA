"""Probe: confirm r446 classify_token + PN-score for the 14 targets, and that
the r446 harvest counts them (subscript-normalised they must match the brief)."""
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path("E:/OneDrive/Coding/LinA/analysis")))

import r446_lexical_core_enumeration as R446  # noqa: E402

corpus = R446.load_corpus()
freq, recs, type_sites, type_cooc = R446.harvest(corpus)
ctx = R446.build_admin_ctx(recs)

sign_freq = R446.sign_corpus_freq(freq)
total_signs = sum(sign_freq.values())
bg_freq = R446.corpus_bigram_freq(freq)
total_bg = sum(bg_freq.values())

# The harvest keys are the RAW transliterations (with subscripts). Map each
# target to whatever raw key(s) the harvest produced.
TARGETS = ["I-RA2", "A-SE", "JA-SA", "*324-DI-RA", "PA-DE", "U-*325-ZA",
           "U-*34-SI", "PA3-NI-NA", "TE-TU", "TE-RI", "RE-ZA", "A-RA",
           "A-RI", "SI-PI-KI"]


def find_keys(t):
    nt = R446.norm(t)
    return [k for k in freq if R446.norm(k) == nt]


print(f"{'target':<14}{'rawkeys':<26}{'cnt':>4}{'cls':>16}{'pn':>8}{'reg':>5}")
for t in TARGETS:
    keys = find_keys(t)
    tot = sum(freq[k] for k in keys)
    cls = ",".join(sorted(set(R446.classify_token(k) for k in keys)))
    # pn-score on the primary (most frequent) raw key
    if keys:
        pk = max(keys, key=lambda k: freq[k])
        pn = R446.pn_score_suffixfree(pk, sign_freq, total_signs, bg_freq,
                                      total_bg, freq.get(pk, 0))
        reg = ("a" if ctx[pk]["admin"] else "") + ("c" if ctx[pk]["cult"] else "")
        nsign = R446.count_signs(pk)
    else:
        pn, reg, nsign = float("nan"), "", 0
    print(f"{t:<14}{str(keys)[:24]:<26}{tot:>4}{cls:>16}{pn:>8.2f}{reg:>5}  signs={nsign}")

# Also: is each present in r446's recurring/lexical-core/opaque lists?
print()
recurring = [t for t, c in freq.items() if c >= 3]
print("total recurring (>=3):", len(recurring))
for t in TARGETS:
    keys = find_keys(t)
    rec_in = any(freq[k] >= 3 for k in keys)
    print(f"  {t:<14} in-recurring={rec_in}")
