with open('08-infrastructure/04-operators/.layermap.yaml', 'r') as f:
    content = f.read()

content = content.replace('os-proxy', 'os_proxy')

with open('08-infrastructure/04-operators/.layermap.yaml', 'w') as f:
    f.write(content)
print("Fixed os_proxy in layermap")
