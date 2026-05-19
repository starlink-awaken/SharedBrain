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
# Test E2e Fullchain Exception Governance ≡ Test
# 内涵 ≝ {Test, E2e, Fullchain, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestE2eFullchainExceptionGovernance)}
# 功能 ⊢ {Test_E2e, E2e_Fullchain, Fullchain_Init}
# =============================================================================

# ---
# domain: tests
# layer: unit
# status: active
# ---

import importlib
import io
from contextlib import redirect_stdout

from tests.integration import test_e2e_fullchain_scenarios as e2e_module


def _load_e2e_module():
    return importlib.reload(e2e_module)


class ExternalE2EError(RuntimeError):
    """RuntimeError raised by an external integration dependency."""


def test_run_step_records_supported_runtime_error() -> None:
    module = _load_e2e_module()
    results: list[module.StepResult] = []

    result = module.run_step(
        "Scenario",
        "step",
        lambda: (_ for _ in ()).throw(RuntimeError("step boom")),
        results,
    )

    assert result is None
    assert len(results) == 1
    assert results[0].status == "FAIL"
    assert "RuntimeError: step boom" in results[0].error


def test_run_step_propagates_external_runtime_error() -> None:
    module = _load_e2e_module()
    results: list[module.StepResult] = []

    try:
        module.run_step(
            "Scenario",
            "step",
            lambda: (_ for _ in ()).throw(ExternalE2EError("external step boom")),
            results,
        )
    except ExternalE2EError as exc:
        assert str(exc) == "external step boom"
        assert results == []
    else:
        raise AssertionError("ExternalE2EError should propagate from run_step")


def test_e2e_fullchain_records_supported_scenario_crash(monkeypatch) -> None:
    module = _load_e2e_module()

    def crash(_report):
        raise RuntimeError("scenario boom")

    def success(report):
        report.results.append(
            module.StepResult(
                step="synthetic-pass",
                scenario=report.name,
                status="PASS",
                duration_ms=0,
                detail="ok",
            )
        )
        return report

    monkeypatch.setattr(module, "scenario_1_possession", crash)
    monkeypatch.setattr(module, "scenario_2_ego", success)
    monkeypatch.setattr(module, "scenario_3_swarm", success)

    stdout = io.StringIO()
    with redirect_stdout(stdout):
        module.test_e2e_fullchain()

    output = stdout.getvalue()
    assert "SCENARIO_CRASH" in output
    assert "Scenario crashed: scenario boom" in output


def test_e2e_fullchain_propagates_external_scenario_crash(monkeypatch) -> None:
    module = _load_e2e_module()
    created_reports = []
    original_report_cls = module.ScenarioReport

    def build_report(*args, **kwargs):
        report = original_report_cls(*args, **kwargs)
        created_reports.append(report)
        return report

    def crash(_report):
        raise ExternalE2EError("scenario explosion")

    monkeypatch.setattr(module, "ScenarioReport", build_report)
    monkeypatch.setattr(module, "scenario_1_possession", crash)

    try:
        with redirect_stdout(io.StringIO()):
            module.test_e2e_fullchain()
    except ExternalE2EError as exc:
        assert str(exc) == "scenario explosion"
        assert len(created_reports) == 1
        assert created_reports[0].results == []
    else:
        raise AssertionError("ExternalE2EError should propagate from test_e2e_fullchain")
