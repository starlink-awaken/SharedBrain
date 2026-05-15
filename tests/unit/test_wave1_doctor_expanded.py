from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "Wave 1-B unit tests for PRD-008 — bos doctor completeness audit gap-fill."
Tags:
  - test
  - wave1b
  - doctor
  - diagnostics
  - prd008
Authority: EPOCH DELTA Wave 1-B committee resolution
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Wave1 Doctor Expanded ≡ Test
# 内涵 ≝ {Test, Wave1, Doctor, Expanded}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestWave1DoctorExpanded)}
# 功能 ⊢ {Test_Wave1, Wave1_Doctor, Doctor_Init}
# =============================================================================



from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

# =============================================================================
# PRD-008: Doctor Coverage Audit — unit tests
#
# Tests verify:
# 1. All four new checks are registered and appear in doctor output
# 2. _check_holo_memory returns PASS or WARN (never FAIL) in clean environment
# 3. _check_plugin_ecosystem returns PASS or WARN (never FAIL)
# 4. _check_daemon_port_config returns PASS for default port
# 5. _check_symphony_module returns PASS or WARN (never FAIL)
# 6. Total doctor check count is ≥15
# 7. _check_daemon_port_config returns FAIL for invalid port
# 8. _check_daemon_port_config uses env var when set
# =============================================================================
from pathlib import Path

import pytest

_project_root = Path(__file__).resolve().parents[2]

from nucleus.Z_Spore.interfaces.diagnostics import (
    CheckStatus,
    SystemDoctor,
    get_system_doctor,
)

# ---------------------------------------------------------------------------
# Helper: fresh doctor instance per test (avoid singleton pollution)
# ---------------------------------------------------------------------------


@pytest.fixture()
def doctor() -> SystemDoctor:
    """Return a fresh SystemDoctor instance (not the global singleton)."""
    return SystemDoctor()


# ---------------------------------------------------------------------------
# Test 1: Total check count ≥ 15
# ---------------------------------------------------------------------------


class TestDoctorCheckCount:
    def test_at_least_fifteen_checks_registered(self, doctor: SystemDoctor) -> None:
        """PRD-008 acceptance: ≥15 checks registered after gap-fill."""
        count = len(doctor._checks)
        assert count >= 15, (
            f"Expected ≥15 checks, got {count}. "
            "PRD-008 requires 13 (baseline) + 4 new gap-fill checks."
        )

    def test_new_check_names_are_present(self, doctor: SystemDoctor) -> None:
        """All four PRD-008 checks must be registered by name."""
        registered_names = {name for name, _ in doctor._checks}
        for expected in (
            "holo_memory",
            "plugin_ecosystem",
            "daemon_port_config",
            "symphony_module",
        ):
            assert expected in registered_names, (
                f"PRD-008 check '{expected}' not found in registered checks: {registered_names}"
            )


# ---------------------------------------------------------------------------
# Test 2: _check_holo_memory
# ---------------------------------------------------------------------------


class TestCheckHoloMemory:
    def test_returns_pass_or_warn_never_fail(self, doctor: SystemDoctor) -> None:
        """holo_memory check must not return FAIL in a healthy environment."""
        result = doctor._check_holo_memory()
        assert result.status in (CheckStatus.PASS, CheckStatus.WARN), (
            f"_check_holo_memory returned {result.status}: {result.message}"
        )

    def test_result_has_correct_name(self, doctor: SystemDoctor) -> None:
        result = doctor._check_holo_memory()
        assert result.name == "holo_memory"

    def test_pass_result_mentions_holomemoryapi(self, doctor: SystemDoctor) -> None:
        result = doctor._check_holo_memory()
        if result.status == CheckStatus.PASS:
            assert "HoloMemoryAPI" in result.message

    def test_warn_result_has_fix_hint(self, doctor: SystemDoctor) -> None:
        result = doctor._check_holo_memory()
        if result.status == CheckStatus.WARN:
            assert result.fix_hint, "WARN result should have a fix_hint"


# ---------------------------------------------------------------------------
# Test 3: _check_plugin_ecosystem
# ---------------------------------------------------------------------------


class TestCheckPluginEcosystem:
    def test_returns_pass_or_warn_never_fail(self, doctor: SystemDoctor) -> None:
        """plugin_ecosystem check must not return FAIL in a healthy environment."""
        result = doctor._check_plugin_ecosystem()
        assert result.status in (CheckStatus.PASS, CheckStatus.WARN), (
            f"_check_plugin_ecosystem returned {result.status}: {result.message}"
        )

    def test_result_has_correct_name(self, doctor: SystemDoctor) -> None:
        result = doctor._check_plugin_ecosystem()
        assert result.name == "plugin_ecosystem"

    def test_missing_dir_returns_warn_with_fix_hint(
        self, doctor: SystemDoctor, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """When config/plugins/ doesn't exist, return WARN with a fix hint."""
        monkeypatch.chdir(tmp_path)
        result = doctor._check_plugin_ecosystem()
        assert result.status == CheckStatus.WARN
        assert result.fix_hint

    def test_pass_when_plugin_files_exist(
        self, doctor: SystemDoctor, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        """When config/plugins/ has .yaml files, return PASS."""
        plugins_dir = tmp_path / "config" / "plugins"
        plugins_dir.mkdir(parents=True)
        (plugins_dir / "example.yaml").write_text("name: example\n")
        monkeypatch.chdir(tmp_path)
        result = doctor._check_plugin_ecosystem()
        assert result.status == CheckStatus.PASS
        assert "1" in result.message


# ---------------------------------------------------------------------------
# Test 4: _check_daemon_port_config
# ---------------------------------------------------------------------------


class TestCheckDaemonPortConfig:
    def test_default_port_returns_pass(
        self, doctor: SystemDoctor, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Default port 7420 must return PASS."""
        monkeypatch.delenv("BOS_API_PORT", raising=False)
        result = doctor._check_daemon_port_config()
        assert result.status == CheckStatus.PASS
        assert "7420" in result.message

    def test_custom_valid_port_returns_pass(
        self, doctor: SystemDoctor, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("BOS_API_PORT", "8080")
        result = doctor._check_daemon_port_config()
        assert result.status == CheckStatus.PASS
        assert "8080" in result.message

    def test_invalid_port_below_1024_returns_fail(
        self, doctor: SystemDoctor, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("BOS_API_PORT", "80")
        result = doctor._check_daemon_port_config()
        assert result.status == CheckStatus.FAIL

    def test_invalid_port_above_65535_returns_fail(
        self, doctor: SystemDoctor, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("BOS_API_PORT", "99999")
        result = doctor._check_daemon_port_config()
        assert result.status == CheckStatus.FAIL

    def test_non_numeric_port_returns_fail(
        self, doctor: SystemDoctor, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("BOS_API_PORT", "notaport")
        result = doctor._check_daemon_port_config()
        assert result.status == CheckStatus.FAIL

    def test_result_has_correct_name(self, doctor: SystemDoctor) -> None:
        result = doctor._check_daemon_port_config()
        assert result.name == "daemon_port_config"


# ---------------------------------------------------------------------------
# Test 5: _check_symphony_module
# ---------------------------------------------------------------------------


class TestCheckSymphonyModule:
    def test_returns_pass_or_warn_never_fail(self, doctor: SystemDoctor) -> None:
        """symphony_module check must not return FAIL (only PASS or WARN)."""
        result = doctor._check_symphony_module()
        assert result.status in (CheckStatus.PASS, CheckStatus.WARN), (
            f"_check_symphony_module returned {result.status}: {result.message}"
        )

    def test_result_has_correct_name(self, doctor: SystemDoctor) -> None:
        result = doctor._check_symphony_module()
        assert result.name == "symphony_module"

    def test_warn_result_has_fix_hint(self, doctor: SystemDoctor) -> None:
        result = doctor._check_symphony_module()
        if result.status == CheckStatus.WARN:
            assert result.fix_hint, "WARN result should have a fix_hint"


# ---------------------------------------------------------------------------
# Test 6: Full doctor.run() integration
# ---------------------------------------------------------------------------


class TestDoctorRunIntegration:
    def test_run_returns_report_with_all_new_checks(self, doctor: SystemDoctor) -> None:
        report = doctor.run()
        result_names = {r.name for r in report.results}
        for name in ("holo_memory", "plugin_ecosystem", "daemon_port_config", "symphony_module"):
            assert name in result_names, f"Check '{name}' missing from run() report"

    def test_run_total_checks_is_at_least_fifteen(self, doctor: SystemDoctor) -> None:
        report = doctor.run()
        assert len(report.results) >= 15, f"Expected ≥15 results, got {len(report.results)}"

    def test_new_checks_do_not_raise_exceptions(self, doctor: SystemDoctor) -> None:
        """No new check should raise an unhandled exception."""
        report = doctor.run()
        new_check_names = (
            "holo_memory",
            "plugin_ecosystem",
            "daemon_port_config",
            "symphony_module",
        )
        for r in report.results:
            if r.name in new_check_names:
                # If a check raised, status would be FAIL with "Check raised exception:"
                assert "Check raised exception" not in r.message, (
                    f"Check '{r.name}' raised an exception: {r.message}"
                )

    def test_singleton_doctor_includes_new_checks(self) -> None:
        """The global singleton (get_system_doctor) must also include new checks."""
        # Reset singleton to force re-registration
        import nucleus.Z_Spore.interfaces.diagnostics as diag_mod

        diag_mod._doctor = None
        doc = get_system_doctor()
        registered_names = {name for name, _ in doc._checks}
        assert "holo_memory" in registered_names
        assert "daemon_port_config" in registered_names
