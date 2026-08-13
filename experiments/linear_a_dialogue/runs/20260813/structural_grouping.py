# -*- coding: utf-8 -*-
"""
Blind structural grouping of 25 supplied texts.
No corpus lookup, no metadata: only the codepoint content of the 25 strings.
"""
import sys, unicodedata, itertools, collections

sys.stdout.reconfigure(encoding="utf-8")

T = {}
T[1] = """𐙁𐘾𐘭𐘃𐄁𐘸𐘁𐄁𐘉𐘻
𐘅𐘤𐄁𐘉𐘲𐄇𐘻𐘹𐄇𐙂
𐘴𐘕𐄇𐙁𐘘𐄇𐙂𐘰𐘯𐄇𐘹
𐘶𐙁𐄇𐘉𐘆𐘻𐄇𐘻𐘘𐘳
𐘴𐘙𐄇𐘃𐘱𐘙𐄇𐘅𐘀𐘙𐄇
𐙂𐘁𐄐
—
𐘞𐘳𐄁𐙂𐙂𐘀𐘴𐄇𐘺𐘞𐘚
𐘠𐄇𐘀𐘻𐘯𐄇𐘀𐘗𐙂
𐘠𐄇𐘸𐘀𐘁𐄇"""
T[2] = """𐘰𐘝𐘅𐄁𐙉𐘰𐄁𐚿𐄐𐄈𐘆
𐘭𐘅𐄁𐚴𐄓𐄉𐝆𐘸𐘆
𐘝𐄋𐝆𐝅𐘇𐘈𐄁𐘚
𐛭𐄑𐄌𐝆𐝃𐘞𐘽𐄑𐘌𐘌
𐘘𐄁𐘚𐛭𐄋𐙇𐘚
𐄌𐘦𐘶𐙂𐄇𐝆𐘵𐘠
𐝫𐄁𐝫𐄉𐘀𐘭𐘀𐚦𐄈𐚃𐄈
𐘰𐘝𐘅𐝫𐘂𐘈𐘱𐄑
𐙇𐄐𐝄𐝫𐘾𐄊"""
T[3] = """𐝫𐜙𐝆𐘆𐘤𐝫
𐝫𐘃𐘯𐘙𐝫
𐝫𐘸𐘞𐘗𐜙𐝆𐚇
𐝫𐙗𐝫𐝆𐘭𐘳𐘧𐜙𐝫
𐝫𐘔𐄇𐜙𐝆𐘕𐄇𐘂𐝫
𐝫𐘙𐄁𐙺𐄇𐜙𐝆𐘢𐘞𐝫
𐝫𐜙𐙄𐘙𐘃𐄁𐙚𐄇
𐝫𐄎𐙗𐄈𐝆𐝁"""
T[4] = """𐝫𐘴𐘭𐄁𐘉𐘦𐘍𐄈
𐝫𐄈𐘀𐘤𐙈𐄈𐘂
𐝫𐄁𐝫𐘆𐄇𐘃𐘸𐄈
𐘌𐙠𐘚𐄉𐘱𐘻𐘀𐘙𐄇
𐘤𐘀𐘙𐄇𐙰𐘆𐘴𐄇𐘂𐘦𐄇
𐙂𐘰𐘯𐄇𐘂𐘳𐘗𐄇𐙚𐘹𐄇
𐝫𐘬𐄇𐙂𐘰𐘯𐄇𐘀𐘭𐘀𐄇
𐙂𐘁𐄒𐄇𐙂𐘀𐄇"""
T[5] = """𐘸𐘳𐘚𐄁𐙋𐄒𐄇
𐙜𐄎𐝃𐘸𐘁𐄇𐝎
𐘫𐙍𐙋𐄒𐄇𐝆𐙜𐄎
𐝕𐘸𐘁𐝎𐘞𐘘𐙋𐄐𐄌
𐙜𐄊𐝀𐝫𐘸𐘁𐝆𐝃
𐘀𐘹𐙋𐄐𐄋𐙜𐄊𐝃
𐘸𐘁𐝕𐙂𐘁𐙋
𐄘𐄉𐝆𐙜𐄁𐙂𐘁𐝫𐄑
𐄋𐝅𐘸𐘁𐄌𐝫"""
T[6] = """𐝫
𐝫𐘗𐝫𐄁𐝫𐘸𐙺𐄊𐜙𐄇𐝫
𐝫𐘚𐜚𐝇𐘡𐘅𐘤𐄁
𐛪𐄐𐜙𐝆𐘚𐘱𐘂𐘋𐄁𐘳𐘳𐄁
𐘌𐘠𐘸𐙇𐄊𐜙𐝁𐘈𐙙𐄁𐙂
𐝫𐄁𐝫𐘺𐘡𐛪𐝫𐄐𐄎𐜙𐄇𐝆𐝃𐝉𐝫
𐝫𐝁𐝌"""
T[7] = """𐝫𐘍𐙭𐜓𐄐𐄋𐝃𐜋𐄑𐄈𐘗
𐘸𐄋𐜌𐄉𐝆𐜗𐝫𐜋𐄍𐝆
—
𐘇𐘬𐝫𐄁𐝫𐜓𐄔𐄇𐜔𐄈𐝂
𐜕𐄇𐜌𐄊𐝆𐝫𐙋𐄊𐝫
—
𐘇𐘀𐜋𐄑𐄇𐜗𐄈𐝫
𐝫𐘺𐘇𐘬𐘮𐙖𐝫𐄍𐝂
—
𐘇𐙂𐘹𐚕𐝫𐘸𐄋𐜖𐄇
—"""
T[8] = """𐘤𐝫𐄁𐝫𐘗𐘠𐄇𐘾𐘌𐄈
—
𐘇𐘬𐘍𐄇𐘷𐘳𐘙𐄇
—
𐘷𐘠𐘃𐄇𐘵𐘾𐘻𐘍𐘤
—
𐘚𐘅𐄇
—
𐘵𐘃𐘱𐄇
—
𐘴𐘅𐘹𐘲𐄇𐘝𐘻𐄇𐘹
—
𐘲𐄇𐙁𐘠𐘍𐘚𐘃𐄇
—
𐙁𐘃𐘠𐄇𐙁𐘾𐘚𐘳𐄇"""
T[9] = """𐙞𐝫𐘟𐘫𐘢𐄝𐙝𐝫𐄚𐄘
𐙞𐘸𐘫𐄔𐙝𐘀𐘫𐝫𐄐𐘂
𐘀𐘘𐙝𐘶𐘸𐄙𐙝𐘭𐘶𐝫𐙝𐝫𐄌𐙇
𐄗𐄊𐙟𐘀𐘶𐄐𐄍𐝫
𐙟𐘘𐘾𐄒𐙝𐘭𐘮𐘶𐄙𐄕
𐝫𐙞𐘭𐘶𐄚𐄔𐙞𐝫
𐝫"""
T[10] = """𐘨𐘯𐘴𐘱𐄁𐘚𐄁𐛯𐘭𐘳𐙁
𐘯𐘣𐄈𐙕𐘉𐘴𐘅𐘐
𐘗𐘻𐘅𐄇𐘈𐙂𐘹𐝆
𐘂𐘴𐘗𐄇𐘇𐘈𐘱𐝂𐝂𐝂𐝂
𐘾𐘊𐘘𐄇
𐘭𐘲𐙁𐝫
𐘲𐄈𐝂𐝫
𐝫"""
T[11] = """𐝫𐘞𐘴𐄁𐘃𐄁𐙍𐝫
𐝫𐄐𐄎𐘛𐘠𐝫𐄁𐝫𐄌𐘆𐝫
𐝫𐄊𐝃𐘾𐝫
𐝫𐙇𐝫𐄊𐘺𐝫
𐝫𐘯𐄐𐄍𐝫
𐝫𐄑𐄋𐝫
𐝫
𐝫𐙂𐝫
𐝫𐄇𐘂𐘚𐘸𐝫
𐝫𐄎
𐘞𐘁𐘿𐝫
𐝫𐄑𐄎
𐝫
𐝫"""
T[12] = """𐝫𐄁𐝫𐘠𐘞𐄁𐘫𐘺𐄁𐚪𐝫
𐝫𐄋𐚢𐘌𐘰𐄐𐚯𐘲𐘫𐄐
𐝫𐚰𐘾𐘁𐘰𐄐𐘞𐘱𐙁𐄒𐝫
𐝫𐄐𐘸𐘦𐙁𐙯𐘅
𐝫𐚢𐝫𐄜𐚢𐘲𐘰𐘴𐄛
𐚢𐘂𐘳𐘿𐄤"""
T[13] = """𐝫
𐝫𐄁𐝫𐘽𐘬𐝫
𐝫𐘳𐘅𐘠𐄁𐄇𐝫
𐝫𐘭𐄇𐘲𐘸𐝫
𐝫𐄇𐘠𐘬𐘝𐄇𐝫
𐝫𐘤𐘴𐄇
𐘇𐘘𐄇𐚞𐄇𐙢𐄇𐙂
𐘰𐘯𐄇𐘹𐘲𐘜𐄇𐘸𐄇
—
𐝫𐄋𐘹𐄊𐘸𐄇𐝫
𐝫"""
T[14] = """𐝫
𐝫𐘡𐝫
𐘢𐝫𐄁𐝫𐘈𐝫𐄋𐘱𐘄𐘱
𐝫𐄉𐝫𐘇𐘠𐘘𐄊𐘱
𐘂𐄇𐝫𐝫𐄁𐝫𐘹𐘋𐘈𐄐𐄎
𐘿𐘤𐙀𐘡𐄊𐘛
𐘯𐙁𐘙𐄐𐄉𐘤𐘢
𐘸𐄋𐘡𐙃𐄔
𐘾𐘆𐄉"""
T[15] = """𐘸𐘴𐄁𐘇𐘳𐘙𐄁𐘝𐝆
𐙂𐘹𐘺𐘙𐝓𐘇𐘭
𐘝𐘳𐄇𐝫𐝁𐝁𐘳𐘚𐘯𐙁
𐘂𐝆𐙁𐘾𐘚𐘈𐄈𐝃𐝆
𐘀𐘚𐘢𐘳𐄈𐝆
𐘾𐘚𐘁𐄊𐝒"""
T[16] = """𐘇𐘳𐘚𐙕𐘮𐘡𐄁𐘇𐘆𐘸𐘃𐘃𐝫𐄁
𐄁𐝫𐘙𐄁𐘢𐘃𐘭𐄁𐘇𐘺𐘇𐘗𐄁𐘇
𐘞𐘞𐘴𐘋𐄁𐘉𐘅𐘘𐘾𐘅𐘠𐄁
𐘚𐘢𐘅𐘻𐘅𐝫𐘤𐘘𐝫𐄁𐝫𐄁𐘚𐘅𐘱𐘂𐘌"""
T[17] = """𐝫𐘤𐝫𐘤𐘍𐘗𐙠𐄁𐘀𐘬𐘻𐘗𐄁𐘌𐘻𐘨𐘅𐘴𐄁𐘇𐘮𐘢𐄁𐘃𐘲𐘦𐘈𐘥𐘚𐄁𐘇𐘀𐘴𐄁𐘠𐘆𐘃𐘌𐘠𐄁𐘳𐘞𐘍𐄁𐘳𐘃𐘚𐘥𐘍𐘙𐄁𐝫"""
T[18] = """𐘇𐘳𐘚𐙕𐘮𐘱𐄁𐘱𐘆𐘸𐘹𐘹𐄁𐘱𐘞𐘞𐘴𐝫𐘋𐄁𐘉𐘅𐘾𐘅𐝫𐘤𐝫𐄁𐝫𐘚𐘢𐘅𐙁𐄁
𐘤𐘘𐘃𐄁𐘳𐘅𐘴𐘃𐘉𐘠𐘯𐄁𐘚𐝫𐄁𐝫"""
T[19] = """𐘇𐘳𐘚𐙕𐘮𐘱𐄁𐘇𐘆𐘸𐘃𐝫
𐝫𐘘𐝫𐝫𐘴𐘋𐝫
𐝫𐘇𐝫𐝫𐘗𐄁𐘉𐘅𐘘𐘾𐝫𐝫𐘱𐘤
𐄁𐘇𐘂𐘬𐝫𐝫𐘱𐝫𐝫𐘱𐘂𐘌"""
T[20] = """𐝫𐘅𐘤𐄁𐘚𐘢𐘅𐙁𐝫𐄁𐝫𐘚𐙂𐘰𐘅𐘹𐘅𐘃𐝫
𐝫𐘢𐘻𐘅𐘃𐄁𐘚𐘅𐘱𐘙𐘳𐝫𐄁𐝫𐘌𐄁"""
T[21] = """𐘇𐘳𐘚𐙕𐘮𐘱
𐘹𐘘𐘞𐄁𐘬𐙦𐘙𐄁𐘚𐘀
𐘇𐄁𐘉𐘅𐘾𐘅𐘤𐄁𐘚
𐘢𐘅𐙁𐄁𐘤𐘘𐘃"""
T[22] = """𐝫𐘯𐄁𐘰𐘡𐄁𐘱𐘆𐘸𐘃𐘃𐙛𐘜𐘙𐄁𐘹𐘋𐘚
𐘱𐘞𐝫𐘉𐘅𐘾𐘅𐘤𐝫
𐘚𐘢𐝫"""
T[23] = """𐝫𐘳𐄁𐘣𐘃𐘱𐘕𐄁𐘉𐘿𐘠𐄁𐘱𐘞𐘞𐘴𐘋𐄁𐘳𐘯𐘝𐘸𐘅𐄁𐘝𐘯𐘝𐄁𐝫𐄁𐝫𐘚𐝫𐄁𐝫"""
T[24] = """𐘇𐘳𐘚𐙕𐘮𐘱𐄁𐘵𐘲𐘌𐘙𐄁
𐘱𐘞𐘞𐘴𐘋𐄁𐘉𐘅𐘾𐘅𐘤𐝫
𐝫𐘅𐙁𐘤𐘘𐝫"""
T[25] = """𐙍𐄒𐄈𐘆𐘆𐘾𐘈𐄁𐘇𐘞𐘕𐘗𐄁𐘇𐘈
𐘇𐘳𐘚𐙕𐘦𐘾𐄁𐘇𐘙𐘢𐘙𐘅𐄁𐘠𐘠𐙂"""

SEP = 0x10101
DASH = "—"


def cls(ch):
    cp = ord(ch)
    if cp == SEP:
        return "SEP"
    if 0x10107 <= cp <= 0x10133:
        return "NUM"
    if 0x10600 <= cp <= 0x10652:
        return "SYL"        # AB signs (shared Linear A/B syllabary)
    if 0x10653 <= cp <= 0x1073F:
        return "ALOG"       # A-only signs: logograms / ligatures / metrograms
    if 0x10740 <= cp <= 0x1075F:
        return "FRAC"       # A7xx fraction & measure signs
    if 0x10760 <= cp <= 0x1076A:
        return "A8"
    if cp == 0x1076B:
        return "GAP"        # unassigned codepoint used here as a damage marker
    if ch == DASH:
        return "RULE"
    return "OTHER"


def name(ch):
    try:
        return unicodedata.name(ch)
    except ValueError:
        return "<unassigned U+%04X>" % ord(ch)


def phon(ch):
    n = name(ch)
    if n.startswith("LINEAR A SIGN "):
        rest = n[len("LINEAR A SIGN "):].split()
        return rest[-1] if len(rest) > 1 else rest[0]
    if n.startswith("AEGEAN NUMBER "):
        return "#" + n[len("AEGEAN NUMBER "):].replace(" ", "")
    if n.startswith("AEGEAN WORD SEPARATOR"):
        return "|"
    return "?"


def tl(s):
    """transliterate a line"""
    out = []
    for ch in s:
        c = cls(ch)
        if c == "GAP":
            out.append("[]")
        elif c == "SEP":
            out.append(" | ")
        elif c == "NUM":
            out.append(" " + phon(ch) + " ")
        elif c == "FRAC":
            out.append("{" + phon(ch) + "}")
        elif c == "ALOG":
            out.append("<" + phon(ch) + ">")
        elif c == "SYL":
            out.append(phon(ch) + "-")
        else:
            out.append(ch)
    return "".join(out).replace("- ", " ").replace("-|", " |")


rows = []
for k in sorted(T):
    txt = T[k]
    lines = [l for l in txt.split("\n")]
    body = "".join(lines)
    c = collections.Counter(cls(ch) for ch in body)
    nlines = len([l for l in lines if l.strip() and l.strip() != DASH])
    signs = c["SYL"] + c["ALOG"] + c["FRAC"] + c["A8"]
    rows.append(dict(
        id=k, lines=nlines, signs=signs,
        SEP=c["SEP"], NUM=c["NUM"], SYL=c["SYL"], ALOG=c["ALOG"],
        FRAC=c["FRAC"], GAP=c["GAP"], RULE=c["RULE"],
        nonsyl=c["ALOG"] + c["FRAC"],
        sep_per_line=round(c["SEP"] / max(nlines, 1), 2),
        num_per_line=round(c["NUM"] / max(nlines, 1), 2),
        # who does the delimiting?
        delim_ratio=round(c["SEP"] / max(c["SEP"] + c["NUM"], 1), 2),
        nonsyl_pct=round(100.0 * (c["ALOG"] + c["FRAC"]) / max(signs, 1), 1),
    ))

hdr = ["id", "lines", "signs", "SEP", "NUM", "SYL", "ALOG", "FRAC", "GAP", "RULE",
       "sep_per_line", "num_per_line", "delim_ratio", "nonsyl_pct"]
print("=" * 110)
print("PER-TEXT SIGN-CLASS PROFILE")
print("  SEP=word divider  NUM=numeral  SYL=AB syllabary  ALOG=A-only logogram/ligature")
print("  FRAC=A7xx fraction sign  GAP=U+1076B damage marker  RULE=em-dash section rule")
print("  delim_ratio = SEP / (SEP+NUM)   -> 1.00 = words divided by dots only, 0.00 = by numerals only")
print("=" * 110)
print("".join(h.rjust(13) for h in hdr))
for r in rows:
    print("".join(str(r[h]).rjust(13) for h in hdr))

# ---------------------------------------------------------------- shared n-grams
print()
print("=" * 110)
print("SHARED SYLLABIC n-GRAMS  (n=4..6, GAP/SEP/NUM stripped, appearing in >=2 texts)")
print("=" * 110)
pure = {}
for k in sorted(T):
    pure[k] = "".join(ch for ch in T[k].replace("\n", "") if cls(ch) == "SYL")

grams = collections.defaultdict(set)
for k, s in pure.items():
    for n in (4, 5, 6):
        for i in range(len(s) - n + 1):
            grams[s[i:i + n]].add(k)

shared = {g: ks for g, ks in grams.items() if len(ks) >= 2}
# keep maximal ones
maximal = []
for g, ks in sorted(shared.items(), key=lambda x: (-len(x[0]), -len(x[1]))):
    if any(g in h and ks <= hk for h, hk in maximal):
        continue
    maximal.append((g, ks))
for g, ks in sorted(maximal, key=lambda x: (-len(x[1]), -len(x[0]))):
    print("  %-28s  %s   texts: %s" % ("-".join(phon(c) for c in g), "", sorted(ks)))

# ---------------------------------------------------------------- run lengths
print()
print("=" * 110)
print("TOKEN SHAPE: length of uninterrupted syllabic runs, and what terminates them")
print("=" * 110)
for k in sorted(T):
    s = T[k].replace("\n", "")
    runs, cur, term = [], 0, collections.Counter()
    for ch in s:
        c = cls(ch)
        if c in ("SYL", "GAP"):
            cur += 1
        else:
            if cur:
                runs.append(cur)
                term[c] += 1
            cur = 0
    if cur:
        runs.append(cur)
        term["EOT"] += 1
    avg = sum(runs) / len(runs) if runs else 0
    print("  %02d  n_tok=%-3d avg_len=%-5.2f max=%-3d terminators=%s"
          % (k, len(runs), avg, max(runs) if runs else 0, dict(term)))

# ---------------------------------------------------------------- transliteration
print()
print("=" * 110)
print("TRANSLITERATION  ( [] = damage marker,  | = word divider,  <> = A-only logogram,  {} = fraction )")
print("=" * 110)
for k in sorted(T):
    print("\n--- %02d ---" % k)
    for line in T[k].split("\n"):
        print("    " + (tl(line) if line.strip() else ""))
