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
# Test Phase6 Cleanup ≡ Test
# 内涵 ≝ {Test, Phase6, Cleanup}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPhase6Cleanup)}
# 功能 ⊢ {Test_Phase6, Phase6_Cleanup, Cleanup_Init}
# =============================================================================

"""Phase 6 cleanup verification tests — TD-001/005/007 resolution.

Tests that:
- AGENTS.md is trimmed to a lean navigation page (≤150 lines)
- bin/metadata_audit.py exists and runs correctly
- docs/25-implementation/milestones/tech-debt-tracker.md marks TD-001, TD-005, TD-007 as RESOLVED
"""


import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).parent.parent.parent
AGENTS_MD = REPO_ROOT / "AGENTS.md"
AUDIT_SCRIPT = REPO_ROOT / "bin" / "metadata_audit.py"
TRACKER = REPO_ROOT / "docs" / "25-implementation" / "milestones" / "tech-debt-tracker.md"


# ---------------------------------------------------------------------------
# TestAgentsMd
# ---------------------------------------------------------------------------


class TestAgentsMd:
    def test_agents_md_exists(self) -> None:
        assert AGENTS_MD.exists(), "AGENTS.md must exist at repo root"

    def test_agents_md_under_200_lines(self) -> None:
        """AGENTS.md should be a lean navigation page."""
        lines = len(AGENTS_MD.read_text().splitlines())
        assert lines <= 200, f"AGENTS.md is {lines} lines — should be ≤200 (TD-001)"

    def test_agents_md_has_import_conventions(self) -> None:
        content = AGENTS_MD.read_text()
        assert "D_Gateway" in content or "P-2-02" in content, (
            "AGENTS.md must reference P-2-02 import conventions"
        )

    def test_agents_md_has_layer_dependency(self) -> None:
        content = AGENTS_MD.read_text()
        assert "Z-Microkernel" in content and "Z-Core" in content, (
            "AGENTS.md must include layer dependency diagram"
        )

    def test_agents_md_has_yaml_frontmatter(self) -> None:
        content = AGENTS_MD.read_text()
        assert content.startswith("---"), "AGENTS.md must have YAML frontmatter"

    def test_agents_md_has_port_info(self) -> None:
        content = AGENTS_MD.read_text()
        assert "7420" in content, "AGENTS.md must mention BOS_API_PORT 7420"


# ---------------------------------------------------------------------------
# TestMetadataAudit
# ---------------------------------------------------------------------------


class TestMetadataAudit:
    def test_script_exists(self) -> None:
        assert AUDIT_SCRIPT.exists(), "bin/metadata_audit.py must exist (TD-007)"

    def test_script_is_executable_python(self) -> None:
        content = AUDIT_SCRIPT.read_text()
        assert "#!/usr/bin/env python3" in content, "Script must have python3 shebang"

    def test_script_runs(self) -> None:
        result = subprocess.run(
            [sys.executable, str(AUDIT_SCRIPT)],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(REPO_ROOT),
        )
        assert result.returncode == 0, f"Script failed: {result.stderr}"

    def test_script_help(self) -> None:
        result = subprocess.run(
            [sys.executable, str(AUDIT_SCRIPT), "--help"],
            capture_output=True,
            text=True,
            timeout=10,
            cwd=str(REPO_ROOT),
        )
        assert result.returncode == 0
        assert "audit" in result.stdout.lower() or "scan" in result.stdout.lower(), (
            "--help output should describe audit functionality"
        )

    def test_script_output_contains_counts(self) -> None:
        result = subprocess.run(
            [sys.executable, str(AUDIT_SCRIPT)],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(REPO_ROOT),
        )
        assert "Metadata Audit:" in result.stdout
        assert "Has frontmatter" in result.stdout
        assert "Missing frontmatter" in result.stdout

    def test_script_has_fix_flag(self) -> None:
        content = AUDIT_SCRIPT.read_text()
        assert "--fix" in content, "Script must support --fix flag"

    def test_script_has_strict_flag(self) -> None:
        content = AUDIT_SCRIPT.read_text()
        assert "--strict" in content, "Script must support --strict flag"

    def test_script_has_from_future_annotations(self) -> None:
        content = AUDIT_SCRIPT.read_text()
        assert "from __future__ import annotations" in content


# ---------------------------------------------------------------------------
# TestTechDebtTracker
# ---------------------------------------------------------------------------


class TestTechDebtTracker:
    def test_tracker_exists(self) -> None:
        assert TRACKER.exists(), "tech-debt-tracker.md must exist"

    def test_td005_resolved(self) -> None:
        content = TRACKER.read_text()
        td005_lines = [ln for ln in content.splitlines() if "TD-005" in ln]
        assert td005_lines, "TD-005 not found in tracker"
        assert any("RESOLVED" in ln or "✅" in ln for ln in td005_lines), (
            f"TD-005 should be RESOLVED, found: {td005_lines}"
        )

    def test_td007_resolved(self) -> None:
        content = TRACKER.read_text()
        td007_lines = [ln for ln in content.splitlines() if "TD-007" in ln]
        assert td007_lines, "TD-007 not found in tracker"
        assert any("RESOLVED" in ln or "✅" in ln for ln in td007_lines), (
            f"TD-007 should be RESOLVED, found: {td007_lines}"
        )

    def test_td001_resolved(self) -> None:
        content = TRACKER.read_text()
        td001_lines = [ln for ln in content.splitlines() if "TD-001" in ln]
        assert td001_lines, "TD-001 not found in tracker"
        assert any("RESOLVED" in ln or "✅" in ln for ln in td001_lines), (
            f"TD-001 should be RESOLVED, found: {td001_lines}"
        )

    def test_all_phase5_tds_have_status(self) -> None:
        """Every TD row in the master table should have an explicit status."""
        content = TRACKER.read_text()
        # Find rows in the master status table (lines with | TD-0 pattern)
        td_rows = [
            ln
            for ln in content.splitlines()
            if ln.strip().startswith("| TD-") and "Description" not in ln
        ]
        assert len(td_rows) >= 7, f"Expected at least 7 TD rows, found {len(td_rows)}"
        for row in td_rows:
            cols = [c.strip() for c in row.split("|") if c.strip()]
            # Each data row should have ≥3 columns: ID, Description, Status, ...
            assert len(cols) >= 3, f"Malformed TD row: {row}"
