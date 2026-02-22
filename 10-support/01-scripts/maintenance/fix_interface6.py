with open('10-support/03-bridge/sharedbrain-interface.py', 'r') as f:
    content = f.read()

content = content.replace('10-support/02-scripts', '10-support/01-scripts')

with open('10-support/03-bridge/sharedbrain-interface.py', 'w') as f:
    f.write(content)
print("Fixed sharedbrain-interface.py back to 01-scripts")
