#!/usr/bin/env python3
"""
Fix files with scrambled imports caused by the print->log conversion script.
"""
from pathlib import Path


def fix_imports(filepath: Path) -> int:
    """Fix scrambled imports in a Python file."""
    content = filepath.read_text()
    lines = content.split("\n")

    # Find import section (lines starting with import or from)
    import_lines = []
    other_lines = []
    in_imports = False
    in_docstring = False

    for _i, line in enumerate(lines):
        # Track docstrings
        if '"""' in line or "'''" in line:
            if in_docstring:
                in_docstring = False
            else:
                in_docstring = True

        # Import section
        if not in_docstring and (line.startswith("import ") or line.startswith("from ")):
            import_lines.append(line)
            in_imports = True
        elif in_imports and line.strip() == "":
            import_lines.append(line)
            in_imports = False
        elif in_imports and not line.startswith(" ") and not line.startswith("\t"):
            in_imports = False
            other_lines.append(line)
        else:
            other_lines.append(line)

    # Check if we have duplicate/misplaced _log lines in imports
    clean_imports = []
    for line in import_lines:
        if "_log = logging.getLogger" not in line:
            clean_imports.append(line)

    # Rebuild file
    new_lines = clean_imports + [""] + other_lines

    # Add _log = logging.getLogger after imports if not present
    has_log_setup = any("_log = logging.getLogger" in line for line in new_lines)
    if not has_log_setup:
        # Find position after imports
        for i, line in enumerate(new_lines):
            if line.startswith("import ") or line.startswith("from "):
                continue
            if i > 0 and (new_lines[i-1].startswith("import ") or new_lines[i-1].startswith("from ")):
                # This is the first non-import line
                new_lines.insert(i, '_log = logging.getLogger(__name__)')
                break

    new_content = "\n".join(new_lines)

    if new_content != content:
        filepath.write_text(new_content)
        return 1
    return 0


def main():
    target = Path("organs")
    count = 0

    for pyfile in target.rglob("*.py"):
        if pyfile.is_file():
            try:
                count += fix_imports(pyfile)
            except Exception as e:
                print(f"Error: {pyfile}: {e}")

    print(f"Fixed {count} files in organs/")


if __name__ == "__main__":
    main()
