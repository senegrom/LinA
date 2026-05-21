"""Find where I-DA appears -- maritime or inland?"""
import json
import sys
sys.stdout.reconfigure(encoding='utf-8')

data = json.loads(open('E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json', encoding='utf-8').read())

def site_prefix(name):
    out = ""
    for c in name:
        if c.isalpha():
            out += c
        else:
            break
    return out[:4]

for k, e in data.items():
    name = e.get('name', k) or k
    words = e.get('transliteratedWords') or []
    for w in words:
        if isinstance(w, str) and w.strip() == 'I-DA':
            print(name, '->', e.get('support'), '|', site_prefix(name))
            break

# Also check THE prefix tokens
print('\n--- THE-prefix tokens ---')
for k, e in data.items():
    name = e.get('name', k) or k
    if name.startswith('THE'):
        words = e.get('transliteratedWords') or []
        content = [w for w in words if isinstance(w, str) and len(w) >= 3 and '-' in w]
        if content:
            print(name, '->', e.get('support'), '|', site_prefix(name), '|', content[:6])
