import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r462_libation_pericope_template as M

corpus = M.load_corpus()
e = corpus["HT90"]
raw = e.get("transliteratedWords")
print("RAW:", raw)
seq = M.clean_seq(raw)
print("clean_seq:", seq)
seqn = [M.normsub(t) for t in seq]
print("normsub:", seqn)
text = " ".join(seqn)
print("text repr:", repr(text))
print("'SI-RU' in text:", "SI-RU" in text)
for m in M.SUBSTRING_MARKERS:
    if m in text:
        print("  MATCH:", repr(m))
print("SUBSTRING_MARKERS sample:", M.SUBSTRING_MARKERS[:3], "... contains SI-RU?", "SI-RU" in M.SUBSTRING_MARKERS)
