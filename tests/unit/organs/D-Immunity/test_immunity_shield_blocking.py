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
# Test Immunity Shield Blocking ≡ Test
# 内涵 ≝ {Test, Immunity, Shield, Blocking}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestImmunityShieldBlocking)}
# 功能 ⊢ {Test_Immunity, Immunity_Shield, Shield_Init}
# =============================================================================

import pytest

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Spore.interfaces.bos_uri import _TRACE_CONTEXT
from organs.D_Immunity.organs.trace_analyzer import analyzer


class MockOrgan(BaseMembrane):
    def __init__(self):
        super().__init__(metadata_path="organs/D-Test/organs/mock_organ.py")

    def _handle_test(self, params):
        return {"status": "success"}


def test_basemembrane_quarantine_blocking():
    # 1. Setup analyzer state
    trace_id = "blocked-trace"
    analyzer._history.clear()
    analyzer._quarantined.clear()
    analyzer.quarantine(trace_id, reason="Test blocking")

    organ = MockOrgan()

    # 2. Set trace context
    token = _TRACE_CONTEXT.set({"trace_id": trace_id})

    try:
        # 3. Call the organ - should raise PermissionError
        with pytest.raises(PermissionError) as excinfo:
            organ.call("test", {})

        assert "Immunity Shield" in str(excinfo.value)
        assert trace_id in str(excinfo.value)

    finally:
        _TRACE_CONTEXT.reset(token)


def test_basemembrane_healthy_trace_allowed():
    # 1. Setup analyzer state
    trace_id = "healthy-trace"
    analyzer._history.clear()
    analyzer._quarantined.clear()

    organ = MockOrgan()

    # 2. Set trace context
    token = _TRACE_CONTEXT.set({"trace_id": trace_id})

    try:
        # 3. Call the organ - should succeed
        res = organ.call("test", {})
        assert res["status"] == "success"

    finally:
        _TRACE_CONTEXT.reset(token)
