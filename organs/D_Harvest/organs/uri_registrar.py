# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
"""
D-Harvest URI Registrar — bos://harvest/* route registration.
"""

from __future__ import annotations

import importlib
import logging
from typing import Any

from nucleus.interfaces.bos_uri import BOSUri

_log = logging.getLogger(__name__)


def register_harvest_routes(router: Any) -> None:
    """Register D-Harvest endpoints in URIRouter."""

    async def _orchestrator_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://harvest/pipeline/* actions."""
        try:
            mod = importlib.import_module("organs.D_Harvest.orchestrator")
            orchestrator = mod.create_orchestrator()
            parsed = BOSUri.parse(uri)
            p = params or {}

            if parsed.action == "run":
                result = await orchestrator.run_pipeline(p.get("sources", []))
                return {"status": "success", "result": result}
            if parsed.action == "status":
                return {"status": "success", "pipeline": "idle"}
            return {"status": "error", "detail": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest pipeline handler error")
            return {"status": "error", "detail": str(exc)}

    async def _source_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://harvest/source/* actions."""
        _ = params  # Reserved for future use
        try:
            importlib.import_module("organs.D_Harvest.cli")
            parsed = BOSUri.parse(uri)

            if parsed.action == "list":
                return {"status": "success", "sources": []}
            if parsed.action == "health":
                return {"status": "success", "healthy": True}
            return {"status": "error", "detail": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest source handler error")
            return {"status": "error", "detail": str(exc)}

    async def _factgraph_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://harvest/factgraph/* actions."""
        try:
            importlib.import_module("organs.D_Harvest.organs.factgraph_importer")
            parsed = BOSUri.parse(uri)
            p = params or {}

            if parsed.action == "import":
                triples = p.get("triples", [])
                return {"status": "success", "imported": len(triples)}
            if parsed.action == "stats":
                return {"status": "success", "stats": {}}
            return {"status": "error", "detail": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest factgraph handler error")
            return {"status": "error", "detail": str(exc)}

    async def _evolution_handler(uri: str, params: dict | None = None) -> Any:
        """Handle bos://harvest/evolution/* actions - activates EvolutionBridge."""
        try:
            from organs.D_Harvest.organs.evolution_bridge import (
                HarvestEvolutionBridge,
                HarvestFinding,
            )

            parsed = BOSUri.parse(uri)
            p = params or {}

            if parsed.action == "ingest":
                # Ingest a single finding into EvolutionBridge
                finding_data = p.get("finding")
                if not finding_data:
                    return {"status": "error", "detail": "Missing 'finding' parameter"}

                finding = HarvestFinding(
                    finding_id=finding_data.get("finding_id", "unknown"),
                    source=finding_data.get("source", "unknown"),
                    fact_type=finding_data.get("fact_type", "pattern"),
                    subject=finding_data.get("subject", ""),
                    predicate=finding_data.get("predicate", ""),
                    obj=finding_data.get("obj", ""),
                    confidence=finding_data.get("confidence", 0.5),
                )

                bridge = HarvestEvolutionBridge()
                proposal = bridge.ingest_finding(finding)

                if proposal:
                    # EvolutionBridge successfully created proposal (confidence >= 0.6)
                    # The proposal can be retrieved via bridge.get_proposal()
                    # Future integration with EvolutionForge can consume these proposals
                    return {
                        "status": "success",
                        "proposal_id": proposal.proposal_id,
                        "proposal_type": proposal.proposal_type,
                        "confidence": finding.confidence,
                        "message": "Finding evolved to proposal",
                    }
                else:
                    return {
                        "status": "accepted",
                        "message": "Finding below threshold, stored but no proposal created",
                        "confidence": finding.confidence,
                    }

            if parsed.action == "batch":
                # Batch ingest multiple findings
                findings_data = p.get("findings", [])
                findings = [
                    HarvestFinding(
                        finding_id=f.get("finding_id", f"batch-{i}"),
                        source=f.get("source", "batch"),
                        fact_type=f.get("fact_type", "pattern"),
                        subject=f.get("subject", ""),
                        predicate=f.get("predicate", ""),
                        obj=f.get("obj", ""),
                        confidence=f.get("confidence", 0.5),
                    )
                    for i, f in enumerate(findings_data)
                ]

                bridge = HarvestEvolutionBridge()
                proposals = bridge.batch_ingest(findings)

                return {
                    "status": "success",
                    "ingested": len(findings),
                    "proposals_created": len(proposals),
                    "proposal_ids": [p.proposal_id for p in proposals],
                }

            if parsed.action == "status":
                from organs.D_Harvest.organs.evolution_bridge import HarvestEvolutionBridge

                bridge = HarvestEvolutionBridge()
                return {
                    "status": "success",
                    "findings_count": len(bridge._findings),
                    "proposals_count": len(bridge._proposals),
                    "threshold": HarvestEvolutionBridge.CONFIDENCE_THRESHOLD,
                }

            return {"status": "error", "detail": f"Unknown action: {parsed.action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest evolution handler error")
            return {"status": "error", "detail": str(exc)}

    # Register routes
    router.register("bos://harvest/pipeline", _orchestrator_handler)
    router.register("bos://harvest/source", _source_handler)
    router.register("bos://harvest/factgraph", _factgraph_handler)
    router.register("bos://harvest/evolution", _evolution_handler)
    _log.debug("[URIRegistrar] D-Harvest: 4 routes registered")
