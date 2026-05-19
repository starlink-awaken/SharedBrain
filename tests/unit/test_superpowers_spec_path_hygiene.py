from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrail preventing machine-local absolute path leaks in committed superpowers specs.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SPECS_DIR = PROJECT_ROOT / "docs" / "superpowers" / "specs"
FORBIDDEN_MACHINE_LOCAL_PATH_FRAGMENTS = [
    ".copilot/session-state/",
    "/Users/xiamingxing/Workspace/SharedBrain",
]


def test_superpowers_spec_docs_do_not_contain_machine_local_absolute_paths() -> None:
    spec_docs = sorted(SPECS_DIR.glob("*.md"))
    assert spec_docs, f"No spec docs found under {SPECS_DIR}"

    violations: list[str] = []
    for spec_doc in spec_docs:
        content = spec_doc.read_text(encoding="utf-8")
        relative_path = spec_doc.relative_to(PROJECT_ROOT)
        for forbidden_fragment in FORBIDDEN_MACHINE_LOCAL_PATH_FRAGMENTS:
            if forbidden_fragment in content:
                violations.append(f"{relative_path} contains {forbidden_fragment!r}")

    assert not violations, (
        "Committed superpowers spec docs must not contain machine-local absolute paths:\n"
        + "\n".join(violations)
    )
