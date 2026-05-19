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
# Test M12 Demo ≡ Test
# 内涵 ≝ {Test, M12, Demo}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM12Demo)}
# 功能 ⊢ {Test_M12, M12_Demo, Demo_Init}
# =============================================================================

"""Tests ensuring all demo sections run without exception.

Covers M1-M12 integration via subprocess invocation of docs/archive/legacy_20260428/demos/tools/bos_demo.py.
Each section is exercised independently, then the full run is validated.
"""


import subprocess
import sys
from pathlib import Path


class TestDemoScript:
    """Validate the B-OS full-stack demo script (M1-M12)."""

    DEMO_PATH = Path("docs/archive/legacy_20260428/demos/tools/bos_demo.py")

    # ------------------------------------------------------------------
    # Structural checks
    # ------------------------------------------------------------------

    def test_demo_script_exists(self) -> None:
        """Demo script must exist at the expected path."""
        assert self.DEMO_PATH.exists(), f"Missing: {self.DEMO_PATH}"

    def test_demo_help_flag(self) -> None:
        """--help must exit 0 and print usage information."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--help"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert result.returncode == 0, result.stderr
        assert "section" in result.stdout.lower()

    # ------------------------------------------------------------------
    # Individual section tests
    # ------------------------------------------------------------------

    def test_demo_plugins_section(self) -> None:
        """Plugin System (M5+M11) section must complete without error."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "plugins"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert "Plugin system OK" in result.stdout

    def test_demo_federation_section(self) -> None:
        """Federation (M4+M6) section must complete without error."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "federation"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert "Node identity OK" in result.stdout

    def test_demo_rl_section(self) -> None:
        """RL Autonomous Router (M10) section must complete without error."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "rl"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert "RL Router OK" in result.stdout

    def test_demo_tenant_section(self) -> None:
        """Multi-Tenant EU Quotas (M9) section must complete without error."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "tenant"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert "Quota enforcement" in result.stdout

    def test_demo_rbac_section(self) -> None:
        """RBAC (M12) section must complete without error."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "rbac"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert "RBAC enforcement" in result.stdout

    def test_demo_doctor_section(self) -> None:
        """System Doctor (M12) section must complete without error."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "doctor"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert "Doctor OK" in result.stdout

    def test_demo_trace_section(self) -> None:
        """Distributed Trace Context (M8) section must complete without error."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "trace"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert "Trace context OK" in result.stdout

    # ------------------------------------------------------------------
    # Output content checks
    # ------------------------------------------------------------------

    def test_demo_plugins_outputs_calculator_result(self) -> None:
        """Calculator plugin must output the correct numeric result (1066)."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "plugins"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        # 2**10 + 42 = 1066
        assert "1066" in result.stdout

    def test_demo_rl_outputs_best_action(self) -> None:
        """RL section must report a learned best action after training."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "rl"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert "best action" in result.stdout

    def test_demo_tenant_utilization_reported(self) -> None:
        """Tenant section must report utilization percentage."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "tenant"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert "Utilization" in result.stdout
        assert "50.0%" in result.stdout

    def test_demo_doctor_reports_pass(self) -> None:
        """System Doctor must report PASS or WARN overall (no failures)."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH), "--section", "doctor"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert result.returncode == 0, result.stderr
        assert "Failed: 0" in result.stdout
        assert "Doctor OK" in result.stdout

    # ------------------------------------------------------------------
    # Full-run integration test
    # ------------------------------------------------------------------

    def test_demo_all_sections(self) -> None:
        """Running all sections together must exit 0 with success banner."""
        result = subprocess.run(
            [sys.executable, str(self.DEMO_PATH)],
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, (
            f"Demo exited with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )
        assert "All demo sections passed" in result.stdout
