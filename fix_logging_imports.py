#!/usr/bin/env python3
"""
Fix files that have _log = logging.getLogger(__name__) but missing import logging.
"""
import re
import sys
from pathlib import Path


def fix_file(filepath: Path) -> int:
    """Fix missing logging imports."""
    content = filepath.read_text()

    # Check if file uses _log but doesn't import logging
    has_log_usage = "_log = logging.getLogger" in content
    has_logging_import = "import logging" in content or "from logging import" in content

    if has_log_usage and not has_logging_import:
        # Add import logging after the first import or at the beginning
        lines = content.split("\n")

        # Find a good place to insert - after docstring if present
        insert_idx = 0
        in_docstring = False
        for i, line in enumerate(lines):
            if '"""' in line or "'''" in line:
                if in_docstring:
                    insert_idx = i + 1
                    break
                else:
                    in_docstring = True
            elif line.startswith("import ") or line.startswith("from "):
                if not in_docstring:
                    insert_idx = i + 1

        lines.insert(insert_idx, "import logging")
        content = "\n".join(lines)
        filepath.write_text(content)
        return 1
    return 0


def main():
    target = Path(".")
    count = 0

    for pyfile in target.rglob("*.py"):
        if "node_modules" in str(pyfile) or ".venv" in str(pyfile):
            continue
        try:
            count += fix_file(pyfile)
        except Exception as e:
            print(f"Error: {pyfile}: {e}")

    print(f"Fixed {count} files")


if __name__ == "__main__":
    main()
