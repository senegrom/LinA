# -*- coding: utf-8 -*-
"""Pass 3: positional test for dividers, and arithmetic test for the recurring
AB081-AB002 / AB067-AB002 tokens."""
import sys, io, contextlib, unicodedata, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "E:/OneDrive/Coding/LinA/experiments/linear_a_dialogue")


class _Quiet(io.StringIO):
    def reconfigure(self, **kw):
        pass


with contextlib.redirect_stdout(_Quiet()):
    from structural_grouping import T, cls

from structural_grouping2 import numerals_of

SIG = {"AB081-AB002": "KU-RO?", "AB067-AB002": "KI-RO?"}


def sig(ch):
    try:
        return unicodedata.name(ch)[len("LINEAR A SIGN "):]
    except ValueError:
        return "GAP"


print("=" * 100)
print("A. WHERE DO THE WORD DIVIDERS SIT?  (share of a text's dividers on its first line)")
print("=" * 100)
for k in sorted(T):
    lines = [l for l in T[k].split("\n") if l.strip() and l.strip() != "—"]
    per = [sum(1 for ch in l if cls(ch) == "SEP") for l in lines]
    tot = sum(per)
    if not tot:
        print("  %02d  no dividers" % k)
        continue
    print("  %02d  total=%-3d line1=%-3d (%3.0f%%)  per-line=%s"
          % (k, tot, per[0], 100.0 * per[0] / tot, per))

print()
print("=" * 100)
print("B. THE TOKEN AB081-AB002 AS A SUMMATION OPERATOR")
print("=" * 100)
for k in sorted(T):
    flat = T[k].replace("\n", "")
    names = [sig(ch) for ch in flat]
    hits = []
    for i in range(len(flat) - 1):
        pair = names[i] + "-" + names[i + 1]
        if pair in SIG:
            hits.append((i, pair))
    if not hits:
        continue
    print("\n  --- text %02d ---" % k)
    for i, pair in hits:
        # value attached to the token
        j = i + 2
        buf = ""
        while j < len(flat) and cls(flat[j]) == "NUM":
            buf += flat[j]
            j += 1
        val = numerals_of(buf)
        before = numerals_of(flat[:i])
        print("      %-6s @sign %-3d  its value=%-6s | numerals before it=%s sum=%d"
              % (SIG[pair], i, val[0] if val else "-", before, sum(before)))

print()
print("=" * 100)
print("C. GROUP-A LEXICON: fixed word-strings and the order they appear in")
print("=" * 100)
FORMULA = {
    "AB008-AB059-AB028-A301": "a-ta-i-*301-…",
    "AB057-AB031-AB031-AB060-AB013": "ja-sa-sa-ra-me",
    "AB031-AB031-AB060-AB013": "-sa-sa-ra-me",
    "AB010-AB006-AB077-AB006-AB041": "u-na-ka-na-si",
    "AB010-AB006-AB026-AB077-AB006-AB037": "u-na-ru-ka-na-ti",
    "AB028-AB039-AB006-AB080": "i-pi-na-ma",
    "AB041-AB026-AB004": "si-ru-te",
    "AB028-AB006-AB057-AB003-AB016": "i-na-ja-pa-qa",
}
for k in sorted(T):
    flat = "".join(ch for ch in T[k].replace("\n", "") if cls(ch) == "SYL")
    names = [sig(ch) for ch in flat]
    found = []
    for pat, label in FORMULA.items():
        p = pat.split("-")
        for i in range(len(names) - len(p) + 1):
            if names[i:i + len(p)] == p:
                found.append((i, label))
    found.sort()
    # drop a shorter match nested in a longer one at the same place
    keep = [f for n, f in enumerate(found)
            if not any(f[0] >= g[0] and f[1] in g[1] and f is not g for g in found)]
    if keep:
        print("  %02d  %s" % (k, "  >  ".join(l for _, l in keep)))
