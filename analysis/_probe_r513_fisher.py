"""Verify the Fisher-exact p-value for the 2x2 heading contrast
VIR+KA (7/10 head) vs VIR+*313x (0/7 head), stdlib only."""
import math


def fisher_two_sided(a, b, c, d):
    """2x2 table [[a,b],[c,d]] two-sided Fisher exact via summing all tables
    with the same margins whose probability <= observed."""
    n = a + b + c + d
    r1, r2 = a + b, c + d
    c1, c2 = a + c, b + d

    def logfact(x):
        return math.lgamma(x + 1)

    def logp(a_):
        b_ = r1 - a_
        c_ = c1 - a_
        d_ = r2 - c_
        if min(a_, b_, c_, d_) < 0:
            return None
        return (logfact(r1) + logfact(r2) + logfact(c1) + logfact(c2)
                - logfact(n) - logfact(a_) - logfact(b_) - logfact(c_)
                - logfact(d_))

    p_obs = logp(a)
    lo = max(0, a - d)
    hi = min(r1, c1)
    total = 0.0
    for a_ in range(lo, hi + 1):
        lp = logp(a_)
        if lp is not None and lp <= p_obs + 1e-9:
            total += math.exp(lp)
    return total


# VIR+KA: 7 head, 3 not.  VIR+*313x: 0 head, 7 not.
# table: rows = class (KA, *313x), cols = (head, not-head)
p = fisher_two_sided(7, 3, 0, 7)
print(f"VIR+KA 7/10 head vs VIR+*313x 0/7 head: Fisher two-sided p = {p:.5f}")

# also the 70% vs 0% as raw rates
print(f"  KA head-rate    = {7/10:.2f}")
print(f"  *313x head-rate = {0/7:.2f}")
