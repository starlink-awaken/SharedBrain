"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for wrap_leading_block.py'
Tags:
- auto-metadata
---
"""

"""
Wrap any leading non-code text (documentation, YAML, markdown) before the first
real Python statement into a module-level triple-quoted docstring. Preserves shebang.

Use after adding metadata to ensure no unquoted '---', '```', or other markdown
remnants remain outside docstrings which would cause SyntaxError.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
EVID = ROOT / ".sisyphus" / "evidence" / "task-1-metadata-compliance.txt"


def load_modified():
    if not EVID.exists():
        return []
    lines = EVID.read_text(encoding="utf-8").splitlines()
    files = []
    for line in lines:
        if (
            line.strip()
            and not line.startswith("Modified files")
            and not line.startswith("Total modified")
        ):
            files.append(ROOT / line.strip())
    return files


def process_file(p: Path) -> bool:
    text = p.read_text(encoding="utf-8")
    shebang = ""
    if text.startswith("#!"):
        parts = text.splitlines(True)
        shebang = parts[0]
        body = "".join(parts[1:])
    else:
        body = text

    # Find first real python statement (import, from, class, def, if __name__)
    m = re.search(r"^\s*(import\s+|from\s+|class\s+|def\s+|if\s+__name__\s*)", body, re.M)
    if not m:
        # no code found; nothing to do
        return False
    cut = m.start()
    leading = body[:cut]
    rest = body[cut:]

    # If leading already inside triple quotes, skip
    if re.search(r"^[ \t]*([\'\"]{3}).*([\'\"]{3})", leading, re.S):
        return False

    # If leading contains only whitespace/newlines, nothing to wrap
    if leading.strip() == "":
        return False

    # Wrap leading into triple-quoted docstring
    wrapped = '"""\n' + leading.strip("\n") + '\n"""\n\n'
    new_text = shebang + wrapped + rest
    # quick syntax compile check
    try:
        compile(new_text, str(p), "exec")
    except SyntaxError:
        # don't write if still bad
        return False

    p.write_text(new_text, encoding="utf-8")
    return True


def main():
    files = load_modified()
    repaired = []
    for f in files:
        if not f.exists():
            continue
        try:
            ok = process_file(f)
            if ok:
                repaired.append(f.relative_to(ROOT).as_posix())
        except Exception:
            continue
    if repaired:
        out = ROOT / ".sisyphus" / "evidence" / "task-1-metadata-wrap.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(repaired) + "\n")
        print("Wrapped leading blocks in:")
        for r in repaired:
            print(r)
    else:
        print("No files modified by wrap")


if __name__ == "__main__":
    raise SystemExit(main())
