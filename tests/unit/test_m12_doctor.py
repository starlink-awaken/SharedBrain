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
# Test M12 Doctor ≡ Test
# 内涵 ≝ {Test, M12, Doctor}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM12Doctor)}
# 功能 ⊢ {Test_M12, M12_Doctor, Doctor_Init}
# =============================================================================

"""Tests for bos doctor diagnostics — M12 Workstream V."""


import time
from pathlib import Path
from unittest.mock import patch

from nucleus.Z_Spore.interfaces.diagnostics import (
    CheckResult,
    CheckStatus,
    DiagnosticsReport,
    SystemDoctor,
    get_system_doctor,
)

# ---------------------------------------------------------------------------
# TestCheckResult
# ---------------------------------------------------------------------------


class TestCheckResult:
    def test_check_result_fields(self) -> None:
        r = CheckResult(
            name="my_check",
            status=CheckStatus.PASS,
            message="all good",
            duration_ms=1.23,
            fix_hint="no fix needed",
        )
        assert r.name == "my_check"
        assert r.status == CheckStatus.PASS
        assert r.message == "all good"
        assert r.duration_ms == 1.23
        assert r.fix_hint == "no fix needed"
        assert r.details == {}

    def test_check_status_values(self) -> None:
        assert CheckStatus.PASS.value == "pass"
        assert CheckStatus.WARN.value == "warn"
        assert CheckStatus.FAIL.value == "fail"
        assert CheckStatus.SKIP.value == "skip"

    def test_check_result_defaults(self) -> None:
        r = CheckResult(name="x", status=CheckStatus.SKIP, message="skipped")
        assert r.duration_ms == 0.0
        assert r.fix_hint == ""
        assert r.details == {}


# ---------------------------------------------------------------------------
# TestDiagnosticsReport
# ---------------------------------------------------------------------------


class TestDiagnosticsReport:
    def _make_report(self, *statuses: CheckStatus) -> DiagnosticsReport:
        report = DiagnosticsReport(timestamp=time.time())
        for i, s in enumerate(statuses):
            report.results.append(CheckResult(name=f"check_{i}", status=s, message="msg"))
        return report

    def test_passed_count(self) -> None:
        report = self._make_report(CheckStatus.PASS, CheckStatus.PASS, CheckStatus.FAIL)
        assert report.passed == 2

    def test_failed_count(self) -> None:
        report = self._make_report(CheckStatus.PASS, CheckStatus.FAIL, CheckStatus.FAIL)
        assert report.failed == 2

    def test_warned_count(self) -> None:
        report = self._make_report(CheckStatus.WARN, CheckStatus.PASS, CheckStatus.WARN)
        assert report.warned == 2

    def test_overall_status_fail_when_any_fail(self) -> None:
        report = self._make_report(CheckStatus.PASS, CheckStatus.WARN, CheckStatus.FAIL)
        assert report.overall_status == CheckStatus.FAIL

    def test_overall_status_warn_when_all_pass_and_warn(self) -> None:
        report = self._make_report(CheckStatus.PASS, CheckStatus.WARN)
        assert report.overall_status == CheckStatus.WARN

    def test_overall_status_pass_when_all_pass(self) -> None:
        report = self._make_report(CheckStatus.PASS, CheckStatus.PASS)
        assert report.overall_status == CheckStatus.PASS

    def test_overall_status_pass_empty(self) -> None:
        report = DiagnosticsReport(timestamp=time.time())
        assert report.overall_status == CheckStatus.PASS

    def test_summary_contains_overall(self) -> None:
        report = self._make_report(CheckStatus.PASS)
        summary = report.summary()
        assert "Overall:" in summary
        assert "PASS" in summary

    def test_summary_shows_fix_hint(self) -> None:
        report = DiagnosticsReport(timestamp=time.time())
        report.results.append(
            CheckResult(
                name="broken",
                status=CheckStatus.FAIL,
                message="something wrong",
                fix_hint="run bos fix --all",
            )
        )
        summary = report.summary()
        assert "run bos fix --all" in summary
        assert "→ Fix:" in summary

    def test_summary_contains_check_counts(self) -> None:
        report = self._make_report(CheckStatus.PASS, CheckStatus.WARN, CheckStatus.FAIL)
        summary = report.summary()
        assert "3 total" in summary
        assert "1 pass" in summary
        assert "1 warn" in summary
        assert "1 fail" in summary

    def test_summary_contains_timestamp(self) -> None:
        ts = time.time()
        report = DiagnosticsReport(timestamp=ts)
        summary = report.summary()
        assert "B-OS Doctor Report" in summary


# ---------------------------------------------------------------------------
# TestSystemDoctor
# ---------------------------------------------------------------------------


class TestSystemDoctor:
    def test_run_returns_report(self) -> None:
        doctor = SystemDoctor()
        report = doctor.run()
        assert isinstance(report, DiagnosticsReport)
        assert report.timestamp > 0
        assert len(report.results) > 0

    def test_default_checks_registered(self) -> None:
        doctor = SystemDoctor()
        names = [name for name, _ in doctor._checks]
        expected = [
            "python_version",
            "config_dir",
            "data_dir",
            "plugin_interface",
            "tenant_interface",
            "rbac_interface",
            "trace_context",
            "federation_config",
            "plugin_registry",
        ]
        for name in expected:
            assert name in names, f"Expected check '{name}' not found in registered checks"

    def test_python_version_passes(self) -> None:
        doctor = SystemDoctor()
        result = doctor._check_python_version()
        # We're running on Python ≥ 3.10 so this must pass
        assert result.status == CheckStatus.PASS
        assert "Python" in result.message

    def test_register_custom_check(self) -> None:
        doctor = SystemDoctor()
        initial_count = len(doctor._checks)

        def my_check() -> CheckResult:
            return CheckResult("custom", CheckStatus.PASS, "custom ok")

        doctor.register("custom", my_check)
        assert len(doctor._checks) == initial_count + 1

        report = doctor.run()
        custom_results = [r for r in report.results if r.name == "custom"]
        assert len(custom_results) == 1
        assert custom_results[0].status == CheckStatus.PASS

    def test_check_exception_handled_as_fail(self) -> None:
        doctor = SystemDoctor()

        def exploding_check() -> CheckResult:
            raise RuntimeError("boom!")

        doctor._checks = [("exploding", exploding_check)]
        report = doctor.run()
        assert len(report.results) == 1
        r = report.results[0]
        assert r.status == CheckStatus.FAIL
        assert "boom!" in r.message
        assert r.fix_hint != ""

    def test_config_dir_check_pass(self, tmp_path: Path) -> None:
        (tmp_path / "config").mkdir()
        with patch("nucleus.Z_Spore.interfaces.diagnostics.Path") as mock_path:
            # Only intercept "config" path, pass through others
            real_path = Path

            def side_effect(arg: str) -> Path:
                if arg == "config":
                    return tmp_path / "config"
                return real_path(arg)

            mock_path.side_effect = side_effect
            doctor = SystemDoctor()
            result = doctor._check_config_dir()
        assert result.status == CheckStatus.PASS

    def test_config_dir_check_fail_when_missing(self, tmp_path: Path) -> None:
        with patch("nucleus.Z_Spore.interfaces.diagnostics.Path") as mock_path:
            real_path = Path

            def side_effect(arg: str) -> Path:
                if arg == "config":
                    return tmp_path / "nonexistent_config"
                return real_path(arg)

            mock_path.side_effect = side_effect
            doctor = SystemDoctor()
            result = doctor._check_config_dir()
        assert result.status == CheckStatus.FAIL
        assert result.fix_hint != ""

    def test_all_import_checks_pass(self) -> None:
        """All module import checks pass in a working environment."""
        doctor = SystemDoctor()
        import_check_names = {
            "plugin_interface",
            "tenant_interface",
            "rbac_interface",
            "trace_context",
        }
        report = doctor.run()
        for r in report.results:
            if r.name in import_check_names:
                assert r.status == CheckStatus.PASS, f"Import check '{r.name}' failed: {r.message}"

    def test_duration_ms_populated(self) -> None:
        doctor = SystemDoctor()
        doctor._checks = [("python_version", doctor._check_python_version)]
        report = doctor.run()
        assert report.results[0].duration_ms >= 0.0

    def test_get_system_doctor_singleton(self) -> None:
        import nucleus.Z_Spore.interfaces.diagnostics as diag

        diag._doctor = None  # reset singleton
        d1 = get_system_doctor()
        d2 = get_system_doctor()
        assert d1 is d2
        diag._doctor = None  # clean up
