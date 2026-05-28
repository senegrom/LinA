import json, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

P = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/'

d = json.load(open(P+'inscriptions.json', encoding='utf-8'))
print('=== inscriptions.json ===')
print('type', type(d).__name__, 'n', len(d))
k = list(d.keys())[0]
r = d[k]
print('first key', k, 'rec keys', sorted(r.keys()))
print('tw sample', (r.get('transliteratedWords') or [])[:15])
print('site', repr(r.get('site')), 'support', repr(r.get('support')))

# words by freq
try:
    w = json.load(open(P+'wordsInCorpus.json', encoding='utf-8'))
    print('\n=== wordsInCorpus.json ===')
    print('type', type(w).__name__, 'n', len(w))
    if isinstance(w, dict):
        print('sample', list(w.items())[:8])
    else:
        print('sample', w[:8])
except Exception as e:
    print('wordsInCorpus err', e)

# lexicon
try:
    lx = json.load(open(P+'lexicon.json', encoding='utf-8'))
    print('\n=== lexicon.json ===')
    print('type', type(lx).__name__, 'n', len(lx))
    if isinstance(lx, dict):
        for kk in list(lx.keys())[:5]:
            print('  ', kk, '->', repr(lx[kk])[:120])
    else:
        print('sample', lx[:5])
except Exception as e:
    print('lexicon err', e)

# words_by_freq index
try:
    wf = json.load(open('E:/OneDrive/Coding/LinA/analysis/indexes/words_by_freq.json', encoding='utf-8'))
    print('\n=== indexes/words_by_freq.json ===')
    print('type', type(wf).__name__, 'n', len(wf))
    print('sample', (wf[:12] if isinstance(wf, list) else list(wf.items())[:12]))
except Exception as e:
    print('words_by_freq err', e)
