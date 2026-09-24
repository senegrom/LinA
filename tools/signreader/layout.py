"""Reading order and tokenisation of classified sign boxes (torch-free).

order_lines  groups boxes into text lines by vertical centre and sorts each line left to right (Linear A is written
             left to right, top to bottom);
decode       picks one label per box: the classifier's top choice, or a Viterbi path through the top-k candidates
             under a sign-bigram model (seqlm.py);
to_tokens    joins syllabic signs into words at small gaps, merges adjacent numeral components (90 + 7 -> 97), keeps
             logograms and fractions as their own tokens and drops 'RARE'.
"""
from __future__ import annotations

import re
from statistics import median

from seqlm import viterbi

NUMERAL = re.compile(r"^\d+$")
SYL = re.compile(r"^(?:[A-Z]+[AEIOU][23]?|[AEIOU][23]?|\*\d+[A-Z]?)$")
LINE_TOL = 0.55   # a box starts a new line when its centre is this many median box heights off the line's mean
WORD_GAP = 0.45   # a horizontal gap wider than this share of the median sign width starts a new word


def order_lines(boxes, payloads):
    """(box, payload) pairs -> list of lines, each a left-to-right list of (box, payload)."""
    if not boxes:
        return []
    items = sorted(zip(boxes, payloads), key=lambda bp: (bp[0][1] + bp[0][3]) / 2)
    med_h = median(b[3] - b[1] for b, _ in items)
    lines, cur, cur_y = [], [], None
    for b, p in items:
        yc = (b[1] + b[3]) / 2
        if cur and abs(yc - cur_y) > LINE_TOL * med_h:
            lines.append(cur)
            cur = []
        cur.append((b, p))
        cur_y = sum((bb[1] + bb[3]) / 2 for bb, _ in cur) / len(cur)
    lines.append(cur)
    return [sorted(line, key=lambda bp: bp[0][0]) for line in lines]


def decode(lines_c, lm=None, weight: float = 0.0):
    """Lines of (box, [(label, prob), ...]) -> lines of (box, label)."""
    out = []
    for line in lines_c:
        cands = [c for _, c in line]
        labs = viterbi(cands, lm, weight) if (lm is not None and weight > 0) else [c[0][0] for c in cands]
        out.append([(b, l) for (b, _), l in zip(line, labs)])
    return out


def to_tokens(lines, breaks=None):
    """breaks: optional per-line lists; breaks[li][k] is True when a word break lies before element k (used only
    between two syllabic signs, in place of the spacing rule)."""
    widths = [b[2] - b[0] for line in lines for b, _ in line]
    med_w = median(widths) if widths else 1.0
    out = []
    for li, line in enumerate(lines):
        toks, word, acc, prev_x1 = [], [], None, None

        def flush_word():
            nonlocal word
            if word:
                toks.append("-".join(word))
                word = []

        for k, ((x0, y0, x1, y1), l) in enumerate(line):
            gap = (x0 - prev_x1) if prev_x1 is not None else 0.0
            prev_x1 = x1
            model_break = breaks[li][k] if breaks is not None else None
            if NUMERAL.match(l):
                flush_word()
                acc = (acc or 0) + int(l)
                continue
            if acc is not None:
                toks.append(str(acc))
                acc = None
            if l == "RARE":
                flush_word()
                continue
            if SYL.match(l):
                is_break = model_break if model_break is not None else gap > WORD_GAP * med_w
                if word and is_break:
                    flush_word()
                word.append(l)
            else:
                flush_word()
                toks.append(l)
        flush_word()
        if acc is not None:
            toks.append(str(acc))
        out.append(toks)
    return out
