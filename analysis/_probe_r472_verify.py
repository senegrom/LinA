"""Verify: (1) per-tablet sign of a>b size gap (independent of permutation);
(2) R464-safety: subscript syllabograms and *NNN are NOT numerals."""
import json, re, sys
from collections import defaultdict
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import importlib.util
spec = importlib.util.spec_from_file_location(
    "r472", "E:/OneDrive/Coding/LinA/analysis/r472_tablet_recto_verso_structure.py")
r = importlib.util.module_from_spec(spec)
# prevent main() from running on import
import builtins
spec.loader.exec_module(r)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

data = json.loads(open(r.CORPUS, encoding="utf-8").read())
two_sided, _ = r.build_inventory(data)
ab = [t for t in two_sided if t["labels"] == ("a", "b")]

# (1) sign test on content length
a_longer = b_longer = tie = 0
for t in ab:
    pa = r.profile_side(data[t["a_id"]])
    pb = r.profile_side(data[t["b_id"]])
    if pa["n_content"] > pb["n_content"]:
        a_longer += 1
    elif pb["n_content"] > pa["n_content"]:
        b_longer += 1
    else:
        tie += 1
print("(1) content-length sign test over %d a/b tablets:" % len(ab))
print("    side a longer: %d   side b longer: %d   tie: %d" % (a_longer, b_longer, tie))
# binomial-ish: probability of >= a_longer successes under p=0.5 (excluding ties)
n = a_longer + b_longer
from math import comb
p_two = 2 * sum(comb(n, k) for k in range(max(a_longer, b_longer), n + 1)) / (2 ** n)
print("    two-sided sign-test p (ties dropped, n=%d) = %.2e" % (n, min(p_two, 1.0)))

# (2) R464-safety
print("\n(2) R464-safety checks (token classification):")
tests = ["KU-PA₃-NU", "*306", "*306-TU", "QA-*310-I", "7", "65", "¹⁄₂", "RA-RI",
         "KU-RO", "PO-TO-KU-RO", "KI-RO", "OLIV", "*556", "VIR+[?]"]
print("    %-14s numeral? commodity? pn? total?" % "token")
for t in tests:
    print("    %-14s %-8s %-10s %-5s %s"
          % (repr(t), r.is_numeral_token(t), r.commodity_of(t),
             r.is_pn_like(t), r.is_total_word(t)))
