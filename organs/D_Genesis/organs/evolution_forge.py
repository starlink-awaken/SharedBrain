from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import importlib
import inspect
import logging
import os
import queue
import re
import sqlite3
import threading
import time
from dataclasses import dataclass, field
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.microkernel.llm_provider import LLMConfig, LLMProviderFactory
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

try:
    from nucleus.Z_Microkernel.organs.traced_decorator import traced
    from nucleus.Z_Spore.interfaces.trace_context import TraceContext, get_current_trace

    _TRACING_AVAILABLE = True
except ImportError:
    _TRACING_AVAILABLE = False
    TraceContext = None  # type: ignore[assignment,misc]

    def get_current_trace() -> None:  # type: ignore[misc]
        return None

    def traced(func: object | None = None, *, domain: str = "") -> object:  # type: ignore[misc]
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


@dataclass
class _GenesisLLMBridgeResponse:
    content: str
    model: str = "evolved-synthesis"
    provider: str = "d-genesis-bridge"
    input_tokens: int = 0
    output_tokens: int = 0
    finish_reason: str = "stop"
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def text(self) -> str:
        return self.content

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


def _coerce_llm_bridge_response(response: object) -> _GenesisLLMBridgeResponse:
    content = getattr(response, "content", None)
    if content is None:
        content = getattr(response, "text", response)
    if content is None:
        content = ""

    input_tokens = int(getattr(response, "input_tokens", 0) or 0)
    output_tokens = getattr(response, "output_tokens", None)
    if output_tokens is None:
        output_tokens = getattr(response, "tokens_used", 0)

    return _GenesisLLMBridgeResponse(
        content=str(content),
        model=str(getattr(response, "model", "evolved-synthesis")),
        provider=str(getattr(response, "provider", "d-genesis-bridge")),
        input_tokens=input_tokens,
        output_tokens=int(output_tokens or 0),
        finish_reason=str(getattr(response, "finish_reason", "stop")),
        metadata=dict(getattr(response, "metadata", {}) or {}),
    )


class AsyncWriteQueue(BaseMembrane):
    """
    Phase 1 Fix: The Excretion Queue.
    Serializes mass SQLite writes during evolutionary death-waves to prevent 'database is locked'.
    """

    def __init__(self, db_path: str) -> None:
        super().__init__()
        self.db_path = db_path
        self.q = queue.Queue()
        self._running = True
        self.worker = threading.Thread(
            target=self._batch_writer, daemon=True, name="ExcretionQueue"
        )
        self.worker.start()

    def submit(
        self, msg_id: str, source: str, content: str, consumed_eu: float, roi: float
    ) -> None:
        self.q.put((msg_id, source, content, consumed_eu, roi))

    def _batch_writer(self) -> None:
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

    def _flush_batch(self, batch: list[tuple[str, str, str, float, float]]) -> None:
        max_retries = 3
        for attempt in range(max_retries):
            try:
                conn = sqlite3.connect(self.db_path, timeout=30.0)
                conn.execute("PRAGMA journal_mode=WAL")
                cursor = conn.cursor()
                conn.execute("BEGIN IMMEDIATE")
                # Ensure tables exist (shared with MCP server)
                cursor.executescript("""
                    CREATE TABLE IF NOT EXISTS messages (
                        id TEXT PRIMARY KEY,
                        source TEXT,
                        target TEXT,
                        phase INTEGER DEFAULT 0,
                        summary TEXT,
                        content TEXT,
                        constraints TEXT,
                        status TEXT DEFAULT 'pending',
                        created_at REAL,
                        energy_consumed REAL DEFAULT 0,
                        roi_score REAL DEFAULT 0
                    );
                    CREATE TABLE IF NOT EXISTS evolution_metrics (
                        role_name TEXT PRIMARY KEY,
                        lifetime_energy REAL DEFAULT 0,
                        average_roi REAL DEFAULT 0,
                        task_count INTEGER DEFAULT 0
                    );
                """)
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
                return
            except sqlite3.OperationalError as e:
                if "locked" in str(e) and attempt < max_retries - 1:
                    time.sleep(0.5 * (2 ** attempt))
                    continue
                logger.error(f"❌ [D-Genesis] Batch write failed: {e}")
                return
            except (sqlite3.Error, OSError) as e:
                logger.error(f"❌ [D-Genesis] Batch write failed: {e}")
                return


class EvolutionForge(BaseMembrane):
    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Genesis/organs/evolution_forge.py")
        self.db_path = str(ProjectPaths.get_db_path("core", "mcp_messages.db"))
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

    def _create_llm(self, provider_name: str = "ollama") -> object | None:
        try:
            factory = LLMProviderFactory()
            config = LLMConfig(
                model=os.environ.get("BOS_OLLAMA_MODEL", "qwen3.5:4b"),
                base_url=os.environ.get("BOS_OLLAMA_URL", "http://localhost:11434"),
            )
            return factory.create(provider_name, config)
        except (
            KeyError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as exc:
            _log.warning("⚠️ [D-Genesis] LLM provider init failed: %s", exc)
            return None

    def _generate_response(self, llm: object, prompt: str) -> object | None:
        try:
            response = llm.generate(prompt)
        except (
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as exc:
            _log.warning("⚠️ [D-Genesis] LLM generation failed: %s", exc)
            return None

        if inspect.isawaitable(response) or inspect.isasyncgen(response):
            # [FIX] Bridge async LLM response to this sync path
            _log.info("🌉 [D-Genesis] Bridging async LLM response to sync path...")
            try:
                import asyncio  # noqa: PLC0415

                async def _consume_async(res: object) -> object:
                    if inspect.isasyncgen(res):
                        chunks = []
                        async for chunk in res:
                            chunks.append(chunk)
                        return "".join(chunks)
                    return await res

                content = asyncio.run(_consume_async(response))

                return _coerce_llm_bridge_response(content)
            except Exception as e:  # noqa: BLE001
                _log.error(f"❌ [D-Genesis] Failed to bridge async response: {e}")
                return None

        return response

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
        """[PB-5] 实装基于 LLM 的 ROI 评分 (Phase 2 Task 1 Cleanup)"""
        if "EXECUTION FAILED" in content or "StarvationError" in content:
            return 0.0

        llm = self._create_llm("ollama")
        try:
            if llm is None:
                raise RuntimeError("LLM provider unavailable")
            prompt = f"""
            [SYSTEM: EVALUATOR_MODE]
            Evaluate the value of the following agent output.
            OUTPUT: {content[:1000]}

            Instruction: Provide a score between 0.0 and 100.0 based on technical depth, correctness, and structural integrity.
            RESPONSE MUST BE A SINGLE FLOAT NUMBER ONLY.
            """

            res = self._generate_response(llm, prompt)
            if res is None:
                raise RuntimeError("LLM response unavailable")
            # Try to extract a float
            match = re.search(r"(\d+\.\d+|\d+)", res.text)
            if match:
                base_value = float(match.group(1))
            else:
                # Fallback to legacy heuristic if LLM fails
                base_value = self._heuristic_roi(content)

        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ):
            base_value = self._heuristic_roi(content)

        if consumed_eu <= 0:
            consumed_eu = 0.5
        return round(base_value / consumed_eu, 2)

    def _heuristic_roi(self, content: str) -> float:
        """Legacy heuristic ROI calculation as fallback."""
        val = 10.0
        if "{" in content and "}" in content:
            val += 20.0
        if "def " in content or "class " in content:
            val += 30.0
        if "✅" in content or "success" in content.lower():
            val += 40.0
        return val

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
                _effective_trace.trace_id[:8],
                msg_id,
                roi,
            )

    def analyze_and_propose_healing(self, health_score: float, context: dict) -> dict[str, Any]:
        """[PB-5] 调用 LLM 分析系统瓶颈并提出自愈策略。"""
        _log.info(
            f"🧠 [D-Genesis] Analyzing system health (Score: {health_score * 100:.1f}/100)..."
        )

        llm = self._create_llm("ollama")
        try:
            if llm is None:
                raise RuntimeError("LLM provider unavailable")
            # Structured Prompt for reliable JSON output
            prompt = f"""
            [SYSTEM: ARCHITECT_MODE]
            Analyze the following B-OS system health metrics and identify the PRIMARY bottleneck.
            Propose an automated remediation strategy.

            METRICS:
            - System Health Score: {health_score}
            - SLO Violations: {context.get("slo_report", [])}

            STRATEGY OPTIONS:
            1. AUTO_FIX_SQL_INDEX: Use if high latency is detected on database-backed URIs.
            2. AUTO_FIX_METADATA: Use if frontmatter issues or registration errors are suspected.
            3. REFACTOR_SUGGESTION: Use for complex logic bottlenecks.

            RESPONSE MUST BE JSON ONLY:
            {{
                "action": "AUTO_FIX_SQL_INDEX" | "AUTO_FIX_METADATA" | "REFACTOR_SUGGESTION",
                "target": "URI_OR_COLUMN_NAME",
                "reason": "Detailed explanation of the diagnosis",
                "confidence": 0.0-1.0
            }}
            """

            response = self._generate_response(llm, prompt)
            if response is None:
                raise RuntimeError("LLM response unavailable")
            if not response.text:
                _log.warning("[D-Genesis] LLM returned empty response.")
                return {}

            import json

            # Attempt to extract JSON if LLM wraps it in markdown blocks
            text = response.text
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            elif "```" in text:
                text = text.split("```")[1].split("```")[0]

            try:
                strategy = json.loads(text.strip())
                _log.info(
                    f"✅ [D-Genesis] LLM Strategy generated with confidence {strategy.get('confidence', 0)}"
                )
                return strategy
            except json.JSONDecodeError:
                _log.error(f"[D-Genesis] LLM returned unparsable JSON: {response.text}")
                return {}

        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as e:
            _log.warning(f"⚠️ [D-Genesis] LLM healing analysis failed: {e}")
            return {}

    def synthesize_new_tool(self, tool_name: str, failure_context: str) -> dict[str, Any]:
        """[PB-6] Neural Growth Circuit: Generate a new tool implementation based on failure context."""
        _log.info(
            f"🌱 [D-Genesis] Synthesizing new tool '{tool_name}' due to failures: {failure_context[:50]}..."
        )

        llm = self._create_llm("ollama")
        try:
            if llm is None:
                raise RuntimeError("LLM provider unavailable")
            prompt = f"""
            [SYSTEM: CREATOR_MODE]
            The B-OS system lacks a tool required to solve a recurring failure.

            FAILURE CONTEXT:
            {failure_context}

            TOOL NAME REQUESTED:
            {tool_name}

            Instruction:
            Write a complete, self-contained Python module that implements this tool.
            The code MUST contain a function named `execute_tool(params: dict) -> dict`.
            Ensure it is highly defensive, typed, and well-commented.

            RESPONSE MUST BE PURE PYTHON CODE ONLY (No markdown formatting, no explanations).
            """

            response = self._generate_response(llm, prompt)
            if response is None:
                raise RuntimeError("LLM response unavailable")
            code = response.text.replace("```python", "").replace("```", "").strip()

            if not code or "def execute_tool" not in code:
                return {
                    "status": "error",
                    "message": "Generated code is invalid or missing entrypoint.",
                }

            # Save the new tool to a dynamic plugins directory
            import os

            plugin_dir = os.path.abspath(
                os.path.join(
                    os.path.dirname(__file__),
                    "..",
                    "..",
                    "D-Execution",
                    "organs",
                    "plugins",
                    "dynamic",
                )
            )
            os.makedirs(plugin_dir, exist_ok=True)

            tool_path = os.path.join(plugin_dir, f"{tool_name.lower().replace(' ', '_')}.py")
            with open(tool_path, "w", encoding="utf-8") as f:
                f.write(code)

            _log.info(f"✅ [D-Genesis] Tool synthesized and saved to {tool_path}")
            return {"status": "success", "tool_path": tool_path, "code": code}

        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as e:
            _log.error(f"⚠️ [D-Genesis] Tool synthesis failed: {e}")
            return {"status": "error", "message": str(e)}

    def analyze_failures_for_growth(self) -> dict[str, Any]:
        """[PB-6] Analyzes recent errors from FactGraph and triggers ToolFactory if missing tools are detected."""
        _log.info("🧠 [D-Genesis] Analyzing recent failures for potential neural growth...")
        try:
            fact_graph_module = importlib.import_module("organs.D_Memory.organs.fact_graph")
            get_fact_graph = fact_graph_module.get_fact_graph
            graph = get_fact_graph()

            # Fetch recent errors
            error_facts = graph.query(pred="has_error") or graph.query(pred="failed_with")
            if not error_facts:
                return {"status": "success", "message": "No recent errors found."}

            error_msgs = [
                f.get("metadata", {}).get("message", "")
                for f in error_facts[-10:]
                if "metadata" in f
            ]
            context = "\\n".join(error_msgs)

            if (
                "missing tool" in context.lower()
                or "not found" in context.lower()
                or "AttributeError" in context
            ):
                tool_factory_module = importlib.import_module("organs.D_Logos.organs.tool_factory")
                factory = tool_factory_module.ToolFactory()

                # Use a generic name for now, in a real system the LLM would name it
                tool_name = "auto_healed_utility"
                return factory.trigger_growth(tool_name, context)

            return {"status": "success", "message": "No growth required at this time."}

        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as e:
            _log.error(f"⚠️ [D-Genesis] Failure analysis error: {e}")
            return {"status": "error", "message": str(e)}


# Singleton for use in orchestrator
global_forge = EvolutionForge()
