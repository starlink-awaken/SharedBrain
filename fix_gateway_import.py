import re

with open("organs/D-Gateway/organs/api_gateway.py", "r") as f:
    content = f.read()

# Add missing os import
if "import os" not in content:
    content = content.replace("import socket", "import socket\nimport os")

with open("organs/D-Gateway/organs/api_gateway.py", "w") as f:
    f.write(content)

