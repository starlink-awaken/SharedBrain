import re

with open("nucleus/interfaces/__init__.py", "r") as f:
    content = f.read()

# Add missing logging import
if "import logging" not in content[:200]:
    content = content.replace("from abc import ABC, abstractmethod", "import logging\nfrom abc import ABC, abstractmethod")

with open("nucleus/interfaces/__init__.py", "w") as f:
    f.write(content)
