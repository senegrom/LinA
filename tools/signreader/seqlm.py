"""Sign-sequence rescoring for the reader: an interpolated bigram model of Linear A sign sequences (per line, with
word boundaries), trained on the corpus transliterations EXCLUDING the test documents (all faces), and a Viterbi pass
that combines the classifier's top-k candidates per box with the bigram scores.
"""
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from config import CORPUS  # noqa: E402

SUB = str.maketrans({"₂": "2", "₃": "3"})
SIGN = re.compile(r"^(?:[A-Z]+[AEIOU][23]?|[AEIOU][23]?|\*\d+[A-Z]?)$")
BOS, EOS = "<s>", "</s>"


def stem(doc: str) -> str:
    return doc[:-1] if re.fullmatch(r".*\d[a-z]", doc) else doc


def line_sequences(exclude_stems: set):
    """Yield per-line label sequences as the reader would output them: syllabic signs, NUM for numerals, LOGO for other
    tokens; words contribute their signs in order."""
    data = json.loads(CORPUS.read_text(encoding="utf-8"))
    for rid, rec in data.items():
        if stem(rid) in exclude_stems:
            continue
        seq = []
        for t in (rec.get("transliteratedWords") or []):
            if t == "\n":
                if seq:
                    yield seq
                seq = []
                continue
            t2 = t.translate(SUB).upper()
            if t2.isdigit():
                seq.append("NUM")
            elif "-" in t2 and all(SIGN.match(s) for s in t2.split("-")):
                seq.extend(t2.split("-"))
            elif SIGN.match(t2):
                seq.append(t2)
            elif t2 and t2 != "\U00010101" and "\U0001076B" not in t2:
                seq.append("LOGO")
        if seq:
            yield seq


class BigramLM:
    def __init__(self, sequences, alpha=0.1):
        self.uni, self.bi, self.ctx = Counter(), Counter(), Counter()
        for seq in sequences:
            prev = BOS
            for s in seq + [EOS]:
                self.uni[s] += 1
                self.bi[(prev, s)] += 1
                self.ctx[prev] += 1
                prev = s
        self.total = sum(self.uni.values())
        self.V = len(self.uni) + 1
        self.alpha = alpha

    def logp(self, prev, s):
        p_uni = (self.uni[s] + self.alpha) / (self.total + self.alpha * self.V)
        c = self.ctx[prev]
        lam = c / (c + 5.0) if c else 0.0
        p_bi = self.bi[(prev, s)] / c if c else 0.0
        return math.log(lam * p_bi + (1 - lam) * p_uni)


def lm_class(label: str) -> str:
    if label.isdigit():
        return "NUM"
    if SIGN.match(label):
        return label
    return "LOGO"


def viterbi(candidates, lm: BigramLM, weight: float):
    """candidates: list over positions of [(label, prob), ...]; returns best label sequence."""
    if not candidates:
        return []
    states = [{BOS: (0.0, [])}]
    for cands in candidates:
        nxt = {}
        for lab, p in cands:
            cls = lm_class(lab)
            best = None
            for prev_cls, (score, path) in states[-1].items():
                sc = score + math.log(max(p, 1e-6)) + weight * lm.logp(prev_cls, cls)
                if best is None or sc > best[0]:
                    best = (sc, path + [lab])
            key = cls
            if key not in nxt or best[0] > nxt[key][0]:
                nxt[key] = best
        states.append(nxt)
    final = max(((sc + weight * lm.logp(c, EOS), path) for c, (sc, path) in states[-1].items()), key=lambda r: r[0])
    return final[1]
