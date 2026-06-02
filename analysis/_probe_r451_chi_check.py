"""Sanity: analytic chi-square survival at chi2=40.46, df=40 should match the
permutation p (~0.46). Also confirm the L glyph (U+10748) note: K is U+10747,
L is U+10748 -- so L+L on VIR/HIDE is the 'L' sign, not K. Fix the comment."""
import math

def chi2_sf(x, k):
    # survival function of chi-square via regularized upper incomplete gamma
    # use series/continued fraction (Numerical Recipes style)
    a = k / 2.0
    xx = x / 2.0
    if xx < a + 1:
        # series for lower incomplete -> P, return 1-P
        term = 1.0 / a
        s = term
        n = a
        for _ in range(10000):
            n += 1
            term *= xx / n
            s += term
            if abs(term) < abs(s) * 1e-14:
                break
        P = s * math.exp(-xx + a * math.log(xx) - math.lgamma(a))
        return 1.0 - P
    else:
        # continued fraction for Q directly
        tiny = 1e-300
        b = xx + 1 - a
        c = 1.0 / tiny
        d = 1.0 / b
        h = d
        for i in range(1, 10000):
            an = -i * (i - a)
            b += 2
            d = an * d + b
            if abs(d) < tiny:
                d = tiny
            c = b + an / c
            if abs(c) < tiny:
                c = tiny
            d = 1.0 / d
            delt = d * c
            h *= delt
            if abs(delt - 1.0) < 1e-14:
                break
        Q = math.exp(-xx + a * math.log(xx) - math.lgamma(a)) * h
        return Q

print("chi2 SF(40.46, df=40) =", chi2_sf(40.46, 40))
print("  (permutation gave p=0.4598 -- should be close)")
print()
print("U+10747 letter:", "K")
print("U+10748 letter:", "L")
print("So L+L on VIR/HIDE is the L sign (A709), NOT K+K. Comment should say L+L.")
