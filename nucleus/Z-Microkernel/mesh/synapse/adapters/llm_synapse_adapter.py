"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md
Layer: L2
Constraint: "[!!] LLM_SYNAPSE_BRIDGE"
Summary: 'Adapter wrapping StandardAdapter (LLM) as ISynapseWorker for unified Synapse routing.'
Tags: ["llm", "synapse", "adapter", "bridge"]
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Llm Synapse Adapter ≡ Module
# 内涵 ≝ {Llm, Synapse, Adapter}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LlmSynapseAdapter)}
# 功能 ⊢ {Llm_Synapse, Synapse_Adapter, Adapter_Init}
# =============================================================================
# 🔌 LLM Synapse Adapter — bridges LLM capability into the Synapse bus
import importlib
import logging
import threading
from typing import Any

_log = logging.getLogger(__name__)

from nucleus.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt


def _load_standard_adapter_class() -> Any:
    """Resolve the canonical StandardAdapter implementation lazily."""
    for module_name in (
        "nucleus.Z_Spore.engine.llm_adapter",
        "organs.D_Execution.organs.engine.llm_adapter",
    ):
        try:
            module = importlib.import_module(module_name)
            return module.StandardAdapter
        except (ImportError, AttributeError):
            continue
    raise ImportError("StandardAdapter is unavailable")


class LLMSynapseAdapter(ISynapseWorker):
    """
    Wraps the StandardAdapter (OpenAI-compatible LLM) as an ISynapseWorker.

    This allows LLM capability to be:
    - Registered in SynapseRegistry
    - Routed via SynapseRouter (with circuit breaker)
    - EU-budget tracked
    - Health-monitored via heartbeat

    Capabilities exposed:
      - llm.chat        : single-turn chat completion
      - llm.embed       : text embeddings (if provider supports)
      - llm.mock        : always available in mock mode
    """

    DEFAULT_EU_BUDGET = 200.0
    COST_PER_CALL = 1.0  # EU units per LLM call

    def __init__(self, model_name: str | None = None, eu_budget: float = DEFAULT_EU_BUDGET):
        StandardAdapter = _load_standard_adapter_class()
        self._adapter = StandardAdapter(model_name=model_name)
        self._eu_remaining = eu_budget
        self._eu_lock = threading.Lock()
        self._call_count = 0
        self._error_count = 0

    # ── ISynapseWorker contract ───────────────────────────────────────────────

    def _deduct_eu(self, cost: float) -> bool:
        """原子化扣减 EU，返回 True 表示成功，False 表示余额不足。"""
        with self._eu_lock:
            if self._eu_remaining < cost:
                return False
            self._eu_remaining -= cost
            return True

    def describe(self) -> AgentCard:
        capabilities = (
            ["llm.chat", "llm.mock"] if self._adapter.is_mock else ["llm.chat", "llm.embed"]
        )
        return AgentCard(
            capabilities=capabilities,
            cost_class="high" if not self._adapter.is_mock else "low",
            mode="active",
            max_eu_budget=self._eu_remaining,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        if envelope.eu_budget > self._eu_remaining:
            raise ValueError(
                f"Insufficient EU for LLM call. Need {envelope.eu_budget}, "
                f"have {self._eu_remaining}"
            )
        return Receipt(envelope_id=envelope.id, estimated_eu=self.COST_PER_CALL)

    def heartbeat(self) -> dict[str, Any]:
        return {
            "agent_id": f"llm-synapse-{self._adapter.model_name}",
            "health": "healthy",
            "remaining_eu": self._eu_remaining,
            "load": 0,
            "is_mock": self._adapter.is_mock,
            "model": self._adapter.model_name,
            "call_count": self._call_count,
            "error_count": self._error_count,
        }

    # ── Execution ─────────────────────────────────────────────────────────────

    def process(self, envelope: MessageEnvelope) -> MessageEnvelope:
        """
        Process a MessageEnvelope with LLM capability.
        Expects envelope.payload = {"prompt": str, "context": list | None}
        Returns result envelope with {"response": str, "model": str, "usage": dict}
        """
        self.accept(envelope)  # EU check — raises ValueError if budget exceeded
        prompt = envelope.payload.get("prompt", "")
        context = envelope.payload.get("context")

        try:
            result = self._adapter.chat(prompt=prompt, context=context)
            self._call_count += 1
            self._deduct_eu(self.COST_PER_CALL)
            return MessageEnvelope(
                source="llm-synapse",
                target=envelope.source,
                type="RESULT",
                payload=result,
                eu_budget=0.0,
            )
        except Exception as e:  # noqa: BLE001
            self._error_count += 1
            _log.error(f"LLMSynapseAdapter error: {e}")
            return MessageEnvelope(
                source="llm-synapse",
                target=envelope.source,
                type="ERROR",
                payload={"error": str(e), "model": self._adapter.model_name},
                eu_budget=0.0,
            )


def create_llm_synapse(
    model_name: str | None = None, eu_budget: float = 200.0
) -> LLMSynapseAdapter:
    """Factory function: create and return an LLMSynapseAdapter."""
    return LLMSynapseAdapter(model_name=model_name, eu_budget=eu_budget)
