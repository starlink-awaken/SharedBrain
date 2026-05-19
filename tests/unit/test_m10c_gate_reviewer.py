from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Layer: L0
Phase: 10C
Summary: Tests for GateReviewer and GateCheckResult — Phase 10C CI gate runner.
Tags:
  - test
  - gate
  - ci
  - phase-10c
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M10c Gate Reviewer ≡ Test
# 内涵 ≝ {Test, M10c, Gate, Reviewer}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10cGateReviewer)}
# 功能 ⊢ {Test_M10c, M10c_Gate, Gate_Init}
# =============================================================================



from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from dataclasses import fields
from pathlib import Path
from unittest.mock import MagicMock, patch

_PROJECT_ROOT = Path(__file__).resolve().parents[2]

from bin.devtools.gate_review import GateCheckResult, GateReviewer  # noqa: E402

# =============================================================================
# GateCheckResult dataclass tests
# =============================================================================


class TestGateCheckResult:
    def test_dataclass_fields_exist(self) -> None:
        """GateCheckResult must have name, passed, message, details fields."""
        field_names = {f.name for f in fields(GateCheckResult)}
        assert {"name", "passed", "message", "details"} <= field_names

    def test_default_details_empty(self) -> None:
        r = GateCheckResult(name="ruff", passed=True, message="ok")
        assert r.details == ""

    def test_passed_true(self) -> None:
        r = GateCheckResult(name="check", passed=True, message="PASS")
        assert r.passed is True

    def test_passed_false(self) -> None:
        r = GateCheckResult(name="check", passed=False, message="FAIL")
        assert r.passed is False

    def test_details_stored(self) -> None:
        r = GateCheckResult(name="x", passed=True, message="ok", details="some detail")
        assert r.details == "some detail"

    def test_name_stored(self) -> None:
        r = GateCheckResult(name="test_count", passed=True, message="5500 tests")
        assert r.name == "test_count"


# =============================================================================
# GateReviewer init tests
# =============================================================================


class TestGateReviewerInit:
    def test_default_phase(self) -> None:
        r = GateReviewer()
        assert r.phase == 10

    def test_custom_phase(self) -> None:
        r = GateReviewer(phase=9)
        assert r.phase == 9

    def test_base_dir_defaults_to_project_root(self) -> None:
        r = GateReviewer()
        assert r.base_dir.exists()

    def test_custom_base_dir(self, tmp_path: Path) -> None:
        r = GateReviewer(base_dir=tmp_path)
        assert r.base_dir == tmp_path


# =============================================================================
# check_test_count tests
# =============================================================================


class TestCheckTestCount:
    """Tests for GateReviewer.check_test_count() with mocked subprocess."""

    def _make_subprocess_result(self, stdout: str, returncode: int = 0) -> MagicMock:
        mock = MagicMock()
        mock.stdout = stdout
        mock.stderr = ""
        mock.returncode = returncode
        return mock

    def test_passes_when_count_above_minimum(self) -> None:
        output = "6000 tests selected\n"
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._make_subprocess_result(output),
        ):
            r = GateReviewer(10).check_test_count(min_count=5500)
        assert r.passed is True
        assert r.name == "test_count"

    def test_fails_when_count_below_minimum(self) -> None:
        output = "100 tests selected\n"
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._make_subprocess_result(output),
        ):
            r = GateReviewer(10).check_test_count(min_count=5500)
        assert r.passed is False

    def test_passes_exact_minimum(self) -> None:
        output = "5500 tests selected\n"
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._make_subprocess_result(output),
        ):
            r = GateReviewer(10).check_test_count(min_count=5500)
        assert r.passed is True

    def test_returns_gate_check_result_type(self) -> None:
        output = "5600 tests collected\n"
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._make_subprocess_result(output),
        ):
            r = GateReviewer(10).check_test_count()
        assert isinstance(r, GateCheckResult)

    def test_handles_timeout(self) -> None:
        import subprocess

        with patch(
            "bin.devtools.gate_review.subprocess.run",
            side_effect=subprocess.TimeoutExpired(cmd="pytest", timeout=60),
        ):
            r = GateReviewer(10).check_test_count()
        assert r.passed is False
        assert "timed out" in r.message.lower()


# =============================================================================
# check_ruff tests
# =============================================================================


class TestCheckRuff:
    def _make_result(self, stdout: str = "", returncode: int = 0) -> MagicMock:
        mock = MagicMock()
        mock.stdout = stdout
        mock.stderr = ""
        mock.returncode = returncode
        return mock

    def test_passes_when_ruff_exits_zero(self) -> None:
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._make_result("", returncode=0),
        ):
            r = GateReviewer(10).check_ruff()
        assert r.passed is True

    def test_fails_when_ruff_exits_nonzero(self) -> None:
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._make_result("error found\n", returncode=1),
        ):
            r = GateReviewer(10).check_ruff()
        assert r.passed is False

    def test_returns_gate_check_result(self) -> None:
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._make_result("", 0),
        ):
            r = GateReviewer(10).check_ruff()
        assert isinstance(r, GateCheckResult)
        assert r.name == "ruff"


# =============================================================================
# check_metadata tests
# =============================================================================


class TestCheckMetadata:
    def _make_result(self, returncode: int = 0) -> MagicMock:
        mock = MagicMock()
        mock.stdout = "✅ All modules have valid frontmatter"
        mock.stderr = ""
        mock.returncode = returncode
        return mock

    def test_passes_when_audit_exits_zero(self) -> None:
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._make_result(0),
        ):
            r = GateReviewer(10).check_metadata()
        assert r.passed is True

    def test_fails_when_audit_exits_nonzero(self) -> None:
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._make_result(1),
        ):
            r = GateReviewer(10).check_metadata()
        assert r.passed is False

    def test_returns_gate_check_result(self) -> None:
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._make_result(0),
        ):
            r = GateReviewer(10).check_metadata()
        assert isinstance(r, GateCheckResult)
        assert r.name == "metadata"

    def test_fails_when_audit_script_missing(self, tmp_path: Path) -> None:
        r = GateReviewer(10, base_dir=tmp_path).check_metadata()
        assert r.passed is False
        assert "not found" in r.message.lower()


# =============================================================================
# run_all tests
# =============================================================================


class TestRunAll:
    def _mock_all_pass(self) -> MagicMock:
        mock = MagicMock()
        mock.stdout = "5600 tests selected\n"
        mock.stderr = ""
        mock.returncode = 0
        return mock

    def test_returns_list_of_four(self) -> None:
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._mock_all_pass(),
        ):
            results = GateReviewer(10).run_all()
        assert len(results) == 4

    def test_all_items_are_gate_check_result(self) -> None:
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._mock_all_pass(),
        ):
            results = GateReviewer(10).run_all()
        assert all(isinstance(r, GateCheckResult) for r in results)

    def test_check_names_present(self) -> None:
        with patch(
            "bin.devtools.gate_review.subprocess.run",
            return_value=self._mock_all_pass(),
        ):
            results = GateReviewer(10).run_all()
        names = {r.name for r in results}
        assert "test_count" in names
        assert "ruff" in names
        assert "metadata" in names


# =============================================================================
# passed() tests
# =============================================================================


class TestPassed:
    def test_true_when_all_checks_pass(self) -> None:
        reviewer = GateReviewer(10)
        pass_result = GateCheckResult("x", True, "ok")
        with patch.object(reviewer, "run_all", return_value=[pass_result, pass_result]):
            assert reviewer.passed() is True

    def test_false_when_any_check_fails(self) -> None:
        reviewer = GateReviewer(10)
        pass_r = GateCheckResult("a", True, "ok")
        fail_r = GateCheckResult("b", False, "fail")
        with patch.object(reviewer, "run_all", return_value=[pass_r, fail_r]):
            assert reviewer.passed() is False


# =============================================================================
# summary_text() tests
# =============================================================================


class TestSummaryText:
    def _reviewer_with_results(self, results: list[GateCheckResult]) -> GateReviewer:
        reviewer = GateReviewer(10)
        reviewer.run_all = lambda: results  # type: ignore[method-assign]
        return reviewer

    def test_contains_pass_when_all_pass(self) -> None:
        results = [GateCheckResult("a", True, "ok"), GateCheckResult("b", True, "ok")]
        text = self._reviewer_with_results(results).summary_text()
        assert "PASS" in text

    def test_contains_fail_when_any_fails(self) -> None:
        results = [GateCheckResult("a", True, "ok"), GateCheckResult("b", False, "bad")]
        text = self._reviewer_with_results(results).summary_text()
        assert "FAIL" in text

    def test_contains_phase_number(self) -> None:
        results = [GateCheckResult("x", True, "ok")]
        reviewer = GateReviewer(phase=10)
        reviewer.run_all = lambda: results  # type: ignore[method-assign]
        assert "10" in reviewer.summary_text()

    def test_returns_string(self) -> None:
        results = [GateCheckResult("ruff", True, "0 errors")]
        text = self._reviewer_with_results(results).summary_text()
        assert isinstance(text, str)


# =============================================================================
# Integration smoke test
# =============================================================================


class TestGateReviewerIntegration:
    def test_run_all_does_not_crash(self) -> None:
        """Full integration: GateReviewer(10).run_all() must not raise."""
        results = GateReviewer(10).run_all()
        assert isinstance(results, list)
        assert len(results) == 4
        for r in results:
            assert isinstance(r, GateCheckResult)
            assert isinstance(r.passed, bool)
            assert isinstance(r.message, str)
