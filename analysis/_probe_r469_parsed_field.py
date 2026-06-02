"""R469 -- peek at parsedInscription/words/names fields for HT1 & HT123+124a,
to see if they give cleaner structural info than transliteratedWords."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
raw = json.load(open("E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json",
                     encoding="utf-8"))
for tid in ["HT1", "HT123+124a", "HT88"]:
    v = raw[tid]
    print("=" * 60, tid)
    for f in ["parsedInscription", "words", "names", "translatedWords"]:
        val = v.get(f)
        s = repr(val)
        print("  %-20s : %s" % (f, s[:400]))
    print()
