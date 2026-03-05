#!/usr/bin/env python3
"""
Convert print() to logging in Python files.
"""
import re
import sys
from pathlib import Path


def convert_file(filepath: Path) -> int:
    """Convert print statements to logger calls in a file."""
    content = filepath.read_text()

    # Check if logging is already imported
    has_logging = "import logging" in content or "from logging import" in content

    # Add logging import if not present
    if not has_logging and "def " in content:
        # Find the first import block
        lines = content.split("\n")
        insert_idx = 0
        for i, line in enumerate(lines):
            if line.startswith("import ") or line.startswith("from "):
                insert_idx = i + 1

        # Insert after imports
        lines.insert(insert_idx, "import logging")
        lines.insert(insert_idx + 1, "")
        content = "\n".join(lines)

    # Add logger initialization after imports if not present
    logger_pattern = r'_log\s*=\s*logging\.getLogger\(__name__\)'
    if not re.search(logger_pattern, content):
        # Find a good place to add logger
        lines = content.split("\n")
        new_lines = []
        for i, line in enumerate(lines):
            new_lines.append(line)
            if (line.startswith("import ") or line.startswith("from ")) and i > 0:
                # Check next non-empty line
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and not (lines[j].startswith("import ") or lines[j].startswith("from ")):
                    # Add logger after imports
                    new_lines.append("")
                    new_lines.append("_log = logging.getLogger(__name__)")
                    # Skip original lines until we reach the same position
                    while len(new_lines) < j + 2:
                        new_lines.append(lines[len(new_lines)])

        content = "\n".join(new_lines)

    # Convert print(f"...") to _log.info(...)
    # Pattern 1: print(f"message")
    content = re.sub(
        r'print\(f"([^"]*)"\)',
        r'_log.info("\1")',
        content
    )

    # Pattern 2: print(f"message".format(...))
    content = re.sub(
        r'print\(f"([^"]*)"\.format\(([^)]*)\)\)',
        r'_log.info("\1".format(\2))',
        content
    )

    # Pattern 3: print("message")
    content = re.sub(
        r'print\("([^"]*)"\)',
        r'_log.info("\1")',
        content
    )

    # Pattern 4: print(message)
    content = re.sub(
        r'\bprint\(([^)]+)\)',
        r'_log.info(\1)',
        content
    )

    filepath.write_text(content)
    return 1


def main():
    if len(sys.argv) < 2:
        print("Usage: convert_print_to_log.py <file_or_directory>")
        sys.exit(1)

    target = Path(sys.argv[1])
    count = 0

    if target.is_file():
        if target.suffix == ".py":
            count += convert_file(target)
    elif target.is_dir():
        for pyfile in target.rglob("*.py"):
            try:
                count += convert_file(pyfile)
            except Exception as e:
                print(f"Error processing {pyfile}: {e}")

    print(f"Converted {count} files")


if __name__ == "__main__":
    main()
