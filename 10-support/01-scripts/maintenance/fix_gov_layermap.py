with open('04-governance/.layermap.yaml', 'r') as f:
    content = f.read()

content = content.replace('- "03-protocols"', '- "02-protocols"')

with open('04-governance/.layermap.yaml', 'w') as f:
    f.write(content)
print("Fixed 04-governance/.layermap.yaml")
