import os

BASE = r'C:\Users\asapi\OneDrive\Documents\DASHBOARD\static'

# The correct replacement lines (exact indentation matters)
FIXES = {
    'dashboard.js': {
        551: "  const icons = { job: '\U0001f4bc', contact: '\U0001f464', event: '\U0001f4c5', goal: '\U0001f3af', task: '✔', project: '\U0001f4e8', note: '\U0001f4dd', account: '\U0001f4b3', transaction: '\U0001f4b8' };\n"
    },
    'views.js': {
        883: "  return { job:'\U0001f4bc', contact:'\U0001f464', event:'\U0001f4c5', goal:'\U0001f3af', task:'✔', project:'\U0001f4e8', note:'\U0001f4dd', account:'\U0001f4b3', transaction:'\U0001f4b8' }[type] || '•';\n"
    }
}

for fname, line_fixes in FIXES.items():
    path = os.path.join(BASE, fname)
    with open(path, encoding='utf-8', errors='replace') as f:
        lines = f.readlines()
    for lineno, replacement in line_fixes.items():
        lines[lineno - 1] = replacement
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print(f'Fixed {fname}')

print('Done')
