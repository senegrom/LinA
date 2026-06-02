"""Probe R507: align raw fraction glyphs (U+1074x) with the editor's
transliterated decimal token, corpus-wide. Establishes:
  (1) which single-sign codepoints exist and the editor decimal(s) seen for each,
  (2) which MULTI-sign (ligature/additive) raw tokens exist and the editor
      decimal token aligned with each (these are the additive-relation source),
  (3) frequency of every fraction token.
Stdlib only. E:/ paths."""
from __future__ import annotations
import json, sys
from collections import Counter, defaultdict

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CORPUS = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
FRAC_LO, FRAC_HI = 0x10740, 0x1075F
DAMAGE = "\U0001076b"

def is_frac_glyph(t):
    if not isinstance(t, str) or t == "":
        return False
    return all(FRAC_LO <= ord(c) <= FRAC_HI for c in t)

def strip_damage(t):
    return t.replace(DAMAGE, "") if isinstance(t, str) else t

def names(t):
    return "+".join("U+%05X" % ord(c) for c in t)

def main():
    data = json.loads(open(CORPUS, encoding="utf-8").read())
    n_aligned = 0
    n_total = 0
    single_decimals = defaultdict(Counter)   # cp -> Counter(editor decimal token)
    multi_decimals = defaultdict(Counter)     # raw multi-token -> Counter(editor decimal)
    token_freq = Counter()                    # raw token (damage-stripped) -> count
    multi_freq = Counter()
    raw_with_damage = Counter()               # raw tokens that carried a damage mark

    for tid, rec in data.items():
        if not isinstance(rec, dict):
            continue
        n_total += 1
        tw = rec.get("transliteratedWords") or []
        wds = rec.get("words") or []
        if len(tw) != len(wds):
            continue
        n_aligned += 1
        for dec, raw in zip(tw, wds):
            if not isinstance(raw, str):
                continue
            had_dmg = DAMAGE in raw
            bare = strip_damage(raw)
            if not is_frac_glyph(bare):
                continue
            token_freq[bare] += 1
            if had_dmg:
                raw_with_damage[bare] += 1
            decs = dec.strip() if isinstance(dec, str) else repr(dec)
            if len(bare) == 1:
                single_decimals[bare][decs] += 1
            else:
                multi_freq[bare] += 1
                multi_decimals[bare][decs] += 1

    print("records total=%d aligned=%d" % (n_total, n_aligned))
    print()
    print("=== SINGLE fraction signs (codepoint -> editor decimals seen) ===")
    for cp in sorted(single_decimals, key=lambda t: -token_freq[t]):
        decs = single_decimals[cp]
        ds = ", ".join("%r:%d" % (d, n) for d, n in decs.most_common())
        print("  %-10s freq=%-4d dmg=%-3d  decimals: %s"
              % (names(cp), token_freq[cp], raw_with_damage.get(cp, 0), ds))
    print()
    print("=== MULTI-sign (ligature/additive) raw tokens ===")
    print("  (these are the additive-relation source: editor decimal vs component sum)")
    for tok in sorted(multi_decimals, key=lambda t: -multi_freq[t]):
        decs = multi_decimals[tok]
        ds = ", ".join("%r:%d" % (d, n) for d, n in decs.most_common())
        print("  %-22s freq=%-4d dmg=%-3d  decimals: %s"
              % (names(tok), multi_freq[tok], raw_with_damage.get(tok, 0), ds))
    print()
    print("total distinct single signs:", len(single_decimals))
    print("total distinct multi tokens:", len(multi_decimals))

if __name__ == "__main__":
    main()
