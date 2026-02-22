with open('10-support/01-scripts/generate_ssot_indexes.py', 'r') as f:
    content = f.read()

replacements = [
    ('"rel_path": "04-governance/01-protocols"', '"rel_path": "04-governance/02-protocols"'),
    ('"rel_path": "04-governance/02-standards"', '"rel_path": "04-governance/03-standards"'),
    ('"rel_path": "04-governance/03-operations"', '"rel_path": "04-governance/05-operations"'),
    ('"rel_path": "04-governance/04-hive-org"', '"rel_path": "04-governance/06-hive-org"'),
    ('"rel_path": "06-context/02-projects"', '"rel_path": "06-context/20-projects"'),
    ('"rel_path": "06-context/03-sessions"', '"rel_path": "06-context/10-inbox"'),
    ('"rel_path": "06-context/04-capability-map"', '"rel_path": "06-context/30-areas/capabilities"'),
    ('"rel_path": "07-memory/02-vector"', '"rel_path": "07-memory/03-vector"'),
    ('"rel_path": "07-memory/03-sqlite"', '"rel_path": "07-memory/04-sqlite"'),
    ('"rel_path": "07-memory/04-learnings"', '"rel_path": "07-memory/06-learnings"'),
    ('"rel_path": "07-memory/05-audit"', '"rel_path": "07-memory/09-audit"'),
    ('"rel_path": "07-memory/06-archive"', '"rel_path": "07-memory/12-archive"'),
    ('"rel_path": "09-output/02-archives"', '"rel_path": "09-output/02-archive"'),
    ('"rel_path": "10-support/02-bridge"', '"rel_path": "10-support/03-bridge"'),
    ('"rel_path": "10-support/04-capabilities"', '"rel_path": "10-support/05-capabilities"'),
    ('"rel_path": "10-support/05-iteration"', '"rel_path": "10-support/06-iteration"'),
    ('"rel_path": "10-support/08-infrastructure"', '"rel_path": "10-support/07-infrastructure"')
]

for old, new in replacements:
    content = content.replace(old, new)

with open('10-support/01-scripts/generate_ssot_indexes.py', 'w') as f:
    f.write(content)
print("Fixed generator script")
