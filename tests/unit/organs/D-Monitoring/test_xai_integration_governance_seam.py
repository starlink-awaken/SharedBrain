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
# Test Xai Integration Governance Seam ≡ Test
# 内涵 ≝ {Test, Xai, Integration, Governance, Seam}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, TestXaiIntegrationGovernanceSeam)}
# 功能 ⊢ {Test_Xai, Xai_Integration, Integration_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: test
# status: active
# ---

import pytest

from bin import metadata_audit
from organs.D_Monitoring.organs.xai_integration import XAIMonitoringIntegration


def test_xai_integration_no_longer_imports_xai_framework_cross_domain() -> None:
    violations = metadata_audit.check_cross_organ_imports(["organs"])

    assert not any(
        "xai_integration.py" in violation and "xai_framework" in violation for violation in violations
    )


@pytest.mark.asyncio
async def test_xai_integration_uses_governance_uri_proxy(monkeypatch) -> None:
    integration = XAIMonitoringIntegration()

    class _FakeRouter:
        def __init__(self) -> None:
            self.resolved: list[str] = []
            self.calls: list[tuple[str, dict[str, object] | None]] = []

        async def resolve(self, uri: str):
            self.resolved.append(uri)

            def _handler(handler_uri: str, params: dict[str, object] | None = None):
                self.calls.append((handler_uri, params))
                if handler_uri.endswith("/initialize"):
                    return {"status": "success", "initialized": True}
                if handler_uri.endswith("/start_decision"):
                    return {"status": "success", "decision_id": "dec-1"}
                if handler_uri.endswith("/record_step"):
                    return {"status": "success"}
                if handler_uri.endswith("/explain_decision"):
                    return {
                        "status": "success",
                        "explanation": {"summary": "synthetic explanation"},
                    }
                raise AssertionError(f"Unexpected URI: {handler_uri}")

            return _handler

    router = _FakeRouter()
    monkeypatch.setattr(integration, "_get_governance_router", lambda: router)

    initialized = await integration.initialize()
    result = integration.explain_anomaly(
        metric_name="cpu_usage",
        current_value=90.0,
        baseline_value=50.0,
        threshold=80.0,
    )

    assert initialized is True
    assert router.resolved == [
        "bos://governance/xai/initialize",
        "bos://governance/xai/start_decision",
        "bos://governance/xai/record_step",
        "bos://governance/xai/explain_decision",
    ]
    assert result["decision_id"] == "dec-1"
    assert result["explanation"]["summary"] == "synthetic explanation"
