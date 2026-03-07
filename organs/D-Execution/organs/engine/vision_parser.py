import json
import logging
import os
import re
import sys
import uuid
from dataclasses import dataclass, field
from typing import Any

"""
---
Type: Engine Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md
Layer: L3
Summary: >
  VisionParser — converts a natural-language vision/task description into
  a list of structured TaskEnvelopes.  Uses CognitiveBus @Sage with a
  few-shot prompt when available; falls back to deterministic rule-based
  decomposition that never fails.
Tags:
  - vision
  - parser
  - swarm
  - p2
  - task-envelope
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Vision Parser ≡ Parser
# 内涵 ≝ {Vision, Parser}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, VisionParser)}
# 功能 ⊢ {Vision_Parser, Init_Vision, Validate_Parser}
# =============================================================================

# ─────────────────────────────────────────────────────────────────────────────
# organs/D-Execution/organs/engine/vision_parser.py
# VisionParser: Vision text → list[TaskEnvelope]
# ─────────────────────────────────────────────────────────────────────────────

_log = logging.getLogger(__name__)
# ── sys.path bootstrap (mirrors cli_avatar_worker.py pattern) ─────────────────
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

    _mk_organs = os.path.join(_project_root or ".", "nucleus", "Z-Microkernel", "organs")
    if os.path.isdir(_mk_organs) and _mk_organs not in sys.path:
        sys.path.insert(0, _mk_organs)
except OSError as e:
    _log.error("%s: %s", type(e).__name__, e)
    _project_root = None

# ── Optional CognitiveBus import ──────────────────────────────────────────────
try:
    from cognitive_bus import CognitiveBus  # type: ignore[import]

    HAS_COGNITIVE_BUS = True
except ImportError:
    HAS_COGNITIVE_BUS = False
    CognitiveBus = None  # type: ignore[assignment,misc]

logger = logging.getLogger("bos.vision_parser")


# ─────────────────────────────────────────────────────────────────────────────
# TaskEnvelope — the primary DTO produced by this module
# ─────────────────────────────────────────────────────────────────────────────


@dataclass
class TaskEnvelope:
    """
    Structured representation of a single atomic task extracted from a vision.

    Fields
    ------
    task_id         Unique identifier, e.g. ``"T-3A7F8C1D"``.
    description     Human-readable task description.
    capability_hint Dot-path capability pattern, e.g. ``"code.generation.python"``.
    eu_budget       Energy Units allocated to this task.
    phase           Execution phase: ``"P0"`` (plan), ``"P1"`` (implement),
                    ``"P2"`` (validate/polish).
    dependencies    List of ``task_id`` values that must complete first.
    context         Arbitrary metadata dict (source, vision_index, etc.).
    """

    task_id: str
    description: str
    capability_hint: str
    eu_budget: float
    phase: str  # "P0" | "P1" | "P2"
    dependencies: list[str] = field(default_factory=list)
    context: dict[str, Any] = field(default_factory=dict)


# ─────────────────────────────────────────────────────────────────────────────
# Rule-based helpers
# ─────────────────────────────────────────────────────────────────────────────

# Ordered list of (keywords, capability_hint) tuples — first match wins.
_KEYWORD_CAP_MAP: list[tuple[list[str], str]] = [
    (["security", "audit", "flaw", "vulnerability", "pentest", "scan"], "security.audit.*"),
    (
        ["test", "spec", "pytest", "unittest", "coverage", "e2e", "integration test"],
        "code.testing.*",
    ),
    (
        ["deploy", "ci", "pipeline", "docker", "kubernetes", "k8s", "helm", "release"],
        "infra.deployment.*",
    ),
    (["database", "schema", "migration", "sql", "orm", "model"], "data.modeling.*"),
    (["design", "architect", "uml", "diagram", "plan", "structure"], "architecture.design.*"),
    (["document", "docs", "readme", "comment", "wiki", "changelog"], "knowledge.documentation.*"),
    (["analyze", "research", "investigate", "explore", "study"], "analysis.research.*"),
    (["refactor", "clean", "optimize", "review", "lint", "format"], "code.refinement.*"),
    (["api", "endpoint", "rest", "graphql", "grpc", "openapi"], "code.api.*"),
    (
        ["code", "implement", "write", "develop", "build", "program", "function", "class"],
        "code.generation.*",
    ),
]


def _infer_capability(text: str) -> str:
    """Return the first matching capability hint for *text*, or a generic fallback."""
    lower = text.lower()
    for keywords, cap in _KEYWORD_CAP_MAP:
        if any(kw in lower for kw in keywords):
            return cap
    return "general.task.*"


def _assign_phase(index: int, total: int) -> str:
    """Heuristically assign a phase based on position in the task list."""
    if total == 1:
        return "P1"
    fraction = index / max(total - 1, 1)
    if fraction < 0.25:
        return "P0"
    if fraction > 0.75:
        return "P2"
    return "P1"


def _split_vision_text(vision_text: str) -> list[str]:
    """
    Split a vision string into candidate task descriptions.

    Strategy (in order):
    1. Markdown bullet / numbered-list lines.
    2. Sentence splitting on ``.``, ``!``, ``?``.
    3. Whole text as a single task.
    """
    lines = vision_text.strip().splitlines()

    # Bullet / numbered list
    bullet_pattern = re.compile(r"^[\s\-\*\d\.\)\>]+(.+)")
    tasks = []
    for line in lines:
        m = bullet_pattern.match(line)
        if m:
            cleaned = m.group(1).strip()
            if len(cleaned) > 5:
                tasks.append(cleaned)

    if len(tasks) >= 2:
        return tasks

    # Sentence splitting
    sentences = re.split(r"(?<=[.!?])\s+", vision_text.strip())
    tasks = [s.strip() for s in sentences if len(s.strip()) > 5]

    if tasks:
        return tasks

    # Fallback: whole text
    return [vision_text.strip()]


# ─────────────────────────────────────────────────────────────────────────────
# VisionParser
# ─────────────────────────────────────────────────────────────────────────────

_FEW_SHOT_PROMPT_TEMPLATE = """You are a senior task-decomposition specialist for a multi-agent AI operating system.

Parse the following vision description into a structured list of atomic tasks.

Return ONLY a valid JSON array. Each element must have exactly these keys:
  "description"     – concise, actionable task description (string)
  "capability_hint" – dot-path pattern such as "code.generation.*",
                      "code.testing.*", "infra.deployment.*",
                      "architecture.design.*", "security.audit.*",
                      "data.modeling.*", "knowledge.documentation.*",
                      "code.refinement.*", "code.api.*",
                      "analysis.research.*", or "general.task.*"
  "phase"           – "P0" (planning/design), "P1" (implementation), or
                      "P2" (validation/polish)
  "dependencies"    – zero-based indices of tasks this task depends on (list of int)

Example input: "Build a REST API with JWT auth and write integration tests"
Example output:
[
  {{"description": "Design REST API endpoints and JWT auth schema", "capability_hint": "architecture.design.*", "phase": "P0", "dependencies": []}},
  {{"description": "Implement REST API with JWT authentication", "capability_hint": "code.api.*", "phase": "P1", "dependencies": [0]}},
  {{"description": "Write integration tests for REST API", "capability_hint": "code.testing.*", "phase": "P2", "dependencies": [1]}}
]

Vision to parse:
{vision_text}

Return ONLY the JSON array. No explanation, no markdown fences."""


class VisionParser:
    """
    Parses a vision/task description into a list of :class:`TaskEnvelope` objects.

    Strategy
    --------
    1. **LLM path** — instantiate ``CognitiveBus(mode="Self")``, switch to
       ``@Sage`` persona, call :meth:`CognitiveBus.think` with a few-shot
       prompt requesting a JSON task array.
    2. **Rule-based fallback** — split text into sentences / bullet points,
       infer ``capability_hint`` via keyword table, assign phases heuristically.

    The rule-based path is always available: it never raises.

    Usage::

        parser = VisionParser()
        envelopes = parser.parse("Build an auth service and write tests", 3000.0)
    """

    def __init__(self) -> None:
        self._bus: Any | None = None
        if HAS_COGNITIVE_BUS and CognitiveBus is not None:
            try:
                self._bus = CognitiveBus(mode="Self")
                logger.debug("[VisionParser] CognitiveBus (Self) instantiated")
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[VisionParser] CognitiveBus init failed: {exc}")

    # ── LLM path ──────────────────────────────────────────────────────────────

    def _try_llm_parse(self, vision_text: str) -> list[dict[str, Any]] | None:
        """
        Attempt semantic parsing via CognitiveBus @Sage.

        Returns a list of raw task dicts on success, else ``None``.
        """
        if self._bus is None:
            return None
        try:
            self._bus.set_persona("@Sage")
            prompt = _FEW_SHOT_PROMPT_TEMPLATE.format(vision_text=vision_text)
            result = self._bus.think(prompt, schema={"type": "json_object"})
            if result is None:
                # Possession mode or no response
                return None

            raw_text: str = result.get("response", "") or ""
            if not raw_text:
                return None

            # Extract the first JSON array from the response
            match = re.search(r"\[.*?\]", raw_text, re.DOTALL)
            if not match:
                return None

            parsed = json.loads(match.group())
            if isinstance(parsed, list) and len(parsed) > 0:
                logger.info(f"[VisionParser] LLM produced {len(parsed)} tasks")
                return parsed

        except (json.JSONDecodeError, OSError) as exc:
            logger.warning(f"[VisionParser] LLM parse failed — using rule-based fallback: {exc}")

        return None

    # ── Rule-based path ───────────────────────────────────────────────────────

    def _rule_based_parse(self, vision_text: str) -> list[dict[str, Any]]:
        """
        Deterministic keyword-based decomposition.  Never raises.
        """
        texts = _split_vision_text(vision_text)
        total = len(texts)
        tasks: list[dict[str, Any]] = []
        for i, text in enumerate(texts):
            tasks.append(
                {
                    "description": text,
                    "capability_hint": _infer_capability(text),
                    "phase": _assign_phase(i, total),
                    "dependencies": [i - 1] if i > 0 else [],
                }
            )
        logger.info(f"[VisionParser] Rule-based produced {len(tasks)} tasks")
        return tasks

    # ── Public API ────────────────────────────────────────────────────────────

    def parse(
        self,
        vision_text: str,
        total_eu_budget: float,
    ) -> list[TaskEnvelope]:
        """
        Convert a vision/task description into structured TaskEnvelopes.

        Args:
            vision_text:     Natural-language description of the work.
            total_eu_budget: EU budget to distribute evenly across tasks.

        Returns:
            Non-empty list of :class:`TaskEnvelope` instances.  Guaranteed to
            return at least one envelope even if *vision_text* is empty.
        """
        if not vision_text or not vision_text.strip():
            vision_text = "General task"

        # 1. Try LLM, fall back to rule-based
        raw_tasks = self._try_llm_parse(vision_text)
        source = "llm"
        if not raw_tasks:
            raw_tasks = self._rule_based_parse(vision_text)
            source = "rule_based"

        # 2. Build TaskEnvelopes
        n = max(len(raw_tasks), 1)
        per_task_budget = total_eu_budget / n

        envelopes: list[TaskEnvelope] = []
        id_map: dict[int, str] = {}  # raw index → task_id

        for i, raw in enumerate(raw_tasks):
            tid = f"T-{uuid.uuid4().hex[:8].upper()}"
            id_map[i] = tid

            # Resolve dependency indices → task IDs (skip forward refs)
            dep_ids: list[str] = [id_map[d] for d in raw.get("dependencies", []) if d in id_map]

            envelope = TaskEnvelope(
                task_id=tid,
                description=str(raw.get("description", vision_text)),
                capability_hint=str(raw.get("capability_hint", "general.task.*")),
                eu_budget=per_task_budget,
                phase=str(raw.get("phase", "P1")),
                dependencies=dep_ids,
                context={"source": source, "vision_index": i},
            )
            envelopes.append(envelope)

        # 3. Ensure at least one envelope
        if not envelopes:
            envelopes.append(
                TaskEnvelope(
                    task_id=f"T-{uuid.uuid4().hex[:8].upper()}",
                    description=vision_text,
                    capability_hint=_infer_capability(vision_text),
                    eu_budget=total_eu_budget,
                    phase="P1",
                    context={"source": "emergency_fallback"},
                )
            )

        return envelopes
