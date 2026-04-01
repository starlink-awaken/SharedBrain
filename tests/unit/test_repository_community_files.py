"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrails for root-level open-source community files.
Authority: AGENTS.md
---
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_root_community_files_exist_and_are_not_placeholders() -> None:
    expected_files = {
        "CONTRIBUTING.md": ["# Contributing to SharedBrain B-OS", "bin/bos-dev"],
        "CODE_OF_CONDUCT.md": ["# Code of Conduct", "harassment-free"],
        "SECURITY.md": ["# Security Policy", "Responsible disclosure"],
        "SUPPORT.md": ["# Support", "bug report"],
    }

    for relative_path, required_snippets in expected_files.items():
        content = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "[待补充" not in content
        for snippet in required_snippets:
            assert snippet in content


def test_readme_surfaces_community_entrypoints() -> None:
    readme = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")

    assert "CONTRIBUTING.md" in readme
    assert "CODE_OF_CONDUCT.md" in readme
    assert "SECURITY.md" in readme
    assert "SUPPORT.md" in readme
