from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Uri Registrar ≡ Module
# 内涵 ≝ {Uri, Registrar}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, UriRegistrar)}
# 功能 ⊢ {Uri_Registrar, Init_Uri, Validate_Registrar}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
"""
D-Harvest URI Registrar — bos://harvest/* route registration.
"""


import importlib
import logging

_log = logging.getLogger(__name__)


def _parse_action(uri: str) -> str:
    """Parse action segment from bos://domain/resource[/action]."""
    path = uri.split("?", 1)[0]
    if path.startswith("bos://"):
        path = path[6:]
    parts = [segment for segment in path.strip("/").split("/") if segment]
    return parts[2] if len(parts) > 2 else "default"


def _load_evolution_loop_class() -> type[object] | None:
    try:
        evolution_loop_mod = importlib.import_module("organs.D_Genesis.organs.evolution_loop")
        return evolution_loop_mod.EvolutionLoop
    except (ImportError, ModuleNotFoundError, AttributeError):
        return None


def _load_learning_evolution_bridge_class() -> type[object] | None:
    try:
        learning_bridge_mod = importlib.import_module(
            "organs.D_Genesis.organs.learning_evolution_bridge"
        )
        return learning_bridge_mod.LearningEvolutionBridge
    except (ImportError, ModuleNotFoundError, AttributeError):
        return None


def _register_evolution_loop_handler(bridge: object) -> None:
    evolution_loop_cls = _load_evolution_loop_class()
    if evolution_loop_cls is None:
        _log.warning("EvolutionLoop not available for auto-processing")
        return

    loop = evolution_loop_cls()

    def on_proposal_created(_proposal: object) -> None:
        """当新提案创建时自动处理"""
        results = loop.process_bridge_proposals(bridge=bridge, dry_run=False)
        _log.info("🧬 Auto-processed %d proposals from bridge", len(results))

    bridge.register_proposal_handler(on_proposal_created)


def register_harvest_routes(router: object) -> None:
    """Register D-Harvest endpoints in URIRouter."""

    async def _orchestrator_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> dict[str, object]:
        """Handle bos://harvest/pipeline/* actions."""
        try:
            mod = importlib.import_module("organs.D_Harvest.orchestrator")
            orchestrator = mod.create_orchestrator()
            action = _parse_action(uri)
            p = params or {}

            if action == "run":
                result = await orchestrator.run_pipeline(p.get("sources", []))
                return {"status": "success", "result": result}
            if action == "status":
                return {"status": "success", "pipeline": "idle"}
            return {"status": "error", "detail": f"Unknown action: {action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest pipeline handler error")
            return {"status": "error", "detail": str(exc)}

    async def _source_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> dict[str, object]:
        """Handle bos://harvest/source/* actions."""
        _ = params  # Reserved for future use
        try:
            importlib.import_module("organs.D_Harvest.cli")
            action = _parse_action(uri)

            if action == "list":
                return {"status": "success", "sources": []}
            if action == "health":
                return {"status": "success", "healthy": True}
            return {"status": "error", "detail": f"Unknown action: {action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest source handler error")
            return {"status": "error", "detail": str(exc)}

    async def _factgraph_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> dict[str, object]:
        """Handle bos://harvest/factgraph/* actions."""
        try:
            importlib.import_module("organs.D_Harvest.organs.factgraph_importer")
            action = _parse_action(uri)
            p = params or {}

            if action == "import":
                triples = p.get("triples", [])
                return {"status": "success", "imported": len(triples)}
            if action == "stats":
                return {"status": "success", "stats": {}}
            return {"status": "error", "detail": f"Unknown action: {action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest factgraph handler error")
            return {"status": "error", "detail": str(exc)}

    async def _evolution_handler(
        uri: str, params: dict[str, object] | None = None
    ) -> dict[str, object]:
        """Handle bos://harvest/evolution/* actions - activates EvolutionBridge."""
        try:
            from organs.D_Harvest.organs.evolution_bridge import (
                HarvestEvolutionBridge,
                HarvestFinding,
            )

            action = _parse_action(uri)
            p = params or {}

            if action == "ingest":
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
                _register_evolution_loop_handler(bridge)

                result = bridge.ingest_finding(finding)

                if result:
                    # EvolutionBridge successfully created proposal (confidence >= 0.6)
                    return {
                        "status": "success",
                        "proposal_id": result.proposal_id,
                        "proposal_type": result.proposal_type,
                        "confidence": finding.confidence,
                        "message": "Finding evolved to proposal",
                    }
                else:
                    return {
                        "status": "accepted",
                        "message": "Finding below threshold, stored but no proposal created",
                        "confidence": finding.confidence,
                    }

            if action == "batch":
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
                _register_evolution_loop_handler(bridge)

                proposals = bridge.batch_ingest(findings)

                return {
                    "status": "success",
                    "ingested": len(findings),
                    "proposals_created": len(proposals),
                    "proposal_ids": [p.proposal_id for p in proposals],
                }

            if action == "status":
                from organs.D_Harvest.organs.evolution_bridge import HarvestEvolutionBridge

                bridge = HarvestEvolutionBridge()
                return {
                    "status": "success",
                    "findings_count": len(bridge._findings),
                    "proposals_count": len(bridge._proposals),
                    "threshold": HarvestEvolutionBridge.CONFIDENCE_THRESHOLD,
                }

            if action == "evolve":
                # 触发EvolutionLoop处理桥接提案
                try:
                    from organs.D_Harvest.organs.evolution_bridge import HarvestEvolutionBridge

                    evolution_loop_cls = _load_evolution_loop_class()
                    if evolution_loop_cls is None:
                        raise ImportError("EvolutionLoop unavailable")

                    bridge = HarvestEvolutionBridge()
                    loop = evolution_loop_cls()

                    # 处理桥接提案
                    results = loop.process_bridge_proposals(bridge=bridge, dry_run=False)

                    accepted = sum(1 for r in results if r.accepted)
                    return {
                        "status": "success",
                        "proposals_processed": len(results),
                        "proposals_accepted": accepted,
                        "results": [
                            {
                                "file": r.candidate.source_file if r.candidate else "N/A",
                                "accepted": r.accepted,
                            }
                            for r in results
                        ],
                    }
                except ImportError as exc:
                    return {
                        "status": "error",
                        "detail": f"Evolution components unavailable: {exc}",
                    }

            if action == "poll":
                # 轮询LearningEvolutionBridge处理事件
                try:
                    learning_bridge_cls = _load_learning_evolution_bridge_class()
                    if learning_bridge_cls is None:
                        raise ImportError("LearningEvolutionBridge unavailable")

                    bridge = learning_bridge_cls()
                    evaluations = bridge.poll_and_evaluate()

                    return {
                        "status": "success",
                        "events_processed": len(evaluations),
                        "evaluations": evaluations,
                    }
                except ImportError as exc:
                    return {
                        "status": "error",
                        "detail": f"LearningEvolutionBridge unavailable: {exc}",
                    }

            return {"status": "error", "detail": f"Unknown action: {action}"}
        except (ImportError, AttributeError, TypeError, ValueError, OSError) as exc:
            _log.exception("Harvest evolution handler error")
            return {"status": "error", "detail": str(exc)}

    # Register routes
    router.register("bos://harvest/pipeline", _orchestrator_handler)
    router.register("bos://harvest/source", _source_handler)
    router.register("bos://harvest/factgraph", _factgraph_handler)
    router.register("bos://harvest/evolution", _evolution_handler)
    _log.debug("[URIRegistrar] D-Harvest: 4 routes registered")
