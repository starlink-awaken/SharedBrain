"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for repair_metadata_wrappers.py'
Tags:
- auto-metadata
---
"""

"""
Repair script: for modified files, wrap standalone YAML frontmatter blocks (--- ... ---)
found near the top of the file into the existing module triple-quoted docstring (or create one)
so that Python source remains syntactically valid.

Run after fix_organs_metadata.py when some files show syntax errors due to unquoted '---' blocks.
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


def first_triple_quote_index(text: str):
    m = re.search(r"([\'\"]{3})", text)
    return m.start() if m else -1


def find_yaml_block_outside_quotes(text: str):
    # find first '---' that is not inside triple quotes
    q_positions = [(m.start(), m.end()) for m in re.finditer(r"([\'\"]{3})", text)]
    # pair them into spans
    quote_spans = []
    for i in range(0, len(q_positions), 2):
        if i + 1 < len(q_positions):
            quote_spans.append((q_positions[i][0], q_positions[i + 1][1]))
    # find '---' occurrences
    for m in re.finditer(r"^---\s*$", text, re.M):
        s = m.start()
        # check if s is inside any quote_span
        inside = any(s >= a and s < b for a, b in quote_spans)
        if not inside:
            # find next '---' after s
            m2 = re.search(r"^---\s*$", text[m.end() :], re.M)
            if m2:
                return (m.start(), m.end() + m2.end())
    return None


def ensure_docstring_and_merge(p: Path):
    try:
        text = p.read_text(encoding="utf-8")
    except Exception:
        return False
    # preserve shebang
    shebang = ""
    if text.startswith("#!"):
        parts = text.splitlines(True)
        shebang = parts[0]
        rest = "".join(parts[1:])
    else:
        rest = text

    # find first triple quote
    tq = re.search(r"^[ \t]*([\'\"]{3})", rest, re.M)
    yaml_span = find_yaml_block_outside_quotes(rest[:2000])
    if not yaml_span:
        return False
    y_start, y_end = yaml_span
    yaml_block = rest[y_start:y_end]
    # remove it from rest
    new_rest = rest[:y_start] + rest[y_end:]
    if tq:
        # insert yaml_block inside the first triple-quoted docstring before its closing quotes
        # find closing triple quote corresponding to first
        tq.start()
        quote = tq.group(1)
        # find closing
        close = re.search(re.escape(quote), new_rest[tq.end() :])
        if close:
            insert_pos = tq.end() + close.start()
            # create insertion text without extra leading/trailing newlines
            to_insert = "\n" + yaml_block.strip() + "\n"
            new_rest = new_rest[:insert_pos] + to_insert + new_rest[insert_pos:]
        else:
            # no closing found, just prefix a docstring
            new_rest = quote + "\n" + yaml_block.strip() + "\n" + quote + "\n\n" + new_rest
    else:
        # create a new module docstring and place at top
        doc = '"""\n' + yaml_block.strip() + '\n"""\n\n'
        new_rest = doc + new_rest

    final = shebang + new_rest
    p.write_text(final, encoding="utf-8")
    return True


def main():
    files = load_modified()
    repaired = []
    for f in files:
        if not f.exists():
            continue
        try:
            # quick syntax check
            src = f.read_text(encoding="utf-8")
            compile(src, str(f), "exec")
            continue
        except SyntaxError:
            ok = ensure_docstring_and_merge(f)
            if ok:
                repaired.append(f.relative_to(ROOT).as_posix())
    if repaired:
        out = ROOT / ".sisyphus" / "evidence" / "task-1-metadata-repair.txt"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(repaired) + "\n")
        print("Repaired files:")
        for r in repaired:
            print(r)
    else:
        print("No repairs necessary")


if __name__ == "__main__":
    raise SystemExit(main())
