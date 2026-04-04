"""
---
Type: Organ
Status: ACTIVE
Version: 1.3.0
Owner: '@Prime'
Layer: L3
Summary: 'SporeDistiller: Autonomous reverse transcription of runtime experience into Z-Spore DNA.'
---
"""

from __future__ import annotations

import asyncio
import importlib
import json
import logging
import re
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.facades.path_resolver_facade import get_path_resolver
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)


class PathResolver:
    """Topology-safe adapter for genome path resolution."""

    @staticmethod
    def resolve_db(domain: str, db_name: str) -> str:
        return get_path_resolver().resolve_db(domain, db_name)

    @staticmethod
    def get_root() -> str:
        return str(get_path_resolver().get_project_root())


def _load_gene_package_cls() -> type[Any]:
    try:
        gene_package_module = importlib.import_module("nucleus.Z_Core.L0_Genome.gene_package")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise ImportError("GenePackage unavailable") from exc
    gene_package_cls = getattr(gene_package_module, "GenePackage", None)
    if gene_package_cls is None:
        raise AttributeError("gene_package module missing GenePackage")
    return gene_package_cls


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
        try:
            _dal_mod = importlib.import_module("organs.D_Memory.organs.storage_dal")
            _SQLiteRelationalProvider = _dal_mod.SQLiteRelationalProvider
            self.db_path = db_path or PathResolver.resolve_db("memory", "fact_graph.db")
            self._storage = _SQLiteRelationalProvider(self.db_path)
        except (ImportError, AttributeError) as e:
            _log.warning(
                f"⚠️ [SporeDistiller] Storage DAL unavailable: {e}. Falling back to simulation mode."
            )
            self._storage = None

    def _load_energy_ledger_class(self) -> type[Any] | None:
        try:
            ledger_mod = importlib.import_module("organs.D_Economy.organs.energy_ledger")
        except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
            _log.warning("⚠️ [SporeDistiller] EnergyLedger unavailable: %s", exc)
            return None

        energy_ledger_cls = getattr(ledger_mod, "EnergyLedger", None)
        if energy_ledger_cls is None:
            _log.warning("⚠️ [SporeDistiller] EnergyLedger class unavailable")
            return None
        return energy_ledger_cls

    def _load_committee_hall_class(self) -> type[Any] | None:
        try:
            committee_mod = importlib.import_module("organs.D_Governance.organs.committee_hall")
        except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
            _log.warning("⚠️ [SporeDistiller] CommitteeHall unavailable: %s", exc)
            return None

        committee_cls = getattr(committee_mod, "CommitteeHall", None)
        if committee_cls is None:
            _log.warning("⚠️ [SporeDistiller] CommitteeHall class unavailable")
            return None
        return committee_cls

    def _load_gene_gossip_transmitter_class(self) -> type[Any] | None:
        try:
            gossip_mod = importlib.import_module("organs.D_Gateway.organs.gene_gossip")
        except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
            _log.warning("⚠️ [SporeDistiller] GeneGossipTransmitter unavailable: %s", exc)
            return None

        transmitter_cls = getattr(gossip_mod, "GeneGossipTransmitter", None)
        if transmitter_cls is None:
            _log.warning("⚠️ [SporeDistiller] GeneGossipTransmitter class unavailable")
            return None
        return transmitter_cls

    async def harvest_patterns(
        self, importance_threshold: float = 0.8, access_threshold: int = 5
    ) -> list[dict[str, Any]]:
        """从 FactGraph 中提取高价值事实三元组。"""
        if not self._storage:
            return []

        sql = """
            SELECT sub, pred, obj, metadata, importance, access_count
            FROM fact_triples
            WHERE importance >= ? AND access_count >= ?
        """
        params = (importance_threshold, access_threshold)
        return self._storage.fetch_all(sql, params)

    async def _trace_causal_chains(
        self, sub: str, pred: str, obj: str, depth: int = 3
    ) -> list[dict[str, Any]]:
        """
        递归追溯因果链。
        寻找 metadata 中包含 'cause' 字段的事实。
        """
        if depth <= 0 or not self._storage:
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
                cause_sql = (
                    "SELECT sub, pred, obj, metadata FROM fact_triples WHERE sub = ? LIMIT 1"
                )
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

    async def distill_batch(
        self, patterns: list[dict[str, Any]], component_name: str, gateway: Any = None
    ) -> dict[str, Any]:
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
        facts_summary = "\n".join(
            [
                f"- {p['sub']} {p['pred']} {p['obj']} (Meta: {p.get('metadata', '{}')})"
                for p in patterns
            ]
        )

        prompt = (
            f"{self.REVERSE_TRANSCRIPTION_AXIOM}\n\n"
            f"Component: {component_name}\n"
            f"Runtime Facts:\n{facts_summary}\n\n"
            "Task: Generate a robust Python archetype that encapsulates this logic."
        )

        seeds = ["nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-16_archetype_library_axiom.md"]
        response = gateway.call(prompt, iq_req=9.0, spec="geneticist", seed_node_ids=seeds)

        if response.get("status") == "success":
            return {"status": "success", "content": response["content"], "count": len(patterns)}

        return {"status": "error", "message": response.get("message")}

    async def distill_batch_with_fallback(
        self, patterns: list[dict[str, Any]], component_name: str, gateway: Any = None
    ) -> dict[str, Any]:
        """Try LLM distillation first, then fall back to rule-based generation."""
        try:
            result = await self.distill_batch(patterns, component_name, gateway=gateway)
        except (
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
            ImportError,
            ModuleNotFoundError,
        ) as exc:
            _log.warning("⚠️ [SporeDistiller] LLM distillation failed, using fallback: %s", exc)
            return self._rule_based_distill(patterns, component_name)

        if result.get("status") == "success":
            return result

        _log.warning(
            "⚠️ [SporeDistiller] LLM distillation returned %s, using fallback",
            result.get("status", "unknown"),
        )
        return self._rule_based_distill(patterns, component_name)

    def _sanitize_identifier(self, raw: str) -> str:
        """Convert arbitrary labels into stable Python identifiers."""
        sanitized = re.sub(r"[^0-9A-Za-z_]", "_", raw)
        sanitized = re.sub(r"^[0-9]+", "", sanitized)
        return sanitized or "component"

    def _rule_based_distill(
        self, patterns: list[dict[str, Any]], component_name: str
    ) -> dict[str, Any]:
        """Generate a simple deterministic archetype when LLM distillation is unavailable."""
        grouped_patterns: dict[str, list[dict[str, Any]]] = {}
        for pattern in patterns:
            predicate = str(pattern.get("pred", "unknown"))
            grouped_patterns.setdefault(predicate, []).append(pattern)

        component_literal = json.dumps(component_name, ensure_ascii=False)
        lines = [
            "# ---",
            "# domain: D-Genesis",
            "# layer: organ",
            "# status: distilled",
            "# ---",
            "from __future__ import annotations",
            "",
            "from typing import Any",
            "",
            f"COMPONENT = {component_literal}",
            f"PATTERN_COUNT = {len(patterns)}",
            "",
        ]

        group_names: list[str] = []
        for predicate, predicate_patterns in grouped_patterns.items():
            group_name = f"{self._sanitize_identifier(predicate)}_PATTERNS"
            group_names.append(group_name)
            lines.extend(
                [
                    f"# Pattern group: {predicate}",
                    f"{group_name} = {repr(predicate_patterns)}",
                    "",
                ]
            )

        lines.extend(
            [
                "def get_patterns() -> list[dict[str, Any]]:",
                '    """Return distilled runtime patterns."""',
            ]
        )
        if group_names:
            pattern_expr = ", ".join(f"*{name}" for name in group_names)
            lines.append(f"    return [{pattern_expr}]")
        else:
            lines.append("    return []")

        return {
            "status": "success",
            "method": "rule_based",
            "content": "\n".join(lines) + "\n",
            "count": len(patterns),
        }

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
            "reasons": reasons,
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
            "---\n"
            "Type: Archetype\n"
            "Status: DRAFT\n"
            "Origin: SporeDistiller\n"
            f"Component: {component_name}\n"
            "---\n"
            '"""\n\n'
        )

        with open(file_path, "w") as f:
            f.write(metadata + code)

        _log.info("🧬 [Genesis] Archetype committed to genome: %s", file_path)
        return str(file_path)

    async def scan_for_smells(self) -> list[dict[str, Any]]:
        """[RFC-033] 扫描 FactGraph 中标记为代码坏味道的事实。"""
        if not self._storage:
            return []

        sql = """
            SELECT sub, pred, obj, metadata, importance
            FROM fact_triples
            WHERE pred = 'has_smell' OR (metadata LIKE '%"type": "performance_bottleneck"%' AND importance > 0.7)
        """
        return self._storage.fetch_all(sql)

    async def trigger_mutation(self, smell_fact: dict[str, Any]) -> dict[str, Any]:
        """
        [RFC-033] 演化奇点：根据发现的坏味道事实，直接触发 AutoHealer 进行物理重构。
        """
        try:
            from organs.D_Genesis.organs.auto_healer import AutoHealer

            healer = AutoHealer()

            # 解析元数据中的目标文件和模式
            metadata_str = smell_fact.get("metadata", "{}")
            metadata = json.loads(metadata_str) if isinstance(metadata_str, str) else metadata_str

            target_file = metadata.get("target_file")
            if not target_file:
                return {"status": "error", "message": "Target file not specified in smell metadata"}

            failure_pattern = smell_fact.get("obj", "logic_smell")

            _log.info(
                f"🧬 [Distiller] Triggering autonomous mutation for {target_file} (Smell: {failure_pattern})"
            )

            # 这里的 proposed_code 设为 None，强制 AutoHealer 调用其 RefactoringEngine 生成新代码
            # (在完全体中，AutoHealer 应能自主调用 LLM 生成重构建议)
            result = await healer.heal(
                failure_pattern=failure_pattern, target_file=target_file, agent_id="@Distiller"
            )
            return result

        except (
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
            ImportError,
            ModuleNotFoundError,
            json.JSONDecodeError,
        ) as e:
            _log.error(f"❌ [Distiller] Mutation trigger failed: {e}")
            return {"status": "error", "message": str(e)}

    async def metabolic_trigger(self, eu_threshold: float = 1000.0) -> dict[str, Any]:
        """
        代谢触发器：当系统能量 (EU) 充足时，自动启动提炼流程。
        """
        try:
            energy_ledger_cls = self._load_energy_ledger_class()
            if energy_ledger_cls is None:
                return {"status": "error", "message": "EnergyLedger unavailable"}

            ledger = energy_ledger_cls()
            # 获取当前全局余额
            current_eu = ledger.get_balance()
            _log.info(
                "🔋 [Genesis] Checking metabolic state: Current Balance: %.2f (Threshold: %.2f)",
                current_eu,
                eu_threshold,
            )

            if current_eu < eu_threshold:
                return {
                    "status": "skipped",
                    "reason": f"Insufficient EU: {current_eu:.2f} < {eu_threshold:.2f}",
                }

            # 1. Harvest
            patterns = await self.harvest_patterns()
            if not patterns:
                return {"status": "skipped", "reason": "No high-utility patterns found"}

            # 2. Distill with Governance
            # Heuristic: Use the first pattern's subject as component name base
            component_base = patterns[0]["sub"]
            return await self.distill_with_governance(patterns, f"AutoDistilled_{component_base}")

        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.error("❌ [Genesis] Metabolic trigger failed: %s", e)
            return {"status": "error", "message": str(e)}

    async def distill_with_governance(
        self, patterns: list[dict[str, Any]], component_name: str, utility_score: float = 1.0
    ) -> dict[str, Any]:
        """
        全链路带治理的提炼流程。
        """
        # 1. Distill
        distill_result = await self.distill_batch_with_fallback(patterns, component_name)
        if distill_result["status"] != "success":
            return distill_result

        code = distill_result["content"]

        # 2. Assess Risk
        risk_report = self._assess_risk(code, utility_score)

        # 3. Handle Governance
        if risk_report["requires_deliberation"]:
            committee_cls = self._load_committee_hall_class()
            if committee_cls is None:
                _log.warning(
                    "⚠️ [Genesis] CommitteeHall unavailable, blocking high-risk distillation."
                )
                return {
                    "status": "blocked",
                    "reason": "Governance layer unavailable for high-risk component",
                }

            try:
                committee = committee_cls()
                rfc_id = committee.submit_rfc(
                    title=f"SporeDistiller: New Archetype '{component_name}'",
                    content=code,
                    metadata={"risk_report": risk_report, "patterns_count": len(patterns)},
                )
                return {
                    "status": "success",
                    "governance": "deliberation_initiated",
                    "rfc_id": rfc_id,
                    "risk_report": risk_report,
                }
            except (AttributeError, TypeError, ValueError, OSError, RuntimeError):
                _log.warning(
                    "⚠️ [Genesis] CommitteeHall unavailable, blocking high-risk distillation."
                )
                return {
                    "status": "blocked",
                    "reason": "Governance layer unavailable for high-risk component",
                }

        # 4. Commit
        file_path = self._commit_to_genome(code, component_name)

        # 5. Auto-Reload (TRK-026 Loop Closure)
        try:
            from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader
            loader = HotLoader()
            # In B-OS, distilled archetypes are typically loaded into a specific namespace.
            # For now, we attempt to reload the newly written file as a module if it's in the path.
            # Heuristic: Mapped module name
            module_name = f"nucleus.Z_Spore.archetypes.cells.distilled_{component_name.lower().replace('-', '_')}"
            await loader.safe_reload(module_name)
            _log.info("🔄 [Genesis] Evolution loop closed: Archetype '%s' hot-reloaded.", component_name)
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.warning("⚠️ [Genesis] Auto-reload failed for '%s': %s", component_name, e)

        # 6. Swarm Broadcast (TRK-035 Gene Exchange)
        try:
            gene_package_cls = _load_gene_package_cls()
            transmitter_cls = self._load_gene_gossip_transmitter_class()
            if transmitter_cls is None:
                raise ImportError("GeneGossipTransmitter unavailable")
            _log.info("📡 [Genesis] Broadcasting new gene '%s' to the swarm...", component_name)
            package = gene_package_cls(
                source_code=code,
                metadata={"name": component_name, "utility": utility_score, "origin": "local"}
            )
            transmitter = transmitter_cls()
            # Note: We run this in the background to not block the evolution loop
            asyncio.create_task(transmitter.broadcast_gene(package))
        except (ImportError, AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.warning("⚠️ [Genesis] Swarm broadcast failed for '%s': %s", component_name, e)

        return {
            "status": "success",
            "governance": "auto-approved",
            "file_path": file_path,
            "content": code
        }
