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
# Test Tutorial Exception Governance ≡ Test
# 内涵 ≝ {Test, Tutorial, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTutorialExceptionGovernance)}
# 功能 ⊢ {Test_Tutorial, Tutorial_Exception, Exception_Init}
# =============================================================================

# ---
# domain: bin
# layer: test
# status: active
# ---

import pytest

import bin.bos_cli.tutorial as tutorial_mod
from bin.bos_cli.questions import TutorialStep


class ExternalTutorialStepError(RuntimeError):
    """Runtime error raised by an external tutorial step action."""


def _make_engine(tmp_path, monkeypatch: pytest.MonkeyPatch) -> tutorial_mod.TutorialEngine:
    monkeypatch.setattr(tutorial_mod, "PROJECT_ROOT", tmp_path)
    return tutorial_mod.TutorialEngine([], tutorial_id="test")


def test_run_step_propagates_external_runtime_error(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    engine = _make_engine(tmp_path, monkeypatch)

    def _raise_external_error() -> bool:
        raise ExternalTutorialStepError("step boom")

    step = TutorialStep(
        id="demo-step",
        title="Demo Step",
        description="Demonstrate failure propagation",
        action=_raise_external_error,
        skip_allowed=False,
    )

    with pytest.raises(ExternalTutorialStepError, match="step boom"):
        engine._run_step(step, 0)


def test_run_step_wraps_supported_runtime_error(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    engine = _make_engine(tmp_path, monkeypatch)

    def _raise_runtime_error() -> bool:
        raise RuntimeError("step warning")

    step = TutorialStep(
        id="demo-step",
        title="Demo Step",
        description="Demonstrate supported fallback",
        action=_raise_runtime_error,
        skip_allowed=False,
    )

    assert engine._run_step(step, 0) is False
    assert "步骤执行出错: step warning" in capsys.readouterr().out


def test_run_step_wraps_supported_key_error(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    engine = _make_engine(tmp_path, monkeypatch)

    def _raise_key_error() -> bool:
        raise KeyError("missing-step")

    step = TutorialStep(
        id="demo-step",
        title="Demo Step",
        description="Demonstrate lookup fallback",
        action=_raise_key_error,
        skip_allowed=False,
    )

    assert engine._run_step(step, 0) is False
    assert "missing-step" in capsys.readouterr().out


def test_run_step_wraps_supported_import_error(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    engine = _make_engine(tmp_path, monkeypatch)

    def _raise_import_error() -> bool:
        raise ImportError("missing tutorial dependency")

    step = TutorialStep(
        id="demo-step",
        title="Demo Step",
        description="Demonstrate import fallback",
        action=_raise_import_error,
        skip_allowed=False,
    )

    assert engine._run_step(step, 0) is False
    assert "missing tutorial dependency" in capsys.readouterr().out
