import logging
import os
import sqlite3
import sys
import time
import uuid
from typing import Any
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: D-Execution/rules/agent_lifecycle.md
Layer: L3
Constraint: "[!!] BACKWARD_COMPATIBLE_SEMANTIC_ORCHESTRATOR"
Summary: >
  SemanticOrchestrator — backward-compatible replacement for
  ArterialOrchestrator.decompose_vision().  Uses VisionParser for LLM-driven
  (or rule-based) task decomposition, and CapabilityMatcher for three-tier
  worker assignment.  Exports TaskEnvelope as a convenience re-export.
Tags:
  - orchestrator
  - semantic
  - swarm
  - p2
  - backward-compat
---
"""
# ─────────────────────────────────────────────────────────────────────────────
# organs/D-Execution/organs/semantic_orchestrator.py
# SemanticOrchestrator — semantic decompose_vision() with worker assignment
# ─────────────────────────────────────────────────────────────────────────────

_log = logging.getLogger(__name__)
# ── sys.path bootstrap (follows agent_orchestrator.py pattern) ────────────────
try:
    _project_root = os.environ.get("BOS_ROOT")
    if not _project_root:
        _cur = os.path.dirname(os.path.abspath(__file__))
        while _cur != "/":
            if os.path.exists(os.path.join(_cur, "nucleus")) and os.path.exists(
                os.path.join(_cur, "organs")
            ):
                _project_root = _cur
                break
            _cur = os.path.dirname(_cur)

    if _project_root and _project_root not in sys.path:
        sys.path.insert(0, _project_root)

    # Z-Microkernel organs for bare imports (base_membrane, synapse_registry…)
    _mk_organs = os.path.join(_project_root or ".", "nucleus", "Z-Microkernel", "organs")
    if os.path.isdir(_mk_organs) and _mk_organs not in sys.path:
        sys.path.insert(0, _mk_organs)

    # D-Execution engine for VisionParser / CapabilityMatcher
    _engine_dir = os.path.join(
        _project_root or ".",
        "organs",
        "D-Execution",
        "organs",
        "engine",
    )
    if os.path.isdir(_engine_dir) and _engine_dir not in sys.path:
        sys.path.insert(0, _engine_dir)
except (TypeError, ValueError, AttributeError) as e:
    _log.error("%s: %s", type(e).__name__, e)
    _project_root = None

# ── BaseMembrane ──────────────────────────────────────────────────────────────
try:
    from base_membrane import BaseMembrane  # type: ignore[import]
except ImportError:
    # Ultra-thin fallback for isolated testing
    class BaseMembrane:  # type: ignore[misc]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = str(uuid.uuid4())
            self.status = "ACTIVE"
            self.energy_consumed = 0.0

        def _constraint_check(self, operation: str = "unknown") -> None:
            pass

        def initialize(self) -> None:
            self.status = "ACTIVE"

        def shutdown(self) -> None:
            self.status = "SHUTDOWN"

        def validate_internal_state(self) -> bool:
            return True

        def call(self, action: str, params: dict = None) -> dict:
            return {"status": "error", "message": "BaseMembrane stub"}


# ── VisionParser & TaskEnvelope ───────────────────────────────────────────────
try:
    from vision_parser import TaskEnvelope, VisionParser  # type: ignore[import]
except ImportError:
    # Fallback: import directly from the sibling engine package
    try:
        from engine.vision_parser import TaskEnvelope, VisionParser  # type: ignore[import]
    except ImportError:
        from organs.D_Execution.organs.engine.vision_parser import (  # type: ignore[import]
            TaskEnvelope,
            VisionParser,
        )

# ── CapabilityMatcher ─────────────────────────────────────────────────────────
try:
    from capability_matcher import CapabilityMatcher  # type: ignore[import]
except ImportError:
    try:
        from engine.capability_matcher import CapabilityMatcher  # type: ignore[import]
    except ImportError:
        from organs.D_Execution.organs.engine.capability_matcher import (  # type: ignore[import]
            CapabilityMatcher,
        )

# ── WorkerHandle (optional — only needed when assigning from explicit lists) ──
try:
    from nucleus.interfaces.swarm import WorkerHandle  # type: ignore[import]
except ImportError:
    WorkerHandle = None  # type: ignore[assignment,misc]

# Re-export TaskEnvelope at this module level for callers who import from here
__all__ = [
    "SemanticOrchestrator",
    "TaskEnvelope",
]

logger = logging.getLogger("bos.semantic_orchestrator")

# ── Default task DB path (mirrors ArterialOrchestrator) ───────────────────────
_DEFAULT_DB_PATH = str(ProjectPaths.get_db_path("execution", "tasks.db"))


# ─────────────────────────────────────────────────────────────────────────────
# SemanticOrchestrator
# ─────────────────────────────────────────────────────────────────────────────


from organs.D_Execution.organs.intent_particle import IntentParticle, MetabolicStage


class SemanticOrchestrator(BaseMembrane):
    """
    Semantic replacement for :class:`ArterialOrchestrator`.

    Provides
    --------
    ``decompose(vision_text, total_eu_budget)``
        Parse a raw vision string → list of :class:`TaskEnvelope` with
        worker assignments.

    ``decompose_vision_compat(vision_id)``
        Legacy shim: reads vision content from the task DB (same format as
        ``ArterialOrchestrator.decompose_vision``), decomposes it, persists
        tasks, and returns a list of dicts matching the old schema so that
        ``ArterialOrchestrator`` can swap in this orchestrator with zero
        call-site changes::

            # Migration pattern inside ArterialOrchestrator:
            sem = SemanticOrchestrator()
            tasks = sem.decompose_vision_compat(vision_id)

    Design notes
    ------------
    * Never fails hard — all LLM/registry errors are caught and degraded.
    * EU costs 0 per decomposition cycle (Tiers 1-3 all cost 0 EU).
    * TaskEnvelope is also re-exported from this module.
    """

    def __init__(
        self,
        db_path: str | None = None,
        default_eu_budget: float = 5000.0,
    ) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/semantic_orchestrator.py")
        self.db_path: str = db_path or _DEFAULT_DB_PATH
        self.default_eu_budget = default_eu_budget

        self._parser = VisionParser()

        try:
            from organs.D_Memory.organs.role_manager import RoleManager

            # Use the seeded roles DB in Z-Spore
            roles_db = os.path.join(_project_root, "nucleus/Z-Spore/seeds/roles.db")
            if os.path.exists(os.path.dirname(roles_db)):
                role_mgr = RoleManager(db_path=roles_db)
                self._matcher = CapabilityMatcher(role_mgr)
            else:
                self._matcher = CapabilityMatcher(None)
        except sqlite3.Error as e:
            _log.error("%s: %s", type(e).__name__, e)
            self._matcher = CapabilityMatcher(None)  # Fallback

        # Ensure DB schema exists (idempotent)
        try:
            self._ensure_schema()
        except sqlite3.Error as exc:
            logger.warning(f"[SemanticOrchestrator] DB schema setup failed: {exc}")

    # ── Schema ────────────────────────────────────────────────────────────────

    def _ensure_schema(self) -> None:
        """Create visions/tasks tables if absent (mirrors ArterialOrchestrator)."""
        try:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        except sqlite3.Error as e:
            _log.error("%s: %s", type(e).__name__, e)
            pass

        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS visions (
                    id TEXT PRIMARY KEY,
                    content TEXT,
                    status TEXT,
                    created_at REAL
                )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    parent_id TEXT,
                    summary TEXT,
                    capability_req TEXT,
                    assigned_worker TEXT,
                    status TEXT,
                    eu_cost REAL DEFAULT 0.0,
                    feedback TEXT,
                    created_at REAL,
                    updated_at REAL
                )"""
            )
            conn.commit()
        finally:
            conn.close()

    # ── Core decomposition ────────────────────────────────────────────────────

    def decompose(
        self,
        vision_text: str,
        total_eu_budget: float = 5000.0,
    ) -> list[TaskEnvelope]:
        """
        Semantically decompose *vision_text* into worker-assigned TaskEnvelopes.

        Args:
            vision_text:     Natural-language task/vision description.
            total_eu_budget: EU budget to distribute across resulting tasks.

        Returns:
            Non-empty list of :class:`TaskEnvelope` instances, each with
            ``context["assigned_worker"]`` populated when a matching worker
            was found in the SynapseRegistry.
        """
        self._constraint_check(f"decompose: {vision_text[:40]}")

        envelopes = self._parser.parse(vision_text, total_eu_budget)

        # Attempt worker assignment for each envelope
        for envelope in envelopes:
            try:
                worker = self._matcher.match_from_registry(envelope.capability_hint)
                if worker is not None:
                    envelope.context["assigned_worker"] = worker.worker_id
                    envelope.context["assigned_worker_capabilities"] = worker.capabilities
                else:
                    envelope.context["assigned_worker"] = None
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(
                    f"[SemanticOrchestrator] Worker assignment failed for "
                    f"'{envelope.capability_hint}': {exc}"
                )
                envelope.context["assigned_worker"] = None

        logger.info(f"[SemanticOrchestrator] decompose() → {len(envelopes)} envelopes")
        return envelopes

    def decompose_vision_particle(self, vision_particle: Any) -> list[Any]:
        """
        将 VisionParticle 自动展开为分形的 Symphony 任务流并利用 CapabilityMatcher 招募虚拟角色。
        Args:
            vision_particle: VisionParticle 实例
        Returns:
            list[IntentParticle]: 完成任务拆解与角色分配后的子意图粒子列表
        """
        try:
            from intent_digestor import IntentDigestor

            digestor = IntentDigestor(db_path=self.db_path)

            # 1. 使用 D-Logos 的元演化能力（已集成在 IntentDigestor 中）进行分形拆解
            sub_particles = digestor.digest(vision_particle, use_llm=True)

            # 2. 动态分化和招募虚拟角色 (Role 分化)
            for p in sub_particles:
                try:
                    # 将 required_capabilities 转为字符串提示，或者直接利用列表匹配
                    caps_hint = (
                        ",".join(p.required_capabilities) if p.required_capabilities else "general"
                    )
                    worker = self._matcher.match_from_registry(caps_hint)

                    if worker:
                        p.assigned_worker = worker.worker_id
                        p.assigned_role = worker.capabilities[0] if worker.capabilities else None
                        logger.info(
                            f"[SemanticOrchestrator] Assigned {worker.worker_id} to particle {p.id}"
                        )
                    else:
                        p.assigned_worker = "PENDING_ASSIGNMENT"
                        logger.warning(
                            f"[SemanticOrchestrator] No suitable worker for {p.id} ({caps_hint})"
                        )
                except (TypeError, ValueError, AttributeError) as e:
                    logger.error(
                        f"[SemanticOrchestrator] Capability matching failed for {p.id}: {e}"
                    )

            return sub_particles
        except (TypeError, ValueError, AttributeError) as e:
            logger.error(f"[SemanticOrchestrator] Failed to decompose vision particle: {e}")
            return []

    # ── Legacy compatibility shim ─────────────────────────────────────────────

    def assign_role(self, particle: IntentParticle) -> IntentParticle:
        """
        Assign a role to an IntentParticle using CapabilityMatcher.
        Supports dynamic role 'differentiation' if no match is found.
        """
        if self._matcher:
            match = None
            try:
                # Try L2 Organ interface: match(particle)
                match = self._matcher.match(particle)
            except TypeError:
                # Fallback to Engine interface: match(capability, workers)
                # or match_from_registry(capability)
                cap = particle.required_capabilities[0] if particle.required_capabilities else "*"
                if hasattr(self._matcher, "match_from_registry"):
                    match = self._matcher.match_from_registry(cap)

            if match:
                particle.assigned_role = getattr(match, "role_id", str(match))
                particle.stage = MetabolicStage.ABSORBED
            else:
                # Dynamic Differentiation: Create a virtual role for this specific intent
                virtual_role_id = f"VIRTUAL-{particle.intent[:10].upper()}-{uuid.uuid4().hex[:4].upper()}"
                particle.assigned_role = virtual_role_id
                particle.stage = MetabolicStage.ABSORBED
                logger.info(f"[SemanticOrchestrator] Differentiated virtual role: {virtual_role_id}")

        return particle

    def decompose_vision_compat(self, vision_id: str) -> list[dict[str, Any]]:
        """
        Legacy shim that replicates the behaviour of
        ``ArterialOrchestrator.decompose_vision(vision_id)``.

        Reads the vision content from the task DB, runs the semantic
        decomposition pipeline, persists the resulting tasks, and returns a
        list of dicts that match the ``tasks`` table schema::

            [
                {
                    "id": "TASK-XXXXXXXX",
                    "parent_id": "<vision_id>",
                    "summary": "...",
                    "capability_req": "code.generation.*",
                    "assigned_worker": "<worker_id_or_None>",
                    "status": "PENDING",
                    "eu_cost": 833.33,
                    "phase": "P1",
                    "dependencies": ["TASK-YYYYYYYY"],
                    "created_at": 1700000000.0,
                    "updated_at": 1700000000.0,
                },
                ...
            ]

        Args:
            vision_id: Vision ID previously stored by
                       ``ArterialOrchestrator.receive_vision()``.

        Returns:
            List of task dicts (may be empty if vision_id not found).
        """
        self._constraint_check(f"decompose_vision_compat: {vision_id}")

        # 1. Fetch vision content
        vision_text: str | None = None
        try:
            conn = sqlite3.connect(self.db_path)
            row = conn.execute("SELECT content FROM visions WHERE id = ?", (vision_id,)).fetchone()
            conn.close()
            vision_text = row[0] if row else None
        except sqlite3.Error as exc:
            logger.error(f"[SemanticOrchestrator] Cannot read vision {vision_id}: {exc}")

        if not vision_text:
            logger.warning(
                f"[SemanticOrchestrator] Vision '{vision_id}' not found in DB — "
                "returning empty task list"
            )
            return []

        # 2. Decompose
        envelopes = self.decompose(vision_text, self.default_eu_budget)

        # 3. Persist tasks and build legacy dicts
        now = time.time()
        task_dicts: list[dict[str, Any]] = []

        try:
            conn = sqlite3.connect(self.db_path)
            for envelope in envelopes:
                legacy_id = f"TASK-{uuid.uuid4().hex[:8].upper()}"
                assigned = envelope.context.get("assigned_worker")

                conn.execute(
                    """INSERT INTO tasks
                       (id, parent_id, summary, capability_req, assigned_worker,
                        status, eu_cost, feedback, created_at, updated_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        legacy_id,
                        vision_id,
                        envelope.description,
                        envelope.capability_hint,
                        assigned,
                        "PENDING",
                        envelope.eu_budget,
                        None,
                        now,
                        now,
                    ),
                )

                task_dicts.append(
                    {
                        "id": legacy_id,
                        "parent_id": vision_id,
                        "summary": envelope.description,
                        "capability_req": envelope.capability_hint,
                        "assigned_worker": assigned,
                        "status": "PENDING",
                        "eu_cost": envelope.eu_budget,
                        "phase": envelope.phase,
                        "dependencies": envelope.dependencies,
                        "created_at": now,
                        "updated_at": now,
                    }
                )

            conn.execute("UPDATE visions SET status = 'DECOMPOSED' WHERE id = ?", (vision_id,))
            conn.commit()
            conn.close()
        except sqlite3.Error as exc:
            logger.error(f"[SemanticOrchestrator] Failed to persist tasks for {vision_id}: {exc}")

        logger.info(
            f"[SemanticOrchestrator] decompose_vision_compat('{vision_id}') → "
            f"{len(task_dicts)} tasks persisted"
        )
        return task_dicts

    # ── BaseMembrane contract ─────────────────────────────────────────────────

    def validate_internal_state(self) -> bool:
        """Health check — verifies VisionParser and CapabilityMatcher are live."""
        return self._parser is not None and self._matcher is not None
