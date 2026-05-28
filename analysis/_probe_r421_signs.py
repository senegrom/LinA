import json, io, sys, re
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/'
wf = json.load(open('E:/OneDrive/Coding/LinA/analysis/indexes/words_by_freq.json', encoding='utf-8'))

# Build set of syllabic-looking tokens (transliterated, hyphen-separated CV signs)
# Collect all distinct "sign units" across hyphen-separated tokens.
SUB = {'₀':'0','₁':'1','₂':'2','₃':'3','₄':'4','₅':'5','₆':'6','₇':'7','₈':'8','₉':'9'}
def norm(t):
    return ''.join(SUB.get(c,c) for c in t)

sign_counter = Counter()
tok_examples = []
n_syllabic = 0
for tok, freq in wf:
    if not tok or not isinstance(tok, str):
        continue
    # Skip pure numbers, fractions, logograms in *NNN form
    if re.fullmatch(r'[0-9]+', tok): continue
    if tok.startswith('*'): continue
    if any(0x10100 <= ord(c) <= 0x1013F for c in tok): continue  # Aegean numbers
    if any(0xE000 <= ord(c) <= 0xF8FF for c in tok): continue
    # token of hyphen-joined signs
    parts = tok.split('-')
    looks_syllabic = all(re.fullmatch(r'[A-Z][A-Za-z0-9₀-₉\*]*', p) or re.fullmatch(r'[A-Z0-9₀-₉]+', p) for p in parts if p)
    if looks_syllabic and parts:
        n_syllabic += 1
        for p in parts:
            sign_counter[p] += freq
        if len(tok_examples) < 25:
            tok_examples.append((tok, freq))

print('distinct syllabic-ish tokens (in words_by_freq):', n_syllabic)
print('\nexamples:', tok_examples)
print('\nN distinct sign-units:', len(sign_counter))
print('\nTOP 80 sign-units by corpus freq:')
for s, c in sign_counter.most_common(80):
    print(f'  {s:8s} {c}')
