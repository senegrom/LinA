"""R519 PROBE -- inspect lexicon.json so we don't reinvent a comparand list.

(We will NOT use a LinA-internal lexicon as a comparand source -- that would be
circular.  This is only to see what is there.)
"""
import json
import sys
import itertools

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

d = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/lexicon.json",
                   encoding="utf-8"))
print("type:", type(d).__name__, "len:", len(d))
it = d.items() if isinstance(d, dict) else enumerate(d)
for k, v in itertools.islice(it, 6):
    print(repr(k), "->", repr(v)[:200])
