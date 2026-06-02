"""R463 inventory audit: what are the 137 'signs'? Are any logogram fragments?
Compare against R411's stricter uppercase-only rule. Flag *NNN and any oddities.
"""
import json, sys, re
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import importlib.util
spec = importlib.util.spec_from_file_location("r463", "E:/OneDrive/Coding/LinA/analysis/r463_infotheoretic_typology.py")
# don't exec main; just import functions
m = importlib.util.module_from_spec(spec)
# prevent main() autorun
src = open("E:/OneDrive/Coding/LinA/analysis/r463_infotheoretic_typology.py", encoding="utf-8").read()
src = src.replace('if __name__ == "__main__":\n    main()', 'pass')
exec(compile(src, "r463", "exec"), m.__dict__)

S = m.load_streams()
flat = S["syl_sign_stream_flat"]
sign_counts = Counter(flat)
inv = sorted(sign_counts)
print("Inventory size:", len(inv))
print()
# split into: plain uppercase CV (R411-style), subscript-variant, *NNN, lowercase, weird
plain = []; subv = []; starn = []; lower = []; weird = []
for s in inv:
    if re.fullmatch(r"[A-Z]{1,3}", s):
        plain.append(s)
    elif re.fullmatch(r"[A-Z]{1,3}[0-9]", s):
        subv.append(s)
    elif re.fullmatch(r"\*\d+[A-Za-z]?", s):
        starn.append(s)
    elif any(c.islower() for c in s):
        lower.append(s)
    else:
        weird.append(s)

def show(label, lst):
    print(f"{label}: {len(lst)}")
    print("   ", " ".join(f"{x}({sign_counts[x]})" for x in sorted(lst, key=lambda z:-sign_counts[z])))
    print()

show("PLAIN uppercase CV (R411-style core)", plain)
show("SUBSCRIPT-variant (RA2 etc.)", subv)
show("*NNN interior signs", starn)
show("LOWERCASE-containing", lower)
show("WEIRD/other", weird)

# How many sign TOKENS come from *NNN interior signs?
star_tokens = sum(sign_counts[s] for s in starn)
print(f"*NNN interior sign TOKENS: {star_tokens} of {len(flat)} ({100*star_tokens/len(flat):.1f}%)")
# how many sign tokens from subscript variants
sub_tokens = sum(sign_counts[s] for s in subv)
print(f"subscript-variant sign TOKENS: {sub_tokens} ({100*sub_tokens/len(flat):.1f}%)")
plain_tokens = sum(sign_counts[s] for s in plain)
print(f"plain CV sign TOKENS: {plain_tokens} ({100*plain_tokens/len(flat):.1f}%)")

# R411 normalized subscripts AWAY (RA2 -> RA merged? No: R411 kept them as part of the unit
# but its re_syl allowed [A-Z]{1,3}[sub][sub]; it did NOT merge RA2 into RA).
# Key Q: does R411 get 67 because it normalizes subscripts to MERGE, or because it
# excludes *NNN and lowercase? Let's emulate R411's exact rule.
print("\n=== Emulate R411 exact classification ===")
SEP_CHARS = {"\n", "\U0001076b", "\U00010101", "\U00010100", "—", "", "?", "–"}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗⅔¼¾")
COMMODITY = {"GRA","VIN","OLE","CYP","OLIV","VIR","FIC","VAS","TEL","BOS","OVIS","SUS","CAP","EQU","FAR","LANA","AROM","CROC","RICE","GRA-S"}
re_syl411 = re.compile(r"^[A-Z]{1,3}[₀-₉]?[₀-₉]?$")
re_int = re.compile(r"^\d+$")
WL = {"A-TA-I-*301-WA-JA","TA-NA-I-*301-U-TI-NU","A-NA-TI-*301-WA-JA","*301-WA","*28B-NU-MA-RE"}
def is_logo411(s):
    if s in COMMODITY: return True
    if s in WL: return False
    if s.startswith("*"): return True
    if "+" in s: return True
    if re.search(r"\*\d", s): return True
    if "AROM" in s and "-" in s: return True
    return False
def looks_token411(s):
    if s in WL: return True
    if is_logo411(s): return False
    if "-" in s:
        return all(re_syl411.fullmatch(p) for p in s.split("-"))
    return bool(re_syl411.fullmatch(s))

with open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json", encoding="utf-8") as f:
    data = json.load(f)
toks411 = []
for _id, rec in data.items():
    if not isinstance(rec, dict): continue
    for word in (rec.get("transliteratedWords") or []):
        s = str(word).strip()
        if not s or s in SEP_CHARS or s=="None": continue
        if re_int.fullmatch(s): continue
        if looks_token411(s):
            toks411.append(s.split("-"))
flat411 = [sg for t in toks411 for sg in t]
inv411 = Counter(flat411)
print("R411-emulated: words=", len(toks411), "signs=", len(flat411), "inv=", len(inv411))
print("R411 inventory:", " ".join(sorted(inv411)))
print()
# What signs does R463 have that R411 doesn't?
extra = set(inv) - set(inv411)
print(f"Signs in R463 NOT in R411 ({len(extra)}):")
for s in sorted(extra, key=lambda z:-sign_counts[z]):
    print(f"   {s!r}  freq={sign_counts[s]}")
