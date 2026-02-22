with open('10-support/03-bridge/sharedbrain-interface.py', 'r') as f:
    content = f.read()

content = content.replace('SCRIPTS_DIR = ROOT_DIR / "10-support/01-scripts"', 'SCRIPTS_DIR = ROOT_DIR / "10-support/02-scripts"')
content = content.replace('10-support/01-scripts/synapse.py', '10-support/02-scripts/synapse.py')

with open('10-support/03-bridge/sharedbrain-interface.py', 'w') as f:
    f.write(content)
print("Fixed paths to 02-scripts")
