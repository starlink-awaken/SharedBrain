"""
---
Type: Adapter
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Constraint: "[!!] ISYNAPSE_WORKER_ADAPTER"
Summary: 'EconomySynapseAdapter — bridges EnergyLedger into the unified Synapse bus as ISynapseWorker.'
Tags: ["economy", "synapse", "adapter", "bridge", "eu-ledger"]
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy Synapse Adapter ≡ Module
# 内涵 ≝ {Economy, Synapse, Adapter}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, EconomySynapseAdapter)}
# 功能 ⊢ {Economy_Synapse, Synapse_Adapter, Adapter_Init}
# =============================================================================

# 💰 D-Economy Synapse Adapter — bridges EnergyLedger into the Synapse bus.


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
    from organs.D_Economy.organs.energy_ledger import EnergyLedger
except ImportError:
    try:
        import os
        import sys

        sys.path.insert(0, os.path.join(os.getcwd(), "organs/D-Economy/organs"))
        from energy_ledger import EnergyLedger  # type: ignore[no-redef]
    except ImportError:
        EnergyLedger = None  # type: ignore[assignment,misc]

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]


# ── Supported capabilities ────────────────────────────────────────────────────
_CAPABILITIES = [
    "economy.ledger.consume",   # deduct EU from ledger
    "economy.ledger.report",    # report ledger usage
    "economy.budget.check",     # check current balance
]

_ACTION_MAP = {
    "economy.ledger.consume": "_do_consume",
    "economy.ledger.report":  "_do_report",
    "economy.budget.check":   "_do_budget_check",
}


class EconomySynapseAdapter(ISynapseWorker, BaseMembrane):
    """
    Wraps EnergyLedger as an ISynapseWorker so it can be:
    - Registered in SynapseRegistry
    - Routed via SynapseRouter
    - EU-budget tracked and health-monitored

    Routing table (envelope.payload["action"]):
      economy.ledger.consume  → EnergyLedger.deduct_eu()
      economy.ledger.report   → EnergyLedger.get_balance()
      economy.budget.check    → EnergyLedger.get_balance()
    """

    ADAPTER_ID = "d-economy-adapter"
    COST_CLASS = "low"
    DEFAULT_EU_BUDGET = 500.0

    def __init__(self, ledger: EnergyLedger | None = None, eu_budget: float = DEFAULT_EU_BUDGET):
        BaseMembrane.__init__(self, metadata_path="D-Economy/organs/economy_synapse_adapter.py")
        self._ledger: EnergyLedger | None = ledger
        self._eu_budget = eu_budget
        self._call_count = 0
        self._error_count = 0

    # ── Lazy ledger construction ──────────────────────────────────────────────

    def _get_ledger(self) -> EnergyLedger:
        if self._ledger is None:
            if EnergyLedger is None:
                raise RuntimeError("EnergyLedger is not available in this environment")
            self._ledger = EnergyLedger()
        return self._ledger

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
                f"EconomySynapseAdapter: unknown action '{action}'. "
                f"Supported: {list(_ACTION_MAP)}"
            )
        if envelope.eu_budget > self._eu_budget:
            raise ValueError(
                f"EconomySynapseAdapter: EU budget {envelope.eu_budget} exceeds "
                f"adapter limit {self._eu_budget}"
            )
        return Receipt(
            envelope_id=envelope.id,
            status="ACCEPTED",
            estimated_eu=0.1,
        )

    def heartbeat(self) -> dict[str, Any]:
        """Return adapter health and EU stats."""
        balance: float = 0.0
        health = "healthy"
        try:
            balance = self._get_ledger().get_balance()
        except (AttributeError, RuntimeError, OSError) as exc:
            health = "degraded"
            _log.warning("[EconomySynapseAdapter] ledger unavailable: %s", exc)

        return {
            "agent_id": self.ADAPTER_ID,
            "status": health,
            "domain": "D-Economy",
            "remaining_eu": self._eu_budget,
            "ledger_balance": balance,
            "call_count": self._call_count,
            "error_count": self._error_count,
        }

    # ── Action routing ────────────────────────────────────────────────────────

    def process(self, envelope: MessageEnvelope) -> dict[str, Any]:
        """
        Route envelope to the appropriate EnergyLedger method.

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
        except (TypeError, ValueError, KeyError, RuntimeError) as exc:
            self._error_count += 1
            _log.error("[EconomySynapseAdapter] %s failed: %s", action, exc, exc_info=True)
            return {"status": "error", "message": str(exc), "_receipt_id": receipt.envelope_id}

    # ── Internal handlers ─────────────────────────────────────────────────────

    def _do_consume(self, payload: dict) -> dict[str, Any]:
        agent_id = payload.get("agent_id", "unknown")
        amount = float(payload.get("amount", 1.0))
        operation = payload.get("operation", "INTENT_EXECUTION")
        ref_id = payload.get("ref_id", "")
        result = self._get_ledger().deduct_eu(
            agent_id=agent_id,
            operation=operation,
            ref_id=ref_id,
            amount=amount,
        )
        return {"status": "ok", "consumed": amount, "ledger": result}

    def _do_report(self, payload: dict) -> dict[str, Any]:
        balance = self._get_ledger().get_balance()
        return {"status": "ok", "balance": balance, "domain": "D-Economy"}

    def _do_budget_check(self, payload: dict) -> dict[str, Any]:
        balance = self._get_ledger().get_balance()
        required = float(payload.get("required", 0.0))
        sufficient = balance >= required
        return {
            "status": "ok",
            "balance": balance,
            "required": required,
            "sufficient": sufficient,
        }
