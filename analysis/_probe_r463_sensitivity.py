"""R463 sensitivity: does keeping *NNN interior signs inflate H1/MI?
Compute headline metrics on (A) full clean stream incl *NNN, (B) *NNN dropped.
Also check: are *NNN signs hapax-heavy (the audit's inflation worry)?
"""
import sys, re, math
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")

# load functions from the main module without running main
src = open("E:/OneDrive/Coding/LinA/analysis/r463_infotheoretic_typology.py", encoding="utf-8").read()
src = src.replace('if __name__ == "__main__":\n    main()', 'pass')
m = {}
exec(compile(src, "r463", "exec"), m)

S = m["load_streams"]()
syl_words = S["syl_words"]

def metrics(words, label):
    flat = [sg for wd in words for sg in wd]
    sc = Counter(flat)
    inv = len(sc)
    h1 = m["plugin_entropy"](sc)
    h1mm = m["miller_madow_entropy"](sc)
    pairs = []
    for wd in words:
        for a, b in zip(wd[:-1], wd[1:]):
            pairs.append((a, b))
    hp, hmm, n, sf = m["cond_entropy_from_pairs"](pairs)
    mip, mimm = m["mutual_information_from_pairs"](pairs)
    print(f"[{label}] signs={len(flat)} inv={inv} H1={h1:.3f}(MM {h1mm:.3f}) "
          f"H(next|prev)={hp:.3f} MI={mip:.3f}(MM {mimm:.3f}) pairs={n}")
    return flat, sc

# A: full
flatA, scA = metrics(syl_words, "WITH *NNN interior")
# B: drop *NNN interior signs (and any word that becomes empty)
def drop_star(wd):
    return [s for s in wd if not re.fullmatch(r"\*\d+[A-Za-z]?", s)]
wordsB = [drop_star(wd) for wd in syl_words]
wordsB = [wd for wd in wordsB if wd]
metrics(wordsB, "WITHOUT *NNN (R411-like)")

# hapax check on *NNN
star = {s: c for s, c in scA.items() if re.fullmatch(r"\*\d+[A-Za-z]?", s)}
hapax_star = sum(1 for c in star.values() if c == 1)
print(f"\n*NNN signs: {len(star)} types, {sum(star.values())} tokens; "
      f"hapax(freq=1) = {hapax_star} types ({100*hapax_star/len(star):.0f}% of *NNN types)")
plain_hapax = sum(1 for s,c in scA.items() if c==1 and not s.startswith('*'))
print(f"NON-*NNN signs with freq=1: {plain_hapax}")
# contribution of *NNN to H1
total = sum(scA.values())
h_contrib = -sum((c/total)*math.log2(c/total) for c in star.values())
print(f"*NNN share of H1: {h_contrib:.3f} of {m['plugin_entropy'](scA):.3f} bits "
      f"({100*h_contrib/m['plugin_entropy'](scA):.1f}%) on {100*sum(star.values())/total:.1f}% of tokens")
