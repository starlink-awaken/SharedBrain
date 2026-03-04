import asyncio
import os
import sys
import time
import pytest
from pathlib import Path

# Add project root to sys.path
ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(ROOT))

from tests.chaos import (
    ChaosScenario,
    DBConnectionFailInjector,
    TimeoutInjector,
    ResilienceValidator,
)

# Import actual system components
from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator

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
            assert False, "Expected sqlite3.OperationalError due to invalid db_path"
        except Exception as e:
            # The injection should cause an exception in the target
            assert "unable to open database file" in str(e) or "no such file" in str(e) or "OperationalError" in repr(e)
        
        # Now verify recovery (the context manager restores the DB path)
        # We just call the target operation again to ensure it works after recovery
        target_operation()
        
    def test_orchestrator_timeout_resilience(self):
        """Test how Orchestrator handles timeouts during task dispatch."""
        orchestrator = ArterialOrchestrator()
        
        def target_operation():
            vision_id = orchestrator.receive_vision("Fast vision")

        injector = TimeoutInjector()
        
        # Inject timeout (expecting it to timeout because TimeoutInjector forces a sleep)
        result = injector.inject(target_operation, timeout=0.1)
        
        # success=True means the timeout WAS triggered
        assert result.success is True
        assert isinstance(result.exception, TimeoutError)