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
# Test Reasoning Chain Auditor ≡ Test
# 内涵 ≝ {Test, Reasoning, Chain, Auditor}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestReasoningChainAuditor)}
# 功能 ⊢ {Test_Reasoning, Reasoning_Chain, Chain_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import importlib

_mod = importlib.import_module("organs.D_Governance.organs.reasoning_chain_auditor")
ReasoningChainAuditor = _mod.ReasoningChainAuditor
AuditEntry = _mod.AuditEntry


def _good_steps():
    return [
        {"type": "observe", "input_data": "x=1", "output_data": "y=2", "confidence": 0.9},
        {"type": "analyze", "input_data": "y=2", "output_data": "z=3", "confidence": 0.85},
    ]


def _bad_steps():
    return [
        {"type": "", "input_data": "a", "output_data": "b", "confidence": 0.9},
        {"type": "step", "input_data": "b", "output_data": "b", "confidence": 0.2},
    ]


class TestReasoningChainAuditor:
    def _make(self) -> _mod.ReasoningChainAuditor:
        return ReasoningChainAuditor("test_auditor")

    def test_audit_clean_chain(self):
        auditor = self._make()
        entry = auditor.audit_chain("c1", _good_steps(), "conclusion Z")
        assert entry.verdict == "pass"
        assert entry.issues == []

    def test_audit_empty_chain(self):
        auditor = self._make()
        entry = auditor.audit_chain("c2", [], "conclusion")
        assert entry.verdict == "fail"
        assert any("Empty" in i for i in entry.issues)

    def test_audit_no_conclusion(self):
        auditor = self._make()
        entry = auditor.audit_chain("c3", _good_steps(), "")
        assert entry.verdict == "fail"
        assert any("conclusion" in i.lower() for i in entry.issues)

    def test_check_logical_consistency(self):
        auditor = self._make()
        issues = auditor.check_logical_consistency(_bad_steps())
        assert any("no type" in i.lower() for i in issues)

    def test_check_duplicate_output(self):
        auditor = self._make()
        steps = [
            {"type": "a", "output_data": "same"},
            {"type": "b", "output_data": "same"},
        ]
        issues = auditor.check_logical_consistency(steps)
        assert any("duplicates" in i for i in issues)

    def test_confidence_degradation(self):
        auditor = self._make()
        steps = [
            {"confidence": 0.9},
            {"confidence": 0.3},
        ]
        issues = auditor.check_confidence_degradation(steps)
        assert len(issues) >= 1
        assert any("dropped" in i for i in issues)

    def test_no_confidence_degradation(self):
        auditor = self._make()
        steps = [{"confidence": 0.8}, {"confidence": 0.75}]
        issues = auditor.check_confidence_degradation(steps)
        assert issues == []

    def test_circular_reasoning(self):
        auditor = self._make()
        steps = [
            {"input_data": "A", "output_data": "B"},
            {"input_data": "B", "output_data": "A"},
        ]
        assert auditor.check_circular_reasoning(steps) is True

    def test_no_circular_reasoning(self):
        auditor = self._make()
        assert auditor.check_circular_reasoning(_good_steps()) is False

    def test_audit_history(self):
        auditor = self._make()
        auditor.audit_chain("c1", _good_steps(), "ok")
        auditor.audit_chain("c1", [], "bad")
        history = auditor.get_audit_history("c1")
        assert len(history) == 2

    def test_stats(self):
        auditor = self._make()
        auditor.audit_chain("c1", _good_steps(), "ok")
        auditor.audit_chain("c2", [], "bad")
        stats = auditor.get_stats()
        assert stats["total_audits"] == 2
        assert stats["passed"] == 1
        assert stats["failed"] == 1
