import os, sys

BASE = r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static'

REPLACEMENTS = [
    # · middle dot U+00B7 — double-encoded: C3 82 C2 B7
    (b'\xc3\x82\xc2\xb7', '·'.encode()),
    # – en dash U+2013 — double-encoded: C3 A2 E2 82 AC E2 80 9C
    (b'\xc3\xa2\xe2\x82\xac\xe2\x80\x9c', '–'.encode()),
    # — em dash U+2014 — double-encoded: C3 A2 E2 82 AC E2 80 9D
    (b'\xc3\xa2\xe2\x82\xac\xe2\x80\x9d', '—'.encode()),
    # ▶ U+25B6 — double-encoded: C3 A2 E2 80 93 C2 B6
    (b'\xc3\xa2\xe2\x80\x93\xc2\xb6', '▶'.encode()),
    # ◀ U+25C0 — double-encoded: C3 A2 E2 80 93 C2 80 (if it exists)
    (b'\xc3\xa2\xe2\x80\x93\xc2\x80', '◀'.encode()),
]

for fname in os.listdir(BASE):
    if not fname.endswith('.js'): continue
    path = os.path.join(BASE, fname)
    with open(path, 'rb') as f:
        data = f.read()
    orig = data
    for bad, good in REPLACEMENTS:
        n = data.count(bad)
        if n:
            data = data.replace(bad, good)
            sys.stdout.buffer.write(f'  {fname}: {n}x {good.decode("utf-8")}\n'.encode())
    if data != orig:
        with open(path, 'wb') as f:
            f.write(data)
        sys.stdout.buffer.write(f'{fname}: saved\n'.encode())

sys.stdout.buffer.write(b'Done\n')
