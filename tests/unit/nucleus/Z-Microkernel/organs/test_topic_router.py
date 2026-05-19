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
# Test Topic Router ≡ Test
# 内涵 ≝ {Test, Topic, Router}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTopicRouter)}
# 功能 ⊢ {Test_Topic, Topic_Router, Router_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

from pathlib import Path

import pytest

from nucleus.Z_Microkernel.organs.topic_router import (
    TopicRouter,
)

PROJECT_ROOT = Path(__file__).resolve().parents[5]


@pytest.fixture()
def router():
    return TopicRouter.__new__(TopicRouter)


@pytest.fixture(autouse=True)
def _init_router(router):
    router._subscriptions = {}
    router._known_topics = set()
    router._stats = {"messages_published": 0, "total_deliveries": 0}


# ------------------------------------------------------------------
# Pattern matching
# ------------------------------------------------------------------

class TestMatchPattern:
    def test_exact_match(self):
        assert TopicRouter.match_pattern("memory.write", "memory.write")

    def test_exact_no_match(self):
        assert not TopicRouter.match_pattern("memory.write", "memory.read")

    def test_star_matches_one_segment(self):
        assert TopicRouter.match_pattern("memory.*", "memory.write")

    def test_star_does_not_match_multiple_segments(self):
        assert not TopicRouter.match_pattern("memory.*", "memory.write.short")

    def test_hash_matches_zero_segments(self):
        assert TopicRouter.match_pattern("memory.#", "memory")

    def test_hash_matches_multiple_segments(self):
        assert TopicRouter.match_pattern("memory.#", "memory.write.short")

    def test_hash_in_middle(self):
        assert TopicRouter.match_pattern("a.#.z", "a.b.c.z")

    def test_star_in_middle(self):
        assert TopicRouter.match_pattern("a.*.c", "a.b.c")
        assert not TopicRouter.match_pattern("a.*.c", "a.b.d")

    def test_complex_pattern(self):
        assert TopicRouter.match_pattern("*.write.#", "memory.write.short.term")
        assert not TopicRouter.match_pattern("*.write.#", "memory.read")


def test_topic_router_source_no_longer_inherits_base_membrane() -> None:
    source = (PROJECT_ROOT / "nucleus/Z-Microkernel/organs/topic_router.py").read_text(
        encoding="utf-8"
    )

    assert "from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane" not in source
    assert "class TopicRouter(BaseMembrane):" not in source


# ------------------------------------------------------------------
# Subscribe / publish
# ------------------------------------------------------------------

class TestSubscribePublish:
    def test_subscribe_and_publish(self, router):
        router.subscribe("agent-1", "memory.write")
        count = router.publish("memory.write", {"key": "v"})
        assert count == 1

    def test_publish_no_subscribers(self, router):
        count = router.publish("memory.write", {"key": "v"})
        assert count == 0

    def test_wildcard_subscribe(self, router):
        router.subscribe("agent-1", "memory.*")
        assert router.publish("memory.write", {}) == 1
        assert router.publish("memory.read", {}) == 1
        assert router.publish("cpu.read", {}) == 0

    def test_hash_subscribe(self, router):
        router.subscribe("agent-1", "memory.#")
        assert router.publish("memory", {}) == 1
        assert router.publish("memory.write.short", {}) == 1

    def test_callback_invoked(self, router):
        captured = []
        router.subscribe("agent-1", "t", callback=lambda msg: captured.append(msg))
        router.publish("t", {"x": 1})
        assert len(captured) == 1
        assert captured[0].payload == {"x": 1}

    def test_callback_exception_does_not_crash(self, router):
        def bad_cb(msg):
            raise RuntimeError("boom")
        router.subscribe("agent-1", "t", callback=bad_cb)
        count = router.publish("t", {})
        assert count == 1  # still counted

    def test_multiple_subscribers(self, router):
        router.subscribe("a1", "t")
        router.subscribe("a2", "t")
        assert router.publish("t", {}) == 2


# ------------------------------------------------------------------
# Unsubscribe
# ------------------------------------------------------------------

class TestUnsubscribe:
    def test_unsubscribe(self, router):
        router.subscribe("a1", "t")
        router.unsubscribe("a1", "t")
        assert router.publish("t", {}) == 0

    def test_unsubscribe_one_of_many(self, router):
        router.subscribe("a1", "t")
        router.subscribe("a2", "t")
        router.unsubscribe("a1", "t")
        assert router.publish("t", {}) == 1


# ------------------------------------------------------------------
# Query helpers
# ------------------------------------------------------------------

class TestQueryHelpers:
    def test_get_subscribers(self, router):
        router.subscribe("a1", "memory.*")
        router.subscribe("a2", "memory.write")
        subs = router.get_subscribers("memory.write")
        assert set(subs) == {"a1", "a2"}

    def test_list_topics(self, router):
        router.publish("b", {})
        router.publish("a", {})
        assert router.list_topics() == ["a", "b"]

    def test_get_stats(self, router):
        router.subscribe("a1", "t")
        router.publish("t", {})
        stats = router.get_stats()
        assert stats["messages_published"] == 1
        assert stats["total_deliveries"] == 1
        assert stats["subscriber_count"] == 1
        assert stats["topic_count"] == 1
