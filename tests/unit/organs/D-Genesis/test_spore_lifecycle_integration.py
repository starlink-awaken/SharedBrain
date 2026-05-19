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
# Test Spore Lifecycle Integration ≡ Test
# 内涵 ≝ {Test, Spore, Lifecycle, Integration}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestSporeLifecycleIntegration)}
# 功能 ⊢ {Test_Spore, Spore_Lifecycle, Lifecycle_Init}
# =============================================================================


import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Genesis.organs.evolution_scheduler import EvolutionScheduler, EvolutionTrigger


@pytest.fixture
def scheduler():
    mock_orchestrator = MagicMock()
    return EvolutionScheduler(learning_orchestrator=mock_orchestrator)


@pytest.mark.asyncio
async def test_scheduler_fire_spore_distillation(scheduler):
    """Verify that _fire_spore_distillation dispatches the correct URI."""
    trigger = EvolutionTrigger("spore_distillation")

    # Mock Router
    with patch("nucleus.Z_Microkernel.mesh.routing.uri_router.Router") as mock_router:
        mock_router.call_async = AsyncMock(return_value={"status": "success"})

        scheduler._fire_spore_distillation(trigger, 1000.0)

        # Wait a bit for the async task to be scheduled
        await asyncio.sleep(0.1)

        mock_router.call_async.assert_called_with("bos://genesis/spore/distill")
        assert trigger.trigger_count == 1
        assert scheduler._stats["spore_distillations"] == 1


@pytest.mark.asyncio
async def test_uri_registrar_spore_routing():
    """Verify uri_registrar correctly routes to spore_distiller."""
    from organs.D_Genesis.organs.uri_registrar import register_genesis_routes

    mock_router = MagicMock()
    register_genesis_routes(mock_router)

    # Get the handler function for 'genesis/spore'
    # It was registered with: router.register("genesis", "spore", _genesis_archetype_handler)
    # So we look for the call with "genesis", "spore"
    handler = None
    for call in mock_router.register.call_args_list:
        if call.args[0] == "genesis" and call.args[1] == "spore":
            handler = call.args[2]
            break

    assert handler is not None

    # Mock SporeDistiller
    with patch("organs.D_Genesis.organs.spore_distiller.SporeDistiller") as mock_distiller_class:
        mock_distiller = mock_distiller_class.return_value
        mock_distiller.metabolic_trigger = AsyncMock(return_value={"status": "success"})

        result = await handler("bos://genesis/spore/distill", params={"eu_threshold": 500.0})

        mock_distiller.metabolic_trigger.assert_called_with(eu_threshold=500.0)
        assert result["status"] == "success"
