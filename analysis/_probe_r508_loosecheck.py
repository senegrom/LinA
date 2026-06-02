#!/usr/bin/env python3
r"""Check the loose-match classification for subscript readings.  In _verify
I compared the BARE skeleton string ('ki-ri-ta2'); in the main script the
reading comes from read_token and the matcher runs on it.  Confirm both agree
and explain the summary bucketing (loose vs the SINGLE proposed comparand).
"""
import io, sys, importlib.util
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
spec = importlib.util.spec_from_file_location(
    "r421", "E:/OneDrive/Coding/LinA/analysis/r421_linb_value_transfer_audit.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

for tok, comp in [("KI-RI-TA2", "ko-ri-to"), ("DA-RI-DA", "ti-ri-to"),
                  ("TA-NA-TI", "ta-na-to"), ("A-KA-RU", "a-ke-ro"),
                  ("KI-RE-TA2", "ko-re-te")]:
    rdg = m.read_token(tok.split("-"))
    print(f"{tok:12s} reading={rdg!r:14s}  "
          f"LOOSE(reading,comp)={m.skeleton_match(rdg, comp)}  "
          f"STRICT={m.strict_match(rdg, comp)}")
