import os

BASE = r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static'

# Byte-level replacements: (bad_bytes, good_bytes)
# Order matters — longer/more specific patterns first
REPLACEMENTS = [
    # 💼 briefcase U+1F4BC (F0 9F 92 BC) — 0x92 was corrupted to 0x27 (apostrophe)
    (b'\xc3\xb0\xc5\xb8\x27\xc2\xbc', '💼'.encode('utf-8')),
    # 📅 calendar U+1F4C5 (F0 9F 93 85) — 0x93 was corrupted to 0x22, 0x85 → E2 80 A6
    (b'\xc3\xb0\xc5\xb8\x22\xe2\x80\xa6', '📅'.encode('utf-8')),
    # 💳 credit card U+1F4B3 (F0 9F 92 B3) — 0x92 corrupted to 0x27
    (b'\xc3\xb0\xc5\xb8\x27\xc2\xb3', '💳'.encode('utf-8')),
    # 💸 money wings U+1F4B8 (F0 9F 92 B8) — 0x92 corrupted to 0x27
    (b'\xc3\xb0\xc5\xb8\x27\xc2\xb8', '💸'.encode('utf-8')),
    # 🏢 office building U+1F3E2 (F0 9F 8F A2) — need to check actual bytes
    # F0→C3B0, 9F→C5B8, 8F→?, A2→C2A2
    # 0x8F is undefined in cp1252, treated as 0x8F → in Latin-1 = control char
    # Python cp1252 may keep it as-is or as C2 8F
    (b'\xc3\xb0\xc5\xb8\xc2\x8f\xc2\xa2', '🏢'.encode('utf-8')),
    # Also try without C2 prefix (if 0x8F was kept as-is)
    (b'\xc3\xb0\xc5\xb8\x8f\xc2\xa2', '🏢'.encode('utf-8')),
    # → right arrow U+2192 (E2 86 92) — 0x86 in cp1252 = † → E2 80 A0, 0x92 corrupted to 0x27
    (b'\xc3\xa2\xe2\x80\xa0\x27', '→'.encode('utf-8')),
    # ✗ ballot X U+2717 (E2 9C 97) — 0x9C corrupted? or still encoded
    # E2→C3A2, 9C→C59C? or C5 93? 0x9C in cp1252=œ→C5 93; 0x97 in cp1252=—→E2 80 94→was 0x22?
    # Actually ✗=U+2717=E29C97: E2→C3A2, 9C→C593, 97→cp1252 undefined? 0x97=—=U+2014=E28094
    # After quote fix: C3A2 C593 22
    (b'\xc3\xa2\xc5\x93\x22', '✗'.encode('utf-8')),
    # ■ black square U+25A0 (E2 96 A0) — E2→C3A2, 96→en dash→E28093, A0→C2A0
    (b'\xc3\xa2\xe2\x80\x93\xc2\xa0', '■'.encode('utf-8')),
    # ▲ up triangle U+25B2 (E2 96 B2) — E2→C3A2, 96→E28093, B2→C2B2
    (b'\xc3\xa2\xe2\x80\x93\xc2\xb2', '▲'.encode('utf-8')),
    # ▼ down triangle U+25BC (E2 96 BC) — E2→C3A2, 96→E28093, BC→C2BC
    (b'\xc3\xa2\xe2\x80\x93\xc2\xbc', '▼'.encode('utf-8')),
    # – en dash U+2013 (E2 80 93) — already intact as E2 80 93 in some places
    # This is actually valid UTF-8 so leave it
]

FILES = ['records.js', 'nav.js', 'calendar.js']

for fname in FILES:
    path = os.path.join(BASE, fname)
    with open(path, 'rb') as f:
        data = f.read()
    original = data
    for bad, good in REPLACEMENTS:
        count = data.count(bad)
        if count:
            data = data.replace(bad, good)
            print(f'{fname}: {count}x {repr(bad[:6])} → {good.decode("utf-8")}')
    if data != original:
        with open(path, 'wb') as f:
            f.write(data)
    else:
        print(f'{fname}: no changes')

print('Done')
