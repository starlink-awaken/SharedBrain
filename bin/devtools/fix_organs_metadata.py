"""
Simple fixer: prepend YAML frontmatter docstring to Python files under organs/ and nucleus/
Respects protected paths and preserves shebang if present.

This tool is intentionally conservative: it only adds a triple-quoted module
docstring containing a minimal YAML frontmatter when none is present.

Usage: python bin/devtools/fix_organs_metadata.py
Outputs a list of modified files and writes evidence to .sisyphus/evidence/task-1-metadata-compliance.txt
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
EXCLUDE = ["/Z-Spore/dna/", "/Z-Core/L0-Genome/", "./.agent/workflows/"]


def has_yaml_frontmatter(text: str) -> bool:
    # Find first triple quote and check for a YAML block inside
    m = re.search(r"^[ \t]*([\'\"]{3})", text, re.M)
    if not m:
        return False
    start = m.start()
    after = text[start : start + 2000]
    return bool(re.search(r"---\s*\n.*?\n---", after, re.S))


def make_header(path: Path) -> str:
    # Determine type based on top-level directory
    p = path.as_posix()
    if "/nucleus/" in p:
        typ = "Infrastructure"
        layer = "L0-L2"
    else:
        typ = "Organ"
        layer = "L3"
    summary = f"Auto-added metadata for {path.relative_to(ROOT)}"
    header = (
        '"""\n'
        "---\n"
        f"Type: {typ}\n"
        "Status: ACTIVE\n"
        "Version: 0.0.0\n"
        "Owner: '@Sisyphus'\n"
        f"Layer: {layer}\n"
        'Constraint: "[!!] AUTO_ADDED_METADATA"\n'
        f"Summary: '{summary}'\n"
        "Tags:\n"
        "- auto-metadata\n"
        "---\n"
        '"""\n\n'
    )
    return header


def main() -> int:
    py_files = list(ROOT.glob("organs/**/*.py")) + list(ROOT.glob("nucleus/**/*.py"))
    py_files = sorted(set(py_files))
    modified = []
    for p in py_files:
        sp = p.as_posix()
        if any(x in sp for x in EXCLUDE):
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except Exception:
            continue
        if has_yaml_frontmatter(text):
            continue
        # preserve shebang
        shebang = ""
        rest = text
        if text.startswith("#!"):
            lines = text.splitlines(True)
            shebang = lines[0]
            rest = "".join(lines[1:])
        header = make_header(p)
        new_text = shebang + header + rest
        p.write_text(new_text, encoding="utf-8")
        modified.append(p.relative_to(ROOT).as_posix())

    out_dir = ROOT / ".sisyphus" / "evidence"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "task-1-metadata-compliance.txt"
    with out_file.open("w", encoding="utf-8") as f:
        f.write("Modified files:\n")
        for m in modified:
            f.write(m + "\n")
        f.write("\nTotal modified: %d\n" % len(modified))

    print(f"Modified {len(modified)} files. Evidence written to {out_file}")
    for m in modified:
        print(m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
