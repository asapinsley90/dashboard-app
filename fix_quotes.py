import os

files = [
    r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static\views.js',
    r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static\records.js',
    r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static\dashboard.js',
    r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static\nav.js',
    r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static\state.js',
]

sq = b"'"   # straight single quote
dq = b'"'   # straight double quote

replacements = [
    (b'\xe2\x80\x98', sq),   # U+2018 left single quote
    (b'\xe2\x80\x99', sq),   # U+2019 right single quote
    (b'\xe2\x80\x9c', dq),   # U+201C left double quote
    (b'\xe2\x80\x9d', dq),   # U+201D right double quote
]

for path in files:
    with open(path, 'rb') as f:
        data = f.read()
    original = data
    for bad, good in replacements:
        data = data.replace(bad, good)
    if data != original:
        with open(path, 'wb') as f:
            f.write(data)
        print('Fixed: ' + os.path.basename(path))
    else:
        print('No change: ' + os.path.basename(path))

print('Done')
