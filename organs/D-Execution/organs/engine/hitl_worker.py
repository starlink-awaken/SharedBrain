import logging
import os
import sys
from typing import Any

from agent_daemon_base import AgentDaemonBase
from synapse import AgentCard as SynapseAgentCard
from synapse import ISynapseWorker, MessageEnvelope, Receipt

"""
---
Type: Worker
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: "Human-In-The-Loop (HITL) Worker implementing Universal Synapse Architecture"
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Hitl Worker ≡ Worker
# 内涵 ≝ {Hitl, Worker}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, HitlWorker)}
# 功能 ⊢ {Hitl_Worker, Init_Hitl, Validate_Worker}
# =============================================================================


_log = logging.getLogger(__name__)
BOS_ROOT = os.environ.get("BOS_ROOT", os.getcwd())

# Inject paths
BOS_ROOT = os.environ.get("BOS_ROOT", os.getcwd())
sys.path.append(os.path.join(BOS_ROOT, "nucleus/interfaces"))
sys.path.append(os.path.join(BOS_ROOT, "nucleus/Z-Microkernel/organs"))
sys.path.append(os.path.join(BOS_ROOT, "organs/D-Execution/organs/engine"))

_log = logging.getLogger(__name__)


# Import synapse registry
try:
    from synapse_registry import get_synapse_registry

    HAS_SYNAPSE_REGISTRY = True
except ImportError:
    HAS_SYNAPSE_REGISTRY = False


class HitlWorker(AgentDaemonBase, ISynapseWorker):
    def __init__(self, agent_id: str, persona: str, capabilities: list[str]):
        super().__init__(
            agent_id=agent_id,
            persona=persona,
            capabilities=capabilities,
            heartbeat_interval=10.0,
            poll_interval=2.0,
        )
        self.synapse_id = None
        self._register_with_registry()

    def describe(self) -> SynapseAgentCard:
        return SynapseAgentCard(
            capabilities=self.capabilities, cost_class="high", mode="active", max_eu_budget=100.0
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        if envelope.eu_budget > self.describe().max_eu_budget:
            raise ValueError("EU budget exceeds maximum allowed for this worker.")
        if hasattr(self, "current_eu") and self.current_eu < envelope.eu_budget:
            raise ValueError(f"Insufficient EU. Need {envelope.eu_budget}, have {self.current_eu}")
        return Receipt(envelope_id=envelope.id)

    def heartbeat(self) -> dict[str, Any]:
        return {"load": self.current_load, "health": "healthy", "remaining_eu": 100.0}

    def _register_with_registry(self):
        """Register with SynapseRegistry for dynamic discovery"""
        if not HAS_SYNAPSE_REGISTRY:
            return
        try:
            registry = get_synapse_registry()
            self.synapse_id = registry.register(self)
            _log.info("✅ HitlWorker registered with SynapseRegistry: {self.synapse_id}")
        except (TypeError, ValueError, AttributeError):
            _log.info("⚠️ Failed to register with SynapseRegistry: {e}")
            self.synapse_id = None

    def _unregister_from_registry(self):
        """Unregister from SynapseRegistry"""
        if not HAS_SYNAPSE_REGISTRY or not self.synapse_id:
            return
        try:
            registry = get_synapse_registry()
            registry.unregister(self.synapse_id)
            _log.info("✅ HitlWorker unregistered from SynapseRegistry")
        except (TypeError, ValueError, AttributeError):
            _log.info("⚠️ Failed to unregister from SynapseRegistry: {e}")

    def process_task(self, task_payload: dict[str, Any]) -> dict[str, Any]:
        """
        Process task by asking human for input.
        """
        _log.info("\n🔔 [HITL Alert] {self.agent_id} requires human intervention!")

        task_payload.get("content", str(task_payload))
        task_payload.get("summary", "No summary provided")

        _log.info("Task Summary: {summary}")
        _log.info("Task Details: {prompt}")
        _log.info("Please provide your input (or type 'reject' to fail the task):")

        try:
            # In a real system, this might be an HTTP API or a Slack bot.
            # For this MVP, we use standard input.
            user_input = input("> ")

            if user_input.strip().lower() == "reject":
                return {
                    "status": "FAILED",
                    "error": "Human rejected the task.",
                    "worker_type": "HitlWorker",
                }

            return {
                "status": "SUCCESS",
                "result": user_input,
                "worker_type": "HitlWorker",
                "handover": {"content": user_input, "summary": "Human Input Provided"},
            }
        except (TypeError, ValueError, AttributeError) as e:
            _log.info("❌ [{self.agent_id}] Error getting human input: {e}")
            return {"status": "ERROR", "error": str(e), "worker_type": "HitlWorker"}

    def _execute_task_in_sandbox(self, payload, msg_id, summary):
        """Override to bypass file sandbox for HITL worker."""
        import time

        start_t = time.time()
        result = self.process_task(payload)
        return result, (time.time() - start_t) * 1000

    def shutdown(self):
        """Override shutdown to cleanup registry"""
        self._unregister_from_registry()
        super().shutdown()


if __name__ == "__main__":
    worker = HitlWorker(
        agent_id="hitl_gate_01",
        persona="You are a human-in-the-loop gateway.",
        capabilities=["human.approval", "human.input"],
    )
    _log.info("🚀 Starting HitlWorker: {worker.agent_id}")
    try:
        worker.run()
    except KeyboardInterrupt:
        _log.info("\nWorker stopped.")
    finally:
        worker.shutdown()
    _log.info("🚀 Starting HitlWorker: {worker.agent_id}")
    try:
        worker.run()
    except KeyboardInterrupt:
        _log.info("\nWorker stopped.")
