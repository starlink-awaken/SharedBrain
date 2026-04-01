# ---
# domain: nucleus
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path


def test_nucleus_interfaces_files_have_frontmatter() -> None:
    interfaces_dir = Path("nucleus/interfaces")
    missing: list[str] = []

    for path in sorted(interfaces_dir.glob("*.py")):
        if path.name == "__init__.py":
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "---" not in text[:500]:
            missing.append(path.name)

    assert missing == [], f"nucleus/interfaces missing frontmatter: {missing}"
