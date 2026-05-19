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
# Test Security Observability ≡ Test
# 内涵 ≝ {Test, Security, Observability}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSecurityObservability)}
# 功能 ⊢ {Test_Security, Security_Observability, Observability_Init}
# =============================================================================

from unittest.mock import patch

import pytest


@pytest.mark.asyncio
async def test_reload_status_reports_security_failures():
    """Verify that reload-status API includes security violation counts."""
    from nucleus.Z_Microkernel.mesh.routing.uri_router import Router

    try:
        handler = await Router.resolve_async("bos://sys/reload-status")
        assert handler is not None

        # Mock HotLoader security failures
        with patch("nucleus.Z_Microkernel.infrastructure.hot_loader.HotLoader.get_security_violations",
                   return_value={"evil_mod": 1}):

            result = await handler("bos://sys/reload-status")

            assert result["status"] == "success"
            assert result["security_violations"]["evil_mod"] == 1

    except (KeyError, AttributeError):
        pytest.fail("BOS-URI 'bos://sys/reload-status' or get_security_violations not fully implemented.")

def test_strict_mode_policy_loading():
    """Verify that security policy can be toggled via config."""
    # This task involves creating/loading a new config file
    from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader
    loader = HotLoader()

    # Simulate config-based strict mode
    with patch("nucleus.Z_Core.L0_Genome.path_resolver.PathResolver.resolve_config",
               return_value="/tmp/security.yaml"):
        # We'll check if the attribute exists or the logic is influenced
        assert hasattr(loader, "_strict_mode")
