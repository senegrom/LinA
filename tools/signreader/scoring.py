"""Scoring a reading against the corpus transliteration (torch-free).

Signs are compared by Levenshtein alignment of syllabic-sign sequences: recall = matched / gold signs, precision =
matched / predicted signs. Numerals are aligned the same way; word recall = share of gold syllabic words (>= 2 signs)
reproduced exactly. A reading is a list of lines, each a list of tokens ('KU-RO', 'VIN', '97', ...).
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from functools import lru_cache

from config import CORPUS

SIGN = re.compile(r"^(?:[A-Z]+[AEIOU][23]?|[AEIOU][23]?|\*\d+[A-Z]?)$")
SUB = str.maketrans({"₂": "2", "₃": "3"})
DIVIDER = "\U00010101"
LACUNA = "\U0001076B"


@lru_cache(maxsize=1)
def corpus() -> dict:
    return json.loads(CORPUS.read_text(encoding="utf-8"))


def norm(t: str) -> str:
    return t.translate(SUB).strip().upper()


def gold_tokens(doc: str, data: dict | None = None):
    """Gold signs, numerals and words of a document. Damage written into a syllabic token (']KU-RO', 'KU-RO[',
    'PI-[?]-SE', as in R710's current corpus) keeps the token's legible signs as gold signs, but the token no longer
    counts as a word to be read exactly; '[?]' is an illegible sign and is not scored. Since R731 a restoration edge
    can stand inside a token (IO Za 2's 'JA-SA-SA-RA[-ME', TL Za 1's 'I-PI-]NA-MA'), and '[-]' is a damaged space between
    two read signs (ZA 11a's 'DI-DI-KO-RA-ME[-]TA2'): a leading ']' and a trailing '[' are stripped on each part, so these
    tokens keep the signs they kept as '[?]' forms and count as damaged words."""
    data = data or corpus()
    signs, nums, words = [], [], []
    for t in data[doc].get("transliteratedWords") or []:
        if t in ("\n", DIVIDER) or LACUNA in t:
            continue
        t2 = norm(t)
        parts = t2.replace("[-]", "-").split("-")
        parts = [p[1:] if p.startswith("]") else p for p in parts]
        parts = [p[:-1] if p.endswith("[") else p for p in parts]
        damaged = "[" in t2 or "]" in t2
        if all(SIGN.match(p) or p == "[?]" for p in parts) and any(SIGN.match(p) for p in parts):
            signs += [p for p in parts if p != "[?]"]
            if len(parts) >= 2 and not damaged:
                words.append("-".join(parts))
        elif t2.isdigit():
            nums.append(int(t2))
    return signs, nums, words


def pred_tokens(lines):
    signs, nums, words = [], [], []
    for line in lines:
        for tok in line:
            tok = str(tok).strip()
            if tok in ("·", "", "|"):
                continue
            t2 = norm(tok)
            if t2.isdigit():
                nums.append(int(t2))
                continue
            if "-" in t2 or SIGN.match(t2.rstrip("?")) or t2 == "?":
                parts = [p.rstrip("?") or "?" for p in t2.split("-")]
                signs += parts
                if len(parts) >= 2:
                    words.append("-".join(parts))
    return signs, nums, words


def align(a, b):
    """Levenshtein distance and the number of exact matches on an optimal alignment."""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    i, j, matches = n, m, 0
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            matches += 1
            i, j = i - 1, j - 1
        elif dp[i][j] == dp[i - 1][j - 1] + 1:
            i, j = i - 1, j - 1
        elif dp[i][j] == dp[i - 1][j] + 1:
            i -= 1
        else:
            j -= 1
    return dp[n][m], matches


def score(gold, pred) -> dict:
    gs, gn, gw = gold
    ps, pn, pw = pred
    ed, match = align(gs, ps)
    _, nmatch = align(gn, pn)
    return {"gold_signs": len(gs), "pred_signs": len(ps), "sign_matches": match, "sign_edits": ed,
            "gold_nums": len(gn), "num_matches": nmatch, "gold_words": len(gw),
            "word_hits": sum(1 for w in gw if w in set(pw))}


def pooled(rows) -> dict:
    s = defaultdict(int)
    for r in rows:
        for k, v in r.items():
            s[k] += v
    return {"sign_recall": s["sign_matches"] / s["gold_signs"] if s["gold_signs"] else None,
            "sign_precision": s["sign_matches"] / s["pred_signs"] if s["pred_signs"] else None,
            "sign_error_rate": s["sign_edits"] / s["gold_signs"] if s["gold_signs"] else None,
            "numeral_recall": s["num_matches"] / s["gold_nums"] if s["gold_nums"] else None,
            "word_recall": s["word_hits"] / s["gold_words"] if s["gold_words"] else None,
            **{k: s[k] for k in ("gold_signs", "pred_signs", "sign_matches", "gold_nums", "num_matches", "gold_words",
                                 "word_hits")}}
