"""
---
Type: Adapter
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: D-Memory/rules/holo_memory_protocol_v1.md
Layer: L3
Constraint: "[!!] ISYNAPSE_WORKER_ADAPTER"
Summary: 'MemorySynapseAdapter — bridges HoloMemory into the unified Synapse bus as ISynapseWorker.'
Tags: ["memory", "synapse", "adapter", "bridge", "holo-memory"]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Memory Synapse Adapter ≡ Module
# 内涵 ≝ {Memory, Synapse, Adapter}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, MemorySynapseAdapter)}
# 功能 ⊢ {Memory_Synapse, Synapse_Adapter, Adapter_Init}
# =============================================================================

# 🧠 D-Memory Synapse Adapter — bridges HoloMemory into the Synapse bus.

from __future__ import annotations

import logging
from typing import Any

_log = logging.getLogger(__name__)

try:
    from nucleus.interfaces.synapse import (
        AgentCard,
        ISynapseWorker,
        MessageEnvelope,
        Receipt,
    )
except ImportError:
    import os
    import sys

    sys.path.insert(0, os.path.join(os.getcwd(), "nucleus/interfaces"))
    from synapse import (  # type: ignore[no-redef]
        AgentCard,
        ISynapseWorker,
        MessageEnvelope,
        Receipt,
    )

try:
    from organs.D_Memory.organs.holo_memory import HoloMemory
except ImportError:
    try:
        import os
        import sys

        sys.path.insert(0, os.path.join(os.getcwd(), "organs/D-Memory/organs"))
        from holo_memory import HoloMemory  # type: ignore[no-redef]
    except ImportError:
        HoloMemory = None  # type: ignore[assignment,misc]


# ── Supported capabilities ────────────────────────────────────────────────────
_CAPABILITIES = [
    "memory.write",             # store a memory node
    "memory.read",              # retrieve by key
    "memory.keyword_search",    # BM25/keyword search
    "memory.semantic_search",   # vector/semantic search
]

_ACTION_MAP = {
    "memory.write":           "_do_write",
    "memory.read":            "_do_read",
    "memory.keyword_search":  "_do_keyword_search",
    "memory.semantic_search": "_do_semantic_search",
}


class MemorySynapseAdapter(ISynapseWorker):
    """
    Wraps HoloMemory as an ISynapseWorker so it can be:
    - Registered in SynapseRegistry
    - Routed via SynapseRouter
    - EU-budget tracked and health-monitored

    Routing table (envelope.payload["action"]):
      memory.write            → HoloMemory.write()
      memory.read             → HoloMemory.read()
      memory.keyword_search   → HoloMemory.keyword_search()
      memory.semantic_search  → HoloMemory.semantic_search()
    """

    ADAPTER_ID = "d-memory-adapter"
    COST_CLASS = "medium"
    DEFAULT_EU_BUDGET = 200.0

    def __init__(self, memory: HoloMemory | None = None, eu_budget: float = DEFAULT_EU_BUDGET):
        self._memory: HoloMemory | None = memory
        self._eu_budget = eu_budget
        self._call_count = 0
        self._error_count = 0

    # ── Lazy memory construction ──────────────────────────────────────────────

    def _get_memory(self) -> HoloMemory:
        if self._memory is None:
            if HoloMemory is None:
                raise RuntimeError("HoloMemory is not available in this environment")
            self._memory = HoloMemory()
        return self._memory

    # ── ISynapseWorker contract ───────────────────────────────────────────────

    def describe(self) -> AgentCard:
        """Return capability card for Synapse routing."""
        return AgentCard(
            capabilities=_CAPABILITIES,
            cost_class=self.COST_CLASS,
            mode="active",
            max_eu_budget=self._eu_budget,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        """
        Validate and accept an envelope.

        Raises:
            ValueError: if the requested action is unsupported or EU budget
                        exceeds this adapter's remaining budget.
        """
        action = envelope.payload.get("action", "")
        if action not in _ACTION_MAP:
            raise ValueError(
                f"MemorySynapseAdapter: unknown action '{action}'. "
                f"Supported: {list(_ACTION_MAP)}"
            )
        if envelope.eu_budget > self._eu_budget:
            raise ValueError(
                f"MemorySynapseAdapter: EU budget {envelope.eu_budget} exceeds "
                f"adapter limit {self._eu_budget}"
            )
        return Receipt(
            envelope_id=envelope.id,
            status="ACCEPTED",
            estimated_eu=0.5,
        )

    def heartbeat(self) -> dict[str, Any]:
        """Return adapter health status."""
        health = "healthy"
        try:
            # Probe the memory store with a no-op read
            self._get_memory().read("__heartbeat_probe__")
        except Exception as exc:  # noqa: BLE001 — probe must catch all errors
            health = "degraded"
            _log.warning("[MemorySynapseAdapter] memory unavailable: %s", exc)

        return {
            "agent_id": self.ADAPTER_ID,
            "status": health,
            "domain": "D-Memory",
            "remaining_eu": self._eu_budget,
            "call_count": self._call_count,
            "error_count": self._error_count,
        }

    # ── Action routing ────────────────────────────────────────────────────────

    def process(self, envelope: MessageEnvelope) -> dict[str, Any]:
        """
        Route envelope to the appropriate HoloMemory method.

        Returns a result dict with at minimum {"status": "ok"|"error"}.
        """
        receipt = self.accept(envelope)  # validate first
        action = envelope.payload.get("action", "")
        handler_name = _ACTION_MAP[action]
        handler = getattr(self, handler_name)
        self._call_count += 1
        try:
            result = handler(envelope.payload)
            result["_receipt_id"] = receipt.envelope_id
            return result
        except (TypeError, ValueError, AttributeError, RuntimeError) as exc:
            self._error_count += 1
            _log.error("[MemorySynapseAdapter] %s failed: %s", action, exc)
            return {"status": "error", "message": str(exc), "_receipt_id": receipt.envelope_id}

    # ── Internal handlers ─────────────────────────────────────────────────────

    def _do_write(self, payload: dict) -> dict[str, Any]:
        key = payload.get("key", "")
        value = payload.get("value", "")
        importance = float(payload.get("importance", 0.5))
        tags = payload.get("tags", [])
        self._get_memory().write(key=key, value=value, importance=importance, tags=tags)
        return {"status": "ok", "key": key, "action": "memory.write"}

    def _do_read(self, payload: dict) -> dict[str, Any]:
        key = payload.get("key", "")
        value = self._get_memory().read(key)
        return {"status": "ok", "key": key, "value": value, "found": value is not None}

    def _do_keyword_search(self, payload: dict) -> dict[str, Any]:
        query = payload.get("query", "")
        limit = int(payload.get("limit", 5))
        results = self._get_memory().keyword_search(query=query, limit=limit)
        return {"status": "ok", "query": query, "results": results, "count": len(results)}

    def _do_semantic_search(self, payload: dict) -> dict[str, Any]:
        query = payload.get("query", "")
        limit = int(payload.get("limit", 5))
        results = self._get_memory().semantic_search(query=query, limit=limit)
        return {"status": "ok", "query": query, "results": results, "count": len(results)}
