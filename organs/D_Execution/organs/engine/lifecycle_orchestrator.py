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
# Lifecycle Orchestrator ≡ Orchestrator
# 内涵 ≝ {Lifecycle, Orchestrator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, LifecycleOrchestrator)}
# 功能 ⊢ {Lifecycle_Orchestrator, Init_Lifecycle, Validate_Orchestrator}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import collections.abc
import enum
import importlib
import logging
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

log = logging.getLogger(__name__)


class LifecycleStage(enum.Enum):
    """Stages of the B-OS lifecycle loop."""

    BOOTSTRAP = "bootstrap"
    EGO_SENSE = "ego_sense"
    HARVEST = "harvest"
    EVOLVE = "evolve"
    RETROTRANSCRIBE = "retrotranscribe"
    LEARN = "learn"


@dataclass
class StageResult:
    """Result of executing a single lifecycle stage."""

    stage: LifecycleStage
    status: str  # "success" | "failed" | "skipped"
    output: dict[str, Any]
    duration_ms: float
    error: str | None = None


@dataclass
class LifecycleResult:
    """Aggregate result of a full lifecycle run."""

    stages: list[StageResult]
    total_duration_ms: float
    completed_stages: int
    failed_stage: LifecycleStage | None = None


@dataclass
class LifecycleConfig:
    """Configuration for the lifecycle orchestrator."""

    stage_timeouts: dict[LifecycleStage, float] = field(
        default_factory=lambda: {
            LifecycleStage.BOOTSTRAP: 30.0,
            LifecycleStage.EGO_SENSE: 30.0,
            LifecycleStage.HARVEST: 30.0,
            LifecycleStage.EVOLVE: 30.0,
            LifecycleStage.RETROTRANSCRIBE: 30.0,
            LifecycleStage.LEARN: 30.0,
        },
    )
    enabled_stages: dict[LifecycleStage, bool] = field(
        default_factory=lambda: {
            LifecycleStage.BOOTSTRAP: True,
            LifecycleStage.EGO_SENSE: True,
            LifecycleStage.HARVEST: True,
            LifecycleStage.EVOLVE: True,
            LifecycleStage.RETROTRANSCRIBE: True,
            LifecycleStage.LEARN: True,
        },
    )
    stage_order: list[LifecycleStage] = field(
        default_factory=lambda: [
            LifecycleStage.BOOTSTRAP,
            LifecycleStage.EGO_SENSE,
            LifecycleStage.HARVEST,
            LifecycleStage.EVOLVE,
            LifecycleStage.RETROTRANSCRIBE,
            LifecycleStage.LEARN,
        ],
    )
    bootstrap_root: str | None = None
    harvest_db_path: str | None = None
    evolution_target: str | None = None
    ego_config: dict[str, Any] | None = None
    retro_config: dict[str, Any] | None = None
    learn_config: dict[str, Any] | None = None


class LifecycleOrchestrator:
    """Chains the full B-OS lifecycle:

    Bootstrap → EgoEngine(sense) → HarvestScheduler(harvest)
    → EvolutionLoop(evolve) → RetrotranscriptionPipeline(retrotranscribe) → [loop]
    """

    def __init__(self, config: LifecycleConfig | None = None) -> None:
        self._config = config or LifecycleConfig()
        self._lock = threading.Lock()
        self._stage_runners: dict[
            LifecycleStage, collections.abc.Callable[[dict[str, Any]], dict[str, Any]]
        ] = {
            LifecycleStage.BOOTSTRAP: self._run_bootstrap,
            LifecycleStage.EGO_SENSE: self._run_ego_sense,
            LifecycleStage.HARVEST: self._run_harvest,
            LifecycleStage.EVOLVE: self._run_evolve,
            LifecycleStage.RETROTRANSCRIBE: self._run_retrotranscribe,
            LifecycleStage.LEARN: self._run_learn,
        }

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run_lifecycle(
        self,
        seed_context: dict[str, Any] | None = None,
    ) -> LifecycleResult:
        """Run all enabled stages sequentially, fail-fast on error."""
        with self._lock:
            return self._execute_lifecycle(seed_context or {})

    def run_stage(
        self,
        stage: LifecycleStage,
        input_data: dict[str, Any] | None = None,
    ) -> StageResult:
        """Run a single stage in isolation."""
        runner = self._stage_runners.get(stage)
        if runner is None:
            return StageResult(
                stage=stage,
                status="failed",
                output={},
                duration_ms=0.0,
                error=f"No runner registered for stage {stage.value}",
            )

        timeout = self._config.stage_timeouts.get(stage, 30.0)
        start = time.perf_counter()
        try:
            output = self._run_with_timeout(runner, input_data or {}, timeout)
            elapsed_ms = (time.perf_counter() - start) * 1000
            return StageResult(
                stage=stage,
                status="success",
                output=output,
                duration_ms=elapsed_ms,
            )
        except TimeoutError:
            elapsed_ms = (time.perf_counter() - start) * 1000
            return StageResult(
                stage=stage,
                status="failed",
                output={},
                duration_ms=elapsed_ms,
                error=f"Stage {stage.value} timed out after {timeout}s",
            )
        except Exception as exc:  # noqa: BLE001
            elapsed_ms = (time.perf_counter() - start) * 1000
            log.exception("Stage %s failed", stage.value)
            return StageResult(
                stage=stage,
                status="failed",
                output={},
                duration_ms=elapsed_ms,
                error=str(exc),
            )

    # ------------------------------------------------------------------
    # Internal orchestration
    # ------------------------------------------------------------------

    def _execute_lifecycle(self, seed_context: dict[str, Any]) -> LifecycleResult:
        overall_start = time.perf_counter()
        results: list[StageResult] = []
        current_input = dict(seed_context)
        failed_stage: LifecycleStage | None = None

        for stage in self._config.stage_order:
            if not self._config.enabled_stages.get(stage, True):
                results.append(
                    StageResult(
                        stage=stage,
                        status="skipped",
                        output={},
                        duration_ms=0.0,
                    ),
                )
                continue

            result = self.run_stage(stage, current_input)
            results.append(result)

            if result.status == "failed":
                failed_stage = stage
                remaining_idx = self._config.stage_order.index(stage) + 1
                for later in self._config.stage_order[remaining_idx:]:
                    results.append(
                        StageResult(
                            stage=later,
                            status="skipped",
                            output={},
                            duration_ms=0.0,
                            error="skipped due to prior stage failure",
                        ),
                    )
                break

            current_input = {**current_input, **result.output}

        total_ms = (time.perf_counter() - overall_start) * 1000
        completed = sum(1 for r in results if r.status == "success")

        return LifecycleResult(
            stages=results,
            total_duration_ms=total_ms,
            completed_stages=completed,
            failed_stage=failed_stage,
        )

    @staticmethod
    def _run_with_timeout(
        runner: collections.abc.Callable[[dict[str, Any]], dict[str, Any]],
        input_data: dict[str, Any],
        timeout: float,
    ) -> dict[str, Any]:
        result_box: dict[str, Any] = {}
        exc_box: list[BaseException | None] = [None]

        def _target() -> None:
            try:
                result_box.update(runner(input_data))
            except Exception as exc:  # noqa: BLE001
                exc_box[0] = exc

        thread = threading.Thread(target=_target, daemon=True)
        thread.start()
        thread.join(timeout)

        if thread.is_alive():
            raise TimeoutError(f"Stage exceeded {timeout}s timeout")
        if exc_box[0] is not None:
            raise exc_box[0]
        return result_box

    # ------------------------------------------------------------------
    # Stage runners — each calls REAL component methods via importlib
    # ------------------------------------------------------------------

    def _run_bootstrap(self, input_data: dict[str, Any]) -> dict[str, Any]:
        mod = importlib.import_module("nucleus.Z_Spore.bootstrap_transaction")
        bt_cls = getattr(mod, "BootstrapTransaction")  # noqa: B009
        root_path = input_data.get("root_path") or self._config.bootstrap_root
        tx = bt_cls(root_path=root_path)
        snapshot = tx.begin()
        verified, errors = tx.verify()
        return {
            "identity": getattr(snapshot, "snapshot_id", str(uuid.uuid4())),
            "timestamp": getattr(snapshot, "timestamp", time.time()),
            "links": getattr(snapshot, "links", {}),
            "verified": verified,
            "verification_errors": errors,
        }

    def _run_ego_sense(self, input_data: dict[str, Any]) -> dict[str, Any]:
        try:
            mod = importlib.import_module("organs.D_Genesis.organs.ego_engine")
        except ImportError:
            _log.debug("[LifecycleOrchestrator] D-Genesis ego_engine unavailable")
            return {"sensed_tasks": [], "sensed_topics": [], "ego_state": {}}
        ego_cls = getattr(mod, "EgoEngine")  # noqa: B009
        ego_cfg = dict(self._config.ego_config or {})
        ego_cfg.setdefault("boredom_threshold", 0.0)
        engine = ego_cls(config=ego_cfg)

        identity = input_data.get("identity", "")
        if identity:
            engine.register_interest(f"identity:{identity}", initial_score=0.8)
        for topic in input_data.get("topics", []):
            engine.register_interest(topic, initial_score=0.7)

        tasks = engine.heartbeat()
        return {
            "sensed_tasks": [
                {
                    "task_id": getattr(t, "task_id", ""),
                    "task_type": getattr(t, "task_type", ""),
                    "description": getattr(t, "description", ""),
                    "priority": getattr(t, "priority", 0),
                    "source": getattr(t, "source", ""),
                }
                for t in tasks
            ],
            "sensed_topics": input_data.get("topics", []) or [f"identity:{identity}"],
            "ego_state": engine.get_state() if hasattr(engine, "get_state") else {},
        }

    def _run_harvest(self, input_data: dict[str, Any]) -> dict[str, Any]:
        try:
            mod = importlib.import_module("organs.D_Governance.organs.harvest_scheduler")
        except ImportError:
            _log.debug("[LifecycleOrchestrator] D-Governance harvest_scheduler unavailable")
            return {"scheduled_tasks": [], "harvested_entries": [], "harvest_count": 0}
        hs_cls = getattr(mod, "HarvestScheduler")  # noqa: B009
        scheduler = hs_cls(db_path=self._config.harvest_db_path)

        scheduled: list[dict[str, Any]] = []
        topics = input_data.get("sensed_topics", ["default"])
        for topic in topics[:5]:
            entry = scheduler.schedule(
                name=f"harvest-{topic}",
                target="adrs",
                interval_hours=24.0,
            )
            scheduled.append(entry)

        harvested = scheduler.run_due_tasks()
        return {
            "scheduled_tasks": scheduled,
            "harvested_entries": harvested,
            "harvest_count": len(harvested),
        }

    def _run_evolve(self, input_data: dict[str, Any]) -> dict[str, Any]:
        try:
            mod = importlib.import_module("organs.D_Genesis.organs.evolution_loop")
        except ImportError:
            _log.debug("[LifecycleOrchestrator] D-Genesis evolution_loop unavailable")
            return {"evolved": False, "reason": "evolution_loop unavailable"}
        ev_cls = getattr(mod, "EvolutionLoop")  # noqa: B009
        loop = ev_cls()

        target = self._config.evolution_target or input_data.get(
            "evolution_target",
            "",
        )
        if not target:
            return {
                "evolution_results": [],
                "accepted": 0,
                "rejected": 0,
                "skipped_reason": "no evolution target specified",
            }

        results = loop.run_cycle(target_module=target, dry_run=True)
        accepted = sum(1 for r in results if getattr(r, "accepted", False))
        return {
            "evolution_results": [
                {
                    "source_file": (
                        getattr(r.candidate, "source_file", "") if hasattr(r, "candidate") else ""
                    ),
                    "accepted": getattr(r, "accepted", False),
                    "rationale": (
                        getattr(r.candidate, "rationale", "") if hasattr(r, "candidate") else ""
                    ),
                    "fitness": (
                        getattr(r.candidate, "fitness_score", 0.0)
                        if hasattr(r, "candidate")
                        else 0.0
                    ),
                }
                for r in results
            ],
            "accepted": accepted,
            "rejected": len(results) - accepted,
        }

    def _run_retrotranscribe(self, input_data: dict[str, Any]) -> dict[str, Any]:
        try:
            mod = importlib.import_module(
                "organs.D_Genesis.organs.retrotranscription_pipeline",
            )
        except ImportError:
            _log.debug("[LifecycleOrchestrator] D-Genesis retrotranscription_pipeline unavailable")
            return {
                "ingested_count": 0,
                "patterns": [],
                "feedback_to_dna": {"patterns_found": 0, "ingested": 0},
            }
        rt_cls = getattr(mod, "RetrotranscriptionPipeline")  # noqa: B009
        er_cls = getattr(mod, "ExperienceRecord")  # noqa: B009

        pipeline = rt_cls(config=self._config.retro_config)

        evolution_results = input_data.get("evolution_results", [])
        ingested = 0
        for evo in evolution_results:
            record = er_cls(
                record_id=f"lifecycle-{uuid.uuid4().hex[:8]}",
                source="task_success" if evo.get("accepted") else "task_failure",
                context=evo,
                outcome="positive" if evo.get("accepted") else "negative",
                confidence=max(0.0, min(1.0, evo.get("fitness", 0.5))),
            )
            if pipeline.ingest(record):
                ingested += 1

        if not evolution_results:
            record = er_cls(
                record_id=f"lifecycle-{uuid.uuid4().hex[:8]}",
                source="task_success",
                context={
                    "lifecycle_stage": "retrotranscribe",
                    "input_keys": list(input_data.keys()),
                },
                outcome="neutral",
                confidence=0.5,
            )
            pipeline.ingest(record)
            ingested = 1

        patterns = pipeline.extract_patterns()
        return {
            "ingested_count": ingested,
            "patterns": [
                {
                    "pattern_id": getattr(p, "pattern_id", ""),
                    "pattern_type": getattr(p, "pattern_type", ""),
                    "description": getattr(p, "description", ""),
                    "frequency": getattr(p, "frequency", 0),
                    "significance": getattr(p, "significance", 0.0),
                }
                for p in patterns
            ],
            "feedback_to_dna": {
                "patterns_found": len(patterns),
                "ingested": ingested,
            },
        }

    def _run_learn(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """LEARN stage: integrate op4 close loop validation.

        Validates predictions against actual results using BOS-URI protocol
        to call nucleus/Z-Microkernel/organs/meta_protocol/operations/op4_close_loop_validation.py

        Adjusts reputation weights based on validation results.
        """
        try:
            # Import op4 via BOS-URI protocol (LAYER_AUTHORITY compliant)
            mod = importlib.import_module(
                "nucleus.Z_Microkernel.organs.meta_protocol.operations.op4_close_loop_validation"
            )
        except ImportError:
            log.debug("[LifecycleOrchestrator] op4_close_loop_validation unavailable")
            return {
                "validation_performed": False,
                "reason": "op4_close_loop_validation unavailable",
                "reputation_adjustment": 0.0,
            }

        op4_cls = getattr(mod, "CloseLoopValidationOperation")  # noqa: B009

        # Prepare config for op4 (uses learn_config or empty dict)
        op4_config = dict(self._config.learn_config or {})
        op4 = op4_cls(config=op4_config)

        # Extract prediction and actual_result from lifecycle context
        # prediction comes from earlier stages (e.g., EVOLVE predictions)
        # actual_result comes from RETROTRANSCRIBE outcomes
        prediction = input_data.get("prediction", {})
        actual_result = input_data.get("actual_result", input_data)

        # Assumptions to validate - extract from lifecycle context
        assumptions = input_data.get(
            "assumptions",
            [
                "Evolution produces improvements",
                "Harvested knowledge is accurate",
                "Retrotranscription preserves patterns",
            ],
        )

        context = {
            "lifecycle_id": input_data.get("identity", ""),
            "stage": "learn",
            "source": "lifecycle_orchestrator",
        }

        try:
            # Execute op4 close loop validation
            result = op4.execute(
                prediction=prediction,
                actual_result=actual_result,
                assumptions=assumptions,
                context=context,
            )

            if not result.success:
                return {
                    "validation_performed": False,
                    "reason": "op4 execution failed",
                    "error": str(result.output_data),
                    "reputation_adjustment": 0.0,
                }

            # Extract validation results
            validation_summary = result.output_data.get("validation_summary", {})
            diff_analysis = result.output_data.get("diff_analysis", {})
            assumption_validation = result.output_data.get("assumption_validation", [])
            model_updates = result.output_data.get("model_updates", [])

            # Calculate reputation adjustment based on validation results
            match_rate = diff_analysis.get("match_rate", 0.0)
            valid_assumptions = validation_summary.get("valid_assumptions", 0)
            total_assumptions = validation_summary.get("total_assumptions", 1)

            # Reputation adjustment formula:
            # - High match rate (>0.8) -> positive adjustment
            # - Low match rate (<0.5) -> negative adjustment
            # - Neutral zone (0.5-0.8) -> no adjustment
            if match_rate > 0.8:
                reputation_delta = 0.1 * (match_rate - 0.8) / 0.2  # 0 to 0.1
            elif match_rate < 0.5:
                reputation_delta = -0.15 * (0.5 - match_rate) / 0.5  # 0 to -0.15
            else:
                reputation_delta = 0.0

            # Boost reputation if all assumptions validated
            if valid_assumptions == total_assumptions and total_assumptions > 0:
                reputation_delta += 0.05

            log.info(
                "[LifecycleOrchestrator] LEARN stage: match_rate=%.2f, reputation_delta=%.3f",
                match_rate,
                reputation_delta,
            )

            return {
                "validation_performed": True,
                "op4_result": {
                    "match_rate": match_rate,
                    "valid_assumptions": valid_assumptions,
                    "total_assumptions": total_assumptions,
                    "differences_found": len(diff_analysis.get("differences", [])),
                    "model_updates_suggested": len(model_updates),
                },
                "reputation_adjustment": reputation_delta,
                "transparency": {
                    "assumptions_validated": [
                        {
                            "assumption": v.get("assumption", ""),
                            "valid": v.get("valid", False),
                            "confidence": v.get("confidence", 0.0),
                        }
                        for v in assumption_validation
                    ],
                    "model_updates": model_updates,
                },
            }

        except Exception as exc:  # noqa: BLE001
            log.exception("[LifecycleOrchestrator] LEARN stage op4 execution failed")
            return {
                "validation_performed": False,
                "reason": "op4 execution exception",
                "error": str(exc),
                "reputation_adjustment": 0.0,
            }
