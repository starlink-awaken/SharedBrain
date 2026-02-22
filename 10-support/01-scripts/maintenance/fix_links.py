import os, re

# 1. Fix the brain script
with open('brain', 'r') as f:
    brain_content = f.read()
brain_content = brain_content.replace('10-support/02-bridge', '10-support/03-bridge')
with open('brain', 'w') as f:
    f.write(brain_content)
print("Fixed ./brain script")

# 2. Fix broken links in INDEX.md files
index_fixes = {
    '00-origin/INDEX.md': [
        ('./04-identity/', './05-identity/'),
        ('./05-blueprint/', './06-blueprint/'),
        ('./06-values/', './07-values/'),
        ('./07-legacy/', './08-legacy/')
    ],
    '07-memory/INDEX.md': [
        ('./03-sqlite/', './04-sqlite/'),
        ('./04-learnings/', './06-learnings/'),
        ('./05-audit/', './09-audit/')
    ],
    '09-output/INDEX.md': [
        ('./02-archives/', './02-archive/')
    ]
}

for filepath, fixes in index_fixes.items():
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            content = f.read()
        for old, new in fixes:
            content = content.replace(old, new)
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Fixed links in {filepath}")

