import os, sys

BASE = r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static'

REPLACEMENTS = [
    # 💳 credit card F0 9F 92 B3 — 0x92 corrupted to 0x27
    (b'\xc3\xb0\xc5\xb8\x27\xc2\xb3', '\U0001f4b3'.encode()),
    # 💸 money wings F0 9F 92 B8
    (b'\xc3\xb0\xc5\xb8\x27\xc2\xb8', '\U0001f4b8'.encode()),
    # 💼 briefcase F0 9F 92 BC
    (b'\xc3\xb0\xc5\xb8\x27\xc2\xbc', '\U0001f4bc'.encode()),
    # 📕 closed book F0 9F 93 95 — 0x93 corrupted to 0x22, 0x95 -> E2 80 A2
    (b'\xc3\xb0\xc5\xb8\x22\xe2\x80\xa2', '\U0001f4d5'.encode()),
    # 📘 blue book F0 9F 93 98 — 0x93->22, 0x98->E2 80 98... but fix_quotes replaced E2 80 98 with 27
    (b'\xc3\xb0\xc5\xb8\x22\x27', '\U0001f4d8'.encode()),
    # 📗 green book F0 9F 93 97 — 0x93->22, 0x97->E2 80 94
    (b'\xc3\xb0\xc5\xb8\x22\xe2\x80\x94', '\U0001f4d7'.encode()),
    # 📦 package F0 9F 93 A6 — 0x93->22, 0xA6->C2 A6
    (b'\xc3\xb0\xc5\xb8\x22\xc2\xa6', '\U0001f4e6'.encode()),
    # 📄 page F0 9F 93 84 — 0x93->22, 0x84->E2 80 9E (low double quote, NOT replaced by fix_quotes)
    (b'\xc3\xb0\xc5\xb8\x22\xe2\x80\x9e', '\U0001f4c4'.encode()),
    # 🖼 frame image F0 9F 96 BC — 0x96->E2 80 93, 0xBC->C2 BC
    (b'\xc3\xb0\xc5\xb8\xe2\x80\x93\xc2\xbc', '\U0001f5bc'.encode()),
    # ✓ check mark U+2713 = E2 9C 93 — C3A2 C593 22
    (b'\xc3\xa2\xc5\x93\x22', '✓'.encode()),
    # ✗ ballot X U+2717 = E2 9C 97 — C3A2 C593 E28094
    (b'\xc3\xa2\xc5\x93\xe2\x80\x94', '✗'.encode()),
    # → arrow U+2192 = E2 86 92 — C3A2 E280A0 27
    (b'\xc3\xa2\xe2\x80\xa0\x27', '→'.encode()),
]

for fname in ['dashboard.js', 'views.js', 'records.js', 'nav.js', 'calendar.js']:
    path = os.path.join(BASE, fname)
    with open(path, 'rb') as f:
        data = f.read()
    orig = data
    for bad, good in REPLACEMENTS:
        n = data.count(bad)
        if n:
            data = data.replace(bad, good)
            sys.stdout.buffer.write(f'  {fname}: {n}x {good.decode("utf-8", errors="replace")}\n'.encode())
    if data != orig:
        with open(path, 'wb') as f:
            f.write(data)
        sys.stdout.buffer.write(f'{fname}: saved\n'.encode())

sys.stdout.buffer.write(b'Done\n')
