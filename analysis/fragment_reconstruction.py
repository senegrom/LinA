"""
Fragment reconstruction for the Linear A corpus.

Many tablets carry damage markers (𐝫, U+1076B) where one or more signs are
missing or unreadable.  This script attempts to reconstruct what those signs
might have been by pattern-matching the surrounding context against intact
attestations elsewhere in the corpus.

Strategy
========

Two kinds of reconstruction are attempted:

  (1) **Intra-word**:  a word like "KU-?-RA" (one or more damaged signs
      inside an otherwise readable word) is matched against every intact
      word in the corpus that fits the same visible-sign pattern, with the
      damaged position(s) treated as wildcards.

  (2) **Bigram / formulaic**:  a fully damaged token whose preceding /
      following words are known (e.g. "SA-SA-RA-ME ... I-NA-JA-PA-QA")
      is filled in from the bigram index — what other word is most often
      sandwiched between those two neighbours?

Each candidate carries a confidence score (uniqueness of the match plus
attestation count) and a short citation of the supporting evidence.  A
self-validation pass hides random signs in intact words and measures
reconstruction accuracy as a sanity check.

Inputs
------
  data/lineara.xyz/inscriptions.json   (1721 inscriptions)
  analysis/indexes/word_index.json     (word -> [(id, position), ...])
  analysis/indexes/bigram_index.json   (bigram -> [ids])
  analysis/indexes/sign_index.json     (sign -> [contexts])
  analysis/indexes/inscription_index.json
  analysis/indexes/stats.json

Output
------
  analysis/fragment_reconstruction_results.txt
"""

from __future__ import annotations

import io
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# Ensure UTF-8 stdout so any debug printing handles Linear A code points.
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path("E:/OneDrive/Coding/LinA")
CORPUS = ROOT / "data" / "lineara.xyz" / "inscriptions.json"
INDEX_DIR = ROOT / "analysis" / "indexes"
RESULTS = ROOT / "analysis" / "fragment_reconstruction_results.txt"

# ---------------------------------------------------------------------------
# Marker constants
# ---------------------------------------------------------------------------
DAMAGE = "\U0001076B"   # 𐝫  damage / missing sign
WORDDIV = "\U00010101"  # 𐄁  word divider
NEWLINE = "\n"

# In a transliteration, a damaged sign is rendered as the bare DAMAGE char.
# A damaged *word* boundary may also show up as a token consisting only of
# DAMAGE.  We will write reconstructions in textual form using "?" for the
# missing sign so the report is grep-friendly.

WILD = "?"


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------
def load_corpus() -> dict:
    with open(CORPUS, "r", encoding="utf-8") as f:
        return json.load(f)


def load_index(name: str) -> dict | list:
    with open(INDEX_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Token classification
# ---------------------------------------------------------------------------
LOGOGRAMS = {
    "GRA", "OLE", "VIN", "NI", "CYP", "OLIV", "VIR", "OVIS", "CAP",
    "BOS", "SUS", "TELA", "HIDE", "AROM", "GAL", "LANA", "VAS",
    "FIC", "AES", "AUR", "ARG", "COR", "HORD", "LUNA", "SOL", "EQU",
    "FIG",
}
SEPS = {NEWLINE, "—", "–", WORDDIV, ""}

NUM_RE = re.compile(r"^[\d°-¹⁰-₟¼½¾⅓⅔⅛⅜⅝⅞.,\s/⁄]+$")


def is_separator(t: str) -> bool:
    return t is None or t in SEPS or t.strip() == ""


def is_number(t: str) -> bool:
    if not t:
        return False
    s = t.strip()
    if not s:
        return False
    if re.match(r"^\d+$", s):
        return True
    return bool(NUM_RE.match(s))


def is_logogram(t: str) -> bool:
    if not t:
        return False
    base = t.split("+")[0].split("(")[0]
    return base in LOGOGRAMS or t.startswith("*") or "VAS" in t


def is_pure_damage(t: str) -> bool:
    """Token consisting only of damage markers."""
    if not t:
        return False
    return all(c == DAMAGE for c in t)


def has_damage(t: str) -> bool:
    return isinstance(t, str) and DAMAGE in t


def split_syllables(t: str, sign2syl: dict[str, str] | None = None) -> list[str]:
    """Split a transliteration like "KU-PA3-NU" into ['KU','PA3','NU'].

    Some damaged tokens in the corpus appear as raw Linear A code points
    (because the editors had no syllabic restoration) - e.g. ``\U00010749
    \U0001074B\U0001076B``.  In that case every character is a separate
    sign and we use *sign2syl* to look up its syllabic name.  An unknown
    sign maps to ``?`` so the slot is treated as a wildcard, which
    lets the rest of the (visible!) signs still drive the search.

    A bare damage character is treated as a single 'syllable' = '?'.
    """
    if not t:
        return []

    # Heuristic: a "raw-sign" token has no ASCII letters/digits and no '-';
    # everything is in the Linear A or damage block.
    has_dash = "-" in t
    has_ascii_letter = any("A" <= c <= "Z" or "a" <= c <= "z" or c.isdigit()
                           for c in t)

    if not has_dash and not has_ascii_letter:
        # Raw-sign mode: each char is a sign.
        out = []
        for c in t:
            if c == DAMAGE:
                out.append(WILD)
            elif sign2syl is not None and c in sign2syl:
                out.append(sign2syl[c])
            else:
                # Unknown sign — treat as a wildcard so visible signs still drive
                # the match.  We tag with a marker so callers can know.
                out.append(WILD)
        return out

    # Mixed / dashed mode (the usual case).
    out: list[str] = []
    for chunk in t.split("-"):
        if not chunk:
            continue
        if all(c == DAMAGE for c in chunk):
            out.extend([WILD] * len(chunk))
        elif DAMAGE in chunk:
            # Damage embedded amongst readable signs without a hyphen.
            for c in chunk:
                if c == DAMAGE:
                    out.append(WILD)
                elif sign2syl is not None and c in sign2syl:
                    out.append(sign2syl[c])
                else:
                    out.append(c)
        else:
            out.append(chunk)
    return out


# ---------------------------------------------------------------------------
# Sign -> syllable mapping (from intact alignments)
# ---------------------------------------------------------------------------
def derive_sign_syllable_map(corpus: dict) -> dict[str, str]:
    counts: dict[str, Counter] = defaultdict(Counter)
    for insc in corpus.values():
        ws = insc.get("words", [])
        ts = insc.get("transliteratedWords", [])
        if len(ws) != len(ts):
            continue
        for w, t in zip(ws, ts):
            if not isinstance(w, str) or not isinstance(t, str):
                continue
            if has_damage(w) or has_damage(t):
                continue
            if is_separator(w) or is_separator(t):
                continue
            if is_number(t) or is_logogram(t):
                continue
            # Skip transliterations that look like prose translations or
            # fractions — only accept dash-separated ASCII-letter syllable
            # forms (with optional subscript numerals).
            if not re.match(
                r"^[A-Z][A-Z0-9₀-₉]*(?:-[A-Z*][A-Z0-9*₀-₉]*)*$", t):
                # Single-syllable words: also accept "A", "U" etc.
                if not re.match(r"^[A-Z][A-Z0-9₀-₉]*$", t):
                    continue
            syls = split_syllables(t)
            signs = list(w)
            if len(syls) != len(signs):
                continue
            for s, sy in zip(signs, syls):
                counts[s][sy] += 1
    return {s: c.most_common(1)[0][0] for s, c in counts.items()}


# ---------------------------------------------------------------------------
# Reconstruction helpers
# ---------------------------------------------------------------------------
def normalise_syl(s: str) -> str:
    """Normalise a syllable for matching.

    The file uses Unicode subscripts (PA₃, RA₂, JA₂) but our derived
    sign->syllable map may contain either form.  Squash both into one form.
    """
    if not s:
        return s
    return (s.replace("₀", "0").replace("₁", "1")
             .replace("₂", "2").replace("₃", "3")
             .replace("₄", "4").replace("₅", "5")
             .replace("₆", "6").replace("₇", "7")
             .replace("₈", "8").replace("₉", "9"))


def find_intra_word_candidates(
    pattern: list[str],
    word_index: dict,
    sign2syl: dict[str, str] | None = None,
    word_syls_cache: dict[str, list[str]] | None = None,
) -> list[tuple[str, int, list[str]]]:
    """Given a syllable pattern with WILDs (e.g. ['KU','?','RA']), return
    intact words from the corpus that match.

    Returns (word, attestation_count, locations) sorted by frequency.
    """
    n = len(pattern)
    if n == 0:
        return []
    pat_norm = [normalise_syl(p) if p != WILD else WILD for p in pattern]
    candidates: list[tuple[str, int, list[str]]] = []
    for word, locs in word_index.items():
        if not isinstance(word, str):
            continue
        if has_damage(word):
            continue
        if word_syls_cache is not None and word in word_syls_cache:
            wsyls = word_syls_cache[word]
        else:
            wsyls = [normalise_syl(s) for s in split_syllables(word, sign2syl)]
            if word_syls_cache is not None:
                word_syls_cache[word] = wsyls
        if len(wsyls) != n:
            continue
        ok = True
        for p, s in zip(pat_norm, wsyls):
            if p == WILD:
                continue
            if p != s:
                ok = False
                break
        if not ok:
            continue
        n_attest = len(locs)
        ids = [loc[0] if isinstance(loc, list) else loc for loc in locs]
        candidates.append((word, n_attest, ids))
    candidates.sort(key=lambda x: -x[1])
    return candidates


def damaged_positions(syls: list[str]) -> list[int]:
    return [i for i, s in enumerate(syls) if s == WILD]


def confidence_label(n_top: int, n_alt: int, total_attest: int) -> str:
    """Heuristic confidence band.

    *n_top*       — attestation count of the best candidate
    *n_alt*       — number of competing candidates
    *total_attest* — sum of all candidate attestations
    """
    if n_alt == 1 and n_top >= 3:
        return "HIGH"
    if n_alt <= 2 and n_top >= 5:
        return "HIGH"
    if n_alt == 1 and n_top >= 1:
        return "MEDIUM"
    if n_top >= 0.5 * max(total_attest, 1) and n_top >= 2:
        return "MEDIUM"
    if n_top >= 1:
        return "LOW"
    return "NONE"


# ---------------------------------------------------------------------------
# Bigram-based fill for fully damaged tokens
# ---------------------------------------------------------------------------
def find_bigram_candidates(
    prev_word: str | None,
    next_word: str | None,
    bigram_index: dict,
    word_index: dict,
) -> list[tuple[str, int, int, int]]:
    """Given the immediately preceding and following intact words, find
    every intact word X such that (prev,X) AND (X,next) are both attested.

    Returns (word, joint_score, n_prev_X, n_X_next) sorted by score.
    """
    pre_set: dict[str, int] = {}
    post_set: dict[str, int] = {}

    if prev_word and not has_damage(prev_word):
        for key, ids in bigram_index.items():
            try:
                a, b = key.split("\t")
            except ValueError:
                continue
            if a == prev_word and not has_damage(b) and not is_separator(b):
                pre_set[b] = len(ids)
    if next_word and not has_damage(next_word):
        for key, ids in bigram_index.items():
            try:
                a, b = key.split("\t")
            except ValueError:
                continue
            if b == next_word and not has_damage(a) and not is_separator(a):
                post_set[a] = len(ids)

    out = []
    if pre_set and post_set:
        common = set(pre_set) & set(post_set)
        for w in common:
            score = pre_set[w] + post_set[w]
            out.append((w, score, pre_set[w], post_set[w]))
    elif pre_set:
        for w, n in pre_set.items():
            out.append((w, n, n, 0))
    elif post_set:
        for w, n in post_set.items():
            out.append((w, n, 0, n))

    out.sort(key=lambda x: -x[1])
    return out


# ---------------------------------------------------------------------------
# Cross-validation: hide a sign and predict it
# ---------------------------------------------------------------------------
def cross_validate(
    corpus: dict,
    word_index: dict,
    sign2syl: dict[str, str],
    n_trials: int = 500,
    rng: random.Random | None = None,
) -> dict:
    """Pick intact multi-syllable words at random, hide one syllable, and
    see whether the most-frequent matching candidate happens to be the
    correct one.
    """
    if rng is None:
        rng = random.Random(20260427)

    # Pool of intact words with >= 2 syllables and >= 2 attestations
    word_syls_cache: dict[str, list[str]] = {}
    pool: list[tuple[str, int]] = []
    for w, locs in word_index.items():
        if not isinstance(w, str):
            continue
        if has_damage(w) or is_separator(w) or is_number(w) or is_logogram(w):
            continue
        syls = [normalise_syl(s) for s in split_syllables(w, sign2syl)]
        word_syls_cache[w] = syls
        if len(syls) < 2:
            continue
        if len(locs) < 2:
            continue
        pool.append((w, len(locs)))

    if not pool:
        return {"trials": 0, "correct": 0, "accuracy": 0.0, "by_position": {}}

    rng.shuffle(pool)
    pool = pool[:n_trials]

    correct_top1 = 0
    correct_top3 = 0
    correct_top5 = 0
    truth_in_cand = 0
    total = 0           # trials with at least one alternative candidate
    skipped_no_alt = 0  # trials where the word's pattern is unique
    rank_dist = Counter()
    by_position: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for w, _ in pool:
        syls = word_syls_cache[w]
        n = len(syls)
        # Hide each position once and average
        for hide in range(n):
            true_syl = syls[hide]
            pat = list(syls)
            pat[hide] = WILD
            cands = find_intra_word_candidates(
                pat, word_index, sign2syl, word_syls_cache)
            # Filter out the actual word so we measure prediction power,
            # not memorisation.
            cands = [c for c in cands if c[0] != w]
            if not cands:
                # Pattern is unique — no prediction to make.  Don't count
                # this against accuracy.
                skipped_no_alt += 1
                continue
            total += 1
            pos_label = "first" if hide == 0 else "last" if hide == n - 1 else "middle"
            by_position[pos_label][1] += 1

            # Collect the predicted syllable from each ranked candidate
            preds: list[str] = []
            for c in cands:
                cs = word_syls_cache[c[0]]
                if len(cs) != n:
                    continue
                preds.append(cs[hide])

            if not preds:
                rank_dist["mismatch_len"] += 1
                continue

            if preds[0] == true_syl:
                correct_top1 += 1
                rank_dist["correct"] += 1
                by_position[pos_label][0] += 1
            if true_syl in preds[:3]:
                correct_top3 += 1
            if true_syl in preds[:5]:
                correct_top5 += 1
            if true_syl in preds:
                truth_in_cand += 1
                # Also record the rank
                if preds[0] != true_syl:
                    rank = preds.index(true_syl) + 1
                    rank_dist[f"rank_{rank}" if rank <= 5 else "rank_6+"] += 1
            else:
                rank_dist["truth_unseen"] += 1
    return {
        "trials": total,
        "correct": correct_top1,
        "accuracy": correct_top1 / total if total else 0.0,
        "top3_accuracy": correct_top3 / total if total else 0.0,
        "top5_accuracy": correct_top5 / total if total else 0.0,
        "truth_recall": truth_in_cand / total if total else 0.0,
        "skipped_no_alt": skipped_no_alt,
        "rank_distribution": dict(rank_dist.most_common()),
        "by_position": {k: {"correct": v[0], "total": v[1],
                            "accuracy": (v[0] / v[1]) if v[1] else 0.0}
                        for k, v in by_position.items()},
    }


# ---------------------------------------------------------------------------
# Walk the corpus and try to reconstruct every damaged form
# ---------------------------------------------------------------------------
def reconstruct_editor_restorations(
    corpus: dict,
    word_index: dict,
    sign2syl: dict[str, str],
) -> list[dict]:
    """For every word where the raw `words` form contains a damage marker
    but the editorial `transliteratedWords` form has guessed a sign,
    audit by checking:

      * Is the editor's syllabic restoration attested elsewhere in the
        corpus?  (sanity check: a unique restoration is plausible only
        if the editor saw something identifiable in the trace.)
      * Of the editor's visible signs, what intact words match if we
        treat the damaged positions as wildcards?  Is the editor's form
        the top candidate, or did the editor pick something rarer?

    Editorial transliterations in this corpus invariably *drop* the
    damaged-sign marker, so we can't compare them position-by-position.
    Instead we measure: (a) attestation of the editorial form;
    (b) attestation count of the algorithm's best candidate that
    matches the visible signs; (c) whether they agree on the
    word-form.
    """
    out = []
    word_syls_cache: dict[str, list[str]] = {}
    for ins_id, insc in corpus.items():
        ws = insc.get("words", []) or []
        ts = insc.get("transliteratedWords", []) or []
        if len(ws) != len(ts):
            continue
        for pos, (w, t) in enumerate(zip(ws, ts)):
            if not isinstance(w, str) or not isinstance(t, str):
                continue
            if not has_damage(w):
                continue
            if has_damage(t):
                continue
            if is_separator(w) or is_separator(t):
                continue
            if is_number(t) or is_logogram(t):
                continue

            signs = list(w)
            n_total = len(signs)
            n_damage = sum(1 for c in signs if c == DAMAGE)
            if n_damage == 0 or n_damage == n_total:
                continue
            visible_signs = [c for c in signs if c != DAMAGE]
            visible_syls = [
                normalise_syl(sign2syl[c]) if c in sign2syl else None
                for c in visible_signs
            ]
            if any(v is None for v in visible_syls):
                continue          # unknown signs — give up

            ed_syls = [normalise_syl(s) for s in
                       split_syllables(t, sign2syl)]
            ed_form = "-".join(ed_syls)

            # Attestation of the editor's word
            ed_attest = len(word_index.get(t, []))
            # Try alternative subscript forms too
            if ed_attest == 0:
                # The transliteration uses subscripts; word_index keys may
                # use the same — usually we have direct match.
                pass

            # Generate candidates whose visible-sign sequence (after we
            # account for damage positions) matches what we see.  Two
            # length-classes are possible:
            #   - editor included a sign for each damaged position
            #     (len(ed_syls) == n_total)
            #   - editor dropped damaged positions
            #     (len(ed_syls) == n_total - n_damage)
            cands_full: list[tuple[str, int, list[str]]] = []
            cands_short: list[tuple[str, int, list[str]]] = []

            if len(ed_syls) == n_total:
                # Same length: build pattern from ed_syls but blank
                # damaged slots.
                pat = list(ed_syls)
                for i, c in enumerate(signs):
                    if c == DAMAGE:
                        pat[i] = WILD
                cands_full = find_intra_word_candidates(
                    pat, word_index, sign2syl, word_syls_cache)
            elif len(ed_syls) == len(visible_signs):
                # Editor dropped damage; we still want to know whether
                # the visible-only sequence is attested.  Match all
                # words of length len(ed_syls) whose syllables exactly
                # equal the visible_syls.
                target = "-".join(visible_syls)
                cands_short = find_intra_word_candidates(
                    visible_syls, word_index, sign2syl, word_syls_cache)
            else:
                continue

            cands = cands_full or cands_short
            top = cands[0] if cands else None
            top_word = top[0] if top else None
            top_attest = top[1] if top else 0
            agree = (top_word is not None
                     and (top_word == t or top_word == ed_form))

            out.append({
                "inscription": ins_id,
                "position": pos,
                "editor_form": t,
                "ed_attestations_elsewhere": ed_attest - 1
                    if ed_attest else 0,
                "raw_sign_count": n_total,
                "damaged_positions": [
                    i for i, c in enumerate(signs) if c == DAMAGE
                ],
                "top_candidate": top_word,
                "top_attestations": top_attest,
                "agreement": agree,
                "alternatives": [c[0] for c in cands[1:5]] if cands else [],
                "no_candidate": top is None,
            })
    return out


def reconstruct_corpus(
    corpus: dict,
    word_index: dict,
    bigram_index: dict,
    sign2syl: dict[str, str],
) -> dict:
    """For every damaged transliterated token, try to suggest a fill.

    Returns a dict with three lists keyed by inscription id:

      'intra_word'  — partial damage inside a multi-sign word
      'bigram_fill' — fully damaged token, both neighbours intact
      'opaque'      — damage that we cannot reconstruct (not enough context)
    """
    intra = []
    bg = []
    opaque = []
    word_syls_cache: dict[str, list[str]] = {}

    for ins_id, insc in corpus.items():
        ts = insc.get("transliteratedWords", []) or []
        # Build a list of (index, prev_idx, next_idx) where prev/next skip
        # separators
        idxs = list(range(len(ts)))
        for i, tok in enumerate(ts):
            if not isinstance(tok, str):
                continue
            if not has_damage(tok):
                continue
            if is_separator(tok):
                continue

            syls = [normalise_syl(s) for s in split_syllables(tok, sign2syl)]
            n_dmg = sum(1 for s in syls if s == WILD)
            n_total = len(syls)

            # Find previous/next non-separator transliterated tokens
            j = i - 1
            while j >= 0 and (is_separator(ts[j]) or not isinstance(ts[j], str)):
                j -= 1
            prev_tok = ts[j] if j >= 0 else None
            j = i + 1
            while j < len(ts) and (is_separator(ts[j]) or not isinstance(ts[j], str)):
                j += 1
            next_tok = ts[j] if j < len(ts) else None

            if n_total > 1 and n_dmg < n_total:
                # Intra-word reconstruction
                cands = find_intra_word_candidates(
                    syls, word_index, sign2syl, word_syls_cache)
                if cands:
                    n_top = cands[0][1]
                    n_alt = len(cands)
                    total_attest = sum(c[1] for c in cands)
                    conf = confidence_label(n_top, n_alt, total_attest)
                    intra.append({
                        "inscription": ins_id,
                        "site": insc.get("site", ""),
                        "support": insc.get("support", ""),
                        "position": i,
                        "damaged": tok,
                        "pattern": "-".join(syls),
                        "candidates": [
                            {"word": c[0], "attestations": c[1],
                             "examples": c[2][:5]}
                            for c in cands[:5]
                        ],
                        "confidence": conf,
                        "context": {"prev": prev_tok, "next": next_tok},
                        "n_damaged_signs": n_dmg,
                        "n_total_signs": n_total,
                    })
                    continue
                # Fall through to opaque
                opaque.append({
                    "inscription": ins_id,
                    "position": i,
                    "damaged": tok,
                    "pattern": "-".join(syls),
                    "reason": "no intra-word match",
                    "context": {"prev": prev_tok, "next": next_tok},
                })
                continue

            if n_total >= 1 and n_dmg == n_total:
                # Fully damaged token (most common: '𐝫').
                # Try bigram fill if both neighbours readable.
                if (prev_tok and not has_damage(prev_tok)
                        and next_tok and not has_damage(next_tok)
                        and not is_separator(prev_tok)
                        and not is_separator(next_tok)):
                    cands = find_bigram_candidates(
                        prev_tok, next_tok, bigram_index, word_index
                    )
                    if cands:
                        n_top = cands[0][1]
                        n_alt = len(cands)
                        # Tighter heuristic for bigram: require both sides
                        if cands[0][2] > 0 and cands[0][3] > 0:
                            conf = "HIGH" if n_top >= 4 else (
                                "MEDIUM" if n_top >= 2 else "LOW")
                        else:
                            conf = "LOW"
                        bg.append({
                            "inscription": ins_id,
                            "site": insc.get("site", ""),
                            "support": insc.get("support", ""),
                            "position": i,
                            "damaged": tok,
                            "candidates": [
                                {"word": c[0], "score": c[1],
                                 "n_prev_X": c[2], "n_X_next": c[3]}
                                for c in cands[:5]
                            ],
                            "confidence": conf,
                            "context": {"prev": prev_tok, "next": next_tok},
                        })
                        continue
                opaque.append({
                    "inscription": ins_id,
                    "position": i,
                    "damaged": tok,
                    "reason": "fully damaged, weak/no context",
                    "context": {"prev": prev_tok, "next": next_tok},
                })
                continue

            # Single damaged sign that is a whole token (e.g. just "?") with
            # context — hand off to bigram fill above.
            opaque.append({
                "inscription": ins_id,
                "position": i,
                "damaged": tok,
                "reason": "unhandled",
                "context": {"prev": prev_tok, "next": next_tok},
            })

    return {"intra_word": intra, "bigram_fill": bg, "opaque": opaque}


# ---------------------------------------------------------------------------
# Build the final report
# ---------------------------------------------------------------------------
def fmt_token(t: str | None, sign2syl: dict[str, str] | None = None) -> str:
    """Render a token for the report; show 'DMG' for the damage marker.

    If the token is in raw-sign form (no ASCII letters/digits, no dashes),
    look its component signs up in *sign2syl* and render syllabically so
    the report stays readable.
    """
    if t is None:
        return "(start/end)"
    if t == DAMAGE:
        return "DMG"
    if t == WORDDIV:
        return "|"
    if t == NEWLINE:
        return "\\n"
    has_dash = "-" in t
    has_ascii_letter = any("A" <= c <= "Z" or "a" <= c <= "z" or c.isdigit()
                           for c in t)
    if not has_dash and not has_ascii_letter and sign2syl is not None:
        out = []
        for c in t:
            if c == DAMAGE:
                out.append("?")
            elif c in sign2syl:
                out.append(sign2syl[c])
            else:
                out.append(f"<U+{ord(c):05X}>")
        return "-".join(out)
    return t.replace(DAMAGE, "?")


def build_report(
    corpus: dict,
    recon: dict,
    cv: dict,
    word_index: dict,
    bigram_index: dict,
    sign2syl: dict[str, str],
    audits: list[dict],
) -> str:
    out: list[str] = []
    p = out.append

    p("=" * 80)
    p("LINEAR A FRAGMENT RECONSTRUCTION")
    p("=" * 80)
    p("")
    p("Pattern-matching damaged signs against the intact corpus.")
    p("Damage marker: \U0001076B  (rendered as '?' inside word patterns).")
    p("")

    # ----- Statistics -----
    n_insc = len(corpus)
    n_with_damage = 0
    n_damage_words = 0
    n_damage_signs = 0
    n_total_words = 0
    n_total_signs = 0
    for insc in corpus.values():
        ts = insc.get("transliteratedWords", []) or []
        ws = insc.get("words", []) or []
        any_dmg = False
        for t in ts:
            if not isinstance(t, str) or is_separator(t):
                continue
            n_total_words += 1
            if has_damage(t):
                n_damage_words += 1
                any_dmg = True
        for w in ws:
            if not isinstance(w, str) or is_separator(w):
                continue
            for c in w:
                if c in (NEWLINE, WORDDIV):
                    continue
                n_total_signs += 1
                if c == DAMAGE:
                    n_damage_signs += 1
        if any_dmg:
            n_with_damage += 1

    p("-" * 70)
    p("CORPUS DAMAGE STATISTICS")
    p("-" * 70)
    p(f"Inscriptions in corpus           : {n_insc}")
    p(f"Inscriptions with any damage     : {n_with_damage} "
      f"({n_with_damage/n_insc*100:.1f}%)")
    p(f"Word tokens (excl. separators)   : {n_total_words}")
    p(f"  containing damage marker       : {n_damage_words} "
      f"({n_damage_words/max(n_total_words,1)*100:.1f}%)")
    p(f"Sign tokens (raw, excl. seps)    : {n_total_signs}")
    p(f"  damaged signs                  : {n_damage_signs} "
      f"({n_damage_signs/max(n_total_signs,1)*100:.1f}%)")
    p("")

    intra = recon["intra_word"]
    bg = recon["bigram_fill"]
    opaque = recon["opaque"]
    n_intra = len(intra)
    n_bg = len(bg)
    n_opaque = len(opaque)
    n_attempts = n_intra + n_bg + n_opaque
    p("-" * 70)
    p("RECONSTRUCTION ATTEMPTS")
    p("-" * 70)
    p(f"Total damaged tokens analysed    : {n_attempts}")
    p(f"  intra-word pattern match       : {n_intra}")
    p(f"  bigram (full-damage) fill      : {n_bg}")
    p(f"  opaque (no candidate)          : {n_opaque}")

    # Confidence breakdown
    intra_conf = Counter(r["confidence"] for r in intra)
    bg_conf = Counter(r["confidence"] for r in bg)
    p("")
    p("Confidence — intra-word reconstructions:")
    for label in ("HIGH", "MEDIUM", "LOW", "NONE"):
        if intra_conf[label]:
            p(f"  {label:<6} {intra_conf[label]}")
    p("Confidence — bigram fills:")
    for label in ("HIGH", "MEDIUM", "LOW", "NONE"):
        if bg_conf[label]:
            p(f"  {label:<6} {bg_conf[label]}")

    # Reconstruction yield
    n_high = intra_conf["HIGH"] + bg_conf["HIGH"]
    n_med = intra_conf["MEDIUM"] + bg_conf["MEDIUM"]
    p("")
    p(f"High-confidence reconstructions  : {n_high}")
    p(f"Medium-confidence reconstructions: {n_med}")
    p(f"Fraction of damage tokens with HIGH conf: "
      f"{n_high/max(n_attempts,1)*100:.1f}%")
    p(f"Fraction with MEDIUM-or-better        : "
      f"{(n_high+n_med)/max(n_attempts,1)*100:.1f}%")
    p(f"Fraction remaining opaque              : "
      f"{n_opaque/max(n_attempts,1)*100:.1f}%")
    p("")

    # ----- Cross-validation -----
    p("-" * 70)
    p("CROSS-VALIDATION (hide a sign in an intact word, predict it back)")
    p("-" * 70)
    p("(Method: take an intact word with >=2 attestations and >=2 syllables.")
    p("Hide one syllable.  Look up all corpus words matching the visible-")
    p("syllable pattern, drop the original word, and predict the hidden")
    p("syllable from the top-ranked alternative.)")
    p("")
    p("Caveat: Linear A is a high-hapax corpus.  Most visible-syllable")
    p("patterns have no attested alternative, so single-sign prediction is")
    p("inherently noisy.  truth_recall below is the ceiling - a syllable")
    p("that no candidate ever produced cannot be predicted at any rank.")
    p("")
    p(f"Scoreable trials        : {cv['trials']}  "
      f"(skipped {cv.get('skipped_no_alt', 0)} unique-pattern words)")
    p(f"Correct (top candidate) : {cv['correct']}")
    p(f"Top-1 accuracy          : {cv['accuracy']*100:.1f}%")
    p(f"Top-3 accuracy          : {cv.get('top3_accuracy',0)*100:.1f}%")
    p(f"Top-5 accuracy          : {cv.get('top5_accuracy',0)*100:.1f}%")
    p(f"True syllable in any cand: {cv.get('truth_recall',0)*100:.1f}%  "
      f"(recall ceiling)")
    p("By position:")
    for pos, st in cv["by_position"].items():
        p(f"  {pos:<7} {st['correct']}/{st['total']}  "
          f"acc={st['accuracy']*100:.1f}%")
    p("Rank distribution (where the truth ended up):")
    for k, v in cv["rank_distribution"].items():
        p(f"  {k:<14} {v}")
    p("")

    # ----- Targeted inscriptions -----
    p("-" * 70)
    p("TARGETED INSCRIPTIONS")
    p("-" * 70)

    targets = ["HT117a", "PKZa11"]

    # Add KH inscriptions with damage
    kh_with_dmg = []
    for ins_id, insc in corpus.items():
        if not ins_id.startswith("KH"):
            continue
        if any(has_damage(t) for t in insc.get("transliteratedWords", [])
               if isinstance(t, str)):
            kh_with_dmg.append(ins_id)
    targets.extend(sorted(kh_with_dmg)[:8])

    # Add stone-vessel inscriptions with damage on libation formula sites
    stone_with_dmg = []
    for ins_id, insc in corpus.items():
        if insc.get("support", "") != "Stone vessel":
            continue
        if ins_id in targets:
            continue
        ts = insc.get("transliteratedWords", []) or []
        if any(has_damage(t) for t in ts if isinstance(t, str)):
            stone_with_dmg.append(ins_id)
    targets.extend(sorted(stone_with_dmg)[:6])

    # Index reconstructions by inscription
    by_insc: dict[str, list[dict]] = defaultdict(list)
    for r in intra:
        by_insc[r["inscription"]].append(("intra", r))
    for r in bg:
        by_insc[r["inscription"]].append(("bigram", r))
    for r in opaque:
        by_insc[r["inscription"]].append(("opaque", r))
    for a in audits:
        by_insc[a["inscription"]].append(("audit", a))

    for tgt in targets:
        if tgt not in corpus:
            p(f"\n{tgt}: not in corpus, skipped")
            continue
        insc = corpus[tgt]
        p("")
        p(f"### {tgt}")
        p(f"  site={insc.get('site','?')}  support={insc.get('support','?')}  "
          f"context={insc.get('context','?')}")
        # Show readable transliteration
        tline = " ".join(fmt_token(t, sign2syl) for t in insc.get("transliteratedWords", []))
        # collapse multiple spaces
        tline = re.sub(r"\s+", " ", tline).strip()
        # Clip to 220 chars per line for readability
        if len(tline) > 220:
            tline = tline[:217] + "..."
        p(f"  text: {tline}")
        recs = by_insc.get(tgt, [])
        if not recs:
            p("  (no damage tokens detected)")
            continue
        for kind, r in recs:
            ctx = r.get("context", {}) if isinstance(r, dict) else {}
            prev = fmt_token(ctx.get("prev"), sign2syl)
            nxt = fmt_token(ctx.get("next"), sign2syl)
            if kind == "intra":
                top = r["candidates"][0]
                alts = ", ".join(
                    f"{c['word']}({c['attestations']})" for c in r["candidates"][1:4]
                )
                p(f"  [{r['confidence']:<6}] intra-word  pattern={r['pattern']}  "
                  f"top={top['word']} ({top['attestations']}x)"
                  + (f"  alts={alts}" if alts else ""))
                p(f"           context: {prev} ___ {nxt}")
                ex = ", ".join(top["examples"][:4])
                p(f"           cited in: {ex}")
            elif kind == "bigram":
                top = r["candidates"][0]
                alts = ", ".join(
                    f"{c['word']}(score={c['score']})"
                    for c in r["candidates"][1:4]
                )
                p(f"  [{r['confidence']:<6}] bigram-fill  damaged={fmt_token(r['damaged'], sign2syl)}  "
                  f"top={top['word']} (score={top['score']}, "
                  f"prev->X={top['n_prev_X']}, X->next={top['n_X_next']})"
                  + (f"  alts={alts}" if alts else ""))
                p(f"           context: {prev} ___ {nxt}")
            elif kind == "audit":
                ed = fmt_token(r["editor_form"], sign2syl)
                n_attest = r.get("ed_attestations_elsewhere", 0)
                conf = ("HIGH" if n_attest >= 3
                        else "MEDIUM" if n_attest >= 1
                        else "LOW")
                p(f"  [{conf:<6}] editor-restoration  word={ed}  "
                  f"({r['raw_sign_count']} signs, "
                  f"{len(r['damaged_positions'])} damaged)  "
                  f"other-attest={n_attest}")
            else:
                p(f"  [OPAQUE] {fmt_token(r['damaged'], sign2syl)}  reason: {r['reason']}")
                p(f"           context: {prev} ___ {nxt}")

    # ----- Best high-confidence corrections globally -----
    p("")
    p("-" * 70)
    p("PROPOSED CORRECTIONS — INTRA-WORD (HIGH confidence, ranked)")
    p("-" * 70)
    p(f"{'#':<3} {'inscr':<10} {'pattern':<22} {'top':<22} "
      f"{'attest':<6} {'context':<30}")
    high_intra = [r for r in intra if r["confidence"] == "HIGH"]
    high_intra.sort(key=lambda r: -r["candidates"][0]["attestations"])
    for i, r in enumerate(high_intra[:60], 1):
        top = r["candidates"][0]
        ctx = (fmt_token(r["context"].get("prev"), sign2syl) + " ___ " +
               fmt_token(r["context"].get("next"), sign2syl))
        p(f"{i:<3} {r['inscription']:<10} {r['pattern']:<22} "
          f"{top['word']:<22} {top['attestations']:<6} {ctx[:30]:<30}")
    if len(high_intra) > 60:
        p(f"... {len(high_intra) - 60} more HIGH-confidence intra-word reconstructions")

    p("")
    p("-" * 70)
    p("PROPOSED CORRECTIONS — BIGRAM FILL (HIGH confidence, ranked)")
    p("-" * 70)
    p(f"{'#':<3} {'inscr':<10} {'top':<22} {'score':<6} {'context':<40}")
    high_bg = [r for r in bg if r["confidence"] == "HIGH"]
    high_bg.sort(key=lambda r: -r["candidates"][0]["score"])
    for i, r in enumerate(high_bg[:40], 1):
        top = r["candidates"][0]
        ctx = (fmt_token(r["context"].get("prev"), sign2syl) + " ___ " +
               fmt_token(r["context"].get("next"), sign2syl))
        p(f"{i:<3} {r['inscription']:<10} {top['word']:<22} "
          f"{top['score']:<6} {ctx[:40]:<40}")
    if len(high_bg) > 40:
        p(f"... {len(high_bg) - 40} more HIGH-confidence bigram fills")

    # ----- Medium picks -----
    p("")
    p("-" * 70)
    p("MEDIUM-CONFIDENCE INTRA-WORD RECONSTRUCTIONS (top 40)")
    p("-" * 70)
    med_intra = [r for r in intra if r["confidence"] == "MEDIUM"]
    med_intra.sort(key=lambda r: -r["candidates"][0]["attestations"])
    p(f"{'#':<3} {'inscr':<10} {'pattern':<22} {'top':<22} {'attest':<6}")
    for i, r in enumerate(med_intra[:40], 1):
        top = r["candidates"][0]
        p(f"{i:<3} {r['inscription']:<10} {r['pattern']:<22} "
          f"{top['word']:<22} {top['attestations']:<6}")
    if len(med_intra) > 40:
        p(f"... {len(med_intra) - 40} more MEDIUM-confidence")

    # ----- Editor restoration audit -----
    p("")
    p("-" * 70)
    p("EDITOR RESTORATION AUDIT — confidence by attestation")
    p("-" * 70)
    p("In this corpus the editorial transliterations always *drop* the")
    p("damaged-sign marker rather than committing to a syllabic guess.")
    p("So instead of comparing position-by-position, we audit by asking:")
    p("'is the editor's restored word recurrently attested elsewhere?'")
    p("Hapax restorations on damaged tablets are the weakest links and")
    p("most worth rechecking against the originals.")
    p("")
    n_audit = len(audits)
    n_ed_recurrent = sum(1 for a in audits
                          if a.get("ed_attestations_elsewhere", 0) > 0)
    n_ed_hapax = n_audit - n_ed_recurrent
    n_top_match = sum(1 for a in audits
                       if a.get("top_candidate") == a.get("editor_form"))

    p(f"Total syllabic editorial restorations  : {n_audit}")
    p(f"  editor's reading attested elsewhere  : {n_ed_recurrent} "
      f"({n_ed_recurrent/max(n_audit,1)*100:.1f}%)  — strong restoration")
    p(f"  editor's reading is hapax (this insc only): {n_ed_hapax} "
      f"({n_ed_hapax/max(n_audit,1)*100:.1f}%)  — weak / unverified")
    p(f"  algorithm picks same word as editor  : {n_top_match}")
    p("")
    p("Confidence band assignment for editorial restorations:")
    n_high = sum(1 for a in audits
                  if a.get("ed_attestations_elsewhere", 0) >= 3)
    n_med = sum(1 for a in audits
                if 1 <= a.get("ed_attestations_elsewhere", 0) < 3)
    n_low = sum(1 for a in audits
                if a.get("ed_attestations_elsewhere", 0) == 0)
    p(f"  HIGH  (>=3 other attestations)   : {n_high}")
    p(f"  MED   (1-2 other attestations)   : {n_med}")
    p(f"  LOW   (hapax, no corroboration)  : {n_low}")

    p("")
    p("-- Hapax editorial restorations to recheck (top 40 by length) --")
    p("(words attested only on damaged tablets — confidence low)")
    hapax = [a for a in audits
             if a.get("ed_attestations_elsewhere", 0) == 0]
    hapax.sort(key=lambda a: -a["raw_sign_count"])
    for a in hapax[:40]:
        ed = fmt_token(a["editor_form"], sign2syl)
        n_signs = a["raw_sign_count"]
        n_dmg = len(a["damaged_positions"])
        alts = ", ".join(a["alternatives"][:3])
        p(f"  {a['inscription']:<10} editor={ed:<24}  "
          f"{n_signs} signs ({n_dmg} damaged)"
          + (f"  alts: {alts}" if alts else ""))

    p("")
    p("-- Strongly attested editorial restorations (top 20 by attest count) --")
    strong = [a for a in audits
              if a.get("ed_attestations_elsewhere", 0) >= 3]
    strong.sort(key=lambda a: -a.get("ed_attestations_elsewhere", 0))
    for a in strong[:20]:
        ed = fmt_token(a["editor_form"], sign2syl)
        n_attest = a.get("ed_attestations_elsewhere", 0)
        p(f"  {a['inscription']:<10} editor={ed:<24}  "
          f"({n_attest} other attestations)")

    p("")
    p("-" * 70)
    p("OPAQUE DAMAGE (sample of unreconstructed tokens)")
    p("-" * 70)
    for r in opaque[:25]:
        prev = fmt_token(r["context"].get("prev"), sign2syl)
        nxt = fmt_token(r["context"].get("next"), sign2syl)
        pat = r.get("pattern", "")
        p(f"  {r['inscription']:<10} dmg={fmt_token(r['damaged'], sign2syl)}  "
          f"pat={pat}  ctx: {prev} ___ {nxt}  ({r['reason']})")

    # Stone-vessel libation formula audit
    p("")
    p("-" * 70)
    p("STONE-VESSEL LIBATION FORMULA — DAMAGED ATTESTATIONS")
    p("-" * 70)
    p("Inscriptions on stone vessels often follow the libation formula")
    p("'A-TA-I-*301-WA-(JA/E) ... (A-)JA-SA-SA-RA-ME ...'.  Damaged")
    p("attestations of the formula's anchor words can often be")
    p("reconstructed from intact parallels.")
    formula_words = {
        "A-TA-I-*301-WA-JA", "A-TA-I-*301-WA-E",
        "JA-SA-SA-RA-ME", "A-SA-SA-RA-ME", "SA-SA-RA-ME",
        "I-PI-NA-MA", "I-PI-NA-MI-NA",
        "A-TA-NA-TI", "A-TA-NA-TE",
        "U-NA-RU-KA-NA-TI", "U-NA-RU-KA-NA-SI", "U-NA-RU-KA-JA-SI",
    }
    p("")
    p("Formula-anchor attestations on stone-vessel inscriptions:")
    n_shown = 0
    for ins_id, insc in corpus.items():
        if insc.get("support", "") != "Stone vessel":
            continue
        ts = insc.get("transliteratedWords", []) or []
        ws = insc.get("words", []) or []
        if len(ts) != len(ws):
            continue
        for i, (w, t) in enumerate(zip(ws, ts)):
            if not isinstance(w, str) or not isinstance(t, str):
                continue
            if not has_damage(w):
                continue
            # Was this one of the formula anchors?
            visible = "".join(c for c in w if c != DAMAGE)
            visible_syls = "-".join(
                normalise_syl(sign2syl[c]) if c in sign2syl else f"<{ord(c):05X}>"
                for c in visible
            )
            # Heuristic: does t look like one of our formula anchors?
            if t in formula_words:
                attest_elsewhere = len(word_index.get(t, [])) - 1
                tag = ("HIGH" if attest_elsewhere >= 3
                       else "MEDIUM" if attest_elsewhere >= 1 else "LOW")
                if n_shown < 30:
                    p(f"  [{tag:<6}] {ins_id:<10} editor={t:<22}  "
                      f"({attest_elsewhere}x elsewhere) "
                      f"visible-signs={visible_syls}")
                n_shown += 1
    p(f"({n_shown} formula-anchor attestations on damaged stone vessels)")

    p("")
    p("=" * 80)
    p("FINAL SUMMARY")
    p("=" * 80)
    p(f"Damaged word tokens in corpus              : {n_damage_words}")
    p(f"  reconstructible at HIGH conf (intra+bg)  : "
      f"{intra_conf['HIGH'] + bg_conf['HIGH']}")
    p(f"  reconstructible at MEDIUM conf           : "
      f"{intra_conf['MEDIUM'] + bg_conf['MEDIUM']}")
    p(f"  remain opaque                            : {n_opaque}")
    p(f"Editorial restorations audited             : {len(audits)}")
    p(f"  fully corroborated (HIGH attest band)    : "
      f"{sum(1 for a in audits if a.get('ed_attestations_elsewhere', 0) >= 3)}")
    p(f"  weak / hapax (LOW conf, recommend recheck): "
      f"{sum(1 for a in audits if a.get('ed_attestations_elsewhere', 0) == 0)}")
    p("")
    p("Reconstruction is most successful when the damaged token sits in a")
    p("formulaic position (libation anchors, KU-RO totals, fixed numerals).")
    p("Hapax editorial restorations on damaged tablets are the highest-")
    p("priority items for re-collation against the original tablets.")
    p("")
    p("=" * 80)
    p("END OF REPORT")
    p("=" * 80)
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    print("Loading corpus...")
    corpus = load_corpus()
    print(f"  {len(corpus)} inscriptions")

    print("Loading indexes...")
    word_index = load_index("word_index.json")
    bigram_index = load_index("bigram_index.json")

    print(f"  {len(word_index)} unique words")
    print(f"  {len(bigram_index)} unique bigrams")

    print("Deriving sign->syllable map from intact alignments...")
    sign2syl = derive_sign_syllable_map(corpus)
    print(f"  mapped {len(sign2syl)} signs to syllables")

    print("Reconstructing damaged tokens...")
    recon = reconstruct_corpus(corpus, word_index, bigram_index, sign2syl)
    print(f"  intra-word matches: {len(recon['intra_word'])}")
    print(f"  bigram fills      : {len(recon['bigram_fill'])}")
    print(f"  opaque tokens     : {len(recon['opaque'])}")

    print("Auditing editorial restorations...")
    audits = reconstruct_editor_restorations(corpus, word_index, sign2syl)
    print(f"  audited {len(audits)} editorial restorations")

    print("Cross-validating (this may take a moment)...")
    cv = cross_validate(corpus, word_index, sign2syl, n_trials=400)
    print(f"  top-1 accuracy: {cv['accuracy']*100:.1f}%  "
          f"({cv['correct']}/{cv['trials']})")

    print("Building report...")
    report = build_report(corpus, recon, cv, word_index, bigram_index,
                          sign2syl, audits)

    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"Wrote {RESULTS}")

    # Also dump a machine-readable summary of proposed corrections
    proposals = []
    for r in recon["intra_word"]:
        if r["confidence"] in ("HIGH", "MEDIUM"):
            top = r["candidates"][0]
            proposals.append({
                "kind": "intra_word",
                "inscription": r["inscription"],
                "position": r["position"],
                "pattern": r["pattern"],
                "proposal": top["word"],
                "attestations": top["attestations"],
                "confidence": r["confidence"],
                "examples": top["examples"][:3],
            })
    for r in recon["bigram_fill"]:
        if r["confidence"] in ("HIGH", "MEDIUM"):
            top = r["candidates"][0]
            proposals.append({
                "kind": "bigram_fill",
                "inscription": r["inscription"],
                "position": r["position"],
                "context": r["context"],
                "proposal": top["word"],
                "score": top["score"],
                "n_prev_X": top["n_prev_X"],
                "n_X_next": top["n_X_next"],
                "confidence": r["confidence"],
            })
    json_path = RESULTS.with_suffix(".json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "stats": {
                "n_inscriptions": len(corpus),
                "n_inscriptions_with_damage": sum(
                    1 for insc in corpus.values()
                    if any(has_damage(t)
                           for t in insc.get("transliteratedWords", [])
                           if isinstance(t, str))
                ),
                "n_damaged_word_tokens": sum(
                    1 for insc in corpus.values()
                    for t in insc.get("transliteratedWords", [])
                    if isinstance(t, str) and has_damage(t)
                       and not is_separator(t)
                ),
                "n_proposals": len(proposals),
                "n_high_conf": sum(1 for p in proposals
                                    if p["confidence"] == "HIGH"),
                "n_medium_conf": sum(1 for p in proposals
                                      if p["confidence"] == "MEDIUM"),
                "cross_validation": cv,
            },
            "proposals": proposals,
            "editor_audit_summary": {
                "n_total": len(audits),
                "n_high_conf": sum(1 for a in audits
                                    if a.get("ed_attestations_elsewhere", 0) >= 3),
                "n_medium_conf": sum(1 for a in audits
                                      if 1 <= a.get("ed_attestations_elsewhere", 0) < 3),
                "n_low_conf": sum(1 for a in audits
                                   if a.get("ed_attestations_elsewhere", 0) == 0),
            },
        }, f, indent=2, ensure_ascii=False)
    print(f"Wrote {json_path}")


if __name__ == "__main__":
    main()
