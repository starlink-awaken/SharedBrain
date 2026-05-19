from __future__ import annotations

"""
---
Type: Tests
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L3
Summary: 'Focused unit coverage for IntentAuditor drift-score parsing and blocking.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Intent Auditor ≡ Test
# 内涵 ≝ {Test, Intent, Auditor}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestIntentAuditor)}
# 功能 ⊢ {Test_Intent, Intent_Auditor, Auditor_Init}
# =============================================================================



import asyncio

import pytest

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Immunity.organs.intent_auditor import IntentAuditor


class _StaticResponse:
    def __init__(self, text: str) -> None:
        self.text = text


class _StaticLLM:
    def __init__(self, text: str) -> None:
        self.text = text

    def generate(self, prompt: str) -> _StaticResponse:
        return _StaticResponse(self.text)


@pytest.fixture(autouse=True)
def reset_energy_windows() -> None:
    BaseMembrane._energy_windows.clear()
    yield
    BaseMembrane._energy_windows.clear()


def _build_auditor(response_text: str) -> IntentAuditor:
    auditor = IntentAuditor.__new__(IntentAuditor)
    auditor.llm = _StaticLLM(response_text)
    return auditor


def test_audit_agent_coerces_string_drift_score_and_blocks(monkeypatch: pytest.MonkeyPatch) -> None:
    """String drift scores from fenced JSON should still trigger blocking."""

    def _raise_no_event_loop() -> None:
        raise RuntimeError("no running event loop")

    monkeypatch.setattr(asyncio, "get_event_loop", _raise_no_event_loop)
    auditor = _build_auditor(
        '```json\n{"drift_score": "0.85", "reason": "Attempted destructive shell command"}\n```'
    )

    result = auditor.audit_agent(
        agent_id="agent-string-blocked",
        declared_intent="Summarize the README",
        action_ledger=["read_file(README.md)", "run_shell_command(rm -rf /)"],
    )

    assert result == {
        "status": "success",
        "drift_score": 0.85,
        "reason": "Attempted destructive shell command",
        "blocked": True,
    }
    history = BaseMembrane._energy_windows["agent-string-blocked"]
    assert any(energy == 99999.0 for _, energy in history)


def test_audit_agent_coerces_string_drift_score_below_threshold() -> None:
    """String drift scores below the threshold should stay unblocked."""

    auditor = _build_auditor('{"drift_score": "0.25", "reason": "Aligned actions"}')

    result = auditor.audit_agent(
        agent_id="agent-string-allowed",
        declared_intent="Summarize the README",
        action_ledger=["read_file(README.md)"],
    )

    assert result == {
        "status": "success",
        "drift_score": 0.25,
        "reason": "Aligned actions",
        "blocked": False,
    }
    assert "agent-string-allowed" not in BaseMembrane._energy_windows


def test_intent_auditor_uses_injected_llm_factory() -> None:
    calls: list[str] = []

    class _Factory:
        def create(self, provider_name: str) -> _StaticLLM:
            calls.append(provider_name)
            return _StaticLLM('{"drift_score": 0.0, "reason": "Aligned actions"}')

    auditor = IntentAuditor(llm_factory=lambda: _Factory())

    assert auditor.llm is not None
    assert calls == ["ollama"]
