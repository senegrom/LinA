"""
Export the complete Linear A inscription corpus to compact formats.
Combines data from lineara.xyz (1,721 inscriptions) and lineara2 supplement (1,713 inscriptions).
"""
import json, csv, os

outdir = 'E:/OneDrive/Coding/LinA/data'

# Load lineara.xyz inscriptions
with open(os.path.join(outdir, 'lineara.xyz', 'inscriptions.json'), 'r', encoding='utf-8') as f:
    lax_data = json.load(f)

print(f"lineara.xyz: {len(lax_data)} inscriptions")

# Load lineara2 supplement
with open(os.path.join(outdir, 'lineara2-inscriptions', 'supplement.json'), 'r', encoding='utf-8') as f:
    la2_data = json.load(f)

print(f"lineara2 supplement: {len(la2_data)} inscriptions")

# Load ideogram mappings
with open(os.path.join(outdir, 'lineara.xyz', 'ideograms.js'), 'r', encoding='utf-8') as f:
    ideo_content = f.read()

# Build sign-to-name mapping from ideograms.js
import re
sign_map = {}
for m in re.finditer(r'\["([^"]+)","([^"]+)"\]', ideo_content):
    sign_map[m.group(1)] = m.group(2)

print(f"Sign mappings: {len(sign_map)} entries")

# Export 1: Compact TSV with transliterations
tsv_file = os.path.join(outdir, 'linear_a_corpus.tsv')
with open(tsv_file, 'w', encoding='utf-8', newline='') as f:
    writer = csv.writer(f, delimiter='\t')
    writer.writerow([
        'inscription_id', 'site', 'support', 'context', 'scribe',
        'findspot', 'transliterated_words', 'unicode_signs', 'parsed_inscription'
    ])

    for name, rec in sorted(lax_data.items()):
        # Join transliterated words with spaces, keeping line breaks
        translit = ' '.join(w for w in rec.get('transliteratedWords', []) if w != '\n')
        signs = ' '.join(w for w in rec.get('words', []) if w != '\n')

        writer.writerow([
            name,
            rec.get('site', ''),
            rec.get('support', ''),
            rec.get('context', ''),
            rec.get('scribe', ''),
            rec.get('findspot', ''),
            translit,
            signs,
            rec.get('parsedInscription', '')
        ])

print(f"Wrote {tsv_file} ({os.path.getsize(tsv_file)} bytes)")

# Export 2: Complete merged JSON with both sources
merged = {}
for name, rec in lax_data.items():
    merged[name] = {
        'source': 'lineara.xyz',
        'site': rec.get('site', ''),
        'support': rec.get('support', ''),
        'context': rec.get('context', ''),
        'scribe': rec.get('scribe', ''),
        'findspot': rec.get('findspot', ''),
        'transliteratedWords': rec.get('transliteratedWords', []),
        'words': rec.get('words', []),
        'parsedInscription': rec.get('parsedInscription', ''),
    }

# Add lineara2 tabulation data
la2_by_name = {entry['name']: entry for entry in la2_data}
for name in merged:
    if name in la2_by_name:
        la2_entry = la2_by_name[name]
        merged[name]['catalogue'] = la2_entry.get('catalogue', '')
        merged[name]['dimensions'] = la2_entry.get('dimensions', '')
        merged[name]['tabulatedWords'] = la2_entry.get('tabulatedWords', [])
        merged[name]['tabulation'] = la2_entry.get('tabulation', [])

# Add any entries from la2 that aren't in lax
for entry in la2_data:
    name = entry['name']
    if name not in merged:
        merged[name] = {
            'source': 'lineara2',
            'catalogue': entry.get('catalogue', ''),
            'dimensions': entry.get('dimensions', ''),
            'tabulatedWords': entry.get('tabulatedWords', []),
            'tabulation': entry.get('tabulation', []),
        }

merged_file = os.path.join(outdir, 'linear_a_corpus_merged.json')
with open(merged_file, 'w', encoding='utf-8') as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

print(f"Wrote {merged_file} ({os.path.getsize(merged_file)} bytes)")
print(f"Total merged inscriptions: {len(merged)}")

# Print some stats
n_with_translit = sum(1 for v in merged.values() if v.get('transliteratedWords'))
n_with_tabulation = sum(1 for v in merged.values() if v.get('tabulation'))
n_with_both = sum(1 for v in merged.values() if v.get('transliteratedWords') and v.get('tabulation'))

print(f"\nWith transliterated words: {n_with_translit}")
print(f"With sign-level tabulation: {n_with_tabulation}")
print(f"With both: {n_with_both}")
