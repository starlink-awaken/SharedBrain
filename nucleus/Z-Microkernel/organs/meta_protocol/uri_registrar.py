"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: Meta-Protocol BOS-URI registration seam.
---
"""
from __future__ import annotations

import importlib
import logging
from typing import Any

_log = logging.getLogger(__name__)


def register_meta_protocol_routes(router: Any) -> None:
    """Attach Meta-Protocol cognitive operation handlers to a router-like object."""

    async def _meta_op_handler(uri: str, params: dict | None = None) -> Any:
        """Handler for meta-protocol cognitive operations."""
        try:
            # Parse BOS URI: bos://meta/op1 or bos://meta/op7 etc.
            parts = uri.split("://")[1].split("/") if "://" in uri else []
            if len(parts) < 2 or parts[0] != "meta":
                return {"status": "error", "message": "Invalid meta-protocol URI"}

            op_name = parts[1]

            # Import the operation module
            op_module_name = f"nucleus.Z_Microkernel.organs.meta_protocol.operations.op{op_name}_future_lookback"
            op_module = importlib.import_module(op_module_name)

            # Get the operation class (pattern: op1 -> Op1FutureLookbackOperation or FutureLookbackOperation)
            op_class = getattr(op_module, "FutureLookbackOperation", None)
            if op_class is None:
                op_class = getattr(op_module, f"{op_name.upper()}FutureLookbackOperation", None)

            if op_class is None:
                return {"status": "error", "message": f"Operation {op_name} not found"}

            # Execute the operation
            operation = op_class()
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
                }
            }

        except (ImportError, AttributeError, RuntimeError, ValueError, TypeError) as exc:
            _log.error("[MetaProtocol] Operation failed: %s", exc)
            return {"status": "error", "message": f"Meta-protocol operation error: {exc}"}

    # Register meta-protocol routes
    router.register("meta", "op1", _meta_op_handler)
    router.register("meta", "op7", _meta_op_handler)
    _log.info("[*] Meta-Protocol cognitive operations registered")
