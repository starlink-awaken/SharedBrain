#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Basic ≡ Test
# 内涵 ≝ {Test, Basic}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TestBasic)}
# 功能 ⊢ {Test_Basic, Init_Test, Validate_Basic}
# =============================================================================

"""
Basic verification script for Meta-Protocol Engine.

Run this to verify the core implementation works.
"""

import importlib
import sys

_TEST_BASIC_RUNNER_ERRORS = (
    AssertionError,
    AttributeError,
    ImportError,
    LookupError,
    RuntimeError,
    TypeError,
    ValueError,
)
_TEST_BASIC_SUPPORTED_ERROR_MODULE_PREFIXES = ("builtins",)


def _is_supported_test_basic_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _TEST_BASIC_SUPPORTED_ERROR_MODULE_PREFIXES
    )


def _run_basic_check(name: str, check) -> bool:
    try:
        check()
    except _TEST_BASIC_RUNNER_ERRORS as exc:
        if not _is_supported_test_basic_error(exc):
            raise
        print(f"{name} failed: {exc}")
        return False
    return True


def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    importlib.import_module("nucleus.Z_Microkernel.organs.meta_protocol.service")
    importlib.import_module("nucleus.Z_Microkernel.organs.meta_protocol.worker")
    importlib.import_module("nucleus.Z_Microkernel.organs.meta_protocol.boundary.manager")
    print("✅ All imports successful")


def test_service_singleton():
    """Test service singleton pattern."""
    print("\nTesting service singleton...")
    from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService

    instance1 = MetaProtocolService.get_instance()
    instance2 = MetaProtocolService.get_instance()

    assert instance1 is instance2, "Singleton pattern failed"
    print("✅ Singleton pattern works")


def test_operations():
    """Test all 7 cognitive operations."""
    print("\nTesting cognitive operations...")
    from nucleus.Z_Microkernel.organs.meta_protocol import get_service

    meta = get_service()

    # Test op1
    result1 = meta.op1_future_lookback(
        decision="Test decision",
        timepoint="3 years later",
        context={}
    )
    assert result1.success, "op1 failed"
    assert "future_perspective" in result1.output_data
    print("✅ op1: Future Lookback works")

    # Test op2
    result2 = meta.op2_multi_perspective_analysis(
        problem="Test problem",
        perspectives=["user", "developer"],
        context={}
    )
    assert result2.success, "op2 failed"
    assert "perspective_analyses" in result2.output_data
    print("✅ op2: Multi-Perspective Analysis works")

    # Test op3
    result3 = meta.op3_counterfactual_test(
        decision="Test decision",
        scenarios=["high_load"],
        context={}
    )
    assert result3.success, "op3 failed"
    assert "scenario_evaluations" in result3.output_data
    print("✅ op3: Counterfactual Test works")

    # Test op4
    result4 = meta.op4_close_loop_validation(
        prediction={"value": 10},
        actual_result={"value": 12},
        assumptions=["test assumption"],
        context={}
    )
    assert result4.success, "op4 failed"
    assert "diff_analysis" in result4.output_data
    print("✅ op4: Close Loop Validation works")

    # Test op5
    result5 = meta.op5_process_audit(
        process_trace={"operation": "test"},
        quality_standards=None,
        context={}
    )
    assert result5.success, "op5 failed"
    assert "quality_assessment" in result5.output_data
    print("✅ op5: Process Audit works")

    # Test op6
    result6 = meta.op6_self_evolution(
        historical_data={"errors": []},
        optimization_goals=None,
        context={}
    )
    assert result6.success, "op6 failed"
    assert "optimization_suggestions" in result6.output_data
    print("✅ op6: Self Evolution works")

    # Test op7
    result7 = meta.op7_knowledge_first(
        query="Test query",
        knowledge_sources=None,
        context={}
    )
    assert result7.success, "op7 failed"
    assert "retrieved_knowledge" in result7.output_data
    print("✅ op7: Knowledge First works")


def test_worker():
    """Test ISynapseWorker wrapper."""
    print("\nTesting ISynapseWorker wrapper...")
    from nucleus.Z_Microkernel.organs.meta_protocol.worker import MetaProtocolWorker

    worker = MetaProtocolWorker()

    # Test describe
    card = worker.describe()
    assert card.agent_id == "meta-protocol-engine"
    assert len(card.capabilities) == 7
    print("✅ Worker describe() works")

    # Test heartbeat
    health = worker.heartbeat()
    assert health["status"] == "healthy"
    print("✅ Worker heartbeat() works")


def test_boundary_protocols():
    """Test boundary protocol manager."""
    print("\nTesting boundary protocols...")
    from nucleus.Z_Microkernel.organs.meta_protocol.boundary.manager import (
        BoundaryProtocolManager,
    )

    manager = BoundaryProtocolManager()

    # Test dead loop fuse
    error = ValueError("Test error")
    action1 = manager.check_dead_loop_fuse(error, "test_context")
    assert not action1.should_halt, "Should not halt on first error"

    action2 = manager.check_dead_loop_fuse(error, "test_context")
    assert not action2.should_halt, "Should not halt on second error"

    action3 = manager.check_dead_loop_fuse(error, "test_context")
    assert action3.should_halt, "Should halt on third consecutive error"
    print("✅ Dead loop fuse works")

    # Test escalation protocol
    modification = {"target": "time_dimension"}
    decision = manager.check_escalation_protocol(modification)
    assert decision.requires_escalation, "Should require escalation for core modification"
    print("✅ Escalation protocol works")


def main():
    """Run all tests."""
    print("=" * 60)
    print("Meta-Protocol Engine - Basic Verification")
    print("=" * 60)

    results = []

    results.append(("Imports", _run_basic_check("Imports", test_imports)))
    results.append(("Singleton", _run_basic_check("Singleton", test_service_singleton)))
    results.append(("Operations", _run_basic_check("Operations", test_operations)))
    results.append(("Worker", _run_basic_check("Worker", test_worker)))
    results.append(("Boundary Protocols", _run_basic_check("Boundary Protocols", test_boundary_protocols)))

    print("\n" + "=" * 60)
    print("Test Results Summary")
    print("=" * 60)

    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{name:.<40} {status}")

    total = len(results)
    passed = sum(1 for _, p in results if p)

    print("=" * 60)
    print(f"Total: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed! Meta-Protocol Engine is operational.")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the errors above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
