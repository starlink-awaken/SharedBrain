from __future__ import annotations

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


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Llm Synapse Adapter ≡ Module
# 内涵 ≝ {Llm, Synapse, Adapter}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LlmSynapseAdapter)}
# 功能 ⊢ {Llm_Synapse, Synapse_Adapter, Adapter_Init}
# =============================================================================
import inspect
import logging
import threading
from typing import Any

from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle
from nucleus.Z_Microkernel.organs.async_utils import run_sync
from nucleus.Z_Spore.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt

_log = logging.getLogger(__name__)


class LLMSynapseAdapter(ISynapseWorker):
    """
    Wraps the InferenceOracle as an ISynapseWorker.

    This allows LLM capability to be:
    - Registered in SynapseRegistry
    - Routed via SynapseRouter (with circuit breaker)
    - EU-budget tracked
    - Health-monitored via heartbeat
    """

    DEFAULT_EU_BUDGET = 200.0
    COST_PER_CALL = 1.0  # EU units per LLM call

    def __init__(self, model_name: str | None = None, eu_budget: float = DEFAULT_EU_BUDGET):
        self._oracle = InferenceOracle.get_instance()
        self.model_name = model_name or "default"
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
        is_mock = getattr(self, "is_mock", False)
        capabilities = ["llm.chat", "llm.mock"] if is_mock else ["llm.chat", "llm.embed"]
        return AgentCard(
            capabilities=capabilities,
            cost_class="low" if is_mock else "high",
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
            "agent_id": f"llm-synapse-{self.model_name}",
            "status": "healthy",
            "current_load": 0.0,
            "active_tasks": 0,
            "remaining_eu": self._eu_remaining,
            "is_mock": False,
            "model": self.model_name,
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
            res = self._oracle.infer(prompt=prompt, context=context)
            if inspect.isawaitable(res):
                res = run_sync(res)
            if res.get("status") != "success":
                raise RuntimeError(res.get("message"))

            self._call_count += 1
            self._deduct_eu(self.COST_PER_CALL)

            # Map back to legacy response format
            result = {
                "response": res.get("content"),
                "model": res.get("model", self.model_name),
                "usage": res.get("usage", {}),
            }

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
                payload={"error": str(e), "model": self.model_name},
                eu_budget=0.0,
            )


def create_llm_synapse(
    model_name: str | None = None, eu_budget: float = 200.0
) -> LLMSynapseAdapter:
    """Factory function: create and return an LLMSynapseAdapter."""
    return LLMSynapseAdapter(model_name=model_name, eu_budget=eu_budget)
