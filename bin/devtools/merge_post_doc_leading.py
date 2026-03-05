"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for merge_post_doc_leading.py'
Tags:
- auto-metadata
---
"""

"""
If a file has a leading triple-quoted module docstring followed by stray markdown/YAML
blocks before the first real python statement, merge that stray block into the docstring.

This fixes cases where earlier automatic metadata insertion left additional unquoted
markdown between the docstring and imports/definitions, causing syntax errors.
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


def merge_if_needed(p: Path) -> bool:
    s = p.read_text(encoding="utf-8")
    # find first triple-quoted docstring
    m = re.search(r"^[ \t]*([\'\"]{3})", s, re.M)
    if not m:
        return False
    open_q = m.group(1)
    m.start()
    # find closing quote after that
    close = re.search(re.escape(open_q), s[m.end() :])
    if not close:
        return False
    close_pos = m.end() + close.start() + len(open_q)
    # find first real code after close_pos
    code_m = re.search(
        r"^\s*(import\s+|from\s+|class\s+|def\s+|if\s+__name__\s*)", s[close_pos:], re.M
    )
    if not code_m:
        return False
    code_pos = close_pos + code_m.start()
    middle = s[close_pos:code_pos]
    # if middle contains non-comment, non-empty, then merge
    lines = [ln for ln in middle.splitlines() if ln.strip() and not ln.strip().startswith("#")]
    if not lines:
        return False
    # remove middle and append it inside the docstring before closing
    doc_content = s[m.end() : close_pos - len(open_q)]
    # create new docstring content
    merged = doc_content + "\n" + middle.strip() + "\n"
    new_s = s[: m.end()] + merged + s[close_pos:]
    # verify syntax
    try:
        compile(new_s, str(p), "exec")
    except SyntaxError:
        return False
    p.write_text(new_s, encoding="utf-8")
    return True


def main():
    files = load_modified()
    changed = []
    for f in files:
        if not f.exists():
            continue
        try:
            if merge_if_needed(f):
                changed.append(f.relative_to(ROOT).as_posix())
        except Exception:
            continue
    if changed:
        out = ROOT / ".sisyphus" / "evidence" / "task-1-metadata-merged.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(changed) + "\n")
        print("Merged stray blocks into docstrings for:")
        for c in changed:
            print(c)
    else:
        print("No merges performed")


if __name__ == "__main__":
    raise SystemExit(main())
