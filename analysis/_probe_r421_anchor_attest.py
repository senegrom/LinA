import json, io, sys, re
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

d = json.load(open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', encoding='utf-8'))
SUB = {'₀':'0','₁':'1','₂':'2','₃':'3','₄':'4','₅':'5','₆':'6','₇':'7','₈':'8','₉':'9'}
def norm(t): return ''.join(SUB.get(c,c) for c in t)

# collect all normalized tokens + which records, plus substring search
targets = ["RU-KI-TO","DI-KI-TE","JA-DI-KI-TE","I-DA","I-DA-MA-TE","A-DI-KI-TE",
           "JA-SA-SA-RA","JA-SA-SA-RA-ME","DA-MA-TE","A-TA-NA","KU-NI-SU","PA-I-TO"]
tokfreq = Counter()
recs_with = {t: [] for t in targets}
allnorm = set()
for k,e in d.items():
    tw = e.get('transliteratedWords') or []
    toks = [norm(x) for x in tw if isinstance(x,str)]
    line = " ".join(toks)
    for t in toks:
        tokfreq[t]+=1
        allnorm.add(t)
    for tg in targets:
        if tg in toks:
            recs_with[tg].append(k)

print("EXACT-TOKEN attestation in transliteratedWords:")
for tg in targets:
    print(f"  {tg:16s} exact_tok_freq={tokfreq.get(tg,0):3d}  recs={recs_with[tg][:6]}")

# also check parsedInscription / words / translatedWords for RU-KI-TO etc (substring on raw)
print("\nSubstring search across parsedInscription field (raw):")
for tg in ["RU-KI-TO","DI-KI-TE","JA-DI-KI-TE"]:
    hits=[]
    for k,e in d.items():
        pi = e.get('parsedInscription') or ""
        if isinstance(pi,str) and tg.replace("-","") in pi.replace("-","").replace(" ",""):
            hits.append(k)
    print(f"  {tg:16s} parsedInscription substring recs={hits[:8]} (n={len(hits)})")

# Is there any token CONTAINING ki-to or di-ki etc.?
print("\nTokens containing 'KI-TO' or 'DI-KI':")
for t in sorted(allnorm):
    if 'KI-TO' in t or 'DI-KI' in t:
        print("   ", t, tokfreq[t])
