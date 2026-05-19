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
# Test Patching Observability ≡ Test
# 内涵 ≝ {Test, Patching, Observability}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPatchingObservability)}
# 功能 ⊢ {Test_Patching, Patching_Observability, Observability_Init}
# =============================================================================

from unittest.mock import patch

import pytest


@pytest.mark.asyncio
async def test_reload_status_api_includes_patches():
    """Verify that the reload-status API returns live patch counts."""
    from nucleus.Z_Microkernel.mesh.routing.uri_router import Router

    # We expect this to be implemented in Phase 4
    try:
        handler = await Router.resolve_async("bos://sys/reload-status")
        assert handler is not None

        # Mock HotLoader generations and patches
        with patch("nucleus.Z_Microkernel.infrastructure.hot_loader.HotLoader.get_all_generations",
                   return_value={"test_mod": 2}), \
             patch("nucleus.Z_Microkernel.infrastructure.hot_loader.HotLoader.get_patch_counts",
                   return_value={"test_mod": 5}): # 5 instances patched

            result = await handler("bos://sys/reload-status")

            assert result["status"] == "success"
            assert result["generations"]["test_mod"] == 2
            assert result["patch_counts"]["test_mod"] == 5

    except (KeyError, AttributeError):
        pytest.fail("BOS-URI 'bos://sys/reload-status' or get_patch_counts not fully implemented.")
