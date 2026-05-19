from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: D-Excretion
Summary: MemoryExcretionBridge — subscribes to MEMORY_FORGOTTEN events and triggers knowledge distillation.
Authority: organs/D-Excretion/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory Excretion Bridge ≡ Module
# 内涵 ≝ {Memory, Excretion, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MemoryExcretionBridge)}
# 功能 ⊢ {Memory_Excretion, Excretion_Bridge, Bridge_Init}
# =============================================================================



import hashlib
import importlib
import logging
from typing import Any

from .distilled_knowledge_store import (
    DistillationReason,
    DistilledKnowledgeStore,
    DistilledPattern,
    KnowledgeQuality,
)

_log = logging.getLogger(__name__)


class MemoryExcretionBridge:
    """Bridge between D-Memory forgetting events and D-Excretion knowledge distillation.

    Subscribes to MEMORY_FORGOTTEN events from EventBus and triggers the knowledge
    distillation pipeline to extract patterns from memories before they are completely lost.
    """

    def __init__(self, config: dict[str, object] | None = None) -> None:
        self._config = config or {}
        self._handlers = []
        self._distillation_enabled = True
        self._min_importance_threshold = 0.3
        self._distilled_store = DistilledKnowledgeStore()
        self._enable_refback = self._config.get("enable_refback", True)
        self._refback_threshold = self._config.get("refback_threshold", 0.7)
        self._setup_event_subscription()

    def _setup_event_subscription(self) -> None:
        """Subscribe to MEMORY_FORGOTTEN events via EventBus."""
        try:
            from nucleus.Z_Microkernel.organs.event_bus import (
                EventType,
                get_event_bus,
            )

            event_bus = get_event_bus()
            if event_bus:
                event_bus.subscribe(EventType.MEMORY_FORGOTTEN, self._on_memory_forgotten)
                _log.info("[MemoryExcretionBridge] Subscribed to MEMORY_FORGOTTEN events")
        except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
            _log.debug("[MemoryExcretionBridge] EventBus unavailable: %s", exc)
            self._setup_fallback_subscription()

    def _setup_fallback_subscription(self) -> None:
        """Fallback: use direct import if EventBus is not available."""
        _log.info("[MemoryExcretionBridge] Using fallback subscription mode")

    def _on_memory_forgotten(self, event: object) -> None:
        """Handle MEMORY_FORGOTTEN event - trigger distillation if beneficial."""
        if not self._distillation_enabled:
            return

        try:
            payload = event.payload if hasattr(event, "payload") else {}
            key = payload.get("key", "")
            reason = payload.get("reason", "unknown")

            # Skip low-importance memories (ttl_expired_low_weight already filtered)
            if reason == "ttl_expired_low_weight":
                _log.debug(
                    "[MemoryExcretionBridge] Skipping low-weight expired memory: %s", key
                )
                return

            # Try to distill knowledge from the forgotten memory
            self._trigger_distillation(key, reason)

        except (AttributeError, TypeError, ValueError) as exc:
            _log.warning("[MemoryExcretionBridge] Error handling memory forgotten event: %s", exc)

    def _trigger_distillation(self, memory_key: str, reason: str) -> bool:
        """Trigger knowledge distillation for the forgotten memory.

        Args:
            memory_key: The key of the memory being forgotten
            reason: Reason for forgetting (e.g., 'explicit', 'gc', 'ttl_expired')

        Returns:
            True if distillation was triggered successfully
        """
        try:
            # Try to load memory content before it's fully gone
            memory_content = self._load_memory_for_distillation(memory_key)
            if not memory_content:
                _log.debug(
                    "[MemoryExcretionBridge] No content to distill for memory: %s", memory_key
                )
                return False

            # Extract knowledge patterns
            patterns = self._extract_patterns(memory_content, memory_key)
            if not patterns:
                _log.debug(
                    "[MemoryExcretionBridge] No patterns extracted for memory: %s", memory_key
                )
                return False

            # Store distilled knowledge
            stored = self._store_distilled_knowledge(patterns, memory_key, reason)
            if stored:
                _log.info(
                    "[MemoryExcretionBridge] Distilled %d patterns from memory '%s' (reason: %s)",
                    len(patterns),
                    memory_key,
                    reason,
                )
                # Publish DISTILLATION_COMPLETED event
                self._publish_distillation_event(patterns, memory_key, reason)

            return stored

        except (OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.warning("[MemoryExcretionBridge] Distillation failed for %s: %s", memory_key, exc)
            return False

    def _load_memory_for_distillation(self, memory_key: str) -> dict | None:
        """Load memory content from storage for distillation."""
        # Try to get from HoloMemory first
        try:
            from organs.D_Memory.organs.holo_memory import HoloMemory

            holo = HoloMemory()
            node = holo.get_node(memory_key)
            if node:
                return {"key": node.key, "value": node.value, "importance": node.importance}
        except (ImportError, ModuleNotFoundError, AttributeError, OSError):
            pass

        # Fallback: try to get from LTM tombstone or archive
        try:
            from organs.D_Memory.organs.holo_memory import HoloMemory

            holo = HoloMemory()
            # Check LTM directly
            with holo._get_connection() as conn:
                row = conn.execute(
                    "SELECT key, value, importance FROM ltm_nodes WHERE key = ?", (memory_key,)
                ).fetchone()
                if row:
                    return {"key": row["key"], "value": row["value"], "importance": row["importance"]}
        except (ImportError, ModuleNotFoundError, AttributeError, OSError):
            pass

        return None

    def _extract_patterns(self, memory_content: dict, memory_key: str) -> list[dict]:
        """Extract knowledge patterns from memory content."""
        patterns = []

        try:
            value = memory_content.get("value", "")
            importance = memory_content.get("importance", 0.0)

            # Only distill important memories
            if importance < self._min_importance_threshold:
                return patterns

            # Simple pattern extraction - in production, use more sophisticated methods
            # Extract key phrases, tags, or structural patterns
            if isinstance(value, str) and len(value) > 10:
                # Create a pattern entry
                pattern = {
                    "source_key": memory_key,
                    "importance": importance,
                    "content_hash": hashlib.sha256(value.encode()).hexdigest()[:16],
                    "preview": value[:100] if len(value) > 100 else value,
                    "extracted_at": __import__("time").time(),
                }
                patterns.append(pattern)

        except (AttributeError, TypeError, ValueError) as exc:
            _log.debug("[MemoryExcretionBridge] Pattern extraction failed: %s", exc)

        return patterns

    def _store_distilled_knowledge(
        self, patterns: list[dict], source_key: str, reason: str
    ) -> bool:
        """Store distilled knowledge patterns using DistilledKnowledgeStore."""
        try:
            # Map string reason to DistillationReason enum
            try:
                distillation_reason = DistillationReason(reason)
            except ValueError:
                distillation_reason = DistillationReason.CONSOLIDATION

            stored_count = 0
            for pattern in patterns:
                # 计算质量等级
                quality = self._calculate_quality(pattern)

                # Generate content hash if not present
                content_hash = pattern.get("content_hash", "")
                if not content_hash or not isinstance(content_hash, str):
                    raw_content = pattern.get("preview", "") or str(pattern)
                    content_hash = hashlib.sha256(raw_content.encode()).hexdigest()[:16]

                # Create DistilledPattern
                dp = DistilledPattern(
                    pattern_id="",  # auto-generated
                    source_key=source_key,
                    source_memory_type=pattern.get("memory_type", "unknown"),
                    distillation_reason=distillation_reason,
                    importance=pattern.get("importance", 0.0),
                    content_hash=content_hash,
                    preview=pattern.get("preview", ""),
                    full_content=pattern.get("full_content"),
                    tags=pattern.get("tags", []),
                    quality=quality,
                )

                # Store
                if self._distilled_store.store_pattern(dp):
                    stored_count += 1

                    # 如果质量足够高，尝试回流
                    if self._enable_refback and quality in (KnowledgeQuality.HIGH, KnowledgeQuality.MEDIUM):
                        self._try_refback(dp)

            _log.info(
                "[MemoryExcretionBridge] Stored %d/%d distilled patterns from '%s'",
                stored_count,
                len(patterns),
                source_key,
            )
            return stored_count > 0

        except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
            _log.debug("[MemoryExcretionBridge] DistilledKnowledgeStore unavailable: %s", exc)
            return False

    def _calculate_quality(self, pattern: dict) -> KnowledgeQuality:
        """计算知识质量等级"""
        importance = pattern.get("importance", 0.0)
        if importance >= 0.8:
            return KnowledgeQuality.HIGH
        elif importance >= 0.5:
            return KnowledgeQuality.MEDIUM
        else:
            return KnowledgeQuality.LOW

    def _try_refback(self, pattern: DistilledPattern) -> bool:
        """尝试将知识回流到 D-Memory"""
        if pattern.importance < self._refback_threshold:
            return False

        try:
            holo_memory = self._get_holo_memory()
            if holo_memory:
                refback_key = f"distilled:{pattern.pattern_id}"
                holo_memory.set(
                    key=refback_key,
                    value=pattern.full_content or pattern.preview,
                    memory_type="system_knowledge",
                    importance=pattern.importance * 0.9,
                    tags=["distilled", "refback"] + pattern.tags,
                )

                self._distilled_store.mark_refed_back(pattern.pattern_id, True)
                _log.info(
                    "[MemoryExcretionBridge] Refed back pattern: %s",
                    pattern.pattern_id,
                )
                return True
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.exception(
                "[MemoryExcretionBridge] Failed to refback pattern %s: %s",
                pattern.pattern_id,
                e,
            )
            self._distilled_store.mark_refed_back(pattern.pattern_id, False, str(e))

        return False

    def _get_holo_memory(self) -> object:
        """获取 HoloMemory 实例（用于回流）"""
        try:
            mod = importlib.import_module("organs.D_Memory.organs.holo_memory")
            return mod.HoloMemory.get_instance()
        except (ImportError, ModuleNotFoundError, AttributeError, OSError):
            return None

    def get_distilled_stats(self) -> dict[str, Any]:
        """获取蒸馏知识统计"""
        return self._distilled_store.get_stats()

    def _publish_distillation_event(
        self, patterns: list[dict], memory_key: str, reason: str
    ) -> None:
        """Publish DISTILLATION_COMPLETED event after successful distillation."""
        try:
            from nucleus.Z_Microkernel.organs.event_bus import (
                BosEvent,
                EventType,
                get_event_bus,
            )

            event_bus = get_event_bus()
            if event_bus:
                event = BosEvent(
                    event_type=EventType.DISTILLATION_COMPLETED,
                    source="memory_excretion_bridge",
                    target="memory",
                    payload={
                        "source_memory": memory_key,
                        "reason": reason,
                        "pattern_count": len(patterns),
                        "patterns": patterns[:5],  # Limit payload size
                    },
                )
                event_bus.publish_sync(event)
        except (ImportError, ModuleNotFoundError, AttributeError, OSError):
            pass  # Best-effort

    def enable_distillation(self) -> None:
        """Enable knowledge distillation on memory forgetting."""
        self._distillation_enabled = True
        _log.info("[MemoryExcretionBridge] Distillation enabled")

    def disable_distillation(self) -> None:
        """Disable knowledge distillation on memory forgetting."""
        self._distillation_enabled = False
        _log.info("[MemoryExcretionBridge] Distillation disabled")

    def set_importance_threshold(self, threshold: float) -> None:
        """Set minimum importance threshold for distillation.

        Only memories with importance >= threshold will be distilled.
        """
        self._min_importance_threshold = max(0.0, min(1.0, threshold))
        _log.info(
            "[MemoryExcretionBridge] Importance threshold set to %.2f",
            self._min_importance_threshold,
        )


# Global bridge instance
_bridge_instance = None


def get_memory_excretion_bridge() -> MemoryExcretionBridge:
    """Get the global MemoryExcretionBridge instance."""
    global _bridge_instance
    if _bridge_instance is None:
        _bridge_instance = MemoryExcretionBridge()
    return _bridge_instance
