from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""

import ast
from pathlib import Path


def test_tail_wave_permission_and_role_audit_avoid_direct_sqlite3_imports() -> None:
    organs_dir = Path(__file__).resolve().parents[4] / "organs" / "D-Immunity" / "organs"
    target_files = [
        organs_dir / "permission_checker.py",
        organs_dir / "role_audit_logger.py",
    ]
    offenders: list[str] = []

    for path in target_files:
        module = ast.parse(path.read_text(encoding="utf-8"))
        imports_sqlite3 = any(
            (isinstance(node, ast.Import) and any(alias.name == "sqlite3" for alias in node.names))
            or (isinstance(node, ast.ImportFrom) and node.module == "sqlite3")
            for node in ast.walk(module)
            if isinstance(node, ast.Import | ast.ImportFrom)
        )
        if imports_sqlite3:
            offenders.append(path.name)

    assert offenders == [], (
        "P2 sqlite tail wave targets must use shared sqlite helpers instead of direct "
        f"sqlite3 imports: {offenders}"
    )
