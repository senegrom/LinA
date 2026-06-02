"""Probe: compute R432 PN-scores + R444 threshold for the recurring stratum,
and flag single-sign / bare-logogram contaminants."""
from __future__ import annotations
import json, math, statistics, sys
from collections import Counter
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, str(Path("E:/OneDrive/Coding/LinA/analysis")))
import importlib.util
spec = importlib.util.spec_from_file_location(
    "r444", "E:/OneDrive/Coding/LinA/analysis/r444_onomastic_fraction_estimate.py")
r444 = importlib.util.module_from_spec(spec)
# prevent r444 main() from running
spec.loader.exec_module(r444)

corpus = r444.load_corpus()
freq, inscription_recs, logogram_types = r444.harvest(corpus)
ctx_tags = r444.build_admin_ctx(inscription_recs)

sign_freq = r444.sign_corpus_freq(freq)
total_signs = sum(sign_freq.values())
bg_freq = r444.corpus_bigram_freq(freq)
total_bg = sum(bg_freq.values())


def score(tok):
    return r444.pn_score_suffixfree(tok, sign_freq, total_signs, bg_freq,
                                    total_bg, freq.get(tok, 0))


recurring = sorted([t for t, c in freq.items() if c >= 3], key=lambda t: -freq[t])

# bare-logogram heads that leak into "syllabic" (all-upper, no * or +)
BARE_LOGOS = {"GRA", "VIN", "CYP", "OLIV", "OLE", "CAP", "VIR", "MUL", "FIC",
              "VAS", "BOS", "OVIS", "SUS", "EQU", "HIDE", "AROM", "TELA",
              "GRA-S", "L"}

print("recurring types with PN-score, sign-count, register:")
print(f"{'type':<24}{'cnt':>4}{'nsig':>5}{'pn_score':>10}  flags")
n_single = n_bare = 0
for t in recurring:
    sg = r444.token_to_signs(t)
    nsig = len(sg)
    flags = []
    if nsig == 1:
        flags.append("SINGLE")
        if t in BARE_LOGOS or (t.isupper() and t.isalpha() and len(t) >= 2):
            flags.append("BARELOGO")
            n_bare += 1
        else:
            n_single += 1
    tags = ctx_tags[t]
    reg = []
    if tags["admin"]:
        reg.append("adm")
    if tags["cult"]:
        reg.append("cult")
    print(f"{t:<24}{freq[t]:>4}{nsig:>5}{score(t):>10.3f}  {','.join(flags+reg)}")

print()
print(f"single-sign types in recurring: {sum(1 for t in recurring if len(r444.token_to_signs(t))==1)}")
print(f"  of which bare-logo-like: {n_bare}")
print(f"multi-sign recurring types: {sum(1 for t in recurring if len(r444.token_to_signs(t))>=2)}")

# what is the R444 threshold?
# reproduce labelled set quickly
SUFFIX = r444.SUFFIX_SIGNS_ALL
CULT = r444.CULT_TOKENS
CHANC = {"KU-RO", "KI-RO", "SA-RA2", "SA-RA₂", "PO-TO-KU-RO", "KU-PA3-NU"}
hapax = sorted([t for t, c in freq.items() if c == 1])
hapax_admin = [t for t in hapax if ctx_tags[t]["admin"]]
pos_tokens = []
for t in hapax_admin:
    last = r444.token_to_signs(t)[-1] if r444.token_to_signs(t) else ""
    if last not in SUFFIX and t not in CULT:
        pos_tokens.append(t)
neg_tokens = []
for t in recurring:
    last = r444.token_to_signs(t)[-1] if r444.token_to_signs(t) else ""
    if (last in SUFFIX) or (t in CULT) or (t in CHANC):
        neg_tokens.append(t)
pos_scores = sorted(score(t) for t in pos_tokens)
neg_scores = sorted(score(t) for t in neg_tokens)
all_scored = [(s, 1) for s in pos_scores] + [(s, 0) for s in neg_scores]
thresholds = sorted({s for s, _ in all_scored})
best = (-1.0, None, 0.0, 0.0)
for th in thresholds:
    tp = sum(1 for s, y in all_scored if s >= th and y == 1)
    fn = sum(1 for s, y in all_scored if s < th and y == 1)
    tn = sum(1 for s, y in all_scored if s < th and y == 0)
    fp = sum(1 for s, y in all_scored if s >= th and y == 0)
    tpr_ = tp / (tp + fn) if (tp + fn) else 0.0
    tnr_ = tn / (tn + fp) if (tn + fp) else 0.0
    bal = 0.5 * (tpr_ + tnr_)
    if bal > best[0]:
        best = (bal, th, tpr_, tnr_)
print()
print(f"R444 balanced-acc threshold = {best[1]:.3f}  (R434=12.840)")
print(f"  TPR={best[2]:.3f} TNR={best[3]:.3f}")
print(f"labelled POS={len(pos_scores)} NEG={len(neg_scores)}")
# how many recurring multi-sign score PN-like at threshold?
thr = best[1]
multi = [t for t in recurring if len(r444.token_to_signs(t)) >= 2]
pn_like = [t for t in multi if score(t) >= thr]
print(f"recurring MULTI-sign: {len(multi)};  PN-like (>=thr): {len(pn_like)}")
print("  PN-like multi-sign recurring:", ", ".join(sorted(pn_like, key=lambda t:-freq[t])))
