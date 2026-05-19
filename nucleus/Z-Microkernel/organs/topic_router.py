from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Topic Router ≡ Router
# 内涵 ≝ {Topic, Router}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TopicRouter)}
# 功能 ⊢ {Topic_Router, Init_Topic, Validate_Router}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class TopicSubscription:
    subscriber_id: str
    pattern: str
    callback: Callable | None = None


@dataclass
class TopicMessage:
    topic: str
    payload: dict
    timestamp: float = field(default_factory=time.time)
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))


class TopicRouter:
    """Hierarchical pub/sub router with wildcard topic matching.

    Patterns use dot-separated segments:
      - ``*`` matches exactly one segment
      - ``#`` matches zero or more segments
    """

    def __init__(self, metadata_path: str = "topic_router"):
        self._subscriptions: dict[str, list[TopicSubscription]] = {}
        self._known_topics: set[str] = set()
        self._stats = {
            "messages_published": 0,
            "total_deliveries": 0,
        }

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def subscribe(
        self,
        subscriber_id: str,
        pattern: str,
        callback: Callable | None = None,
    ) -> None:
        sub = TopicSubscription(
            subscriber_id=subscriber_id,
            pattern=pattern,
            callback=callback,
        )
        self._subscriptions.setdefault(pattern, []).append(sub)

    def unsubscribe(self, subscriber_id: str, pattern: str) -> None:
        subs = self._subscriptions.get(pattern, [])
        self._subscriptions[pattern] = [
            s for s in subs if s.subscriber_id != subscriber_id
        ]
        if not self._subscriptions[pattern]:
            del self._subscriptions[pattern]

    def publish(self, topic: str, payload: dict) -> int:
        self._known_topics.add(topic)
        msg = TopicMessage(topic=topic, payload=payload)
        matched = 0
        for pattern, subs in self._subscriptions.items():
            if self.match_pattern(pattern, topic):
                for sub in subs:
                    if sub.callback is not None:
                        try:
                            sub.callback(msg)
                        except Exception:
                            logger.exception(
                                "Callback error for subscriber %s",
                                sub.subscriber_id,
                            )
                    matched += 1
        self._stats["messages_published"] += 1
        self._stats["total_deliveries"] += matched
        return matched

    def get_subscribers(self, topic: str) -> list[str]:
        result: list[str] = []
        for pattern, subs in self._subscriptions.items():
            if self.match_pattern(pattern, topic):
                result.extend(s.subscriber_id for s in subs)
        return result

    def list_topics(self) -> list[str]:
        return sorted(self._known_topics)

    def get_stats(self) -> dict:
        return {
            "messages_published": self._stats["messages_published"],
            "total_deliveries": self._stats["total_deliveries"],
            "subscriber_count": sum(
                len(v) for v in self._subscriptions.values()
            ),
            "topic_count": len(self._known_topics),
            "pattern_count": len(self._subscriptions),
        }

    # ------------------------------------------------------------------
    # Pattern matching
    # ------------------------------------------------------------------

    @staticmethod
    def match_pattern(pattern: str, topic: str) -> bool:
        """Match a hierarchical topic pattern against a concrete topic.

        Rules:
          - ``*`` matches exactly one dot-separated segment.
          - ``#`` matches zero or more segments (greedy).
          - Literal segments must match exactly.
        """
        pat_parts = pattern.split(".")
        top_parts = topic.split(".")
        return TopicRouter._match(pat_parts, 0, top_parts, 0)

    @staticmethod
    def _match(
        pat: list[str], pi: int, top: list[str], ti: int
    ) -> bool:
        while pi < len(pat):
            token = pat[pi]
            if token == "#":
                if pi == len(pat) - 1:
                    return True
                for k in range(ti, len(top) + 1):
                    if TopicRouter._match(pat, pi + 1, top, k):
                        return True
                return False
            if ti >= len(top):
                return False
            if token != "*" and token != top[ti]:
                return False
            pi += 1
            ti += 1
        return ti == len(top)
