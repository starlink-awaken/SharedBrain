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
# Llm Synapse Adapter ≡ Module
# 内涵 ≝ {Llm, Synapse, Adapter}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LlmSynapseAdapter)}
# 功能 ⊢ {Llm_Synapse, Synapse_Adapter, Adapter_Init}
# =============================================================================

"""
---
Type: Adapter
Status: Active
Layer: L2
Summary: LLM synapse adapter providing stub ISynapseWorker implementation for LLM backends
Owner: bos-core
Version: 1.0.0
---
LLMSynapseAdapter — stub ISynapseWorker implementation for LLM backends."""

import sys
import time
from pathlib import Path

# Resolve synapse interface from nucleus.interfaces or local path
_INTERFACES = Path(__file__).parents[3] / "interfaces"
if str(_INTERFACES) not in sys.path:
    sys.path.insert(0, str(_INTERFACES))

try:
    from nucleus.interfaces.synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt
except ImportError:
    from synapse import AgentCard, ISynapseWorker, MessageEnvelope, Receipt  # type: ignore

class LLMSynapseAdapter(ISynapseWorker):
    """Minimal LLM synapse adapter satisfying ISynapseWorker contract."""

    def __init__(self, eu_budget: float = 100.0, model: str = "stub") -> None:
        self._eu_budget = eu_budget
        self._model = model

    # ── ISynapseWorker ────────────────────────────────────────────────────────

    def describe(self) -> AgentCard:
        return AgentCard(
            capabilities=["llm.chat", "llm.complete", "llm.embed"],
            cost_class="medium",
            mode="active",
            max_eu_budget=self._eu_budget,
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        eu_requested = getattr(envelope, "eu_budget", 0.0) or 0.0
        if eu_requested > self._eu_budget:
            raise ValueError(
                f"Insufficient EU: requested {eu_requested}, available {self._eu_budget}"
            )
        return Receipt(
            envelope_id=envelope.id,
            status="ACCEPTED",
            timestamp=time.time(),
            estimated_eu=eu_requested,
        )

    def heartbeat(self) -> dict:
        return {
            "health": "healthy",
            "remaining_eu": self._eu_budget,
            "model": self._model,
            "timestamp": time.time(),
        }

    def process(self, envelope: MessageEnvelope) -> MessageEnvelope:
        """Return a RESULT envelope in mock/stub mode."""
        payload = getattr(envelope, "payload", {}) or {}
        prompt = payload.get("prompt", "")
        return MessageEnvelope(
            source="llm-synapse",
            target=envelope.source,
            type="RESULT",
            payload={"response": f"[LLM stub] echo: {prompt}"},
            eu_budget=0.0,
        )

def create_llm_synapse(eu_budget: float = 100.0, model: str = "stub") -> LLMSynapseAdapter:
    """Factory helper for LLMSynapseAdapter."""
    return LLMSynapseAdapter(eu_budget=eu_budget, model=model)
