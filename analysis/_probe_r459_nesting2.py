import sys
from fractions import Fraction as F
sys.stdout.reconfigure(encoding="utf-8")

print("HT127b structure:")
print("  Line0/1: damage")
print("  NE 13")
print("  KU-RO *307 156   <- subtotal/header for *307 group")
print("  KU 72 / VIR+*313c 24 / KI+MU 15 / *301 11 / KI+MU 14")
print("  KU-RO 291        <- grand total")
print()
print("  Hypothesis A (grand = first-KU-RO + following entries):")
print("    156 + (72+24+15+11+14) =", 156 + (72+24+15+11+14), " vs 291  -> resid", 156+(72+24+15+11+14)-291)
print("  Hypothesis B (grand = first-KU-RO + following entries + NE13):")
print("    156 + 13 + (72+24+15+11+14) =", 156+13+(72+24+15+11+14), " vs 291")
print("  Hypothesis C (291 = NE13 + 156 + 72+24+15+11+14 minus something)")
print("    all visible numbers:", 13+156+72+24+15+11+14)
print()

print("HT123+124a OLIV/*308/KI-RO table:")
oliv = [F(31), F(63,2), F(16), F(15)]   # 31, 31 1/2, 16, 15
st308 = [F(8)+F(1,4), F(8)+F(3,4), F(4)+F(1,6), F(4)+F(1,4)]
kiro_col = [F(1)+F(3,10), F(3,10), F(3,4), F(3,4)]
print("  OLIV entries:", [str(x) for x in oliv], "sum=", sum(oliv,F(0)), " vs KU-RO OLIV 93 1/2 =", F(187,2))
print("    resid:", sum(oliv,F(0)) - (F(93)+F(1,2)))
print("  *308 entries:", [str(x) for x in st308], "sum=", sum(st308,F(0)), " vs KU-RO 25 ~1/6 =", F(25)+F(1,6))
print("    resid:", sum(st308,F(0)) - (F(25)+F(1,6)))
print("  KI-RO column:", [str(x) for x in kiro_col], "sum=", sum(kiro_col,F(0)), " vs final KI-RO 6")
print("    resid (kiro col sum vs 6):", sum(kiro_col,F(0)) - 6)
print()
print("  Deficit model per row: does OLIV_row - *308_row = KI-RO_row?")
for i in range(4):
    print(f"    row{i}: OLIV {oliv[i]} - *308 {st308[i]} = {oliv[i]-st308[i]}  ; KI-RO={kiro_col[i]}")
print("  Deficit model: KU-RO OLIV(93.5) - KU-RO *308(25 1/6) =", (F(187,2))-(F(25)+F(1,6)), " vs KI-RO 6? no")
print("  Alt: is *308 a SECOND commodity (assessment), OLIV delivered, KI-RO=shortfall?")
