"""R462 probe: why do only some HT tablets surface as substring false-positives?
Check HT55a/HT90/HT115a against the prefix-substring markers on the cleaned text."""
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

DATA = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
data = json.load(open(DATA, encoding="utf-8"))

SEP = {"\U00010101", "\U0001076b", "—", "≈", "", "·", "|", ":", "–", "?", "\U00010100"}
def is_num(s):
    if re.fullmatch(r"\d+", s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if any(0x10120 <= ord(c) <= 0x1013F for c in s):
        return True
    if any(ch in "¹²³⁴⁵⁶⁷⁸⁹⁰½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞" for ch in s):
        return True
    return False
def clean(tw):
    out = []
    for t in (tw or []):
        if not isinstance(t, str): continue
        s = t.strip()
        if not s or s == "\n" or s in SEP or is_num(s): continue
        out.append(s)
    return out
def normsub(s):
    return s.replace("₂","2").replace("₃","3").replace("₄","4").replace("₅","5")

SUBSTRING_MARKERS = ["A-TA-I-*301","TA-NA-I-*301","JA-TA-I-*301","A-NA-TI-*301",
 "JA-SA-SA-RA","A-SA-SA-RA","SA-SA-RA","U-NA-KA-NA","U-NA-RU-KA",
 "I-PI-NA-MA","I-PI-NA-MI","I-PI-NA","SI-RU-TE","SI-RU",
 "JA-DI-KI-TE","A-DI-KI-TE","JA-DI-KI-TU","*301-WA","*301-U"]

for n in ["HT55a","HT90","HT115a"]:
    e = data[n]
    seqn = [normsub(t) for t in clean(e.get("transliteratedWords"))]
    text = " ".join(seqn)
    matched = [m for m in SUBSTRING_MARKERS if m in text]
    print(n, "cleaned:", seqn)
    print("   substring markers matched:", matched)
    print()
