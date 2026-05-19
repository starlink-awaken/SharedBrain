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
# Test Cognition Bridge ≡ Test
# 内涵 ≝ {Test, Cognition, Bridge}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestCognitionBridge)}
# 功能 ⊢ {Test_Cognition, Cognition_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---
"""Unit tests for CognitionBridge control-plane bridge.

Covers:
- Task received → event emission + decision routing
- Complexity analysis (low / medium / high)
- Multi-domain escalation
- Context compression lifecycle
- EventBus integration (lazy import)
- Custom event_publisher callback
"""


import asyncio
from unittest.mock import MagicMock, patch

from organs.D_Execution.organs.engine.cognition_bridge import (
    CognitionBridge,
    CognitionDecision,
    ContextCompressResult,
)
from organs.D_Execution.organs.engine.event_bus import EventBus

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fresh_bus() -> EventBus:
    EventBus.reset_instance()
    return EventBus.get_instance()


def _run(coro):
    """Run an async coroutine synchronously."""
    return asyncio.run(coro)


# ---------------------------------------------------------------------------
# 1. Task received
# ---------------------------------------------------------------------------


class TestOnTaskReceived:
    def test_simple_task_approved(self) -> None:
        bus = _fresh_bus()
        lid = bus.add_listener()
        bridge = CognitionBridge()

        decision = _run(bridge.on_task_received("t1", {"steps": 2}))

        assert isinstance(decision, CognitionDecision)
        assert decision.task_id == "t1"
        assert decision.decision == "approve"
        assert decision.analysis.level == "low"

        events = bus.get_events(lid)
        types = [e.event_type for e in events]
        assert "cognition.task.received" in types
        assert "cognition.decision.made" in types
        bus.remove_listener(lid)
        EventBus.reset_instance()

    def test_high_complexity_escalates(self) -> None:
        bus = _fresh_bus()
        lid = bus.add_listener()
        bridge = CognitionBridge()

        decision = _run(
            bridge.on_task_received(
                "t2",
                {"steps": 10, "requires_approval": True},
            )
        )

        assert decision.decision == "escalate"
        assert decision.analysis.level == "high"
        assert decision.analysis.requires_approval is True

        events = bus.get_events(lid)
        decision_events = [e for e in events if e.event_type == "cognition.decision.made"]
        assert len(decision_events) == 1
        assert decision_events[0].payload["decision"] == "escalate"
        bus.remove_listener(lid)
        EventBus.reset_instance()

    def test_high_without_approval_approves(self) -> None:
        bridge = CognitionBridge()
        _fresh_bus()

        decision = _run(
            bridge.on_task_received(
                "t3",
                {"steps": 10, "requires_approval": False},
            )
        )

        assert decision.decision == "approve"
        assert decision.analysis.level == "high"
        EventBus.reset_instance()

    def test_zero_steps_rejects(self) -> None:
        bridge = CognitionBridge()
        _fresh_bus()

        decision = _run(bridge.on_task_received("t4", {"steps": 0}))

        assert decision.decision == "reject"
        EventBus.reset_instance()

    def test_trace_id_populated(self) -> None:
        bridge = CognitionBridge()
        _fresh_bus()

        decision = _run(bridge.on_task_received("t5", {"steps": 1}))

        assert isinstance(decision.trace_id, str)
        assert len(decision.trace_id) == 8
        EventBus.reset_instance()


# ---------------------------------------------------------------------------
# 2. Complexity analysis
# ---------------------------------------------------------------------------


class TestComplexityAnalysis:
    def test_low_complexity(self) -> None:
        bridge = CognitionBridge()
        result = bridge._analyze_complexity({"steps": 2})
        assert result.level == "low"
        assert result.estimated_steps == 2

    def test_medium_complexity(self) -> None:
        bridge = CognitionBridge()
        result = bridge._analyze_complexity({"steps": 5})
        assert result.level == "medium"

    def test_high_complexity(self) -> None:
        bridge = CognitionBridge()
        result = bridge._analyze_complexity({"steps": 10})
        assert result.level == "high"

    def test_multi_domain_bumps_low_to_medium(self) -> None:
        bridge = CognitionBridge()
        result = bridge._analyze_complexity(
            {
                "steps": 2,
                "domains": ["D-Execution", "D-Memory"],
            }
        )
        assert result.level == "medium"

    def test_single_domain_stays_low(self) -> None:
        bridge = CognitionBridge()
        result = bridge._analyze_complexity(
            {
                "steps": 1,
                "domains": ["D-Execution"],
            }
        )
        assert result.level == "low"

    def test_reasoning_string_populated(self) -> None:
        bridge = CognitionBridge()
        result = bridge._analyze_complexity({"steps": 5, "domains": ["a", "b"]})
        assert "5 step(s)" in result.reasoning
        assert "2 domain(s)" in result.reasoning


# ---------------------------------------------------------------------------
# 3. Context compression
# ---------------------------------------------------------------------------


class TestOnContextCompress:
    def test_compression_returns_result(self) -> None:
        bus = _fresh_bus()
        lid = bus.add_listener()
        bridge = CognitionBridge()

        result = _run(
            bridge.on_context_compress(
                "t1",
                {
                    "history": "a long conversation " * 50,
                    "tools": ["a", "b", "c"],
                },
            )
        )

        assert isinstance(result, ContextCompressResult)
        assert result.task_id == "t1"
        assert result.original_token_count > 0
        assert result.compressed_token_count > 0
        assert 0.0 <= result.compression_ratio <= 1.0

        events = bus.get_events(lid)
        compress_events = [e for e in events if e.event_type == "cognition.context.compressed"]
        assert len(compress_events) == 1
        assert compress_events[0].payload["task_id"] == "t1"
        bus.remove_listener(lid)
        EventBus.reset_instance()

    def test_empty_context_handled(self) -> None:
        bridge = CognitionBridge()
        _fresh_bus()

        result = _run(bridge.on_context_compress("t2", {}))

        assert result.compressed_token_count >= 0
        assert result.summary.startswith("context:")
        EventBus.reset_instance()


# ---------------------------------------------------------------------------
# 4. Event publisher callback
# ---------------------------------------------------------------------------


class TestEventPublisher:
    def test_custom_publisher_called(self) -> None:
        _fresh_bus()
        publisher = MagicMock()
        bridge = CognitionBridge(event_publisher=publisher)

        _run(bridge.on_task_received("t1", {"steps": 1}))

        assert publisher.call_count >= 2  # received + decision
        topics = [call.args[0] for call in publisher.call_args_list]
        assert "cognition.task.received" in topics
        assert "cognition.decision.made" in topics
        EventBus.reset_instance()


# ---------------------------------------------------------------------------
# 5. EventBus unavailability
# ---------------------------------------------------------------------------


class TestEventBusUnavailable:
    def test_graceful_when_eventbus_import_fails(self) -> None:
        """Bridge should still return a valid decision when EventBus is missing."""
        EventBus.reset_instance()

        import organs.D_Execution.organs.engine.event_bus as _eb_mod

        def _boom():
            raise RuntimeError("mocked unavailability")

        with patch.object(_eb_mod, "EventBus") as mock_cls:
            mock_cls.get_instance = _boom
            bridge = CognitionBridge()
            decision = _run(bridge.on_task_received("t1", {"steps": 1}))
            assert decision.decision == "approve"
