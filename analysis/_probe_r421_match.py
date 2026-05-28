import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import importlib.util
spec = importlib.util.spec_from_file_location("r421", "E:/OneDrive/Coding/LinA/analysis/r421_linb_value_transfer_audit.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

def show(tok):
    signs = tok.split("-")
    r = m.read_token(signs)
    print(f"{tok:16s} -> reading={r!r}  syl={m.syllabify(r)}")
    print(f"    strict hits:", [(rn,ref) for rn,ref,gl in m.best_reference_hit(r, m.strict_match)])
    print(f"    loose  hits:", [(rn,ref) for rn,ref,gl in m.best_reference_hit(r, m.skeleton_match)][:6])

for t in ["RU-KI-TO","I-DA","PA-I-TO","SU-KI-RI-TA","SE-TO-I-JA","KU-NI-SU",
          "DI-KI-TE","JA-DI-KI-TE","KU-RO","SA-RA2","JA-SA-SA-RA-ME","DA-RE",
          "WI-NA-DU","DA-WA"]:
    show(t)

# sanity: strict should reject a vowel-class violation
print("\nVOWEL-CLASS REJECT TEST (should be False):")
print("  strict('ru-ki-ta','ru-ki-to') =", m.strict_match("ru-ki-ta","ru-ki-to"))
print("  strict('ra-ki-to','ru-ki-to') =", m.strict_match("ra-ki-to","ru-ki-to"))
print("  loose ('ra-ki-to','ru-ki-to') =", m.skeleton_match("ra-ki-to","ru-ki-to"))
print("  strict('ru-ki-to','ru-ki-to') =", m.strict_match("ru-ki-to","ru-ki-to"))
print("\nREF_BY_LEN buckets:", {k:len(v) for k,v in sorted(m.REF_BY_LEN.items())})
