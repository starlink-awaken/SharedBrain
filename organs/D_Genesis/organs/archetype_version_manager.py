from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: "[!!] ARCHETYPE_VERSION_MANAGER"
Summary: 'ArchetypeVersionManager — semantic versioning for archetypes with change tracking and rollback.'
Tags:
- genesis
- archetype
- versioning
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Archetype Version Manager ≡ Manager
# 内涵 ≝ {Archetype, Version, Manager}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ArchetypeVersionManager)}
# 功能 ⊢ {Archetype_Version, Version_Manager, Manager_Init}
# =============================================================================



import hashlib
import json
import logging
import threading
import time
from dataclasses import dataclass, field

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class ArchetypeVersion:
    """Immutable snapshot of an archetype at a specific version."""

    version: str  # SemVer: "1.2.3"
    archetype_id: str
    content_hash: str
    changes: list[str]  # Human-readable change descriptions
    parent_version: str | None = None
    created_at: float = field(default_factory=time.time)
    metadata: dict = field(default_factory=dict)


# ---------------------------------------------------------------------------
# ArchetypeVersionManager
# ---------------------------------------------------------------------------


class ArchetypeVersionManager:
    """Semantic versioning for archetypes with change tracking and rollback.

    Version rules:
    - MAJOR: Breaking changes to archetype interface
    - MINOR: New traits/capabilities added
    - PATCH: Bug fixes, threshold adjustments
    """

    def __init__(self) -> None:
        # archetype_id → list[ArchetypeVersion] (ordered oldest → newest)
        self._versions: dict[str, list[ArchetypeVersion]] = {}
        # archetype_id → version_str → content dict
        self._contents: dict[str, dict[str, dict]] = {}
        self._lock = threading.Lock()

    # -- version management -------------------------------------------------

    def create_version(
        self,
        archetype_id: str,
        content: dict,
        changes: list[str],
        bump: str = "patch",
    ) -> ArchetypeVersion:
        """Create a new version for *archetype_id*.

        *bump* must be one of ``'major'``, ``'minor'``, ``'patch'``.
        """
        if bump not in ("major", "minor", "patch"):
            raise ValueError(f"Invalid bump type: {bump!r}; must be major/minor/patch")

        with self._lock:
            latest = self._latest_unlocked(archetype_id)
            if latest is None:
                new_ver_str = "1.0.0"
                parent = None
            else:
                new_ver_str = self._bump_version(latest.version, bump)
                parent = latest.version

            content_hash = self._hash_content(content)

            version = ArchetypeVersion(
                version=new_ver_str,
                archetype_id=archetype_id,
                content_hash=content_hash,
                changes=list(changes),
                parent_version=parent,
            )

            self._versions.setdefault(archetype_id, []).append(version)
            self._contents.setdefault(archetype_id, {})[new_ver_str] = dict(content)

            _log.info(
                "Created %s v%s (%s): %s",
                archetype_id,
                new_ver_str,
                bump,
                "; ".join(changes) or "no changes listed",
            )
            return version

    def get_version(self, archetype_id: str, version: str | None = None) -> ArchetypeVersion | None:
        """Return a specific version, or the latest if *version* is ``None``."""
        with self._lock:
            if version is None:
                return self._latest_unlocked(archetype_id)
            for v in self._versions.get(archetype_id, []):
                if v.version == version:
                    return v
            return None

    def list_versions(self, archetype_id: str) -> list[ArchetypeVersion]:
        """Return all versions for *archetype_id* (oldest first)."""
        with self._lock:
            return list(self._versions.get(archetype_id, []))

    def get_latest(self, archetype_id: str) -> ArchetypeVersion | None:
        """Shorthand for the most recent version."""
        with self._lock:
            return self._latest_unlocked(archetype_id)

    # -- comparison ---------------------------------------------------------

    def diff(self, archetype_id: str, v1: str, v2: str) -> dict:
        """Compare content of two versions.

        Returns dict with keys: added, removed, modified.
        Raises ``KeyError`` if either version is not found.
        """
        with self._lock:
            c1 = self._get_content_unlocked(archetype_id, v1)
            c2 = self._get_content_unlocked(archetype_id, v2)

        k1 = set(c1.keys())
        k2 = set(c2.keys())
        return {
            "added": {k: c2[k] for k in k2 - k1},
            "removed": {k: c1[k] for k in k1 - k2},
            "modified": {k: {"old": c1[k], "new": c2[k]} for k in k1 & k2 if c1[k] != c2[k]},
        }

    def get_changelog(self, archetype_id: str, since: str | None = None) -> list[dict]:
        """Return changelog entries, optionally filtered to versions after *since*."""
        with self._lock:
            versions = self._versions.get(archetype_id, [])
            collecting = since is None
            entries: list[dict] = []
            for v in versions:
                if collecting:
                    entries.append(
                        {
                            "version": v.version,
                            "changes": v.changes,
                            "created_at": v.created_at,
                        }
                    )
                if v.version == since:
                    collecting = True
            return entries

    # -- rollback -----------------------------------------------------------

    def rollback(self, archetype_id: str, target_version: str) -> ArchetypeVersion:
        """Create a new version that restores content from *target_version*.

        Raises ``KeyError`` if the target version does not exist.
        """
        with self._lock:
            content = self._get_content_unlocked(archetype_id, target_version)

        return self.create_version(
            archetype_id=archetype_id,
            content=content,
            changes=[f"Rollback to v{target_version}"],
            bump="patch",
        )

    # -- query --------------------------------------------------------------

    def list_archetypes(self) -> list[str]:
        """Return all archetype IDs that have at least one version."""
        with self._lock:
            return list(self._versions.keys())

    def get_stats(self) -> dict:
        """Return aggregate statistics across all archetypes."""
        with self._lock:
            total_versions = sum(len(v) for v in self._versions.values())
            return {
                "archetype_count": len(self._versions),
                "total_versions": total_versions,
                "archetypes": {
                    aid: {
                        "version_count": len(vlist),
                        "latest": vlist[-1].version if vlist else None,
                    }
                    for aid, vlist in self._versions.items()
                },
            }

    # -- internal helpers ---------------------------------------------------

    def _latest_unlocked(self, archetype_id: str) -> ArchetypeVersion | None:
        """Return latest version (caller holds lock)."""
        vlist = self._versions.get(archetype_id, [])
        return vlist[-1] if vlist else None

    def _get_content_unlocked(self, archetype_id: str, version: str) -> dict:
        """Return content for a version (caller holds lock). Raises KeyError."""
        try:
            return dict(self._contents[archetype_id][version])
        except KeyError:
            raise KeyError(
                f"Version {version!r} not found for archetype {archetype_id!r}"
            ) from None

    @staticmethod
    def _bump_version(version: str, bump: str) -> str:
        """Increment a SemVer string."""
        parts = [int(p) for p in version.split(".")]
        if bump == "major":
            parts[0] += 1
            parts[1] = 0
            parts[2] = 0
        elif bump == "minor":
            parts[1] += 1
            parts[2] = 0
        else:  # patch
            parts[2] += 1
        return ".".join(str(p) for p in parts)

    @staticmethod
    def _hash_content(content: dict) -> str:
        """Deterministic hash of content dict."""
        raw = json.dumps(content, sort_keys=True, default=str).encode()
        return hashlib.sha256(raw).hexdigest()[:16]
