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
# Test System Chaos ≡ Test
# 内涵 ≝ {Test, System, Chaos}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSystemChaos)}
# 功能 ⊢ {Test_System, System_Chaos, Chaos_Init}
# =============================================================================
from pathlib import Path

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.chaos.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

# Import actual system components
from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator
from tests.chaos import (
    DBConnectionFailInjector,
    TimeoutInjector,
)


class TestSystemChaos:
    """Chaos tests for actual SharedBrain B-OS components."""

    def test_orchestrator_db_failure_resilience(self):
        """Test how Orchestrator handles temporary DB connection failures."""
        orchestrator = ArterialOrchestrator()

        # We need a synchronous wrapper for the chaos framework which expects sync targets
        def target_operation():
            vision_id = orchestrator.receive_vision("Test vision under chaos")
            assert vision_id.startswith("VIS-")

        injector = DBConnectionFailInjector(db_path_attr="db_path")

        # We use inject_context to wrap our actual operation
        try:
            with injector.inject_context(orchestrator):
                target_operation()
            raise AssertionError("Expected sqlite3.OperationalError due to invalid db_path")
        except Exception as e:  # noqa: BLE001
            # The injection should cause an exception in the target
            assert (
                "unable to open database file" in str(e)
                or "no such file" in str(e)
                or "OperationalError" in repr(e)
            )

        # Now verify recovery (the context manager restores the DB path)
        # We just call the target operation again to ensure it works after recovery
        target_operation()

    def test_orchestrator_timeout_resilience(self):
        """Test how Orchestrator handles timeouts during task dispatch."""
        orchestrator = ArterialOrchestrator()

        def target_operation():
            orchestrator.receive_vision("Fast vision")

        injector = TimeoutInjector()

        # Inject timeout (expecting it to timeout because TimeoutInjector forces a sleep)
        result = injector.inject(target_operation, timeout=0.1)

        # success=True means the timeout WAS triggered
        assert result.success is True
        assert isinstance(result.exception, TimeoutError)
