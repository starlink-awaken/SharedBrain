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
# Memory Tiering Policy ≡ Module
# 内涵 ≝ {Memory, Tiering, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MemoryTieringPolicy)}
# 功能 ⊢ {Memory_Tiering, Tiering_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# description: Memory tiering policy for hot/warm/cold/archive lifecycle
# ---

import enum
import threading
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta


class MemoryTier(enum.Enum):
    """Tier levels from hottest to coldest."""

    HOT = "hot"
    WARM = "warm"
    COLD = "cold"
    ARCHIVE = "archive"


_TIER_ORDER: list[MemoryTier] = [
    MemoryTier.HOT,
    MemoryTier.WARM,
    MemoryTier.COLD,
    MemoryTier.ARCHIVE,
]


@dataclass
class TieringRule:
    """Rule for transitioning entries between tiers."""

    from_tier: MemoryTier
    to_tier: MemoryTier
    condition: str  # "access_count_below" | "age_days_above" | "size_above"
    threshold: float


@dataclass
class MemoryEntry:
    """A single memory entry managed by the tiering policy."""

    entry_id: str
    tier: MemoryTier
    data: object
    access_count: int = 0
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    last_accessed: datetime = field(default_factory=lambda: datetime.now(UTC))
    size_bytes: int = 0
    compressed: bool = False


class MemoryTieringPolicy:
    """Manages memory entries across tiers with configurable rules.

    Thread-safe implementation for promoting, demoting, compressing
    and archiving memory entries based on access patterns.
    """

    VALID_CONDITIONS = frozenset(
        {
            "access_count_below",
            "age_days_above",
            "size_above",
        }
    )

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._rules: list[TieringRule] = []
        self._entries: dict[str, MemoryEntry] = {}

    def add_rule(self, rule: TieringRule) -> None:
        """Add a tiering rule."""
        if rule.condition not in self.VALID_CONDITIONS:
            raise ValueError(
                f"Invalid condition {rule.condition!r}; "
                f"must be one of {sorted(self.VALID_CONDITIONS)}"
            )
        with self._lock:
            self._rules.append(rule)

    def remove_rule(self, rule_index: int) -> None:
        """Remove a tiering rule by index."""
        with self._lock:
            if rule_index < 0 or rule_index >= len(self._rules):
                raise IndexError(
                    f"Rule index {rule_index} out of range (0..{len(self._rules) - 1})"
                )
            self._rules.pop(rule_index)

    def add_entry(self, entry: MemoryEntry) -> None:
        """Add or replace a memory entry."""
        with self._lock:
            self._entries[entry.entry_id] = entry

    def evaluate(self, entry_id: str) -> MemoryTier | None:
        """Evaluate rules for a single entry. Returns new tier or None if unchanged."""
        with self._lock:
            entry = self._entries.get(entry_id)
            if entry is None:
                raise KeyError(f"Entry {entry_id!r} not found")
            return self._evaluate_entry(entry)

    def evaluate_all(self) -> dict[str, MemoryTier]:
        """Evaluate all entries. Returns {entry_id: new_tier} for entries that should move."""
        with self._lock:
            results: dict[str, MemoryTier] = {}
            for eid, entry in self._entries.items():
                new_tier = self._evaluate_entry(entry)
                if new_tier is not None:
                    results[eid] = new_tier
            return results

    def promote(self, entry_id: str) -> None:
        """Move entry to the next hotter tier."""
        with self._lock:
            entry = self._entries.get(entry_id)
            if entry is None:
                raise KeyError(f"Entry {entry_id!r} not found")
            idx = _TIER_ORDER.index(entry.tier)
            if idx == 0:
                raise ValueError(f"Entry {entry_id!r} already at hottest tier")
            entry.tier = _TIER_ORDER[idx - 1]

    def demote(self, entry_id: str) -> None:
        """Move entry to the next colder tier."""
        with self._lock:
            entry = self._entries.get(entry_id)
            if entry is None:
                raise KeyError(f"Entry {entry_id!r} not found")
            idx = _TIER_ORDER.index(entry.tier)
            if idx == len(_TIER_ORDER) - 1:
                raise ValueError(f"Entry {entry_id!r} already at coldest tier")
            entry.tier = _TIER_ORDER[idx + 1]

    def compress(self, entry_id: str) -> None:
        """Mark an entry as compressed and simulate size reduction."""
        with self._lock:
            entry = self._entries.get(entry_id)
            if entry is None:
                raise KeyError(f"Entry {entry_id!r} not found")
            if entry.compressed:
                raise ValueError(f"Entry {entry_id!r} already compressed")
            entry.compressed = True
            entry.size_bytes = max(1, entry.size_bytes // 2)

    def archive(self, entry_id: str) -> None:
        """Move entry directly to ARCHIVE tier."""
        with self._lock:
            entry = self._entries.get(entry_id)
            if entry is None:
                raise KeyError(f"Entry {entry_id!r} not found")
            entry.tier = MemoryTier.ARCHIVE

    def cleanup_expired(self, ttl_days: int) -> list[str]:
        """Remove entries older than ttl_days. Returns list of removed entry IDs."""
        cutoff = datetime.now(UTC) - timedelta(days=ttl_days)
        with self._lock:
            expired: list[str] = []
            for eid, entry in list(self._entries.items()):
                if entry.created_at < cutoff:
                    expired.append(eid)
                    del self._entries[eid]
            return expired

    def get_tier_stats(self) -> dict[str, dict[str, int]]:
        """Return count and total_size per tier."""
        with self._lock:
            stats: dict[str, dict[str, int]] = {}
            for tier in MemoryTier:
                stats[tier.value] = {"count": 0, "total_size": 0}
            for entry in self._entries.values():
                stats[entry.tier.value]["count"] += 1
                stats[entry.tier.value]["total_size"] += entry.size_bytes
            return stats

    # ---- internal ----

    def _evaluate_entry(self, entry: MemoryEntry) -> MemoryTier | None:
        """Check rules against a single entry (must hold lock)."""
        now = datetime.now(UTC)
        for rule in self._rules:
            if entry.tier != rule.from_tier:
                continue
            if rule.condition == "access_count_below":
                if entry.access_count < rule.threshold:
                    entry.tier = rule.to_tier
                    return rule.to_tier
            elif rule.condition == "age_days_above":
                age_days = (now - entry.created_at).total_seconds() / 86400
                if age_days > rule.threshold:
                    entry.tier = rule.to_tier
                    return rule.to_tier
            elif rule.condition == "size_above":
                if entry.size_bytes > rule.threshold:
                    entry.tier = rule.to_tier
                    return rule.to_tier
        return None
