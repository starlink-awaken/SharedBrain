import os

files_to_fix = [
    '04-governance/governance-handbook.md',
    '04-governance/02-protocols/creation-protocol.md',
    '04-governance/INDEX.md'
]

replacements = [
    ('./02-standards/', '../03-standards/'),
    ('./03-protocols/', '../02-protocols/'),
    ('02-standards/', '03-standards/'),
    ('03-protocols/', '02-protocols/'),
    ('../02-standards/', '../03-standards/'),
    ('../03-protocols/', '../02-protocols/')
]

for filepath in files_to_fix:
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            content = f.read()
        for old, new in replacements:
            content = content.replace(old, new)
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Fixed {filepath}")

