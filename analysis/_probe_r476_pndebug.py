import importlib.util, sys
sys.stdout.reconfigure(encoding="utf-8")
spec = importlib.util.spec_from_file_location("r476","E:/OneDrive/Coding/LinA/analysis/r476_document_genre_typology.py")
r476 = importlib.util.module_from_spec(spec); spec.loader.exec_module(r476)
for t in ["KU-PA₃-NU","I-RA₂","DA-KA","SI-KA","QE-RA₂-U"]:
    n=r476.normsub(t)
    print(f"{t!r:14s} norm={n!r:12s} units={n.split('-')} non_pn={n in r476.KNOWN_NON_PN} "
          f"comm={r476.commodity_base(t)} pn={r476.is_pn_like(t)}")
    for u in n.split("-"):
        print(f"      {u!r:6s} in AB_SYLL? {u in r476.AB_SYLL}")
print("PA3 in AB_SYLL?", "PA3" in r476.AB_SYLL)
print("RA2 in AB_SYLL?", "RA2" in r476.AB_SYLL)
