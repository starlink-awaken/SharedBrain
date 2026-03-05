import re

with open("nucleus/Z-Microkernel/organs/base_membrane.py", "r") as f:
    content = f.read()

# Add missing logging import
if "import logging" not in content[:500]:
    content = content.replace("import sys\nimport threading", "import logging\nimport sys\nimport threading")

with open("nucleus/Z-Microkernel/organs/base_membrane.py", "w") as f:
    f.write(content)
