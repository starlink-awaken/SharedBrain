from __future__ import annotations

import fnmatch
import logging
import re
import threading
from collections import defaultdict
from collections.abc import Mapping, Sequence
from typing import TypeAlias, TypedDict

"""
---
Type: Engine Component
Status: ACTIVE
Version: 1.1.0
Owner: '@Engineer'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md
Layer: L3
Summary: >
  Enhanced three-tier capability matching pipeline with multi-dimensional scoring.
  Tier 1 — glob pattern (0 EU), Tier 2 — Jaccard similarity (0 EU),
  Tier 3 — nearest-neighbour fallback (0 EU, never fails).
  Plus: Expertise depth, load balancing, historical success rate.
Tags:
  - capability
  - matching
  - swarm
  - p2
  - enhanced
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
CapabilityEntry: TypeAlias = str


class CapabilityRegistryAgent(TypedDict, total=False):
    agent_id: str
    capabilities: Sequence[object]

# ── Swarm interface imports ────────────────────────────────────────────────────
try:
    from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState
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
    from nucleus.Z_Microkernel.organs.synapse_registry import (
        SynapseRegistry,
        get_synapse_registry,
    )

    HAS_SYNAPSE_REGISTRY = True
except ImportError:
    HAS_SYNAPSE_REGISTRY = False
    SynapseRegistry = None  # type: ignore[assignment,misc]
    get_synapse_registry = None  # type: ignore[assignment]

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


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


def _capability_strings(capabilities: Sequence[object]) -> list[CapabilityEntry]:
    """Return only non-empty string capabilities, ignoring invalid entries."""
    return [cap.strip() for cap in capabilities if isinstance(cap, str) and cap.strip()]


# ─────────────────────────────────────────────────────────────────────────────
# CapabilityMatcher
# ─────────────────────────────────────────────────────────────────────────────


class CapabilityMatcher(BaseMembrane):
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

    Multi-dimensional scoring (v1.1+):
        - Expertise depth: specific matches score higher than broad ones
        - Load balancing: prefer workers with lower active task count
        - Historical success rate: track per-capability success/failure

    Usage::

        matcher = CapabilityMatcher()

        # From explicit list
        best = matcher.match("code.generation.python", worker_list)

        # From SynapseRegistry (auto-discovers live workers)
        best = matcher.match_from_registry("code.testing.*")
    """

    TIER1_CONFIDENCE_THRESHOLD: float = 0.9
    TIER2_SIMILARITY_THRESHOLD: float = 0.75
    # Multi-dimensional scoring weights
    EXPERTISE_DEPTH_WEIGHT: float = 0.3
    LOAD_BALANCE_WEIGHT: float = 0.2
    SUCCESS_RATE_WEIGHT: float = 0.2
    CAPABILITY_MATCH_WEIGHT: float = 0.3

    def __init__(self, role_manager: object | None = None) -> None:
        super().__init__()
        self._registry: object | None = None
        self.role_manager = role_manager
        # Multi-dimensional scoring state
        self._worker_load: dict[str, int] = defaultdict(int)
        self._worker_success: dict[str, dict[str, tuple[int, int]]] = defaultdict(
            lambda: defaultdict(lambda: (0, 0))  # capability -> (success, total)
        )
        self._lock = threading.Lock()

    # ── Multi-dimensional scoring helpers ──────────────────────────────────────

    def _calc_expertise_depth(self, required: str, worker: WorkerHandle) -> float:
        """
        Score how precisely the worker's capabilities match the requirement.
        Exact match = 1.0, partial match = 0.5-0.9, wildcard = 0.3-0.7
        """
        req_tokens = _tokenize(required)
        best_depth = 0.0

        for cap in _capability_strings(worker.capabilities):
            cap_tokens = _tokenize(cap)

            # Exact match
            if required == cap:
                return 1.0

            # Wildcard match: "code.generation.*" matches "code.generation.python"
            if fnmatch.fnmatch(required, cap) or fnmatch.fnmatch(cap, required):
                # More specific (longer) patterns are better
                depth = len(cap_tokens & req_tokens) / max(len(req_tokens), 1)
                best_depth = max(best_depth, 0.5 + depth * 0.4)

            # Partial token overlap
            overlap = len(cap_tokens & req_tokens) / max(len(req_tokens), 1)
            if overlap > 0:
                best_depth = max(best_depth, overlap * 0.6)

        return best_depth

    def _calc_load_score(self, worker_id: str) -> float:
        """
        Calculate load score: fewer active tasks = higher score (0.0 - 1.0).
        Inverse relationship: score = 1.0 / (1.0 + active_tasks)
        """
        active_tasks = self._worker_load.get(worker_id, 0)
        # Normalize: 0 tasks = 1.0, 5+ tasks = ~0.17
        return 1.0 / (1.0 + active_tasks * 0.5)

    def _calc_success_rate(self, worker_id: str, capability: str) -> float:
        """Get historical success rate for this worker + capability."""
        cap_stats = self._worker_success.get(worker_id, {}).get(capability, (0, 0))
        success, total = cap_stats
        if total == 0:
            return 0.7  # Default for new workers
        return success / total

    def record_outcome(self, worker_id: str, capability: str, success: bool) -> None:
        """Record task outcome for historical scoring."""
        with self._lock:
            stats = self._worker_success[worker_id][capability]
            s, t = stats
            self._worker_success[worker_id][capability] = (s + (1 if success else 0), t + 1)

    def increment_load(self, worker_id: str) -> None:
        """Increment active task count for a worker."""
        with self._lock:
            self._worker_load[worker_id] += 1

    def decrement_load(self, worker_id: str) -> None:
        """Decrement active task count when task completes."""
        with self._lock:
            current = self._worker_load.get(worker_id, 0)
            if current > 0:
                self._worker_load[worker_id] = current - 1

    def _multi_dim_score(
        self,
        required: str,
        worker: WorkerHandle,
        base_cap_score: float,
    ) -> float:
        """
        Combine base capability score with multi-dimensional factors.
        Returns composite score in [0, 1].
        """
        expertise = self._calc_expertise_depth(required, worker)
        load = self._calc_load_score(worker.worker_id)
        success = self._calc_success_rate(worker.worker_id, required)

        composite = (
            base_cap_score * self.CAPABILITY_MATCH_WEIGHT
            + expertise * self.EXPERTISE_DEPTH_WEIGHT
            + load * self.LOAD_BALANCE_WEIGHT
            + success * self.SUCCESS_RATE_WEIGHT
        )

        logger.debug(
            f"[CapabilityMatcher] Multi-score for {worker.worker_id}: "
            f"base={base_cap_score:.2f} expertise={expertise:.2f} "
            f"load={load:.2f} success={success:.2f} → composite={composite:.3f}"
        )
        return composite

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
        for cap in _capability_strings(worker.capabilities):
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
        for cap in _capability_strings(worker.capabilities):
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
                # Apply multi-dimensional scoring for Tier 1
                final_score = self._multi_dim_score(required_capability, worker, confidence)
                logger.debug(
                    f"[CapabilityMatcher] T1-Glob → worker={worker.worker_id} "
                    f"cap='{required_capability}' base={confidence:.2f} "
                    f"final={final_score:.3f}"
                )
                return worker

        # ── Tier 2: Jaccard keyword similarity ────────────────────────────────
        # Score all workers with multi-dimensional ranking
        candidates: list[tuple[WorkerHandle, float]] = []
        for worker in available_workers:
            base_score = self._tier2_jaccard_score(required_capability, worker)
            if base_score >= self.TIER2_SIMILARITY_THRESHOLD:
                final_score = self._multi_dim_score(required_capability, worker, base_score)
                candidates.append((worker, final_score))
                logger.debug(
                    f"[CapabilityMatcher] T2-Jaccard → worker={worker.worker_id} "
                    f"cap='{required_capability}' base={base_score:.3f} "
                    f"final={final_score:.3f}"
                )

        if candidates:
            # Return best-scoring worker considering all dimensions
            best_worker, best_score = max(candidates, key=lambda x: x[1])
            return best_worker

        # ── Tier 3: Nearest-neighbour fallback ────────────────────────────────
        best_worker = available_workers[0]
        best_score: float = -1.0
        for worker in available_workers:
            base_score = self._tier2_jaccard_score(required_capability, worker)
            final_score = self._multi_dim_score(required_capability, worker, base_score)
            if final_score > best_score:
                best_score = final_score
                best_worker = worker

        logger.warning(
            f"[CapabilityMatcher] T3-Fallback ⚠️  Low-confidence match for "
            f"'{required_capability}': worker={best_worker.worker_id} "
            f"composite_score={best_score:.3f}"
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
                # Fallback to CapabilityRegistry (compat layer for swarm workers)
                return self._match_from_capability_registry(required_capability)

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
            # Fallback to CapabilityRegistry on exception
            return self._match_from_capability_registry(required_capability)

    def _match_from_capability_registry(self, required_capability: str) -> WorkerHandle | None:
        """Fallback: match from CapabilityRegistry when SynapseRegistry is empty."""
        try:
            from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry

            registry = CapabilityRegistry()
            agents = registry.list_agents()

            if not agents:
                logger.warning("[CapabilityMatcher] No workers in CapabilityRegistry either")
                return None

            # Build WorkerHandles from CapabilityRegistry agents
            workers: list[WorkerHandle] = []
            for agent in agents:
                if isinstance(agent, Mapping):
                    capabilities_value = agent.get("capabilities", [])
                    capability_sequence: Sequence[object] = (
                        capabilities_value
                        if isinstance(capabilities_value, Sequence)
                        and not isinstance(capabilities_value, (str, bytes))
                        else []
                    )
                    typed_agent: CapabilityRegistryAgent = {
                        "agent_id": str(agent.get("agent_id", "unknown")),
                        "capabilities": capability_sequence,
                    }
                    agent_id = typed_agent["agent_id"]
                    capabilities = _capability_strings(typed_agent["capabilities"])
                    handle = WorkerHandle(
                        worker_id=agent_id,
                        spore_id=agent_id,
                        pid=0,
                        state=WorkerState.ACTIVE,  # type: ignore[arg-type]
                        eu_budget=20.0,
                        capabilities=capabilities,
                    )
                    workers.append(handle)

            if workers:
                logger.info(
                    f"[CapabilityMatcher] Using CapabilityRegistry fallback ({len(workers)} workers)"
                )
                return self.match(required_capability, workers)

            return None
        except ImportError:
            logger.warning("[CapabilityMatcher] CapabilityRegistry not available for fallback")
            return None
