from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: Meta-Protocol BOS-URI registration seam.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Uri Registrar ≡ Module
# 内涵 ≝ {Uri, Registrar}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, UriRegistrar)}
# 功能 ⊢ {Uri_Registrar, Init_Uri, Validate_Registrar}
# =============================================================================



import importlib
import logging
from typing import Any

_log = logging.getLogger(__name__)


def register_meta_protocol_routes(router: Any) -> None:
    """Attach Meta-Protocol cognitive operation handlers to a router-like object."""

    # Operation class name mapping: op_id -> class_name
    OP_CLASS_MAP = {
        "1": "FutureLookbackOperation",
        "2": "MultiPerspectiveOperation",
        "3": "CounterfactualTestOperation",
        "4": "CloseLoopValidationOperation",
        "5": "ProcessAuditOperation",
        "6": "SelfEvolutionOperation",
        "7": "KnowledgeFirstOperation",
    }

    async def _meta_op_handler(uri: str, params: dict | None = None) -> Any:
        """Handler for meta-protocol cognitive operations."""
        try:
            # Parse BOS URI: bos://meta/op1 or bos://meta/op7 etc.
            parts = uri.split("://")[1].split("/") if "://" in uri else []
            if len(parts) < 2 or parts[0] != "meta":
                return {"status": "error", "message": "Invalid meta-protocol URI"}

            op_id = parts[1]  # e.g., "op1", "op2", etc.

            # Extract numeric ID from "op1", "op2", etc.
            op_num = op_id.replace("op", "") if op_id.startswith("op") else op_id

            # Determine module name based on operation
            if op_num == "1":
                op_module_name = (
                    "nucleus.Z_Microkernel.organs.meta_protocol.operations.op1_future_lookback"
                )
            elif op_num == "7":
                op_module_name = (
                    "nucleus.Z_Microkernel.organs.meta_protocol.operations.op7_knowledge_first"
                )
            else:
                # op2, op3, op5, op6 follow pattern: op{num}_{descriptor}
                op_module_name = f"nucleus.Z_Microkernel.organs.meta_protocol.operations.op{op_num}_multi_perspective"
                if op_num == "3":
                    op_module_name = "nucleus.Z_Microkernel.organs.meta_protocol.operations.op3_counterfactual_test"
                elif op_num == "5":
                    op_module_name = (
                        "nucleus.Z_Microkernel.organs.meta_protocol.operations.op5_process_audit"
                    )
                elif op_num == "6":
                    op_module_name = (
                        "nucleus.Z_Microkernel.organs.meta_protocol.operations.op6_self_evolution"
                    )

            op_module = importlib.import_module(op_module_name)

            # Get the operation class from mapping
            op_class_name = OP_CLASS_MAP.get(op_num)
            if not op_class_name:
                return {
                    "status": "error",
                    "message": f"Operation {op_id} not found in class mapping",
                }

            op_class = getattr(op_module, op_class_name, None)
            if op_class is None:
                return {
                    "status": "error",
                    "message": f"Operation class {op_class_name} not found in module",
                }

            # Execute the operation
            operation = op_class(config=None)
            decision = params.get("decision") if params else None
            timepoint = params.get("timepoint", "3 years later") if params else "3 years later"
            context = params.get("context") if params else None

            if not decision:
                return {"status": "error", "message": "Missing required parameter: decision"}

            result = operation.execute(decision, timepoint, context)

            return {
                "status": "ok",
                "result": {
                    "success": result.success,
                    "output_data": result.output_data,
                    "transparency": {
                        "confidence_level": result.transparency.confidence_level,
                        "assumptions_count": len(result.transparency.assumptions_made),
                    },
                    "execution_time_ms": result.execution_time_ms,
                },
            }

        except (ImportError, AttributeError, RuntimeError, ValueError, TypeError) as exc:
            _log.error("[MetaProtocol] Operation failed: %s", exc)
            return {"status": "error", "message": f"Meta-protocol operation error: {exc}"}

    # Register meta-protocol routes
    router.register("meta", "op1", _meta_op_handler)
    router.register("meta", "op2", _meta_op_handler)
    router.register("meta", "op3", _meta_op_handler)
    router.register("meta", "op5", _meta_op_handler)
    router.register("meta", "op6", _meta_op_handler)
    router.register("meta", "op7", _meta_op_handler)
    _log.info("[*] Meta-Protocol cognitive operations registered")
