from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Version Consistency ≡ Test
# 内涵 ≝ {Test, Version, Consistency}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestVersionConsistency)}
# 功能 ⊢ {Test_Version, Version_Consistency, Consistency_Init}
# =============================================================================

"""Test that version numbers are consistent across the project."""
import json
import re
import tomllib
from pathlib import Path


def test_pyproject_version_matches_version_json():
    root = Path(__file__).parent.parent.parent
    with open(root / "pyproject.toml", "rb") as f:
        pyproject = tomllib.load(f)
    with open(root / "version.json") as f:
        ver_json = json.load(f)
    assert pyproject["project"]["version"] == ver_json["version"]


def test_version_json_exists_and_valid():
    root = Path(__file__).parent.parent.parent
    with open(root / "version.json") as f:
        ver = json.load(f)
    assert "version" in ver
    assert re.match(r"\d+\.\d+\.\d+", ver["version"])
