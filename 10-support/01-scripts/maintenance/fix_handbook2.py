import os

files_to_fix = [
    '04-governance/governance-handbook.md',
    '04-governance/02-protocols/creation-protocol.md'
]

for filepath in files_to_fix:
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            content = f.read()
        
        if 'governance-handbook.md' in filepath:
            # It's in 04-governance/, so relative to itself is ./
            content = content.replace('../03-standards/', './03-standards/')
            content = content.replace('../02-protocols/', './02-protocols/')
        elif 'creation-protocol.md' in filepath:
            # It's in 04-governance/02-protocols/, so relative to 03-standards is ../03-standards/
            # This one might be correct, let's check
            pass
            
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Fixed {filepath}")

