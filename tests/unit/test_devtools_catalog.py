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

import importlib.util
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
    script = DEVTOOLS_DIR / "workspace/workspace_mapper.py"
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
    script = DEVTOOLS_DIR / "workspace/workspace_mapper.py"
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
# 3. metadata_audit.py --help
# ---------------------------------------------------------------------------


def test_metadata_audit_help_exits_zero() -> None:
    """metadata_audit.py --help exits with code 0."""
    script = REPO_ROOT / "bin/metadata_audit.py"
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


def test_metadata_audit_help_describes_purpose() -> None:
    """metadata_audit.py --help mentions metadata or audit."""
    script = REPO_ROOT / "bin/metadata_audit.py"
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
    assert any(kw in combined.lower() for kw in ("metadata", "audit", "fix")), (
        "Expected audit-related content in --help"
    )


# ---------------------------------------------------------------------------
# 3b. generate_final_report.py --help
# ---------------------------------------------------------------------------


def test_generate_final_report_help_exits_zero() -> None:
    """generate_final_report.py --help exits with code 0."""
    script = DEVTOOLS_DIR / "audit/validation/generate_final_report.py"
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


def test_generate_final_report_help_describes_purpose() -> None:
    """generate_final_report.py --help mentions report or migration."""
    script = DEVTOOLS_DIR / "audit/validation/generate_final_report.py"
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
    assert "report" in combined.lower() or "migration" in combined.lower()


def test_generate_final_report_uses_canonical_output_path() -> None:
    """generate_final_report.py should target the canonical lowercase report path."""
    script = DEVTOOLS_DIR / "audit/validation/generate_final_report.py"
    spec = importlib.util.spec_from_file_location("generate_final_report", script)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    report_path = module.get_report_output_path()
    assert report_path == REPO_ROOT / "docs" / "90-internal" / "final-migration-report.md"


def test_generate_final_report_normalizes_external_db_location() -> None:
    """Machine-local DB roots should be rendered as canonical repo labels."""
    script = DEVTOOLS_DIR / "audit/validation/generate_final_report.py"
    spec = importlib.util.spec_from_file_location("generate_final_report", script)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    label = module.canonical_location_label(Path("/tmp/sharedbrain-report-db"), "data/db")
    assert label == "data/db"


# ---------------------------------------------------------------------------
# 3c. smart_test_runner.py --help
# ---------------------------------------------------------------------------


def test_smart_test_runner_help_exits_zero() -> None:
    """smart_test_runner.py --help exits with code 0."""
    script = DEVTOOLS_DIR / "testing/smart_test_runner.py"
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


def test_smart_test_runner_help_describes_purpose() -> None:
    """smart_test_runner.py --help mentions tests or selection."""
    script = DEVTOOLS_DIR / "testing/smart_test_runner.py"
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
    assert "test" in combined.lower() or "select" in combined.lower()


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
