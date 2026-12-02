import os, re, sys

BASE = r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static'

CORRECT_ICONS = {
    'job': '\U0001f4bc',        # 💼
    'contact': '\U0001f464',    # 👤
    'event': '\U0001f4c5',      # 📅
    'goal': '\U0001f3af',       # 🎯
    'task': '✔',           # ✔
    'project': '\U0001f4e8',    # 📨
    'note': '\U0001f4dd',       # 📝
    'account': '\U0001f4b3',    # 💳
    'transaction': '\U0001f4b8', # 💸
    'company': '\U0001f3e2',    # 🏢
}

FALLBACK = '•'  # •

def fix_icons_line(line):
    # Replace broken icon object: { job:'...', contact:'...', ... }
    # Pattern: key:'<any chars up to next >'
    def repl(m):
        key = m.group(1)
        icon = CORRECT_ICONS.get(key, FALLBACK)
        return f"{key}:'{icon}'"
    line = re.sub(r"(\w+):'[^']*'", repl, line)
    # Fix fallback bullet
    line = re.sub(r"'â€¢'|'â€¢'", f"'{FALLBACK}'", line)
    return line

for fname in ['dashboard.js', 'views.js']:
    path = os.path.join(BASE, fname)
    with open(path, encoding='utf-8', errors='replace') as f:
        lines = f.readlines()
    changed = False
    for i, line in enumerate(lines):
        if 'job:' in line and 'contact:' in line and ('icons' in line or 'return' in line):
            fixed = fix_icons_line(line)
            if fixed != line:
                print(f'{fname}:{i+1} fixed')
                sys.stdout.buffer.write(f'{fname}:{i+1} before: '.encode() + line.rstrip().encode('utf-8', errors='replace') + b'\n')
                sys.stdout.buffer.write(f'{fname}:{i+1} after:  '.encode() + fixed.rstrip().encode('utf-8', errors='replace') + b'\n')
                lines[i] = fixed
                changed = True
    if changed:
        with open(path, 'w', encoding='utf-8') as f:
            f.writelines(lines)

print('Done')
