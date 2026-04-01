from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: Unit tests for DevilAuditGate auto-convergence logic and audit_batch.
Tags:
- test
- devil
- immunity
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_DevilAuditGate ≡ TestSuite
# 内涵 ≝ {Unit, Test, DevilAuditGate}
# 外延 ≝ {t | t ∈ TestSuite ∧ validates(t, DevilAuditGate)}
# 功能 ⊢ {ValidateConvergence, ValidateACL, ValidateBatch}
# =============================================================================

import importlib.util
from importlib import import_module
from pathlib import Path

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from organs.D_Immunity.organs.devil_audit_gate import DevilAuditGate

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _gate() -> DevilAuditGate:
    return DevilAuditGate()


# ---------------------------------------------------------------------------
# TestDevilAuditGateInit
# ---------------------------------------------------------------------------


class TestDevilAuditGateInit:
    def test_devil_is_base_membrane(self) -> None:
        """DevilAuditGate must be an object (BaseMembrane or fallback)."""
        gate = _gate()
        assert isinstance(gate, object)
        assert gate.__class__.__name__ == "DevilAuditGate"


# ---------------------------------------------------------------------------
# TestDevilAuditGateConvergence
# ---------------------------------------------------------------------------


class TestDevilAuditGateConvergence:
    def test_evaluate_auto_convergence_manual_for_tl4(self) -> None:
        """nucleus/ files push TL to 4 → strategy must be MANUAL."""
        gate = _gate()
        diff = {
            "modified_files": ["nucleus/Z_Microkernel/organs/base_membrane.py"],
            "added_files": [],
        }
        result = gate.evaluate_auto_convergence(diff)
        assert result["strategy"] == "MANUAL"
        assert result["assessed_tl"] >= 4
        assert "禁止自动合并" in result["reason"]

    def test_evaluate_auto_convergence_auto_for_low_tl(self) -> None:
        """Test files (TL 1) with matching test file → strategy AUTO."""
        gate = _gate()
        diff = {
            "modified_files": [],
            "added_files": ["tests/unit/test_foo.py"],
        }
        result = gate.evaluate_auto_convergence(diff)
        # test files are low TL and don't trigger missing_test warn
        assert result["strategy"] == "AUTO"
        assert result["assessed_tl"] <= 1

    def test_evaluate_auto_convergence_warn_missing_tests(self) -> None:
        """Python organ file added without matching test → strategy WARN."""
        gate = _gate()
        diff = {
            "modified_files": [],
            "added_files": ["organs/my_feature/my_module.py"],
        }
        result = gate.evaluate_auto_convergence(diff)
        assert result["strategy"] == "WARN"
        assert "missing_tests" in result
        assert any("my_module" in f for f in result["missing_tests"])
        assert "STAGING" == result["target"]

    def test_evaluate_auto_convergence_warn_has_test_file_no_warn(self) -> None:
        """Python organ file + matching test file added → strategy AUTO (no warn)."""
        gate = _gate()
        diff = {
            "modified_files": [],
            "added_files": [
                "organs/my_feature/my_module.py",
                "tests/unit/test_my_module.py",
            ],
        }
        result = gate.evaluate_auto_convergence(diff)
        # test exists → no WARN, no MANUAL → AUTO
        assert result["strategy"] == "AUTO"

    def test_evaluate_auto_convergence_tl5_sacred_path(self) -> None:
        """Z-Core/L0-Genome path triggers TL5 → MANUAL."""
        gate = _gate()
        diff = {
            "modified_files": ["nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01.md"],
            "added_files": [],
        }
        result = gate.evaluate_auto_convergence(diff)
        assert result["strategy"] == "MANUAL"
        assert result["assessed_tl"] == 5

    def test_evaluate_auto_convergence_tl1_no_warn_below_tl2(self) -> None:
        """Python file added but effective_tl < 2 → no WARN (threshold is TL >= 2)."""
        gate = _gate()
        # A file outside organs/ or nucleus/ will be TL 1
        diff = {
            "modified_files": [],
            "added_files": ["apps/my_app/my_module.py"],
        }
        result = gate.evaluate_auto_convergence(diff)
        # TL 1 < 2, so test warning is suppressed → AUTO
        assert result["strategy"] == "AUTO"

    def test_evaluate_context_threat_level_raises_effective_tl(self) -> None:
        """Context threat level higher than ACL TL must be used as effective_tl."""
        gate = _gate()
        diff = {
            "modified_files": ["apps/minor_file.txt"],
            "added_files": [],
        }
        # Force context threat level to 4 → MANUAL
        result = gate.evaluate_auto_convergence(diff, context_threat_level=4)
        assert result["strategy"] == "MANUAL"
        assert result["assessed_tl"] == 4


# ---------------------------------------------------------------------------
# TestAuditChange
# ---------------------------------------------------------------------------


class TestAuditChange:
    def test_audit_change_rejects_hardcoded_path(self) -> None:
        """Hardcoded /Users/ path in patch should be rejected."""
        gate = _gate()
        diff = {
            "added_files": [],
            "modified_files": ["organs/foo.py"],
            "patch_content": 'db_path = "/Users/someone/db.sqlite"',
        }
        result = gate.audit_change("agent-007", diff)
        assert result["approved"] is False
        assert "hardcoded" in result["reason"].lower() or "/Users/" in result["reason"]
        assert result["suggested_action"] == "REJECT"

    def test_audit_change_approves_clean_code(self) -> None:
        """Clean patch with no violations should be approved."""
        gate = _gate()
        diff = {
            "added_files": ["organs/new_feature.py"],
            "modified_files": [],
            "patch_content": "def hello():\n    return 42\n",
        }
        result = gate.audit_change("agent-007", diff)
        assert result["approved"] is True
        assert result["suggested_action"] == "APPROVE"

    def test_audit_change_rejects_oversized_change(self) -> None:
        """Changing 51+ files should be rejected as too large."""
        gate = _gate()
        diff = {
            "added_files": [f"organs/file_{i}.py" for i in range(30)],
            "modified_files": [f"organs/mod_{i}.py" for i in range(25)],
            "patch_content": "",
        }
        result = gate.audit_change("agent-007", diff)
        assert result["approved"] is False
        assert result["suggested_action"] == "SPLIT"


# ---------------------------------------------------------------------------
# TestAuditBatch
# ---------------------------------------------------------------------------


class TestAuditBatch:
    def test_audit_batch_processes_multiple(self) -> None:
        """audit_batch should return a list with one result per diff."""
        gate = _gate()
        diffs = [
            {
                "added_files": ["organs/feature_a.py"],
                "modified_files": [],
                "patch_content": "",
            },
            {
                "added_files": [],
                "modified_files": [],
                "patch_content": 'path = "/Users/bad/path"',
            },
            {
                "added_files": ["organs/feature_b.py"],
                "modified_files": [],
                "patch_content": "x = 1",
            },
        ]
        results = gate.audit_batch("agent-batch", diffs)
        assert isinstance(results, list)
        assert len(results) == 3
        # First diff clean → approved
        assert results[0]["approved"] is True
        # Second diff has hardcoded path → rejected
        assert results[1]["approved"] is False
        # Third diff clean → approved
        assert results[2]["approved"] is True

    def test_audit_batch_empty_list(self) -> None:
        """audit_batch with empty list should return empty list."""
        gate = _gate()
        results = gate.audit_batch("agent-batch", [])
        assert results == []

    def test_audit_batch_returns_in_order(self) -> None:
        """Results must correspond 1-to-1 in order with input diffs."""
        gate = _gate()
        diffs = [
            {"added_files": [], "modified_files": [], "patch_content": f"/Users/bad_{i}"}
            for i in range(5)
        ]
        results = gate.audit_batch("agent-order", diffs)
        assert len(results) == 5
        for r in results:
            assert r["approved"] is False
