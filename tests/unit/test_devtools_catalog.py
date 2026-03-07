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
# Test Devtools Catalog ≡ Test
# 内涵 ≝ {Test, Devtools, Catalog}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDevtoolsCatalog)}
# 功能 ⊢ {Test_Devtools, Devtools_Catalog, Catalog_Init}
# =============================================================================

"""
Unit tests for the SharedBrain B-OS devtools catalog and key devtools scripts.

Verifies that DEVTOOLS_CATALOG.md exists and has expected sections, and that
key devtools scripts respond correctly to --help.
"""

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).parents[2]
CATALOG_PATH = REPO_ROOT / "docs" / "50-reference" / "52-devtools-catalog.md"
DEVTOOLS_DIR = REPO_ROOT / "bin" / "devtools"
PYTHON = sys.executable

EXPECTED_SECTIONS = [
    "Code Quality",
    "Architecture",
    "Testing",
    "Unified Entry Point",
]

# ---------------------------------------------------------------------------
# 1. DEVTOOLS_CATALOG.md existence and structure
# ---------------------------------------------------------------------------

def test_devtools_catalog_exists() -> None:
    """docs/DEVTOOLS_CATALOG.md must exist."""
    assert CATALOG_PATH.exists(), f"Expected {CATALOG_PATH} to exist"

def test_devtools_catalog_is_nonempty() -> None:
    """docs/DEVTOOLS_CATALOG.md must not be empty."""
    content = CATALOG_PATH.read_text(encoding="utf-8")
    assert len(content.strip()) > 100, "DEVTOOLS_CATALOG.md seems too short"

def test_devtools_catalog_has_table_of_contents() -> None:
    """DEVTOOLS_CATALOG.md should contain a table of contents or navigation section."""
    content = CATALOG_PATH.read_text(encoding="utf-8")
    assert "Table of Contents" in content or "## " in content

def test_devtools_catalog_has_expected_sections() -> None:
    """DEVTOOLS_CATALOG.md must contain each of the expected section headings."""
    content = CATALOG_PATH.read_text(encoding="utf-8")
    for section in EXPECTED_SECTIONS:
        assert section in content, (
            f"Expected section containing '{section}' not found in DEVTOOLS_CATALOG.md"
        )

def test_devtools_catalog_references_bos_dev() -> None:
    """DEVTOOLS_CATALOG.md should reference the bos-dev entry point."""
    content = CATALOG_PATH.read_text(encoding="utf-8")
    assert "bos-dev" in content, "Expected 'bos-dev' reference in DEVTOOLS_CATALOG.md"

# ---------------------------------------------------------------------------
# 2. workspace_mapper.py --help
# ---------------------------------------------------------------------------

def test_workspace_mapper_help_exits_zero() -> None:
    """workspace_mapper.py --help exits with code 0."""
    script = DEVTOOLS_DIR / "workspace_mapper.py"
    if not script.exists():
        import pytest
        pytest.skip(f"{script} not found")
    result = subprocess.run(
        [PYTHON, str(script), "--help"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert result.returncode == 0

def test_workspace_mapper_help_describes_purpose() -> None:
    """workspace_mapper.py --help mentions mapper or workspace."""
    script = DEVTOOLS_DIR / "workspace_mapper.py"
    if not script.exists():
        import pytest
        pytest.skip(f"{script} not found")
    result = subprocess.run(
        [PYTHON, str(script), "--help"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    combined = result.stdout + result.stderr
    assert "workspace" in combined.lower() or "mapper" in combined.lower()

# ---------------------------------------------------------------------------
# 3. scan_organs_metadata.py --help
# ---------------------------------------------------------------------------

def test_scan_organs_metadata_help_exits_zero() -> None:
    """scan_organs_metadata.py --help exits with code 0."""
    script = DEVTOOLS_DIR / "scan_organs_metadata.py"
    if not script.exists():
        import pytest
        pytest.skip(f"{script} not found")
    result = subprocess.run(
        [PYTHON, str(script), "--help"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert result.returncode == 0

def test_scan_organs_metadata_help_describes_purpose() -> None:
    """scan_organs_metadata.py --help mentions organs or metadata or scan."""
    script = DEVTOOLS_DIR / "scan_organs_metadata.py"
    if not script.exists():
        import pytest
        pytest.skip(f"{script} not found")
    result = subprocess.run(
        [PYTHON, str(script), "--help"],
        capture_output=True,
        text=True,
        timeout=15,
    )
    combined = result.stdout + result.stderr
    assert any(
        kw in combined.lower() for kw in ("organ", "metadata", "scan", "yaml")
    ), "Expected scan-related content in --help"

# ---------------------------------------------------------------------------
# 4. devtools directory sanity
# ---------------------------------------------------------------------------

def test_devtools_dir_exists() -> None:
    """bin/devtools/ directory exists."""
    assert DEVTOOLS_DIR.exists(), f"Expected devtools dir at {DEVTOOLS_DIR}"

def test_devtools_dir_has_python_scripts() -> None:
    """bin/devtools/ contains at least 10 Python scripts (recursive — scripts live in subdirs)."""
    scripts = [p for p in DEVTOOLS_DIR.rglob("*.py") if p.name != "__init__.py"]
    assert len(scripts) >= 10, f"Expected ≥10 scripts in devtools, found {len(scripts)}"
