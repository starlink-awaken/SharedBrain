import fnmatch
import logging
import os
import re
import sys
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
  Three-tier capability matching pipeline for B-OS Swarm P2.
  Tier 1 — glob pattern (0 EU), Tier 2 — Jaccard similarity (0 EU),
  Tier 3 — nearest-neighbour fallback (0 EU, never fails).
Tags:
  - capability
  - matching
  - swarm
  - p2
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Capability Matcher ≡ Module
# 内涵 ≝ {Capability, Matcher}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, CapabilityMatcher)}
# 功能 ⊢ {Capability_Matcher, Init_Capability, Validate_Matcher}
# =============================================================================

# ─────────────────────────────────────────────────────────────────────────────
# organs/D-Execution/organs/engine/capability_matcher.py
# Three-tier capability matching: Glob → Jaccard → Nearest-Neighbour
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

    # Add Z-Microkernel organs so bare imports (base_membrane, synapse_registry) resolve
    _mk_organs = os.path.join(_project_root or ".", "nucleus", "Z-Microkernel", "organs")
    if os.path.isdir(_mk_organs) and _mk_organs not in sys.path:
        sys.path.insert(0, _mk_organs)
except OSError as e:
    _log.error("%s: %s", type(e).__name__, e)
    _project_root = None

# ── Swarm interface imports ────────────────────────────────────────────────────
try:
    from nucleus.interfaces.swarm import WorkerHandle, WorkerState
except ImportError:
    # Graceful degradation for isolated test runs
    import time as _time
    from dataclasses import dataclass
    from dataclasses import field as _field

    class WorkerState:  # type: ignore[misc]
        ACTIVE = "ACTIVE"

    @dataclass
    class WorkerHandle:  # type: ignore[misc]
        worker_id: str
        spore_id: str
        pid: int
        state: object
        eu_budget: float
        eu_consumed: float = 0.0
        started_at: float = _field(default_factory=_time.time)
        last_heartbeat: float = _field(default_factory=_time.time)
        capabilities: list = _field(default_factory=list)
        process: object = _field(default=None, repr=False)


# ── Optional SynapseRegistry ──────────────────────────────────────────────────
try:
    from synapse_registry import SynapseRegistry, get_synapse_registry  # type: ignore[import]

    HAS_SYNAPSE_REGISTRY = True
except ImportError:
    HAS_SYNAPSE_REGISTRY = False
    SynapseRegistry = None  # type: ignore[assignment,misc]
    get_synapse_registry = None  # type: ignore[assignment]

logger = logging.getLogger("bos.capability_matcher")


# ─────────────────────────────────────────────────────────────────────────────
# Internal helpers
# ─────────────────────────────────────────────────────────────────────────────


def _tokenize(capability: str) -> set[str]:
    """
    Decompose a capability string into a lower-cased token set.

    Handles dot-paths ("code.generation.python"), camelCase
    ("codeGeneration"), and whitespace-separated words.
    """
    # Split on dots and spaces
    parts = re.split(r"[.\s_]+", capability)
    tokens: set[str] = set()
    for part in parts:
        # camelCase split: "codeGeneration" → ["code", "Generation"]
        sub = re.sub(r"([a-z])([A-Z])", r"\1 \2", part).split()
        for tok in sub:
            cleaned = tok.lower().strip()
            if cleaned:
                tokens.add(cleaned)
    return tokens


def _jaccard(set_a: set[str], set_b: set[str]) -> float:
    """Jaccard similarity between two token sets in [0, 1]."""
    if not set_a or not set_b:
        return 0.0
    union = set_a | set_b
    return len(set_a & set_b) / len(union)


# ─────────────────────────────────────────────────────────────────────────────
# CapabilityMatcher
# ─────────────────────────────────────────────────────────────────────────────


class CapabilityMatcher:
    """
    Three-tier capability matching pipeline (all tiers cost 0 EU).

    Tier 1 — Glob pattern match
        Workers expose glob patterns like ``"code.generation.*"``.
        Uses :func:`fnmatch.fnmatch` bidirectionally.
        Confidence threshold: ≥ 0.9 → return immediately.

    Tier 2 — TF-IDF / Jaccard keyword similarity
        Tokenises both request string and each worker capability string.
        Returns the first worker whose Jaccard similarity ≥ 0.75.

    Tier 3 — Nearest-neighbour fallback
        Picks the worker with the highest token overlap.
        Emits a WARNING log; always returns something (never ``None`` for
        non-empty lists).

    Usage::

        matcher = CapabilityMatcher()

        # From explicit list
        best = matcher.match("code.generation.python", worker_list)

        # From SynapseRegistry (auto-discovers live workers)
        best = matcher.match_from_registry("code.testing.*")
    """

    TIER1_CONFIDENCE_THRESHOLD: float = 0.9
    TIER2_SIMILARITY_THRESHOLD: float = 0.75

    def __init__(self, role_manager: Any = None) -> None:
        self._registry: object | None = None
        self.role_manager = role_manager

    # ── Private helpers ────────────────────────────────────────────────────────

    def _get_registry(self) -> object | None:
        """Lazy-load the global SynapseRegistry singleton."""
        if not HAS_SYNAPSE_REGISTRY:
            return None
        if self._registry is None:
            try:
                self._registry = get_synapse_registry()  # type: ignore[misc]
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[CapabilityMatcher] Cannot reach SynapseRegistry: {exc}")
        return self._registry

    def _tier1_glob(self, required: str, worker: WorkerHandle) -> float | None:
        """
        Tier 1: Glob pattern matching.

        Returns confidence 1.0 if any worker capability matches the required
        string (or vice-versa), else None.
        """
        for cap in worker.capabilities:
            # Direct equality
            if required == cap:
                return 1.0
            # required matches a worker glob pattern, e.g. "code.generation.python" ~ "code.generation.*"
            if fnmatch.fnmatch(required, cap):
                return 1.0
            # worker cap matches a required glob pattern
            if fnmatch.fnmatch(cap, required):
                return 1.0
        return None

    def _tier2_jaccard_score(self, required: str, worker: WorkerHandle) -> float:
        """
        Tier 2: Maximum Jaccard similarity across all worker capability tokens.
        """
        req_tokens = _tokenize(required)
        best: float = 0.0
        for cap in worker.capabilities:
            cap_tokens = _tokenize(cap)
            score = _jaccard(req_tokens, cap_tokens)
            if score > best:
                best = score
        return best

    # ── Public API ─────────────────────────────────────────────────────────────

    def match(
        self,
        required_capability: str,
        available_workers: list[WorkerHandle],
    ) -> WorkerHandle | None:
        """
        Run the three-tier pipeline against a caller-supplied worker list.

        Args:
            required_capability: Capability string to match, e.g.
                ``"code.generation.python"`` or ``"code.generation.*"``.
            available_workers:   Live WorkerHandle instances to consider.

        Returns:
            Best-matching WorkerHandle, or ``None`` if the list is empty.
        """
        if not available_workers:
            return None

        # ── Tier 1: Glob ──────────────────────────────────────────────────────
        for worker in available_workers:
            confidence = self._tier1_glob(required_capability, worker)
            if confidence is not None and confidence >= self.TIER1_CONFIDENCE_THRESHOLD:
                logger.debug(
                    f"[CapabilityMatcher] T1-Glob → worker={worker.worker_id} "
                    f"cap='{required_capability}' confidence={confidence:.2f}"
                )
                return worker

        # ── Tier 2: Jaccard keyword similarity ────────────────────────────────
        for worker in available_workers:
            score = self._tier2_jaccard_score(required_capability, worker)
            if score >= self.TIER2_SIMILARITY_THRESHOLD:
                logger.debug(
                    f"[CapabilityMatcher] T2-Jaccard → worker={worker.worker_id} "
                    f"cap='{required_capability}' score={score:.3f}"
                )
                return worker

        # ── Tier 3: Nearest-neighbour fallback ────────────────────────────────
        best_worker = available_workers[0]
        best_score: float = -1.0
        for worker in available_workers:
            score = self._tier2_jaccard_score(required_capability, worker)
            if score > best_score:
                best_score = score
                best_worker = worker

        logger.warning(
            f"[CapabilityMatcher] T3-Fallback ⚠️  Low-confidence match for "
            f"'{required_capability}': worker={best_worker.worker_id} "
            f"overlap_score={best_score:.3f}"
        )
        return best_worker

    def match_from_registry(
        self,
        required_capability: str,
    ) -> WorkerHandle | None:
        """
        Discover healthy workers from SynapseRegistry and run the pipeline.

        Args:
            required_capability: Capability string to match.

        Returns:
            Best-matching WorkerHandle, or ``None`` if the registry is
            unavailable or has no healthy workers.
        """
        registry = self._get_registry()
        if registry is None:
            logger.warning(
                "[CapabilityMatcher] SynapseRegistry unavailable — "
                "cannot perform registry-based match"
            )
            return None

        try:
            records = registry.discover(only_healthy=True)  # type: ignore[union-attr]
            if not records:
                logger.warning("[CapabilityMatcher] No healthy workers found in SynapseRegistry")
                return None

            # Build lightweight WorkerHandles from SynapseRecords
            workers: list[WorkerHandle] = []
            for rec in records:
                handle = WorkerHandle(
                    worker_id=rec.synapse_id,
                    spore_id=rec.synapse_id,
                    pid=0,
                    state=WorkerState.ACTIVE,  # type: ignore[arg-type]
                    eu_budget=rec.agent_card.max_eu_budget,
                    capabilities=list(rec.agent_card.capabilities),
                )
                workers.append(handle)

            return self.match(required_capability, workers)

        except (TypeError, ValueError, AttributeError) as exc:
            logger.error(f"[CapabilityMatcher] Registry discovery failed: {exc}", exc_info=True)
            return None
