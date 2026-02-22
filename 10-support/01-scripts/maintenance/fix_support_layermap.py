with open('10-support/.layermap.yaml', 'r') as f:
    content = f.read()

content = content.replace('- "03-templates"', '- "02-tools"\n    - "03-bridge"\n    - "04-daemons"\n    - "05-capabilities"\n    - "06-iteration"\n    - "07-infrastructure"')
# remove duplicate 03-bridge if it exists
lines = content.split('\n')
new_lines = []
seen = set()
for line in lines:
    if line.strip() in seen and line.strip().startswith('-'):
        continue
    seen.add(line.strip())
    new_lines.append(line)

with open('10-support/.layermap.yaml', 'w') as f:
    f.write('\n'.join(new_lines))
print("Fixed 10-support layermap")
