import os
import re

broken = []
for root, _dirs, files in os.walk('.'):
    if '.git' in root or 'node_modules' in root or '.venv' in root:
        continue
    for f in files:
        if f.endswith('.md'):
            path = os.path.join(root, f)
            try:
                with open(path, encoding='utf-8') as file:
                    content = file.read()
                    links = re.findall(r'\[.*?\]\((.*?)\)', content)
                    for link in links:
                        # Ignore external, anchor, and mailto links
                        if link.startswith('http') or link.startswith('#') or link.startswith('mailto:'):
                            continue

                        # Clean up link (remove anchors for file checking)
                        clean_link = link.split('#')[0]
                        if not clean_link:
                            continue

                        target = os.path.normpath(os.path.join(root, clean_link))
                        if not os.path.exists(target):
                            broken.append((path, link, target))
            except Exception:
                pass

print(f"Total broken links found: {len(broken)}")
if broken:
    print("Sample of broken links:")
    for b in broken[:15]:
        print(f"File: {b[0]} | Link: {b[1]}")
