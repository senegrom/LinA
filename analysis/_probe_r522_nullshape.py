"""Probe 3 for R522: nail the null explanation + set up the formal null model.

  1. Confirm the bare-syllabogram openers are single-sign SEALING tags:
     cross-tab opener-token x (support, is-single-token-doc).
  2. Among ACCOUNT supports only (Tablet/Lames/3-sided bar), recompute opener
     frequencies -- a calendar would live on accounts, not on sealings.  See if
     any non-numeric, non-logogram opener recurs across many ACCOUNT docs.
  3. Build the null-model machinery: for a candidate token of frequency f, what
     fraction of its occurrences fall in the document-INITIAL slot, vs the
     null expectation if its positions were random?  (date-slot concentration)
     Prototype it here on a couple of tokens.

Stdlib only.  Python 3.14.
"""
from __future__ import annotations

import collections
import json
import random
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.loads(open(CORPUS, encoding="utf-8").read())

DIVIDER = "\U00010101"
RULE = "—"
DAMAGE = "\U0001076b"
WS_SEP = {"", "\n", DIVIDER, RULE, "–", "·", "・", "[", "]", "?", ":", "|",
          "\U00010100", "\U00010102", DAMAGE}

ACCOUNT_SUPPORTS = {"Tablet", "Lames (short thin tablet)", "3-sided bar"}


def seq_of(v):
    tw = [str(t).strip() for t in (v.get("transliteratedWords") or [])]
    return [t for t in tw if t and t not in WS_SEP]


# 1. single-sign sealing check
print("=== Are bare-syllabogram openers single-sign sealing tags? ===")
CANDS = ["KA", "KU", "SI", "RO", "ZE", "TE", "TA", "*301"]
for cand in CANDS:
    n_head = 0
    n_single = 0          # whole doc is just this one token
    n_nodule = 0
    for tid, v in data.items():
        if not isinstance(v, dict):
            continue
        seq = seq_of(v)
        if seq and seq[0] == cand:
            n_head += 1
            if len(seq) == 1:
                n_single += 1
            if (v.get("support") or "").strip() == "Nodule":
                n_nodule += 1
    print("  %-7s heads=%-4d  single-token-doc=%-4d  on-Nodule=%-4d"
          % (cand, n_head, n_single, n_nodule))
print()

# 2. account-only openers
print("=== Openers on ACCOUNT supports only (Tablet/Lames/bar) ===")
acc_open = collections.Counter()
acc_n = 0
for tid, v in data.items():
    if not isinstance(v, dict):
        continue
    if (v.get("support") or "").strip() not in ACCOUNT_SUPPORTS:
        continue
    acc_n += 1
    seq = seq_of(v)
    if seq:
        acc_open[seq[0]] += 1
print("  account docs:", acc_n)
for t, c in acc_open.most_common(25):
    print("    %-22s opens %d account docs" % (repr(t), c))
print()

# 3. date-slot concentration null prototype
print("=== date-slot concentration null (prototype on a few tokens) ===")
# Gather, per token, list of (position_index, doc_length) over all account+all docs.
# Observed: fraction of occurrences in slot 0.  Null: simulate by placing each
# occurrence at a uniformly random position in a doc drawn from the empirical
# doc-length distribution for docs that contain the token.
rng = random.Random(522)
positions = collections.defaultdict(list)   # token -> list of (pos, doclen)
doclens = []
for tid, v in data.items():
    if not isinstance(v, dict):
        continue
    seq = seq_of(v)
    if not seq:
        continue
    doclens.append(len(seq))
    for i, t in enumerate(seq):
        positions[t].append((i, len(seq)))


def slot0_concentration(tok, n_sim=20000):
    occ = positions.get(tok, [])
    n = len(occ)
    if n == 0:
        return None
    obs = sum(1 for (i, L) in occ if i == 0)
    obs_frac = obs / n
    # null: for each occurrence, pick a random position 0..L-1 in its own doc
    ge = 0
    sim_fracs = []
    for _ in range(n_sim):
        s = 0
        for (i, L) in occ:
            if rng.randrange(L) == 0:
                s += 1
        sim_fracs.append(s)
        if s >= obs:
            ge += 1
    p = (ge + 1) / (n_sim + 1)
    null_mean = sum(sim_fracs) / len(sim_fracs)
    return n, obs, obs_frac, null_mean / n, p


for tok in ["KU-RO", "*301", "KA", "A-TA-I-*301-WA-JA", "VIN", "GRA"]:
    r = slot0_concentration(tok, n_sim=5000)
    if r is None:
        print("  %-22s : not attested" % repr(tok))
        continue
    n, obs, of, nf, p = r
    print("  %-22s n=%-4d obs_slot0=%-4d obs_frac=%.3f null_frac=%.3f p(>=obs)=%.4f"
          % (repr(tok), n, obs, of, nf, p))
