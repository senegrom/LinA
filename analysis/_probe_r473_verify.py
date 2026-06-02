#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Probe 5: verify classification edge cases + cross-check ideograms.js gloss."""
import sys, json, collections, re
sys.stdout.reconfigure(encoding="utf-8")

PATH = "E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json"
RAW = json.load(open(PATH, encoding="utf-8"))

# Check ideograms.js for glosses of GAL, VAS, VS, *4NN, O, *164, *322
ideo = open("E:/OneDrive/Coding/LinA/data/lineara.xyz/ideograms.js", encoding="utf-8").read()
print("ideograms.js length:", len(ideo))
for key in ["GAL", "VAS", '"VS"', "*411", "*164", "*322", "*401", '"O"', "*409"]:
    idx = ideo.find(key)
    if idx >= 0:
        print(f"\n  found {key!r} at {idx}: ...{ideo[max(0,idx-40):idx+120]}...")
    else:
        print(f"\n  {key!r}: NOT in ideograms.js")
