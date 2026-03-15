"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guards runtime code against ad-hoc sys.path insertion outside approved bootstrap helpers.
Authority: docs/AGENTS.md
---
"""

from __future__ import annotations

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RUNTIME_ROOTS = ("bin", "nucleus", "organs")
ALLOWED_FILES = {
    Path("bin/bos_cli/bootstrap.py"),
    Path("bin/bos_daemon/bootstrap.py"),
    Path("bin/bos_cli.py"),  # Legacy shim
    Path("organs/D-Logos/bootstrap.py"),
    Path("bin/ops/bootstrap.py"),
    Path("bin/examples/bootstrap.py"),
}
SYSTPATH_INSERT_PATTERN = re.compile(r"^\s*[^#\n]*sys\.path\.insert\(", re.MULTILINE)


def test_runtime_syspath_insertions_are_limited_to_bootstrap_helpers() -> None:
    actual: set[Path] = set()

    for root in RUNTIME_ROOTS:
        for path in (PROJECT_ROOT / root).rglob("*.py"):
            relative_path = path.relative_to(PROJECT_ROOT)
            if any(part.startswith(".") for part in relative_path.parts):
                continue
            content = path.read_text(encoding="utf-8")
            if SYSTPATH_INSERT_PATTERN.search(content):
                actual.add(relative_path)

    assert actual == ALLOWED_FILES
