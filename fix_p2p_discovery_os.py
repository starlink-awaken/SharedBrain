import re

with open("organs/D-Gateway/organs/p2p_discovery.py", "r") as f:
    content = f.read()

# Add missing os import if it's missing in _handle_new_node
if "import os" not in content:
    content = content.replace("import time", "import time\nimport os")

with open("organs/D-Gateway/organs/p2p_discovery.py", "w") as f:
    f.write(content)
