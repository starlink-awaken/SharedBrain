with open('10-support/03-bridge/sharedbrain-interface.py', 'r') as f:
    content = f.read()

content = content.replace('10-support/02-scripts/synapse.py', '10-support/01-scripts/synapse.py')

with open('10-support/03-bridge/sharedbrain-interface.py', 'w') as f:
    f.write(content)
print("Fixed synapse.py path back to 01-scripts")
