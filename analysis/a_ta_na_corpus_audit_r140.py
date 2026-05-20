"""
R140: A-TA-NA corpus audit.

Find every attestation of A-TA-NA and its variants (A-TA-NA-TE, A-TA-NA-JE,
A-TA-NA-X, X-A-TA-NA, etc.) in the LA corpus. Parallel to R132's SA-RA2
corpus audit but for the HEAVY-stratum theonym lemma.

Outputs:
  - a_ta_na_corpus_audit_r140_results.txt: tabular summary
"""
import json
import sys
import re
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding='utf-8')

INSCR_PATH = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'
OUT_PATH = 'E:/OneDrive/Coding/LinA/analysis/a_ta_na_corpus_audit_r140_results.txt'

# Target lemmata: case-insensitive matching against transliteratedWords.
# A-TA-NA is the central form; A-TA-NA-TE and A-TA-NA-JE are attested
# suffixed forms. We also catch any compound containing A-TA-NA as a
# substring, and report each pattern separately.
LEMMA_TARGETS = {
    'A-TA-NA':     re.compile(r'(?<![A-Z0-9])A-TA-NA(?![A-Z0-9-])', re.IGNORECASE),
    'A-TA-NA-TE':  re.compile(r'(?<![A-Z0-9])A-TA-NA-TE(?![A-Z0-9-])', re.IGNORECASE),
    'A-TA-NA-JE':  re.compile(r'(?<![A-Z0-9])A-TA-NA-JE(?![A-Z0-9-])', re.IGNORECASE),
    'A-TA-NA-X':   re.compile(r'(?<![A-Z0-9])A-TA-NA-[A-Z0-9-]+', re.IGNORECASE),
    'X-A-TA-NA':   re.compile(r'(?:[A-Z0-9]+-)+A-TA-NA(?![A-Z0-9-])', re.IGNORECASE),
}


def main():
    with open(INSCR_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    rows = []
    word_freq = Counter()
    word_to_records = defaultdict(list)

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
            if not re.fullmatch(r'[A-Z0-9*\-]+', wu):
                continue

            matched_kind = None
            # Specific-pattern hits first
            for kind in ('A-TA-NA', 'A-TA-NA-TE', 'A-TA-NA-JE'):
                if LEMMA_TARGETS[kind].fullmatch(wu):
                    matched_kind = kind
                    break
            if matched_kind is None:
                # A-TA-NA-* compounds beyond the two attested suffixes
                if LEMMA_TARGETS['A-TA-NA-X'].fullmatch(wu):
                    matched_kind = 'A-TA-NA-X'
                elif LEMMA_TARGETS['X-A-TA-NA'].fullmatch(wu):
                    matched_kind = 'X-A-TA-NA'
                elif re.search(r'(?<![A-Z0-9])A-TA-NA(?![A-Z0-9])', wu):
                    matched_kind = 'OTHER-CONTAINS'
                else:
                    continue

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
    out.append('R140  A-TA-NA CORPUS AUDIT')
    out.append('=' * 88)
    out.append('')
    out.append(f'Corpus inscriptions scanned: {len(data)}')
    out.append(f'Total raw attestations of any A-TA-NA form: {len(rows)}')
    out.append('')
    out.append('LEMMA FREQUENCY')
    out.append('-' * 60)
    for w, c in word_freq.most_common():
        out.append(f'  {w:<25s} {c:4d}')
    out.append('')

    # Specific per-lemma break-downs
    for target in ('A-TA-NA', 'A-TA-NA-TE', 'A-TA-NA-JE'):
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

    # Multi-sign forms containing A-TA-NA (beyond the three primary lemmata)
    out.append('=' * 88)
    out.append('MULTI-SIGN COMPOUNDS CONTAINING A-TA-NA')
    out.append('=' * 88)
    primary = {'A-TA-NA', 'A-TA-NA-TE', 'A-TA-NA-JE'}
    multi = sorted(
        ((w, c) for w, c in word_freq.items() if w not in primary),
        key=lambda x: (-x[1], x[0])
    )
    for w, c in multi:
        ids = sorted(set(word_to_records[w]))
        out.append(f'  {w:<28s} {c:3d}  in {len(ids)} inscr.: {", ".join(ids[:8])}')
    out.append('')

    # Per-record context dump for every A-TA-NA-family attestation
    out.append('=' * 88)
    out.append('PER-INSCRIPTION CONTEXT DUMP')
    out.append('=' * 88)
    for r in sorted(rows, key=lambda x: (x['word'], x['id'])):
        out.append(
            f'  {r["id"]:<14s} word={r["word"]:<14s} site={r["site"]:<20s} '
            f'support={r["support"]:<20s} context={r["context"]:<10s} '
            f'prev={r["prev"]:<18s} next={r["next"]:<18s}'
        )
    out.append('')

    # Cross-tabulation: A-TA-NA family at each site
    out.append('=' * 88)
    out.append('SITE x SUPPORT CROSS-TABULATION (A-TA-NA family)')
    out.append('=' * 88)
    site_support = defaultdict(Counter)
    for r in rows:
        site_support[r['site']][r['support']] += 1
    for s in sorted(site_support):
        out.append(f'  {s or "(none)":<25s}')
        for sup, c in site_support[s].most_common():
            out.append(f'      {sup or "(none)":<30s} {c}')
    out.append('')

    # Triangulation summary (from R103 / R109 / R131 / R135)
    out.append('=' * 88)
    out.append('TRIANGULATION  (re-stated from R103/R109/R131/R135)')
    out.append('=' * 88)
    out.append('  B14   STRICT    : athana   phon=0.870  ref=PG287  src=B14')
    out.append('  NB14  MODERATE  : istanu   phon=0.637  ref=PG631  src=Kh09')
    out.append('  HAT   STRICT    : estan    phon=0.660  ref=HA004  src=Soy04')
    out.append('')
    out.append('  Profile: STR/MOD/STR')
    out.append('  Stratum: HEAVY (excluded from main R135 tier-2 search;')
    out.append('           re-scored in R135 specific-check section).')
    out.append('  Semantic alignment: TIGHT - all three catalogues classify as')
    out.append('           divine/theonym (vs SA-RA2 which has place/sacred')
    out.append('           split between catalogues).')
    out.append('')
    out.append('  Best LB continuity: KN V 52  A-TA-NA-PO-TI-NI-JA')
    out.append('           (Mistress Athana). Direct LA->LB substrate-root')
    out.append('           preservation.')
    out.append('')

    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    print(f'WROTE {OUT_PATH}')
    print(f'attestations: {len(rows)}; lemmata: {len(word_freq)}')


if __name__ == '__main__':
    main()
