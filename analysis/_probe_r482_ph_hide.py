# -*- coding: utf-8 -*-
"""Verify the 3 Phaistos HIDE docs are genuine (not a parser quirk)."""
import json
import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
import importlib.util
spec = importlib.util.spec_from_file_location(
    "r482", "E:/OneDrive/Coding/LinA/analysis/r482_per_site_archive_profiles.py")
r482 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r482)
raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json",
                     encoding="utf-8"))
for rid, rec in raw.items():
    if (rec.get("site") or "").strip() != "Phaistos":
        continue
    toks = r482.content_tokens(rec)
    hide = [t for t in toks if r482.commodity_group(t) == "hide"]
    if hide:
        print("%-8s support=%-26s hide_toks=%s" % (rid, rec.get("support"), hide))
