import subprocess, os

BASE = r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static'
FILES = ['views.js', 'records.js', 'dashboard.js', 'nav.js', 'state.js']

# Commit before the quote fix
PRE_FIX_COMMIT = '4d9e4e2'

for fname in FILES:
    # Get original double-encoded bytes from git (before quote fix)
    result = subprocess.run(
        ['git', 'show', f'{PRE_FIX_COMMIT}:static/{fname}'],
        capture_output=True,
        cwd=r'C:\Users\asapi\OneDrive\Documents\DASHBOARD'
    )
    data = result.stdout

    # Fully reverse the double-encoding:
    # The file was originally UTF-8, read as cp1252, then saved as UTF-8.
    # Reverse: decode current UTF-8 -> get cp1252 characters -> encode back to cp1252
    # -> the result is the original UTF-8 bytes -> decode as UTF-8

    text = data.decode('utf-8')
    original_bytes = bytearray()
    for ch in text:
        try:
            original_bytes.extend(ch.encode('cp1252'))
        except UnicodeEncodeError:
            # Character not representable in cp1252 — keep as UTF-8
            original_bytes.extend(ch.encode('utf-8'))

    try:
        fixed_text = original_bytes.decode('utf-8')
    except UnicodeDecodeError as e:
        print(f'UTF-8 decode error for {fname}: {e}')
        continue

    dest = os.path.join(BASE, fname)
    with open(dest, 'w', encoding='utf-8') as f:
        f.write(fixed_text)
    print(f'Fixed: {fname}')

print('Done')
