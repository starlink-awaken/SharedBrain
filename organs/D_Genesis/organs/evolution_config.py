from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: "[!!] EVOLUTION_CONFIG"
Summary: 'EvolutionConfig — hot-reloadable evolution thresholds with watcher notifications.'
Tags:
- evolution
- config
- genesis
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Evolution Config ≡ Module
# 内涵 ≝ {Evolution, Config}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, EvolutionConfig)}
# 功能 ⊢ {Evolution_Config, Init_Evolution, Validate_Config}
# =============================================================================



import logging
import threading
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class EvolutionThresholds:
    """All tuneable evolution thresholds with sensible defaults."""

    confidence_min: float = 0.6
    priority_min: float = 3.0
    pattern_frequency_min: int = 3
    max_proposals_per_cycle: int = 5
    boredom_threshold: float = 300.0
    curiosity_threshold: float = 0.7
    dopamine_cooldown: float = 60.0
    audit_threat_max: int = 3
    patch_confidence_min: float = 0.6
    max_retries: int = 3


# ---------------------------------------------------------------------------
# EvolutionConfig
# ---------------------------------------------------------------------------


class EvolutionConfig:
    """Hot-reloadable evolution configuration.

    Loads thresholds from YAML file, supports runtime updates,
    tracks config version, and notifies watchers on changes.
    """

    DEFAULT_CONFIG_PATH = "config/evolution.yaml"

    def __init__(
        self,
        config_path: str | None = None,
        defaults: dict | None = None,
    ) -> None:
        self._lock = threading.Lock()
        self._config_path = config_path or self.DEFAULT_CONFIG_PATH
        self._version: int = 0
        self._history: list[dict] = []
        self._watchers: list[Callable[[str, Any, Any], None]] = []

        base = EvolutionThresholds()
        if defaults:
            for k, v in defaults.items():
                if hasattr(base, k):
                    object.__setattr__(base, k, v)
        self._thresholds = base

    # -- properties ---------------------------------------------------------

    @property
    def thresholds(self) -> EvolutionThresholds:
        with self._lock:
            return self._thresholds

    # -- core ---------------------------------------------------------------

    def get(self, key: str, default: object | None = None) -> object | None:
        """Return a single threshold value by name."""
        with self._lock:
            return getattr(self._thresholds, key, default)

    def set(self, key: str, value: object) -> None:
        """Update a single threshold and notify watchers."""
        with self._lock:
            if not hasattr(self._thresholds, key):
                raise KeyError(f"Unknown threshold key: {key}")
            old = getattr(self._thresholds, key)
            if old == value:
                return
            object.__setattr__(self._thresholds, key, value)
            self._version += 1
            self._history.append(
                {
                    "version": self._version,
                    "key": key,
                    "old": old,
                    "new": value,
                    "timestamp": time.time(),
                }
            )
            watchers = list(self._watchers)

        for cb in watchers:
            try:
                cb(key, old, value)
            except (OSError, RuntimeError, ValueError, TypeError):
                _log.exception("Watcher callback error")

    def reset(self) -> EvolutionThresholds:
        """Reset all thresholds to dataclass defaults."""
        with self._lock:
            default = EvolutionThresholds()
            old_dict = asdict(self._thresholds)
            new_dict = asdict(default)
            changes: list[tuple[str, Any, Any]] = []
            for k in old_dict:
                if old_dict[k] != new_dict[k]:
                    changes.append((k, old_dict[k], new_dict[k]))
            self._thresholds = default
            if changes:
                self._version += 1
                for k, old_v, new_v in changes:
                    self._history.append(
                        {
                            "version": self._version,
                            "key": k,
                            "old": old_v,
                            "new": new_v,
                            "timestamp": time.time(),
                        }
                    )
            watchers = list(self._watchers)

        for k, old_v, new_v in changes:
            for cb in watchers:
                try:
                    cb(k, old_v, new_v)
                except (OSError, RuntimeError, ValueError, TypeError):
                    _log.exception("Watcher callback error")

        return self.thresholds

    # -- persistence --------------------------------------------------------

    def load(self, path: str | None = None) -> EvolutionThresholds:
        """Load thresholds from a YAML file."""
        import yaml  # lazy import — yaml is optional dep

        target = Path(path or self._config_path)
        if not target.exists():
            _log.warning("Config file not found: %s — using defaults", target)
            return self.thresholds

        with target.open("r") as fh:
            data: dict = yaml.safe_load(fh) or {}

        valid_keys = {f.name for f in fields(EvolutionThresholds)}
        with self._lock:
            for k, v in data.items():
                if k in valid_keys:
                    object.__setattr__(self._thresholds, k, v)
            self._version += 1
        return self.thresholds

    def save(self, path: str | None = None) -> bool:
        """Persist current thresholds to a YAML file."""
        import yaml

        target = Path(path or self._config_path)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            with self._lock:
                data = asdict(self._thresholds)
            with target.open("w") as fh:
                yaml.safe_dump(data, fh, default_flow_style=False)
            return True
        except (OSError, RuntimeError, ValueError, TypeError):
            _log.exception("Failed to save config to %s", target)
            return False

    # -- hot reload ---------------------------------------------------------

    def reload(self) -> EvolutionThresholds:
        """Reload from file and notify watchers of any changes."""
        import yaml

        target = Path(self._config_path)
        if not target.exists():
            _log.warning("Config file not found for reload: %s", target)
            return self.thresholds

        with target.open("r") as fh:
            data: dict = yaml.safe_load(fh) or {}

        valid_keys = {f.name for f in fields(EvolutionThresholds)}
        changes: list[tuple[str, Any, Any]] = []

        with self._lock:
            for k, v in data.items():
                if k in valid_keys:
                    old = getattr(self._thresholds, k)
                    if old != v:
                        object.__setattr__(self._thresholds, k, v)
                        changes.append((k, old, v))
            if changes:
                self._version += 1
                for k, old_v, new_v in changes:
                    self._history.append(
                        {
                            "version": self._version,
                            "key": k,
                            "old": old_v,
                            "new": new_v,
                            "timestamp": time.time(),
                        }
                    )
            watchers = list(self._watchers)

        for k, old_v, new_v in changes:
            for cb in watchers:
                try:
                    cb(k, old_v, new_v)
                except (OSError, RuntimeError, ValueError, TypeError):
                    _log.exception("Watcher callback error")

        return self.thresholds

    def watch(self, callback: Callable[[str, Any, Any], None]) -> None:
        """Register a watcher notified with ``(key, old_value, new_value)``."""
        with self._lock:
            self._watchers.append(callback)

    # -- versioning ---------------------------------------------------------

    def get_version(self) -> int:
        with self._lock:
            return self._version

    def get_change_history(self) -> list[dict]:
        with self._lock:
            return list(self._history)
