"""
---
Type: Organ
Status: ACTIVE
Version: 1.2.0
Owner: '@Prime'
Layer: L3
Summary: 'SporeDistiller: Autonomous reverse transcription of runtime experience into Z-Spore DNA.'
---
"""

from __future__ import annotations

import importlib
import json
import logging
from pathlib import Path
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

    async def distill_batch_with_fallback(
        self,
        patterns: list[dict[str, Any]],
        component_name: str,
        gateway: Any = None,
    ) -> dict[str, Any]:
        """Try LLM distillation first; fall back to rule-based templates."""
        try:
            result = await self.distill_batch(patterns, component_name, gateway)
            if result.get("status") != "error":
                return result
            _log.warning(
                "LLM distillation failed, using rule-based fallback: %s",
                result.get("message", "unknown"),
            )
        except Exception as err:  # noqa: BLE001
            _log.warning(
                "LLM distillation failed, using rule-based fallback: %s", err,
            )
        return self._rule_based_distill(patterns, component_name)

    def _rule_based_distill(
        self,
        patterns: list[dict[str, Any]],
        component_name: str,
    ) -> dict[str, Any]:
        """Generate archetype code from patterns using templates (no LLM)."""
        code_lines = [
            "# ---",
            "# domain: D-Genesis",
            "# layer: archetype",
            "# status: auto-generated",
            "# source: spore_distiller_rule_based",
            "# ---",
            '"""',
            f"Rule-based archetype: {component_name}",
            f"Generated from {len(patterns)} harvested patterns.",
            '"""',
            "from __future__ import annotations",
            "",
            f'COMPONENT = "{component_name}"',
            f"PATTERN_COUNT = {len(patterns)}",
            "",
        ]

        # Group patterns by predicate
        groups: dict[str, list[tuple[str, str]]] = {}
        for p in patterns:
            pred = p.get("pred", "unknown")
            groups.setdefault(pred, []).append((p.get("sub", ""), p.get("obj", "")))

        for predicate, pairs in groups.items():
            safe_name = self._sanitize_identifier(predicate)
            code_lines.append(f"# Pattern group: {predicate}")
            code_lines.append(f"{safe_name}_PATTERNS = [")
            for sub, obj in pairs:
                code_lines.append(f"    ({sub!r}, {obj!r}),")
            code_lines.append("]")
            code_lines.append("")

        # Lookup function
        code_lines.append("")
        code_lines.append("_PATTERN_REGISTRY: dict[str, list[tuple[str, str]]] = {")
        for predicate in groups:
            safe_name = self._sanitize_identifier(predicate)
            code_lines.append(f"    {predicate!r}: {safe_name}_PATTERNS,")
        code_lines.append("}")
        code_lines.append("")
        code_lines.append("")
        code_lines.append("def get_patterns(predicate: str) -> list[tuple[str, str]]:")
        code_lines.append('    """Return pattern tuples for *predicate*, or empty list."""')
        code_lines.append("    return _PATTERN_REGISTRY.get(predicate, [])")
        code_lines.append("")

        return {
            "status": "success",
            "content": "\n".join(code_lines),
            "count": len(patterns),
            "method": "rule_based",
        }

    def _sanitize_identifier(self, name: str) -> str:
        """Convert *name* to a valid Python identifier."""
        cleaned = "".join(c if c.isalnum() else "_" for c in name)
        cleaned = cleaned.lstrip("0123456789")
        return cleaned or "_unnamed"

    def _assess_risk(self, code: str, utility_score: float) -> dict[str, Any]:
        """
        评估提炼出的 Archetype 风险。
        """
        risk_level = "low"
        reasons = []

        # Heuristic 1: Complexity (Lines of Code)
        loc = len(code.splitlines())
        if loc > 100:
            risk_level = "high"
            reasons.append(f"High complexity (LOC: {loc})")

        # Heuristic 2: Critical keywords
        dangerous_keywords = ["eval(", "exec(", "os.system", "subprocess", "rm -rf"]
        for kw in dangerous_keywords:
            if kw in code:
                risk_level = "high"
                reasons.append(f"Dangerous keyword detected: {kw}")

        # Heuristic 3: Low utility score
        if utility_score < 0.5:
            risk_level = "high"
            reasons.append(f"Low utility score: {utility_score}")

        return {
            "risk_level": risk_level,
            "requires_deliberation": risk_level == "high",
            "reasons": reasons
        }

    def _commit_to_genome(self, code: str, component_name: str) -> str:
        """
        将代码持久化到 Z-Spore 基因组。
        """
        root = PathResolver.get_root()
        cells_dir = Path(root) / "nucleus" / "Z-Spore" / "archetypes" / "cells"
        cells_dir.mkdir(parents=True, exist_ok=True)

        filename = f"distilled_{component_name.lower().replace('-', '_')}.py"
        file_path = cells_dir / filename

        metadata = (
            '"""\n'
            '---\n'
            'Type: Archetype\n'
            'Status: DRAFT\n'
            'Origin: SporeDistiller\n'
            f'Component: {component_name}\n'
            '---\n'
            '"""\n\n'
        )

        with open(file_path, "w") as f:
            f.write(metadata + code)

        _log.info("🧬 [Genesis] Archetype committed to genome: %s", file_path)
        return str(file_path)

    async def metabolic_trigger(self, eu_threshold: float = 1000.0) -> dict[str, Any]:
        """
        代谢触发器：当系统能量 (EU) 充足时，自动启动提炼流程。
        """
        try:
            _mod = importlib.import_module("organs.D_Economy.organs.energy_ledger")
            EnergyLedger = _mod.EnergyLedger
            ledger = EnergyLedger()
            # 获取当前全局余额
            current_eu = ledger.get_balance()
            _log.info("🔋 [Genesis] Checking metabolic state: Current Balance: %.2f (Threshold: %.2f)", current_eu, eu_threshold)

            if current_eu < eu_threshold:
                return {"status": "skipped", "reason": f"Insufficient EU: {current_eu:.2f} < {eu_threshold:.2f}"}

            # 1. Harvest
            patterns = await self.harvest_patterns()
            if not patterns:
                return {"status": "skipped", "reason": "No high-utility patterns found"}

            # 2. Distill with Governance
            # Heuristic: Use the first pattern's subject as component name base
            component_base = patterns[0]["sub"]
            return await self.distill_with_governance(patterns, f"AutoDistilled_{component_base}")

        except Exception as e:  # noqa: BLE001
            _log.error("❌ [Genesis] Metabolic trigger failed: %s", e)
            return {"status": "error", "message": str(e)}

    async def distill_with_governance(self, patterns: list[dict[str, Any]], component_name: str, utility_score: float = 1.0) -> dict[str, Any]:
        """
        全链路带治理的提炼流程。
        """
        # 1. Distill
        distill_result = await self.distill_batch(patterns, component_name)
        if distill_result["status"] != "success":
            return distill_result

        code = distill_result["content"]

        # 2. Assess Risk
        risk_report = self._assess_risk(code, utility_score)

        # 3. Handle Governance
        if risk_report["requires_deliberation"]:
            try:
                _mod = importlib.import_module("organs.D_Governance.organs.committee_hall")
                CommitteeHall = _mod.CommitteeHall
                committee = CommitteeHall()
                rfc_id = committee.submit_rfc(
                    title=f"SporeDistiller: New Archetype '{component_name}'",
                    content=code,
                    metadata={"risk_report": risk_report, "patterns_count": len(patterns)}
                )
                return {
                    "status": "success",
                    "governance": "deliberation_initiated",
                    "rfc_id": rfc_id,
                    "risk_report": risk_report
                }
            except ImportError:
                _log.warning("⚠️ [Genesis] CommitteeHall unavailable, blocking high-risk distillation.")
                return {"status": "blocked", "reason": "Governance layer unavailable for high-risk component"}

        # 4. Commit
        file_path = self._commit_to_genome(code, component_name)
        return {
            "status": "success",
            "governance": "auto-approved",
            "file_path": file_path,
            "content": code
        }
