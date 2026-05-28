"""R392 probe: list every KI-RO attestation in the corpus, with line structure."""
import io
import json
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

CORPUS_PATH = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/inscriptions.json'

ADMIN_PREFIXES = ('HT', 'KH', 'ZA', 'KN', 'PH', 'PE', 'SY', 'ARKH', 'MA')


def is_admin(tablet_id, val):
    site = val.get('site', '')
    support = val.get('support', '')
    admin_supports = {'Tablet', 'Roundel', 'Nodulus', 'Noduli', 'Sealing'}
    if not (support in admin_supports or 'Tablet' in support or 'Stone vessel' in support):
        return False
    return any(tablet_id.upper().startswith(p) for p in ADMIN_PREFIXES)


def split_lines(tw):
    lines = []
    cur = []
    for t in tw:
        if t == '\n':
            if cur:
                lines.append(cur)
                cur = []
        else:
            cur.append(t)
    if cur:
        lines.append(cur)
    return lines


def main():
    with open(CORPUS_PATH, encoding='utf-8') as f:
        data = json.load(f)

    kiro_all = []
    kiro_admin = []
    kiro_with_kuro = []
    total_kiro_tokens = 0
    for k, v in data.items():
        tw = v.get('transliteratedWords', [])
        count = sum(1 for t in tw if t == 'KI-RO')
        if count == 0:
            continue
        kiro_all.append((k, count))
        total_kiro_tokens += count
        if is_admin(k, v):
            kiro_admin.append((k, count))
            if 'KU-RO' in tw:
                kiro_with_kuro.append(k)

    print('KI-RO tablets total : {}    tokens: {}'.format(len(kiro_all), total_kiro_tokens))
    print('KI-RO admin tablets : {}'.format(len(kiro_admin)))
    print('KI-RO + KU-RO admin : {}'.format(len(kiro_with_kuro)))
    print()
    print('Per-tablet KI-RO token counts:')
    for k, c in sorted(kiro_all):
        print('  {:<14} count={}'.format(k, c))

    print()
    print('All KI-RO tablets:')
    for k, _c in sorted(kiro_all):
        v = data[k]
        site = v.get('site', '')
        support = v.get('support', '')
        admin = is_admin(k, v)
        has_kuro = 'KU-RO' in v.get('transliteratedWords', [])
        print('  {:<14} site={:<22} support={:<22} admin={} kuro={}'.format(
            k, site, support, admin, has_kuro))

    print()
    print('=' * 78)
    print('PER-TABLET KI-RO INSCRIPTIONS (admin only)')
    print('=' * 78)
    for k, _c in sorted(kiro_admin):
        v = data[k]
        tw = v.get('transliteratedWords', [])
        print()
        print('-' * 78)
        print('TABLET {} site={} support={}'.format(k, v.get('site', ''), v.get('support', '')))
        print('-' * 78)
        lines = split_lines(tw)
        for i, ln in enumerate(lines):
            marker = ''
            if 'KI-RO' in ln:
                marker = ' <-- KI-RO'
            if 'KU-RO' in ln:
                marker += ' <-- KU-RO'
            print('  line {:>2}: {}{}'.format(i, ' '.join(repr(t) for t in ln), marker))


if __name__ == '__main__':
    main()
