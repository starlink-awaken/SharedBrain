"""
---
Type: Organ
Status: ACTIVE
Version: 1.1.0
Owner: '@Prime'
Layer: L3
Summary: 'SporeDistiller: Autonomous reverse transcription of runtime experience into Z-Spore DNA.'
---
"""

from __future__ import annotations

import json
import logging
from typing import Any

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

class SporeDistiller(BaseMembrane):
    """
    [RFC-025] 孢子提炼器 (SporeDistiller)
    负责将 FactGraph 中的高频成功经验“逆转录”为 Z-Spore Archetypes。
    """

    REVERSE_TRANSCRIPTION_AXIOM = (
        "ACT-SYS-AX-RT-01: Reverse Transcription Axiom\n"
        "1. Extract the core logic from runtime causal chains (facts).\n"
        "2. Transform specific observations into reusable, decoupled Python archetypes.\n"
        "3. Ensure the output follows the Z-Spore 'Cell' structure (DNA-compatible)."
    )

    def __init__(self, db_path: str = None):
        super().__init__(metadata_path="organs/D-Genesis/organs/spore_distiller.py")

        # Resolve storage (lazy cross-organ import for topology compliance)
        import importlib
        _dal_mod = importlib.import_module("organs.D_Memory.organs.storage_dal")
        _SQLiteRelationalProvider = _dal_mod.SQLiteRelationalProvider
        self.db_path = db_path or PathResolver.resolve_db("memory", "fact_graph.db")
        self._storage = _SQLiteRelationalProvider(self.db_path)

    async def harvest_patterns(self, importance_threshold: float = 0.8, access_threshold: int = 5) -> list[dict[str, Any]]:
        """从 FactGraph 中提取高价值事实三元组。"""
        sql = """
            SELECT sub, pred, obj, metadata, importance, access_count
            FROM fact_triples
            WHERE importance >= ? AND access_count >= ?
        """
        params = (importance_threshold, access_threshold)
        return self._storage.fetch_all(sql, params)

    async def _trace_causal_chains(self, sub: str, pred: str, obj: str, depth: int = 3) -> list[dict[str, Any]]:
        """
        递归追溯因果链。
        寻找 metadata 中包含 'cause' 字段的事实。
        """
        if depth <= 0:
            return []

        # Find the starting fact
        sql = "SELECT sub, pred, obj, metadata FROM fact_triples WHERE sub = ? AND pred = ? AND obj = ?"
        facts = self._storage.fetch_all(sql, (sub, pred, obj))
        if not facts:
            return []

        current_fact = facts[0]
        chain = [current_fact]

        # Check for cause in metadata
        metadata_str = current_fact.get("metadata", "{}")
        try:
            metadata = json.loads(metadata_str) if isinstance(metadata_str, str) else metadata_str
            cause_sub = metadata.get("cause")
            if cause_sub:
                # Find the fact where this cause is the subject
                # Heuristic: looking for the 'primary' action of that cause
                cause_sql = "SELECT sub, pred, obj, metadata FROM fact_triples WHERE sub = ? LIMIT 1"
                causes = self._storage.fetch_all(cause_sql, (cause_sub,))
                if causes:
                    cause_fact = causes[0]
                    sub_chain = await self._trace_causal_chains(
                        cause_fact["sub"], cause_fact["pred"], cause_fact["obj"], depth - 1
                    )
                    chain.extend(sub_chain)
        except (json.JSONDecodeError, TypeError):
            pass

        return chain

    async def distill_batch(self, patterns: list[dict[str, Any]], component_name: str, gateway: Any = None) -> dict[str, Any]:
        """
        将提取的模式批量提炼为 Archetype 代码。
        """
        if not patterns:
            return {"status": "skipped", "reason": "Empty patterns"}

        if not gateway:
            try:
                from nucleus.Z_Microkernel.gateways.cognitive_gateway import Gateway
                gateway = Gateway
            except ImportError:
                return {"status": "error", "message": "Gateway unavailable"}

        _log.info("🧪 [Genesis] Distilling %d patterns into '%s'...", len(patterns), component_name)

        # Format facts for prompt
        facts_summary = "\n".join([f"- {p['sub']} {p['pred']} {p['obj']} (Meta: {p.get('metadata', '{}')})" for p in patterns])

        prompt = (
            f"{self.REVERSE_TRANSCRIPTION_AXIOM}\n\n"
            f"Component: {component_name}\n"
            f"Runtime Facts:\n{facts_summary}\n\n"
            "Task: Generate a robust Python archetype that encapsulates this logic."
        )

        seeds = ["nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-16_archetype_library_axiom.md"]
        response = gateway.call(prompt, iq_req=9.0, spec="geneticist", seed_node_ids=seeds)

        if response.get("status") == "success":
            return {
                "status": "success",
                "content": response["content"],
                "count": len(patterns)
            }

        return {"status": "error", "message": response.get("message")}
