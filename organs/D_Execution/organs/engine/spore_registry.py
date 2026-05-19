from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import fnmatch
import logging
import os
from pathlib import Path
from threading import RLock
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Engine_Component ≡ Spore_Registry
# 内涵 ≝ {Load, Index, Match, Discover}
# 外延 ≝ {s | s ∈ D-Execution ∧ provides(s, SporeTemplates)}
# 功能 ⊢ {LoadYAML, IndexByCapability, FindByCapability, ReloadOnDemand}
# =============================================================================

"""
---
Type: Engine Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/archetypes/workers/swarm_spores.yaml
Layer: L3
Constraint: "[!!] READ_ONLY_REGISTRY. NO RUNTIME MUTATION OF SPORE TEMPLATES."
Summary: 'SporeRegistry — Loads swarm spore templates from YAML and provides
  capability-based discovery for the Hatcher.'
Tags:
- spore
- registry
- swarm
- engine
---
"""

_log = logging.getLogger(__name__)

try:
    import yaml
except ImportError:
    yaml = None  # type: ignore[assignment]

_log = logging.getLogger(__name__)

logger = logging.getLogger(__name__)

# ─── Default spore YAML path (relative to BOS_ROOT) ──────────────────────────
_DEFAULT_SPORE_PATH = "nucleus/Z-Spore/archetypes/workers/swarm_spores.yaml"


def _repository_root() -> Path:
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "nucleus").is_dir() and (parent / "organs").is_dir():
            return parent
    raise FileNotFoundError("Unable to locate SharedBrain repository root from spore_registry.py")


def _resolve_default_spore_path() -> str:
    rel_path = Path(_DEFAULT_SPORE_PATH)
    env_root = os.environ.get("BOS_ROOT")
    env_candidate = Path(env_root) / rel_path if env_root else None
    project_candidate = _repository_root() / rel_path

    if env_candidate is not None and env_candidate.exists():
        return str(env_candidate)
    if project_candidate.exists():
        return str(project_candidate)
    if env_candidate is not None:
        return str(env_candidate)
    return str(project_candidate)


class SporeNotFoundError(LookupError):
    """Raised when no spore template matches the requested capability."""


class SporeRegistry(BaseMembrane):
    """
    Loads swarm spore templates from YAML on first access (lazy init).

    Thread-safe — all public methods are protected by an RLock.

    Typical usage:
        registry = SporeRegistry()
        spore = registry.find_spore_by_capability("code.generation.python")
        _log.info(spore["id"])  # → "claude-cli-swarm"
    """

    def __init__(self, spore_yaml_path: str | None = None) -> None:
        super().__init__(metadata_path="D-Execution/organs/engine/spore_registry.py")
        self._lock = RLock()
        self._spores: list[dict[str, Any]] = []
        self._loaded = False

        # Resolve YAML path: explicit > env > default
        if spore_yaml_path:
            self._yaml_path = spore_yaml_path
        else:
            self._yaml_path = _resolve_default_spore_path()

        self.initialize()

    # ─── IOrgan / BaseMembrane lifecycle ──────────────────────────────────────

    def initialize(self) -> None:
        """Load spore definitions from YAML immediately on init."""
        super().initialize()
        self._load()

    # ─── YAML loading ─────────────────────────────────────────────────────────

    def _load(self) -> None:
        """Parse the spore YAML file and index entries by capability glob."""
        with self._lock:
            if yaml is None:
                raise ImportError(
                    "PyYAML is required by SporeRegistry. Install it with: pip install pyyaml"
                )

            path = Path(self._yaml_path)
            if not path.exists():
                raise FileNotFoundError(f"[SporeRegistry] Spore YAML not found: {self._yaml_path}")

            with path.open("r", encoding="utf-8") as fh:
                doc = yaml.safe_load(fh)

            spores = doc.get("spores", [])
            if not isinstance(spores, list):
                raise ValueError(
                    f"[SporeRegistry] 'spores' key in {self._yaml_path} must be a list."
                )

            self._spores = spores
            self._loaded = True
            logger.info(
                f"[SporeRegistry] Loaded {len(self._spores)} spore templates from {self._yaml_path}"
            )

    def reload(self) -> None:
        """Force re-read of the YAML file (e.g., after a hot-update)."""
        logger.info("[SporeRegistry] Reloading spore templates…")
        self._loaded = False
        self._load()

    # ─── Public API ───────────────────────────────────────────────────────────

    def all_spores(self) -> list[dict[str, Any]]:
        """Return all loaded spore template dicts (shallow copies)."""
        with self._lock:
            return list(self._spores)

    def get_spore(self, spore_id: str) -> dict[str, Any]:
        """Return the spore template dict for a given spore ID.

        Args:
            spore_id: Exact spore identifier string.

        Returns:
            Spore template dict.

        Raises:
            SporeNotFoundError: If no spore with that ID exists.
        """
        with self._lock:
            for spore in self._spores:
                if spore.get("id") == spore_id:
                    return dict(spore)
            raise SporeNotFoundError(
                f"[SporeRegistry] No spore with id='{spore_id}' found. "
                f"Available: {[s.get('id') for s in self._spores]}"
            )

    def find_spore_by_capability(
        self,
        requested_capability: str,
        cost_class: str | None = None,
    ) -> dict[str, Any]:
        """Find the best spore template whose capability globs match the request.

        Uses :func:`fnmatch.fnmatch` for glob matching — e.g., the spore pattern
        ``"code.generation.*"`` matches ``"code.generation.python"``.

        Args:
            requested_capability: Dot-separated capability string (e.g.,
                ``"code.generation.python"``).
            cost_class:           Optional cost-class filter (``"low"``,
                ``"medium"``, ``"high"``).  When provided, only spores with a
                matching cost_class are considered.

        Returns:
            Best-matching spore template dict (first glob match wins, ordered by
            the YAML file's spore sequence).

        Raises:
            SporeNotFoundError: If no spore matches the capability (+ optional
                cost_class).
        """
        with self._lock:
            candidates: list[dict[str, Any]] = []

            for spore in self._spores:
                # Optional cost-class filter
                if cost_class and spore.get("cost_class") != cost_class:
                    continue

                for pattern in spore.get("capabilities", []):
                    if fnmatch.fnmatch(requested_capability, pattern):
                        candidates.append(spore)
                        break  # spore already matched; no need to check more patterns

            if not candidates:
                raise SporeNotFoundError(
                    f"[SporeRegistry] No spore found for capability='{requested_capability}'"
                    + (f", cost_class='{cost_class}'" if cost_class else "")
                    + f". Available spores: {[s.get('id') for s in self._spores]}"
                )

            # Return the first match (YAML ordering is the implicit priority)
            chosen = candidates[0]
            logger.debug(
                f"[SporeRegistry] Matched '{requested_capability}' → spore '{chosen.get('id')}'"
            )
            return dict(chosen)

    def list_capabilities(self) -> dict[str, list[str]]:
        """Return a mapping of spore_id → capability globs for diagnostics."""
        with self._lock:
            return {
                spore.get("id", "unknown"): list(spore.get("capabilities", []))
                for spore in self._spores
            }

    # ─── BaseMembrane.call dispatch ───────────────────────────────────────────

    def _handle_find_by_capability(self, params: dict[str, Any]) -> dict[str, Any]:
        capability = params.get("capability", "")
        cost_class = params.get("cost_class")
        try:
            spore = self.find_spore_by_capability(capability, cost_class=cost_class)
            return {"status": "ok", "spore": spore}
        except SporeNotFoundError as exc:
            return {"status": "not_found", "message": str(exc)}

    def _handle_get_spore(self, params: dict[str, Any]) -> dict[str, Any]:
        spore_id = params.get("spore_id", "")
        try:
            return {"status": "ok", "spore": self.get_spore(spore_id)}
        except SporeNotFoundError as exc:
            return {"status": "not_found", "message": str(exc)}

    def _handle_list(self, params: dict[str, Any]) -> dict[str, Any]:
        return {"status": "ok", "spores": self.all_spores()}

    def _handle_reload(self, params: dict[str, Any]) -> dict[str, Any]:
        self.reload()
        return {"status": "ok", "count": len(self._spores)}
