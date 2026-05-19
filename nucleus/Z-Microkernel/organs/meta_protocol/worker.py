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
# Worker ≡ Worker
# 内涵 ≝ {Worker}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Worker)}
# 功能 ⊢ {Init_Worker, Execute_Worker, Validate_Worker}
# =============================================================================

"""
---
Type: Worker
Status: OPTIONAL
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "MetaProtocolWorker - optional ISynapseWorker wrapper for BOS-URI access"
---

Meta-Protocol Worker Wrapper

Optional ISynapseWorker implementation that wraps MetaProtocolService
for BOS-URI access. Only needed when external agents require URI-based access.
"""

import logging
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

from nucleus.Z_Microkernel.organs.meta_protocol.contracts import AgentCard as _BaseAgentCard
from nucleus.Z_Microkernel.organs.meta_protocol.contracts import ISynapseWorker, MessageEnvelope
from nucleus.Z_Microkernel.organs.meta_protocol.contracts import Receipt as _BaseReceipt
from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService


@dataclass
class AgentCard(_BaseAgentCard):
    """Extended AgentCard with meta-protocol metadata."""

    agent_id: str = ""
    agent_name: str = ""
    version: str = "2.0.0"
    metadata: dict = field(default_factory=dict)


@dataclass
class Receipt(_BaseReceipt):
    """Extended Receipt with result payload and metadata."""

    receipt_id: str = ""
    result: Any = None
    error: str | None = None
    metadata: dict = field(default_factory=dict)


_log = logging.getLogger(__name__)


class MetaProtocolWorker(ISynapseWorker):
    """Meta-Protocol Worker wrapper.

    Lightweight wrapper that delegates to MetaProtocolService for actual
    cognitive operations. Provides BOS-URI access capability.
    """

    def __init__(self):
        """Initialize the worker wrapper."""
        # Delegate to core service
        self.service = MetaProtocolService.get_instance()
        self.config = self.service.config
        _log.info("MetaProtocolWorker initialized")

    def describe(self) -> AgentCard:
        """Return capability description.

        Returns:
            AgentCard: Agent capabilities and metadata
        """
        return AgentCard(
            agent_id="meta-protocol-engine",
            agent_name="Meta-Protocol Engine",
            version=self.config.get("version", "2.0.0"),
            capabilities=[
                "meta.op1.future_lookback",
                "meta.op2.multi_perspective",
                "meta.op3.counterfactual",
                "meta.op4.close_loop",
                "meta.op5.process_audit",
                "meta.op6.self_evolution",
                "meta.op7.knowledge_first",
            ],
            cost_class="low",
            mode="active",
            metadata={
                "compatible_with": self.config.get("compatible_with", ["2.x"]),
                "perspectives": [p.get("id") for p in self.config.get("perspectives", [])],
                "scenarios": [s.get("id") for s in self.config.get("scenarios", [])],
                "mode": "delegation",
                "cost_class": "low",
            },
        )

    def accept(self, envelope: MessageEnvelope) -> Receipt:
        """Accept and process message.

        Args:
            envelope: Message envelope with capability and payload

        Returns:
            Receipt: Execution receipt with results
        """
        start_time = time.time()
        receipt_id = str(uuid.uuid4())

        try:
            # Extract capability and payload
            capability = envelope.payload.get("capability", "")

            _log.info(f"MetaProtocolWorker accepting: {capability}")

            # Route to appropriate operation
            result = self._route_to_operation(capability, envelope.payload)

            # Calculate execution time
            execution_time = (time.time() - start_time) * 1000

            # Calculate EU cost
            eu_cost = self._calculate_eu_cost(capability, execution_time)

            return Receipt(
                receipt_id=receipt_id,
                envelope_id=envelope.id if hasattr(envelope, "id") else receipt_id,
                status="ACCEPTED",
                result=result.output_data if result.success else None,
                error=result.error if not result.success else None,
                timestamp=time.time(),
                metadata={
                    "execution_time_ms": execution_time,
                    "operation": capability,
                    "success": result.success,
                    "confidence_level": result.transparency.confidence_level,
                },
                estimated_eu=eu_cost,
            )

        except Exception as e:  # noqa: BLE001
            _log.error(f"MetaProtocolWorker failed: {e}")
            execution_time = (time.time() - start_time) * 1000
            return Receipt(
                receipt_id=receipt_id,
                envelope_id=envelope.id if hasattr(envelope, "id") else receipt_id,
                status="REJECTED",
                error=str(e),
                timestamp=time.time(),
                metadata={
                    "operation": envelope.payload.get("capability", "unknown"),
                    "execution_time_ms": execution_time,
                },
            )

    def heartbeat(self) -> dict[str, Any]:
        """Health check.

        Returns:
            Dict: Health status information
        """
        return {
            "status": "healthy",
            "service_mode": "delegation",
            "operations_available": 7,
            "config_loaded": self.config is not None,
            "version": self.config.get("version", "unknown"),
        }

    def _route_to_operation(self, capability: str, payload: dict) -> Any:
        """Route capability to specific operation.

        Args:
            capability: Capability name
            payload: Request payload

        Returns:
            CognitiveResult from the operation
        """
        routing_map = {
            "meta.op1.future_lookback": self.service.op1_future_lookback,
            "meta.op2.multi_perspective": self.service.op2_multi_perspective_analysis,
            "meta.op3.counterfactual": self.service.op3_counterfactual_test,
            "meta.op4.close_loop": self.service.op4_close_loop_validation,
            "meta.op5.process_audit": self.service.op5_process_audit,
            "meta.op6.self_evolution": self.service.op6_self_evolution,
            "meta.op7.knowledge_first": self.service.op7_knowledge_first,
        }

        handler = routing_map.get(capability)
        if not handler:
            raise ValueError(f"Unknown capability: {capability}")

        # Extract operation-specific parameters from payload
        # Remove 'capability' key as it's not needed by operations
        operation_params = {k: v for k, v in payload.items() if k != "capability"}

        # Delegate to service handler
        return handler(**operation_params)

    def _calculate_eu_cost(self, capability: str, execution_time_ms: float) -> float:
        """Calculate EU budget consumption.

        Args:
            capability: Capability name
            execution_time_ms: Execution time in milliseconds

        Returns:
            float: EU cost
        """
        # Base costs for each operation
        base_costs = {
            "meta.op1.future_lookback": 10.0,
            "meta.op2.multi_perspective": 15.0,
            "meta.op3.counterfactual": 12.0,
            "meta.op4.close_loop": 8.0,
            "meta.op5.process_audit": 6.0,
            "meta.op6.self_evolution": 20.0,
            "meta.op7.knowledge_first": 5.0,
        }

        base_cost = base_costs.get(capability, 10.0)
        time_cost = execution_time_ms / 1000.0  # 1 EU per second

        return base_cost + time_cost
