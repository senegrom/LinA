import json, io, sys, re
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

wf = json.load(open('E:/OneDrive/Coding/LinA/analysis/indexes/words_by_freq.json', encoding='utf-8'))

# The shared (CONTINUITY+MODIFIED) phonetic values from R321, as the transliteration strings appear.
# R321 CONTINUITY la_phon values:
CONT = set("""DA RO PA TE TO NA DI A SE U PO ME QA ZA ZO QI MU NE RU RE I NI SA TI E PI WI SI KE DE JE PU DU RI WA NU JA SU TA RA O KI TU KO MI ZE WE KA QE MA KU""".split())
MOD = set(["PU2","DI?","PA3","JU","TA2","RA2","ZU?","AU?"])  # MODIFIED in R321
# Clean MOD to transliteration forms (subscripts): PU2->PU₂? In corpus we see PU₂, PA₃, RA₂, TA₂
# We'll handle subscript normalization in main.

# Normalize corpus subscript tokens to plain-digit
SUB = {'₀':'0','₁':'1','₂':'2','₃':'3','₄':'4','₅':'5','₆':'6','₇':'7','₈':'8','₉':'9'}
def norm(t):
    return ''.join(SUB.get(c,c) for c in t)

# Examine which sign-units appear and whether they're in CONT/MOD or unknown
sign_status = Counter()
unknown_signs = Counter()
multisign_tokens = []
for tok, freq in wf:
    if not tok or not isinstance(tok,str): continue
    if re.fullmatch(r'[0-9]+', tok): continue
    if tok.startswith('*'): continue
    if any(0x10100 <= ord(c) <= 0x1013F for c in tok): continue
    if any(0xE000 <= ord(c) <= 0xF8FF for c in tok): continue
    parts = [norm(p) for p in tok.split('-') if p]
    if not parts: continue
    # is each part a plausible syllable label?
    if not all(re.fullmatch(r'[A-Z][A-Za-z0-9]*', p) for p in parts): continue
    for p in parts:
        base = p  # already normalized (RA2, PA3, PU2, TA2)
        if base in CONT:
            sign_status['shared_cont'] += 1
        elif base in {"PU2","PA3","RA2","TA2","JU","ZU","AU"}:
            sign_status['shared_mod'] += 1
        else:
            sign_status['unknown'] += 1
            unknown_signs[base] += 1
    if len(parts) >= 2 and len(multisign_tokens) < 30:
        multisign_tokens.append((tok, parts, freq))

print('sign occurrence status (token-position counts over distinct tokens):')
for k,v in sign_status.most_common(): print('  ',k,v)
print('\nUNKNOWN sign-units (not in shared CONT/MOD), by distinct-token count:')
for s,c in unknown_signs.most_common(40):
    print(f'   {s:8s} {c}')
print('\nsample multi-sign tokens parsed:')
for tok,parts,freq in multisign_tokens[:30]:
    print(f'   {tok:18s} -> {parts}  (f={freq})')
