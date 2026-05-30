"""Probe: why do PKZa11/SYZa2/SYZa4/ZAZb3 register as bridge inscriptions?"""
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path("E:/OneDrive/Coding/LinA")
data = json.loads((ROOT / "data" / "lineara.xyz" / "inscriptions.json").read_text(encoding="utf-8"))

COMMODITY_LOGOS = {
    "GRA", "VIN", "OLE", "CYP", "OLIV", "VIR", "FIC", "VAS", "TEL", "TELA",
    "BOS", "OVIS", "SUS", "CAP", "EQU", "FAR", "LANA", "AROM", "CROC",
    "GRA-S", "HIDE", "NI", "BOSm", "OVISm", "OVISf", "CAPm", "CAPf", "SUSf",
    "*307", "*304", "*308", "*131", "*120",
}
FRAC_CHARS = set("¹²³⁴⁵⁶⁷⁸⁹⁰⁄₀₁₂₃₄₅₆₇₈₉⅛⅙⅔⅚⅜⅝⅞½⅓⅖⅕⅗¼¾")
WS = {"", "\n", "𐄁", "—", "–", "\U0001076b", "\U00010101", "\U00010100", "?"}
NUM_RE = re.compile(r"^\d+$")


def is_numeral(s):
    s = (s or "").strip()
    if not s:
        return False
    if NUM_RE.match(s):
        return True
    if any(0x10740 <= ord(c) <= 0x1077F for c in s):
        return True
    if any(c in FRAC_CHARS for c in s):
        return True
    if "⁄" in s or s.startswith("≈"):
        return True
    return False


def cleaned(rec):
    return [str(t).strip() for t in (rec.get("transliteratedWords") or [])
            if str(t).strip() not in WS and not is_numeral(str(t).strip())]


for tid in ("PKZa11", "SYZa2", "SYZa4", "ZAZb3"):
    rec = data[tid]
    raw = [str(t) for t in (rec.get("transliteratedWords") or [])]
    tc = cleaned(rec)
    print(f"\n{tid} support={rec.get('support')}")
    print("  raw tokens:", raw)
    print("  cleaned   :", tc)
    print("  any bare commodity:", [t for t in tc if t in COMMODITY_LOGOS])
    print("  any numeral in raw:", [t.strip() for t in raw if is_numeral(t.strip())])
