"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for force_wrap_leading_to_docstring.py'
Tags:
- auto-metadata
---
"""

"""
Force-wrap everything from file start (after shebang) up to the first real Python
statement into a single triple-quoted module docstring. This is aggressive but
safe for our metadata sweep because it only touches leading documentation blocks
and preserves code after the first import/def/class.

Use with caution: will overwrite existing leading docstrings with a merged one.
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


def force_wrap(p: Path) -> bool:
    s = p.read_text(encoding="utf-8")
    shebang = ""
    if s.startswith("#!"):
        parts = s.splitlines(True)
        shebang = parts[0]
        body = "".join(parts[1:])
    else:
        body = s

    m = re.search(r"^\s*(import\s+|from\s+|class\s+|def\s+|if\s+__name__\s*)", body, re.M)
    if not m:
        return False
    cut = m.start()
    leading = body[:cut]
    rest = body[cut:]
    # collapse multiple leading newlines
    leading = leading.rstrip("\n")
    # create new docstring
    new_doc = '"""\n' + leading + '\n"""\n\n'
    new_text = shebang + new_doc + rest
    try:
        compile(new_text, str(p), "exec")
    except SyntaxError:
        return False
    p.write_text(new_text, encoding="utf-8")
    return True


def main():
    files = load_modified()
    changed = []
    for f in files:
        if not f.exists():
            continue
        # skip protected
        if any(
            x in f.as_posix() for x in ["/Z-Spore/dna/", "/Z-Core/L0-Genome/", "/.agent/workflows/"]
        ):
            continue
        try:
            if force_wrap(f):
                changed.append(f.relative_to(ROOT).as_posix())
        except Exception:
            continue
    if changed:
        out = ROOT / ".sisyphus" / "evidence" / "task-1-metadata-forcewrap.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(changed) + "\n")
        print("Force-wrapped leading blocks for:")
        for c in changed:
            print(c)
    else:
        print("No files force-wrapped")


if __name__ == "__main__":
    raise SystemExit(main())
