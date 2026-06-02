import sys, json, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
with open(PATH, encoding="utf-8") as f:
    raw = json.load(f)

def content_tokens(rec):
    return [w for w in rec.get("transliteratedWords", [])
            if w != "\n" and isinstance(w, str) and w.strip() != ""]

# Replicate the buggy is_numeral
def is_numeral(tok):
    if tok is None:
        return False
    if tok.isdigit():
        return True
    for ch in tok:
        o = ord(ch)
        if ch.isdigit():
            return True
        if 0x2150 <= o <= 0x215F:
            return True
        if 0xBC <= o <= 0xBE:
            return True
        if 0x10140 <= o <= 0x1018F:
            return True
    return False

for rid in ["HTWa1006", "HTWa1623", "HTWa1849", "HTWa1855"]:
    rec = raw[rid]
    ct = content_tokens(rec)
    print(f"\n{rid}: content={ct}")
    for t in ct:
        flagged = is_numeral(t)
        codepoints = [(c, hex(ord(c))) for c in t]
        print(f"   token={t!r} is_numeral={flagged} codepoints={codepoints}")
