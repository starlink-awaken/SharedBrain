from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: "[!!] DIFF_ANALYZER"
Summary: 'DiffAnalyzer — genome version comparison and evolution trajectory tracking.'
Tags:
- evolution
- diff
- genesis
- trajectory
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Diff Analyzer ≡ Module
# 内涵 ≝ {Diff, Analyzer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, DiffAnalyzer)}
# 功能 ⊢ {Diff_Analyzer, Init_Diff, Validate_Analyzer}
# =============================================================================



import logging
import threading
import time
import uuid
from collections import Counter
from dataclasses import dataclass, field

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class GenomeDiff:
    """Difference between two genome versions."""

    diff_id: str
    version_a: str
    version_b: str
    added: list[str]
    removed: list[str]
    modified: list[dict]
    timestamp: float = field(default_factory=time.time)

    @property
    def total_changes(self) -> int:
        return len(self.added) + len(self.removed) + len(self.modified)


@dataclass
class EvolutionTrajectory:
    """Summary of the evolution path across all registered versions."""

    lineage: list[str]
    diffs: list[GenomeDiff]
    total_additions: int
    total_removals: int
    total_modifications: int
    evolution_rate: float


# ---------------------------------------------------------------------------
# DiffAnalyzer
# ---------------------------------------------------------------------------


class DiffAnalyzer:
    """Analyzes differences between genome versions and tracks evolution trajectory.

    Capabilities:
        1. Compare two genome dictionaries
        2. Track version history
        3. Generate evolution lineage
        4. Calculate evolution rate and direction
        5. Detect convergent/divergent trends
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._versions: dict[str, dict] = {}
        self._version_order: list[str] = []

    # -- version management -------------------------------------------------

    def register_version(self, version_id: str, genome: dict) -> None:
        """Register a genome snapshot under *version_id*."""
        with self._lock:
            self._versions[version_id] = dict(genome)
            if version_id not in self._version_order:
                self._version_order.append(version_id)

    def get_version(self, version_id: str) -> dict | None:
        with self._lock:
            v = self._versions.get(version_id)
            return dict(v) if v is not None else None

    def list_versions(self) -> list[str]:
        with self._lock:
            return list(self._version_order)

    # -- diff operations ----------------------------------------------------

    def diff(self, version_a: str, version_b: str) -> GenomeDiff:
        """Compare two registered genome versions."""
        with self._lock:
            if version_a not in self._versions:
                raise KeyError(f"Version not found: {version_a}")
            if version_b not in self._versions:
                raise KeyError(f"Version not found: {version_b}")
            dict_a = self._versions[version_a]
            dict_b = self._versions[version_b]
        return self._compute_diff(dict_a, dict_b, version_a, version_b)

    def diff_dicts(
        self,
        dict_a: dict,
        dict_b: dict,
        label_a: str = "a",
        label_b: str = "b",
    ) -> GenomeDiff:
        """Compare two arbitrary dictionaries without registering them."""
        return self._compute_diff(dict_a, dict_b, label_a, label_b)

    # -- trajectory ---------------------------------------------------------

    def get_trajectory(self) -> EvolutionTrajectory:
        """Build trajectory from all registered versions in order."""
        with self._lock:
            order = list(self._version_order)
            versions = {k: dict(v) for k, v in self._versions.items()}

        diffs: list[GenomeDiff] = []
        for i in range(1, len(order)):
            d = self._compute_diff(
                versions[order[i - 1]],
                versions[order[i]],
                order[i - 1],
                order[i],
            )
            diffs.append(d)

        total_add = sum(len(d.added) for d in diffs)
        total_rem = sum(len(d.removed) for d in diffs)
        total_mod = sum(len(d.modified) for d in diffs)
        rate = (total_add + total_rem + total_mod) / len(diffs) if diffs else 0.0

        return EvolutionTrajectory(
            lineage=order,
            diffs=diffs,
            total_additions=total_add,
            total_removals=total_rem,
            total_modifications=total_mod,
            evolution_rate=rate,
        )

    def get_evolution_rate(self) -> float:
        """Average changes per version transition."""
        return self.get_trajectory().evolution_rate

    def detect_trends(self) -> dict:
        """Analyze whether evolution is accelerating, decelerating, or stable.

        Returns a dict with keys: ``trend``, ``rates``, ``direction``.
        """
        traj = self.get_trajectory()
        if len(traj.diffs) < 2:
            return {"trend": "insufficient_data", "rates": [], "direction": 0.0}

        rates = [d.total_changes for d in traj.diffs]
        deltas = [rates[i] - rates[i - 1] for i in range(1, len(rates))]
        avg_delta = sum(deltas) / len(deltas)

        if avg_delta > 0.5:
            trend = "accelerating"
        elif avg_delta < -0.5:
            trend = "decelerating"
        else:
            trend = "stable"

        return {"trend": trend, "rates": rates, "direction": avg_delta}

    # -- analysis -----------------------------------------------------------

    def find_stable_genes(self) -> list[str]:
        """Return genes that appear in every version and never changed value."""
        traj = self.get_trajectory()
        if not traj.diffs:
            return []

        changed: set[str] = set()
        for d in traj.diffs:
            changed.update(d.added)
            changed.update(d.removed)
            changed.update(m["key"] for m in d.modified)

        with self._lock:
            if not self._version_order:
                return []
            first = self._versions[self._version_order[0]]
        return sorted(k for k in first if k not in changed)

    def find_volatile_genes(self) -> list[str]:
        """Return genes ranked by how often they changed (most first)."""
        traj = self.get_trajectory()
        counter: Counter[str] = Counter()
        for d in traj.diffs:
            for key in d.added:
                counter[key] += 1
            for key in d.removed:
                counter[key] += 1
            for m in d.modified:
                counter[m["key"]] += 1
        return [k for k, _ in counter.most_common()]

    def summarize(self) -> dict:
        """Summary statistics of evolution history."""
        traj = self.get_trajectory()
        return {
            "version_count": len(traj.lineage),
            "total_diffs": len(traj.diffs),
            "total_additions": traj.total_additions,
            "total_removals": traj.total_removals,
            "total_modifications": traj.total_modifications,
            "evolution_rate": traj.evolution_rate,
            "stable_genes": self.find_stable_genes(),
            "volatile_genes": self.find_volatile_genes(),
        }

    # -- internals ----------------------------------------------------------

    @staticmethod
    def _compute_diff(
        dict_a: dict,
        dict_b: dict,
        label_a: str,
        label_b: str,
    ) -> GenomeDiff:
        keys_a = set(dict_a.keys())
        keys_b = set(dict_b.keys())

        added = sorted(keys_b - keys_a)
        removed = sorted(keys_a - keys_b)
        modified: list[dict] = []
        for key in sorted(keys_a & keys_b):
            if dict_a[key] != dict_b[key]:
                modified.append({"key": key, "old": dict_a[key], "new": dict_b[key]})

        return GenomeDiff(
            diff_id=uuid.uuid4().hex[:12],
            version_a=label_a,
            version_b=label_b,
            added=added,
            removed=removed,
            modified=modified,
        )
