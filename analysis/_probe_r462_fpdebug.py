"""Debug substring_only_falsepos by importing the module functions."""
import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, "E:/OneDrive/Coding/LinA/analysis")
import r462_libation_pericope_template as M

corpus = M.load_corpus()
fp = M.substring_only_falsepos(corpus)
print("substr_fp ids:", [r["id"] for r in fp])

# manually check HT90, HT115a
for n in ["HT55a", "HT90", "HT115a"]:
    e = corpus[n]
    seq = M.clean_seq(e.get("transliteratedWords"))
    seqn = [M.normsub(t) for t in seq]
    text = " ".join(seqn)
    is_z = bool(M.Z_RE.search(n))
    has_substr = any(m in text for m in M.SUBSTRING_MARKERS)
    has_token = any(t in M.TOKEN_SLOT for t in seqn)
    print(f"{n}: is_z={is_z} has_substr={has_substr} has_exact_token={has_token} "
          f"-> qualifies_as_substr_fp={(not is_z) and has_substr and (not has_token)}")
    print("   exact tokens present:", [t for t in seqn if t in M.TOKEN_SLOT])
