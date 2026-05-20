"""
R132: SA-RA2 corpus audit.

Find every attestation of the lemmata SA-RA, SA-RA2, SA-RA-NU, SA-RU and any
multi-sign sequence containing SA-RA(2) anywhere in the LA corpus.

Outputs:
  - sa_ra2_corpus_audit_r132_results.txt: tabular summary
"""
import json
import sys
import re
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding='utf-8')

INSCR_PATH = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
OUT_PATH = 'E:/OneDrive/Coding/LinA/analysis/sa_ra2_corpus_audit_r132_results.txt'

# Target lemmata: case-insensitive matching against transliteratedWords
# We treat SA-RA2 and SA-RA as the central forms but also catch SA-RA-NU,
# SA-RU, and any word containing the substring SA-RA(2)
LEMMA_TARGETS = {
    'SA-RA2': re.compile(r'(?<![A-Z0-9])SA-RA2(?![A-Z0-9-])', re.IGNORECASE),
    'SA-RA':  re.compile(r'(?<![A-Z0-9])SA-RA(?!2)(?![A-Z0-9-])', re.IGNORECASE),
    'SA-RU':  re.compile(r'(?<![A-Z0-9])SA-RU(?![A-Z0-9-])', re.IGNORECASE),
    'SA-RA-X': re.compile(r'(?<![A-Z0-9])SA-RA-[A-Z0-9-]+', re.IGNORECASE),
    'X-SA-RA': re.compile(r'(?:[A-Z0-9]+-)+SA-RA(?:2)?(?![A-Z0-9])', re.IGNORECASE),
    'SA-SA-RA': re.compile(r'(?<![A-Z0-9])SA-SA-RA(?:2)?(?:-[A-Z0-9-]+)?', re.IGNORECASE),
}


def main():
    with open(INSCR_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Each record: id -> { transliteratedWords: [...], support, site, context, findspot, ... }
    rows = []  # (id, site, support, context, found_word, word_index, neighbors)
    word_freq = Counter()
    word_to_records = defaultdict(list)

    # Map subscript-2 (U+2082) and ASCII 2 both onto "2" for normalization
    def norm(s):
        return (s
                .upper()
                .replace('₂', '2')
                .replace('₃', '3')
                .replace('₄', '4'))

    for rec_id, rec in data.items():
        tw = rec.get('transliteratedWords') or []
        if not isinstance(tw, list):
            continue
        for i, w in enumerate(tw):
            if not isinstance(w, str):
                continue
            wu = norm(w)
            # Only care about word-shaped tokens
            if not re.fullmatch(r'[A-Z0-9*\-]+', wu):
                # Could be word separator (Unicode dot) or numeral graph; skip
                continue
            # Test against each pattern
            matched_kind = None
            for kind, rx in LEMMA_TARGETS.items():
                if rx.fullmatch(wu):
                    matched_kind = kind
                    break
            if matched_kind is None:
                # Substring fallback — flag any token CONTAINING SA-RA[2]
                if re.search(r'(?<![A-Z0-9])SA-RA2?(?![A-Z0-9])', wu):
                    matched_kind = 'OTHER-CONTAINS'
                else:
                    continue
            # Capture neighbors (preceding + following non-separator tokens)
            prev_tok = ''
            for j in range(i - 1, -1, -1):
                pj = tw[j] if j < len(tw) else ''
                if isinstance(pj, str):
                    pjn = norm(pj)
                    if re.fullmatch(r'[A-Z0-9*\-]+', pjn):
                        prev_tok = pjn
                        break
            next_tok = ''
            for j in range(i + 1, len(tw)):
                nj = tw[j]
                if isinstance(nj, str):
                    njn = norm(nj)
                    if re.fullmatch(r'[A-Z0-9*\-]+', njn):
                        next_tok = njn
                        break
            rows.append({
                'id': rec_id,
                'site': rec.get('site', '') or '',
                'support': rec.get('support', '') or '',
                'context': rec.get('context', '') or '',
                'findspot': rec.get('findspot', '') or '',
                'word': wu,
                'kind': matched_kind,
                'i': i,
                'prev': prev_tok,
                'next': next_tok,
            })
            word_freq[wu] += 1
            word_to_records[wu].append(rec_id)

    # Build output
    out = []
    out.append('=' * 88)
    out.append('R132  SA-RA2 CORPUS AUDIT')
    out.append('=' * 88)
    out.append('')
    out.append(f'Corpus inscriptions scanned: {len(data)}')
    out.append(f'Total raw attestations of any SA-RA[2] form: {len(rows)}')
    out.append('')
    out.append('LEMMA FREQUENCY')
    out.append('-' * 60)
    for w, c in word_freq.most_common():
        out.append(f'  {w:<25s} {c:4d}')
    out.append('')

    # Support / site / context cross-tab for the two main lemmata
    for target in ('SA-RA2', 'SA-RA'):
        out.append('=' * 88)
        out.append(f'TARGET LEMMA = {target}')
        out.append('=' * 88)
        target_rows = [r for r in rows if r['word'] == target]
        out.append(f'Attestations of bare {target}: {len(target_rows)}')
        if target_rows:
            site_c = Counter(r['site'] for r in target_rows)
            support_c = Counter(r['support'] for r in target_rows)
            context_c = Counter(r['context'] for r in target_rows)
            out.append('')
            out.append('By site:')
            for s, c in site_c.most_common():
                out.append(f'  {s or "(none)":<30s} {c}')
            out.append('')
            out.append('By support:')
            for s, c in support_c.most_common():
                out.append(f'  {s or "(none)":<30s} {c}')
            out.append('')
            out.append('By context (phase):')
            for s, c in context_c.most_common():
                out.append(f'  {s or "(none)":<30s} {c}')
            out.append('')
            out.append('Inscription IDs:')
            ids = sorted(set(r['id'] for r in target_rows))
            for j in range(0, len(ids), 6):
                out.append('  ' + '  '.join(f'{x:<14s}' for x in ids[j:j + 6]))
            out.append('')
            out.append('Neighbor frequency (preceding token):')
            prev_c = Counter(r['prev'] for r in target_rows if r['prev'])
            for s, c in prev_c.most_common(20):
                out.append(f'  {s:<25s} {c}')
            out.append('')
            out.append('Neighbor frequency (following token):')
            next_c = Counter(r['next'] for r in target_rows if r['next'])
            for s, c in next_c.most_common(20):
                out.append(f'  {s:<25s} {c}')
        out.append('')

    # All multi-sign forms containing SA-RA(2)
    out.append('=' * 88)
    out.append('MULTI-SIGN COMPOUNDS CONTAINING SA-RA OR SA-RA2')
    out.append('=' * 88)
    multi = sorted(
        ((w, c) for w, c in word_freq.items() if '-' in w and w not in ('SA-RA', 'SA-RA2', 'SA-RU')),
        key=lambda x: (-x[1], x[0])
    )
    for w, c in multi:
        ids = sorted(set(word_to_records[w]))
        out.append(f'  {w:<28s} {c:3d}  in {len(ids)} inscr.: {", ".join(ids[:8])}')
    out.append('')

    # Per-record context dump for SA-RA2 (the central lemma) — first 25 attestations
    out.append('=' * 88)
    out.append('SA-RA2 ATTESTATIONS WITH CONTEXT')
    out.append('=' * 88)
    sa_ra2_rows = [r for r in rows if r['word'] == 'SA-RA2']
    for r in sa_ra2_rows:
        out.append(f'  {r["id"]:<14s} site={r["site"]:<20s} support={r["support"]:<20s} context={r["context"]:<10s} prev={r["prev"]:<18s} next={r["next"]:<18s}')
    out.append('')

    # Per-record context dump for SA-RA (the variant lemma)
    out.append('=' * 88)
    out.append('SA-RA (NON-2) ATTESTATIONS WITH CONTEXT')
    out.append('=' * 88)
    sa_ra_rows = [r for r in rows if r['word'] == 'SA-RA']
    for r in sa_ra_rows:
        out.append(f'  {r["id"]:<14s} site={r["site"]:<20s} support={r["support"]:<20s} context={r["context"]:<10s} prev={r["prev"]:<18s} next={r["next"]:<18s}')
    out.append('')

    # All SA-RA-NU attestations if any
    sara_nu_rows = [r for r in rows if r['word'] == 'SA-RA-NU']
    if sara_nu_rows:
        out.append('=' * 88)
        out.append('SA-RA-NU ATTESTATIONS')
        out.append('=' * 88)
        for r in sara_nu_rows:
            out.append(f'  {r["id"]:<14s} site={r["site"]:<20s} support={r["support"]:<20s} context={r["context"]:<10s} prev={r["prev"]:<18s} next={r["next"]:<18s}')
        out.append('')

    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    print(f'WROTE {OUT_PATH}')
    print(f'attestations: {len(rows)}; lemmata: {len(word_freq)}')


if __name__ == '__main__':
    main()
