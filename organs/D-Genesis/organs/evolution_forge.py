"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
import os
import queue
import sqlite3
import threading
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

try:
    from nucleus.interfaces.trace_context import TraceContext, get_current_trace
    from nucleus.Z_Microkernel.organs.traced_decorator import traced
    _TRACING_AVAILABLE = True
except ImportError:
    _TRACING_AVAILABLE = False
    TraceContext = None  # type: ignore[assignment,misc]
    def get_current_trace():  # type: ignore[misc]
        return None
    def traced(func=None, *, domain=''):  # type: ignore[misc]
        if func is not None:
            return func
        return lambda f: f

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ Evolution_Engine
# 内涵 ≝ {Evolve, Create, Transform}
# 外延 ≝ {g | g ∈ D-Genesis ∧ evolves(g, System)}
# 功能 ⊢ {EvolveSystem, CreateComponents, TransformStructure}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.1.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] SYMPHONY_FEEDBACK_LOOP_ENABLED"
Summary: 'D-Genesis: Evolution Forge. Implements ROI scoring and Skill Distillation.'
Authority: organs/D-Genesis/AGENTS.md
---
"""

_log = logging.getLogger(__name__)


logger = logging.getLogger("bos.genesis.forge")


class AsyncWriteQueue(BaseMembrane):
    """
    Phase 1 Fix: The Excretion Queue.
    Serializes mass SQLite writes during evolutionary death-waves to prevent 'database is locked'.
    """

    def __init__(self, db_path):
        super().__init__()
        self.db_path = db_path
        self.q = queue.Queue()
        self._running = True
        self.worker = threading.Thread(
            target=self._batch_writer, daemon=True, name="ExcretionQueue"
        )
        self.worker.start()

    def submit(self, msg_id, source, content, consumed_eu, roi):
        self.q.put((msg_id, source, content, consumed_eu, roi))

    def _batch_writer(self):
        while self._running:
            batch = []
            try:
                item = self.q.get(timeout=1.0)
                batch.append(item)
                while not self.q.empty():
                    try:
                        batch.append(self.q.get_nowait())
                    except queue.Empty:
                        break
            except queue.Empty:
                continue
            if batch:
                self._flush_batch(batch)

    def _flush_batch(self, batch):
        try:
            conn = sqlite3.connect(self.db_path, timeout=30.0)
            conn.execute("PRAGMA journal_mode=WAL")
            cursor = conn.cursor()
            conn.execute("BEGIN EXCLUSIVE")
            for msg_id, source, _content, consumed_eu, roi in batch:
                cursor.execute(
                    "UPDATE messages SET energy_consumed=?, roi_score=? WHERE id=?",
                    (consumed_eu, roi, msg_id),
                )
                cursor.execute(
                    "SELECT lifetime_energy, average_roi, task_count FROM evolution_metrics WHERE role_name=?",
                    (source,),
                )
                row = cursor.fetchone()
                if row:
                    lifetime_energy, avg_roi, task_count = row
                else:
                    lifetime_energy, avg_roi, task_count = 0.0, 0.0, 0
                new_lifetime = lifetime_energy + consumed_eu
                new_task_count = task_count + 1
                new_avg = (
                    (avg_roi * lifetime_energy + roi * consumed_eu) / new_lifetime
                    if new_lifetime > 0
                    else roi
                )
                cursor.execute(
                    "INSERT INTO evolution_metrics (role_name, lifetime_energy, average_roi, task_count) VALUES (?, ?, ?, ?) ON CONFLICT(role_name) DO UPDATE SET lifetime_energy=excluded.lifetime_energy, average_roi=excluded.average_roi, task_count=excluded.task_count",
                    (source, new_lifetime, round(new_avg, 2), new_task_count),
                )
            conn.commit()
            conn.close()
        except (sqlite3.Error, OSError) as e:
            logger.error(f"❌ [D-Genesis] Batch write failed: {e}")


class EvolutionForge(BaseMembrane):
    def __init__(self):
        super().__init__(metadata_path="organs/D-Genesis/organs/evolution_forge.py")
        self.db_path = os.path.expanduser("~/.bos-mcp/messages.db")
        self.roles_dir = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "..",
                "..",
                "..",
                "nucleus",
                "Z-Spore",
                "archetypes",
                "roles",
            )
        )
        os.makedirs(self.roles_dir, exist_ok=True)
        self.writer_queue = AsyncWriteQueue(self.db_path)

    def _handle_archetype_distill(self, params: dict[str, Any]) -> dict[str, Any]:
        """
        处理技能蒸馏请求。
        连通 SkillExtractor 回馈回路。
        """
        component_name = params.get("component_name")
        sample_codes = params.get("sample_codes", [])

        if not component_name or not sample_codes:
            return {"status": "error", "message": "Missing component_name or sample_codes"}

        _log.info(f"🧬 [Genesis] 接收到技能回馈: {component_name}。启动原型提取...")

        try:
            from organs.D_Genesis.organs.archetype_extractor import ArchetypeExtractor

            extractor = ArchetypeExtractor()

            # 1. 蒸馏原型
            archetype_code = extractor.distill_archetype(sample_codes, component_name)

            # 2. 提交至 Z-Spore
            success = extractor.commit_archetype(archetype_code, component_name)

            if success:
                return {"status": "success", "archetype_name": component_name}
            else:
                return {"status": "error", "message": "Failed to commit archetype"}
        except ImportError as e:
            return {"status": "error", "message": f"Distillation process failed: {str(e)}"}

    def _calculate_roi(self, content: str, consumed_eu: float) -> float:
        if "EXECUTION FAILED" in content or "StarvationError" in content:
            return 0.0
        base_value = 10.0
        if "{" in content and "}" in content:
            base_value += 20.0
        if "def " in content or "class " in content or "import " in content:
            base_value += 30.0
        if "✅" in content or "success" in content.lower():
            base_value += 40.0
        if consumed_eu <= 0:
            consumed_eu = 0.5
        return round(base_value / consumed_eu, 2)

    def evaluate_and_update_roster(
        self,
        msg_id: str,
        source: str,
        content: str,
        consumed_eu: float,
        trace_ctx: TraceContext | None = None,
    ) -> None:
        """Score a completed task and enqueue its metrics for persistence."""
        # Attach a trace span for this evolution event.
        _effective_trace: TraceContext | None = trace_ctx or get_current_trace()
        _span = None
        if _effective_trace is not None:
            _span = _effective_trace.add_span(
                "evolution.evaluate_roster", source=source, msg_id=msg_id
            )

        roi = self._calculate_roi(content, consumed_eu)
        self.writer_queue.submit(msg_id, source, content, consumed_eu, roi)

        if _effective_trace is not None and _span is not None:
            _effective_trace.finish_span(_span)
            logger.debug(
                "[D-Genesis] trace=%s evaluated msg=%s roi=%.2f",
                _effective_trace.trace_id[:8], msg_id, roi,
            )

    def analyze_and_propose_healing(self, health_score: float, context: dict) -> dict[str, Any]:
        """[PB-5] 调用 LLM 分析系统瓶颈并提出自愈策略。"""
        _log.info(f"🧠 [D-Genesis] Analyzing system health (Score: {health_score*100:.1f}/100)...")
        
        try:
            from organs.D_Execution.organs.llm_provider import LLMProviderFactory
            factory = LLMProviderFactory()
            llm = factory.create("ollama") # 默认尝试 ollama
            
            prompt = f"""
            System Health Analysis Request:
            Current Health Score: {health_score}
            SLO Report: {context.get('slo_report', [])}
            
            Task: Identify the most critical performance bottleneck and propose a 'Self-Healing' action.
            Response format (JSON):
            {{
                "action": "AUTO_FIX_SQL_INDEX" | "AUTO_FIX_METADATA" | "REFACTOR_SUGGESTION",
                "target": "identifier_of_the_bottleneck",
                "reason": "concise explanation",
                "command": "optional executable command"
            }}
            """
            
            response = llm.generate(prompt)
            # 模拟解析 LLM 返回的 JSON
            import json
            try:
                # 如果是 StubProvider 或者是模拟返回，构造默认策略
                if not response.text or "Ollama response" in response.text:
                    return {
                        "action": "AUTO_FIX_METADATA",
                        "target": context.get("slo_report", [{}])[0].get("endpoint", "unknown"),
                        "reason": "Mocked LLM diagnosis: Latency detected.",
                        "command": None
                    }
                return json.loads(response.text)
            except json.JSONDecodeError:
                _log.warning("[D-Genesis] Failed to parse LLM JSON response.")
                return {}
                
        except (ImportError, Exception) as e:
            _log.warning(f"⚠️ [D-Genesis] LLM healing analysis failed: {e}")
            return {}


# Singleton for use in orchestrator
global_forge = EvolutionForge()
