import re, os, json

infile = 'E:/OneDrive/Coding/LinA/data/lineara.xyz/LinearAInscriptions.js'
outdir = 'E:/OneDrive/Coding/LinA/data/lineara.xyz'

with open(infile, 'r', encoding='utf-8') as f:
    content = f.read()

print(f"Read {len(content)} chars from {infile}")

# Split into sections by finding "var <name> = new Map(["
# Sections are: inscriptions, lexicon, sequences
section_pattern = re.compile(r'var\s+(\w+)\s*=\s*new\s+Map\(\[')
sections = {}
matches = list(section_pattern.finditer(content))
print(f"Found {len(matches)} Map sections: {[m.group(1) for m in matches]}")

for i, m in enumerate(matches):
    name = m.group(1)
    start = m.start()
    # End is the start of the next section, or end of file
    if i + 1 < len(matches):
        end = matches[i + 1].start()
    else:
        end = len(content)
    sections[name] = content[start:end]

def js_map_to_dict(js_text, var_name):
    """Convert a JS Map definition to a Python dict."""
    text = js_text.strip()
    # Remove var <name> = new Map([  ...  ]);
    text = re.sub(r'^var\s+' + var_name + r'\s*=\s*new\s+Map\(\[', '[', text)
    text = re.sub(r'\]\);\s*$', ']', text)

    # Remove trailing commas before ] or }
    text = re.sub(r',(\s*[\]\}])', r'\1', text)

    # Replace ES6 unicode escapes like \u{1076b}
    es6_pattern = re.compile(r'\\u\{([0-9a-fA-F]+)\}')
    count = len(es6_pattern.findall(text))
    if count > 0:
        print(f"  Replacing {count} ES6 unicode escapes")
    text = es6_pattern.sub(lambda m: chr(int(m.group(1), 16)), text)

    data = json.loads(text)
    result = {}
    for item in data:
        key, value = item[0], item[1]
        result[key] = value
    return result

# Parse each section
for name, text in sections.items():
    print(f"\nParsing {name} ({len(text)} chars)...")
    try:
        result = js_map_to_dict(text, name)
        print(f"  Parsed {len(result)} entries")

        outfile = os.path.join(outdir, f'{name}.json')
        with open(outfile, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"  Saved {outfile} ({os.path.getsize(outfile)} bytes)")

        # Show sample
        keys = list(result.keys())
        print(f"  First 5 keys: {keys[:5]}")

    except Exception as e:
        print(f"  ERROR: {e}")
        # Try to show context around error
        if hasattr(e, 'pos'):
            start = max(0, e.pos - 100)
            end = min(len(text), e.pos + 100)

# Extra stats for inscriptions
if 'inscriptions' in sections:
    insc_file = os.path.join(outdir, 'inscriptions.json')
    if os.path.exists(insc_file):
        with open(insc_file, 'r', encoding='utf-8') as f:
            inscriptions = json.load(f)

        print(f"\n=== Inscription Statistics ===")
        print(f"Total inscriptions: {len(inscriptions)}")

        sites = {}
        for key in inscriptions:
            # Extract site code - letters before first digit or special char
            site = re.match(r'^([A-Z]+(?:\(\?\))?)', key)
            if site:
                s = site.group(1)
                sites[s] = sites.get(s, 0) + 1

        print(f"\nBy site prefix ({len(sites)} unique prefixes):")
        for s in sorted(sites.keys()):
            print(f"  {s}: {sites[s]}")

        print(f"\nFields per record: {list(inscriptions[list(inscriptions.keys())[0]].keys())}")
