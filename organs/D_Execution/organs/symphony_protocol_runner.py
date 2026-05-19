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
# Symphony Protocol Runner ≡ Module
# 内涵 ≝ {Symphony, Protocol, Runner}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SymphonyProtocolRunner)}
# 功能 ⊢ {Symphony_Protocol, Protocol_Runner, Runner_Init}
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
Symphony protocol runner — extracted orchestration flow for ArterialOrchestrator.
"""


import asyncio
import json
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator


_log = logging.getLogger(__name__)
logger = logging.getLogger("bos.arterial_orchestrator")


def _load_holo_memory() -> type[object] | None:
    try:
        return __import__("organs.D_Memory.organs.holo_memory", fromlist=["HoloMemory"]).HoloMemory
    except (ImportError, AttributeError):
        return None


class SymphonyProtocolRunner:
    def __init__(self, orchestrator: ArterialOrchestrator) -> None:
        self._orchestrator = orchestrator

    async def master_approve(self, phase_name: str, vision_id: str) -> bool:
        if self._orchestrator._master_worker == "W-SYSTEM-PROXY":
            logger.info("⚖️ [Orchestrator] System Proxy auto-approving %s", phase_name)
            return True
        logger.info(
            "⚖️ [Orchestrator] Requesting Master (%s) approval for %s...",
            self._orchestrator._master_worker,
            phase_name,
        )
        payload = {"phase": phase_name, "vision_id": vision_id, "action": "REVIEW_AND_APPROVE"}
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            result = await Router.call(
                f"bos://agent/{self._orchestrator._master_worker}/review", payload
            )
            if result.get("status") == "success" and result.get("approved"):
                logger.info(
                    "✅ [Orchestrator] Master approved %s: %s", phase_name, result.get("reason")
                )
                return True
            logger.warning(
                "❌ [Orchestrator] Master rejected %s: %s", phase_name, result.get("reason")
            )
            return False
        except asyncio.CancelledError:
            logger.warning("⚠️ [Orchestrator] Master approval cancelled for %s", phase_name)
            raise
        except TimeoutError as e:
            logger.error("⚠️ [Orchestrator] Master approval timed out for %s: %s", phase_name, e)
            return False

    async def execute(self, vision_id: str) -> None:
        _log.info("🎵 [Orchestrator] Running Symphony Protocol for Vision: %s", vision_id)
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            sense_res = await Router.call("bos://genesis/ego/sense")
            if sense_res.get("status") == "success":
                state = sense_res["state"]
                eval_res = await Router.call("bos://genesis/ego/evaluate", {"state": state})
                if eval_res.get("status") == "success" and eval_res["motivation"] == "SURVIVE":
                    _log.warning("⚠️ [Orchestrator] SURVIVE mode (EU=%.2f).", state["eu_balance"])
                    await asyncio.sleep(2.0)
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            TypeError,
            ValueError,
            OSError,
            RuntimeError,
            TimeoutError,
            ConnectionError,
        ) as e:
            _log.debug("[Orchestrator] Ego intervention skipped: %s", e)

        record = self._orchestrator._store.get(vision_id)
        if not record:
            logger.error("Vision %s not found in store.", vision_id)
            return
        current_phase = record.metadata.get("current_phase", "ANCHORING")
        context = record.metadata.get("context_snapshot", {})
        context = await self._orchestrator._inject_harvest_knowledge(vision_id, record.intent, context)
        self._orchestrator._master_worker = self._orchestrator._recruit_symphony_master(vision_id)
        _log.info(f"🎭 [Orchestrator] Master worker for {vision_id}: {self._orchestrator._master_worker}")

        for phase_key, phase_fn, phase_label, next_phase in [
            ("ANCHORING", self._orchestrator._phase_anchoring, "Anchoring", "SCAFFOLDING"),
            ("SCAFFOLDING", self._orchestrator._phase_scaffolding, "Scaffolding", "IMPLEMENTATION"),
            ("IMPLEMENTATION", self._orchestrator._phase_implementation, "Implementation", "POLISHING"),
            ("POLISHING", self._orchestrator._phase_polishing, "Polishing", "COMPLETED"),
        ]:
            if current_phase == phase_key:
                _log.info(f"🚀 [Orchestrator] Entering phase: {phase_label} for {vision_id}")
                await phase_fn(vision_id)

                # [FIX-REAL-WAIT-STRICT] For Implementation phase, wait until ALL sub-tasks are done and VERIFIED
                if phase_key == "IMPLEMENTATION":
                    _log.info(f"⏳ [Orchestrator] Waiting for ALL sub-tasks of {vision_id} to finish...")

                    while True:
                        await asyncio.sleep(2)
                        try:
                            # 1. Check logical completion in task_records
                            total_res = self._orchestrator._store.fetch_one(
                                "SELECT count(*) FROM task_records WHERE parent_id=?",
                                (vision_id,)
                            )
                            total_count = total_res[0] if total_res else 0

                            done_res = self._orchestrator._store.fetch_one(
                                "SELECT count(*) FROM task_records WHERE parent_id=? AND state='completed'",
                                (vision_id,)
                            )
                            done_count = done_res[0] if done_res else 0

                            if total_count > 0:
                                _log.info(f"📊 [Orchestrator] Implementation Progress: {done_count}/{total_count} tasks marked done.")

                                if done_count >= total_count:
                                    # 2. [RFC-039] VERIFICATION GATE: Check physical output in task_results
                                    evidence_res = self._orchestrator._store.fetch_one(
                                        "SELECT count(*) FROM task_results WHERE task_id IN "
                                        "(SELECT task_id FROM task_records WHERE parent_id=?) "
                                        "AND success=1 AND output != '' AND output != 'null'",
                                        (vision_id,)
                                    )
                                    evidence_count = evidence_res[0] if evidence_res else 0

                                    _log.info(f"🛡️ [Orchestrator] Physical Evidence: {evidence_count}/{total_count} artifacts verified.")

                                    if evidence_count >= total_count:
                                        _log.info(f"🎯 [Orchestrator] All tasks and physical evidence verified for {vision_id}. Proceeding.")
                                        break
                                    else:
                                        _log.warning(f"⚠️ [Orchestrator] Tasks marked done but physical evidence missing for {vision_id}. Retrying check...")
                            else:
                                _log.warning(f"⚠️ [Orchestrator] No sub-tasks found for {vision_id}. Moving to Polishing.")
                                break
                        except Exception as e:  # noqa: BLE001
                            _log.error(f"Error in verification gate: {e}")
                            break

                _log.info(f"⚖️ [Orchestrator] Phase {phase_label} done, requesting master approval...")
                if not await self._orchestrator._master_approve(phase_label, vision_id):
                    _log.warning(f"❌ [Orchestrator] Phase {phase_label} rejected by master.")
                    return
                current_phase = next_phase
                _log.info(f"✅ [Orchestrator] Phase {phase_label} approved. Transitioning to {current_phase}")
                self._orchestrator.checkpoint_vision(vision_id, current_phase, context)
        logger.info("✅ [Orchestrator] Symphony Protocol finalized for %s.", vision_id)
        await self.post_symphony(vision_id)

    async def post_symphony(self, vision_id: str) -> None:
        if not self._orchestrator._arena:
            return
        review_report = self._orchestrator._arena.perform_final_review(vision_id)
        verdict = review_report.get("verdict", "FAILED")
        try:
            from nucleus.Z_Microkernel.organs.uri_router import Router

            await Router.call(
                "bos://economy/reputation/report",
                {
                    "node_id": "LOCAL-NODE",
                    "success": verdict == "PASSED",
                    "quality": 1.0 if verdict == "PASSED" else 0.2,
                },
            )
        except (
            ImportError,
            ModuleNotFoundError,
            OSError,
            TimeoutError,
            ConnectionError,
        ) as e:
            _log.warning("Reputation report failed: %s", e)
        if self._orchestrator._evolver and verdict == "PASSED":
            self._orchestrator._evolver.solidify_knowledge_to_archetype(review_report)
        try:
            if self._orchestrator._master_worker:
                delta = 0.1 if verdict == "PASSED" else -0.05
                Ledger = __import__(
                    "organs.D_Economy.organs.energy_ledger", fromlist=["Ledger"]
                ).Ledger
                Ledger.adjust_worker_leverage(self._orchestrator._master_worker, delta)
        except (ImportError, ModuleNotFoundError, TypeError, ValueError, AttributeError) as e:
            logger.warning("⚠️ [Orchestrator] leverage adjustment failed: %s", e)
        uri_report = f"bos://memory/workspace/{vision_id}/final_review"
        try:
            memory = _load_holo_memory()()
            memory.write(key=uri_report, value=json.dumps(review_report), sacred=True)
        except (ImportError, TypeError, ValueError, OSError) as exc:
            _log.info("⚠️ [Orchestrator] Failed to persist review report: %s", exc)
