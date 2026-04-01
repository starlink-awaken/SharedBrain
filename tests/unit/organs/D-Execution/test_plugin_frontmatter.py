# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path


def test_plugin_facade_files_have_frontmatter() -> None:
    targets = [
        Path("organs/D-Execution/organs/plugin_base.py"),
        Path("organs/D-Execution/organs/plugin_registry.py"),
    ]

    missing: list[str] = []
    for path in targets:
        text = path.read_text(encoding="utf-8", errors="replace")
        if "---" not in text[:500]:
            missing.append(path.as_posix())

    assert missing == [], f"plugin facade files missing frontmatter: {missing}"
