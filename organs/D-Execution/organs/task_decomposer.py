# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

import asyncio
import importlib
import json
import logging
import threading
import uuid
from typing import Any

_log = logging.getLogger(__name__)
logger = logging.getLogger("bos.arterial_orchestrator")


class TaskDecomposer:
    """Decomposes visions into tasks and manages execution phases."""

    def __init__(self, store, db_path: str = "") -> None:
        self._store = store
        self.db_path = db_path

    def decompose_vision(self, vision_id: str) -> None:
        from organs.D_Execution.organs.engine.task_store import TaskRecord, TaskState

        vision_record = self._store.get(vision_id)
        if not vision_record:
            logger.error(f"Vision {vision_id} not found in store.")
            return
        vision_text = vision_record.intent
        _log.info("🧠 [Orchestrator] Decomposing Vision semantically: '%s'", vision_text)
        vision_lower = vision_text.lower()
        tasks_to_create = []
        if "security" in vision_lower or "flaw" in vision_lower or "audit" in vision_lower:
            tasks_to_create.append(
                {"summary": "Security Code Audit", "capability_req": "infra.scan"}
            )
        elif "write" in vision_lower or "code" in vision_lower or "implement" in vision_lower:
            tasks_to_create.append(
                {"summary": "Write Implementation", "capability_req": "code.refinement"}
            )
        elif "schema" in vision_lower or "database" in vision_lower or "model" in vision_lower:
            tasks_to_create.append(
                {"summary": "Design Data Model", "capability_req": "architecture.design"}
            )
        else:
            tasks_to_create.append(
                {"summary": "Analyze Requirement", "capability_req": "infra.scan"}
            )
            tasks_to_create.append(
                {"summary": "Implement Solution", "capability_req": "code.refinement"}
            )
        for t in tasks_to_create:
            tid = f"TASK-{uuid.uuid4().hex[:8].upper()}"
            sub_record = TaskRecord(
                task_id=tid,
                parent_id=vision_id,
                intent=t["summary"],
                task_type="task",
                role_id=t["capability_req"],
                state=TaskState.pending,
            )
            self._store.save(sub_record)
            if t["capability_req"] == "code.refinement":
                polish_tid = f"TASK-{uuid.uuid4().hex[:8].upper()}"
                self._store.save(
                    TaskRecord(
                        task_id=polish_tid,
                        parent_id=tid,
                        intent="Review & Polish",
                        task_type="task",
                        role_id="code.refinement",
                        state=TaskState.pending,
                    )
                )
        self._store.transition(vision_id, TaskState.decomposed)
        _log.info(
            "✅ [Orchestrator] Vision decomposed into %d specialized tasks.", len(tasks_to_create)
        )

    async def inject_harvest_knowledge(
        self,
        vision_id: str,
        content: str,
        context: dict[str, Any],
    ) -> dict[str, Any]:
        """Enrich context with harvested knowledge from D-KnowledgeIntegration."""
        try:
            mod = importlib.import_module("organs.D_KnowledgeIntegration.services.context_injector")
            injector = mod.get_context_injector()
        except (ImportError, ModuleNotFoundError, AttributeError) as exc:
            _log.debug("[Orchestrator] Knowledge injector unavailable: %s", exc)
            return context

        try:
            enriched_prompt = await injector.inject_harvest_context(
                persona="symphony_orchestrator",
                task_msg={"role": "user", "content": content},
                workspace_path=str(self.db_path),
                knowledge_query=content[:200],
            )
            if enriched_prompt:
                context["knowledge_context"] = enriched_prompt
                _log.info(
                    "[Orchestrator] Knowledge injection OK (%d chars) for %s",
                    len(enriched_prompt),
                    vision_id,
                )
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.debug("[Orchestrator] Knowledge injection skipped: %s", exc)
        return context

    async def phase_scaffolding(self, vision_id: str) -> None:
        _log.info("🏗️ [Phase 2: Scaffolding] Preparing workspaces for {vision_id}...")
        record = self._store.get(vision_id)
        vision_text = record.intent if record else "Unknown Vision"
        scaffold_json = json.dumps(
            {
                "vision_id": vision_id,
                "vision_text": vision_text,
                "status": "SCAFFOLDING_COMPLETE",
                "instructions": "Follow the architectural guidelines in SOUL.md.",
            },
            indent=2,
        )
        uri = f"bos://memory/workspace/{vision_id}/scaffold"
        try:
            HM = __import__(
                "organs.D_Memory.organs.holo_memory", fromlist=["HoloMemory"]
            ).HoloMemory
            memory = HM()
            memory.write(key=uri, value=scaffold_json, sacred=True)
            memory.consolidate(uri)
        except (ImportError, OSError) as exc:
            _log.info("⚠️ [Orchestrator] Failed to write scaffold to HoloMemory: %s", exc)
        await asyncio.sleep(0.1)

    async def phase_polishing(self, vision_id: str) -> None:
        import sqlite3

        from organs.D_Execution.organs.engine.task_store import TaskState

        _log.info("✨ [Phase 4: Polishing] Reviewing artifacts for {vision_id}...")
        try:
            cur = self._store._conn.execute(
                "SELECT task_id, intent, state FROM task_records "
                "WHERE parent_id=? OR parent_id IN "
                "(SELECT task_id FROM task_records WHERE parent_id=?)",
                (vision_id, vision_id),
            )
            tasks = cur.fetchall()
        except sqlite3.Error:
            tasks = []
        all_completed = all(
            t["state"] == "completed" for t in tasks if t["intent"] != "Review & Polish"
        )
        if not all_completed:
            _log.info("⚠️ [Orchestrator] Not all tasks completed for {vision_id}.")
            return
        # @Devil Code Review
        _log.info("😈 [Orchestrator] Invoking @Devil persona for code review...")
        try:
            from organs.D_Execution.organs.conflict_resolver import DeterministicConflictResolver

            task_dicts = [
                {"id": t["task_id"], "summary": t["intent"], "status": t["state"].upper()}
                for t in tasks
            ]
            llm_provider = None
            try:
                from organs.D_Execution.organs.llm_provider import LLMProviderFactory

                llm_provider = LLMProviderFactory().create("ollama")
            except (ImportError, ModuleNotFoundError, AttributeError, OSError, RuntimeError):
                pass
            review = DeterministicConflictResolver().review_with_fallback(
                vision_id=vision_id, tasks=task_dicts, llm_provider=llm_provider
            )
            _log.info(
                "😈 [@Devil %s Assessment]: %s (score=%.2f)",
                review["method"].upper(),
                review["assessment"],
                review.get("score", -1),
            )
            if review.get("issues"):
                for issue in review["issues"]:
                    _log.info("  ⚠️ %s", issue)
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as e:
            _log.warning(f"⚠️ [Orchestrator] @Devil review failed: {e}")
        # Sovereign Shield Intent Audit
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            record = self._store.get(vision_id)
            declared_intent = record.intent if record else "Unknown Intent"
            action_ledger = [t["intent"] for t in tasks]

            def _run_audit():
                try:
                    res = asyncio.run(
                        Router.call(
                            "bos://immunity/audit_intent",
                            {
                                "agent_id": f"VisionOwner-{vision_id}",
                                "declared_intent": declared_intent,
                                "action_ledger": action_ledger,
                            },
                        )
                    )
                    if res and res.get("blocked"):
                        _log.critical(
                            f"🛑 [Orchestrator] Vision {vision_id} blocked by Sovereign Shield!"
                        )
                except (
                    AttributeError,
                    TypeError,
                    ValueError,
                    OSError,
                    RuntimeError,
                    TimeoutError,
                    ConnectionError,
                ) as exc:
                    _log.debug(f"[Orchestrator] Intent audit skipped/failed: {exc}")

            threading.Thread(target=_run_audit, daemon=True).start()
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
        ) as e:
            _log.warning(f"⚠️ [Orchestrator] Failed to trigger intent audit: {e}")
        for t in tasks:
            if t["intent"] == "Review & Polish":
                self._store.transition(t["task_id"], TaskState.completed)
        self._store.transition(vision_id, TaskState.completed)
        _log.info("✅ [Orchestrator] Polishing complete. Vision {vision_id} successfully realized.")
