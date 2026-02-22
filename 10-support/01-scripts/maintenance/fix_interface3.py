with open('10-support/03-bridge/sharedbrain-interface.py', 'r') as f:
    content = f.read()

content = content.replace('SCRIPTS_DIR = ROOT_DIR / "10-support/02-scripts"', 'SCRIPTS_DIR = ROOT_DIR / "10-support/01-scripts"')

with open('10-support/03-bridge/sharedbrain-interface.py', 'w') as f:
    f.write(content)
print("Fixed SCRIPTS_DIR back to 01-scripts")
