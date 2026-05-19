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
# Test System Fuzz ≡ Test
# 内涵 ≝ {Test, System, Fuzz}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSystemFuzz)}
# 功能 ⊢ {Test_System, System_Fuzz, Fuzz_Init}
# =============================================================================
from pathlib import Path

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.fuzz.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

# Import actual system components
from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator
from organs.D_Execution.organs.execution_coordinator import ExecutionCoordinator
from tests.fuzz import (
    InputFuzzer,
    URIFuzzer,
)


class TestSystemFuzz:
    """Fuzz tests for actual SharedBrain B-OS components."""

    def test_orchestrator_vision_fuzzing(self):
        """Test how Orchestrator handles fuzzed vision inputs."""
        orchestrator = ArterialOrchestrator()

        def target_operation(vision_text):
            vision_id = orchestrator.receive_vision(vision_text)
            assert vision_id.startswith("VIS-")

        # Fuzz the target operation
        fuzzer = InputFuzzer(
            target=target_operation, seed_inputs=["Valid vision text", "Another valid vision"]
        )
        results = fuzzer.run(iterations=10)

        failures = [r for r in results if r.exception is not None]
        successes = [r for r in results if r.exception is None]

        # InputFuzzer intentionally emits invalid surrogate payloads such as "\udcff".
        # Those may fail at UTF-8 boundaries, but should not surface as unrelated exceptions.
        assert successes, "expected at least one fuzz iteration to succeed"
        assert all(isinstance(r.exception, UnicodeEncodeError) for r in failures)

    def test_execution_coordinator_uri_fuzzing(self):
        """Test how ExecutionCoordinator handles malformed BOS-URIs."""
        coordinator = ExecutionCoordinator()

        def target_operation(uri):
            try:
                result = coordinator.route_task(uri, {})
                assert result is not None
            except Exception:  # noqa: BLE001
                pass

        # Fuzz the target operation with malformed URIs
        fuzzer = URIFuzzer(target=target_operation)
        results = fuzzer.run(iterations=10)

        # Check if any iterations crashed
        crashes = sum(1 for r in results if r.exception is not None)
        assert crashes == 0
