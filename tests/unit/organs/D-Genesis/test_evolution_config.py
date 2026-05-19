from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Constraint: "[!!] TEST_EVOLUTION_CONFIG"
Summary: 'Unit tests for EvolutionConfig hot-reloadable thresholds.'
Tags:
- test
- evolution
- config
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Evolution Config ≡ Test
# 内涵 ≝ {Test, Evolution, Config}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestEvolutionConfig)}
# 功能 ⊢ {Test_Evolution, Evolution_Config, Config_Init}
# =============================================================================



import threading
from pathlib import Path

import pytest

from organs.D_Genesis.organs.evolution_config import EvolutionConfig, EvolutionThresholds

# ---------------------------------------------------------------------------
# Default / custom defaults
# ---------------------------------------------------------------------------


class TestDefaults:
    def test_default_thresholds(self):
        cfg = EvolutionConfig()
        t = cfg.thresholds
        assert t.confidence_min == 0.6
        assert t.priority_min == 3.0
        assert t.pattern_frequency_min == 3
        assert t.max_proposals_per_cycle == 5
        assert t.boredom_threshold == 300.0
        assert t.curiosity_threshold == 0.7
        assert t.dopamine_cooldown == 60.0
        assert t.audit_threat_max == 3
        assert t.patch_confidence_min == 0.6
        assert t.max_retries == 3

    def test_custom_defaults(self):
        cfg = EvolutionConfig(defaults={"confidence_min": 0.9, "max_retries": 10})
        assert cfg.thresholds.confidence_min == 0.9
        assert cfg.thresholds.max_retries == 10
        # unchanged fields keep defaults
        assert cfg.thresholds.priority_min == 3.0


# ---------------------------------------------------------------------------
# Get / set
# ---------------------------------------------------------------------------


class TestGetSet:
    def test_get_set(self):
        cfg = EvolutionConfig()
        assert cfg.get("confidence_min") == 0.6
        cfg.set("confidence_min", 0.8)
        assert cfg.get("confidence_min") == 0.8

    def test_set_notifies_watchers(self):
        cfg = EvolutionConfig()
        notifications: list[tuple] = []
        cfg.watch(lambda k, o, n: notifications.append((k, o, n)))
        cfg.set("confidence_min", 0.99)
        assert notifications == [("confidence_min", 0.6, 0.99)]

    def test_get_nonexistent_key_returns_default(self):
        cfg = EvolutionConfig()
        assert cfg.get("nonexistent") is None
        assert cfg.get("nonexistent", 42) == 42

    def test_set_unknown_key_raises(self):
        cfg = EvolutionConfig()
        with pytest.raises(KeyError, match="Unknown threshold key"):
            cfg.set("totally_invalid", 1)


# ---------------------------------------------------------------------------
# Persistence (save / load)
# ---------------------------------------------------------------------------


class TestPersistence:
    def test_save_load_yaml(self, tmp_path: Path):
        yaml_file = tmp_path / "evo.yaml"
        cfg = EvolutionConfig(config_path=str(yaml_file))
        cfg.set("confidence_min", 0.99)
        assert cfg.save() is True

        cfg2 = EvolutionConfig(config_path=str(yaml_file))
        cfg2.load()
        assert cfg2.get("confidence_min") == 0.99

    def test_load_missing_file_uses_defaults(self):
        cfg = EvolutionConfig(config_path="/nonexistent/path.yaml")
        result = cfg.load()
        assert result.confidence_min == 0.6


# ---------------------------------------------------------------------------
# Hot reload
# ---------------------------------------------------------------------------


class TestHotReload:
    def test_reload_detects_changes(self, tmp_path: Path):
        yaml_file = tmp_path / "evo.yaml"
        cfg = EvolutionConfig(config_path=str(yaml_file))
        cfg.save()

        # Manually write a different value
        import yaml

        yaml_file.write_text(yaml.safe_dump({"confidence_min": 0.42}))

        cfg.reload()
        assert cfg.get("confidence_min") == 0.42

    def test_reload_notifies(self, tmp_path: Path):
        import yaml

        yaml_file = tmp_path / "evo.yaml"
        cfg = EvolutionConfig(config_path=str(yaml_file))
        cfg.save()

        notifications: list[tuple] = []
        cfg.watch(lambda k, o, n: notifications.append((k, o, n)))

        yaml_file.write_text(yaml.safe_dump({"confidence_min": 0.11}))
        cfg.reload()

        assert any(k == "confidence_min" for k, _, _ in notifications)

    def test_reload_missing_file_no_crash(self):
        cfg = EvolutionConfig(config_path="/nonexistent/reload.yaml")
        result = cfg.reload()
        assert isinstance(result, EvolutionThresholds)


# ---------------------------------------------------------------------------
# Reset
# ---------------------------------------------------------------------------


class TestReset:
    def test_reset_to_defaults(self):
        cfg = EvolutionConfig()
        cfg.set("confidence_min", 0.99)
        cfg.set("max_retries", 100)
        result = cfg.reset()
        assert result.confidence_min == 0.6
        assert result.max_retries == 3


# ---------------------------------------------------------------------------
# Versioning
# ---------------------------------------------------------------------------


class TestVersioning:
    def test_version_increments(self):
        cfg = EvolutionConfig()
        assert cfg.get_version() == 0
        cfg.set("confidence_min", 0.8)
        assert cfg.get_version() == 1
        cfg.set("max_retries", 5)
        assert cfg.get_version() == 2

    def test_change_history(self):
        cfg = EvolutionConfig()
        cfg.set("confidence_min", 0.8)
        cfg.set("max_retries", 5)
        history = cfg.get_change_history()
        assert len(history) == 2
        assert history[0]["key"] == "confidence_min"
        assert history[1]["key"] == "max_retries"


# ---------------------------------------------------------------------------
# Watchers
# ---------------------------------------------------------------------------


class TestWatchers:
    def test_watch_multiple_callbacks(self):
        cfg = EvolutionConfig()
        log_a: list[str] = []
        log_b: list[str] = []
        cfg.watch(lambda k, o, n: log_a.append(k))
        cfg.watch(lambda k, o, n: log_b.append(k))
        cfg.set("confidence_min", 0.5)
        assert log_a == ["confidence_min"]
        assert log_b == ["confidence_min"]


# ---------------------------------------------------------------------------
# Property
# ---------------------------------------------------------------------------


class TestProperty:
    def test_thresholds_property(self):
        cfg = EvolutionConfig()
        t = cfg.thresholds
        assert isinstance(t, EvolutionThresholds)
        cfg.set("max_retries", 7)
        assert cfg.thresholds.max_retries == 7


# ---------------------------------------------------------------------------
# Thread safety
# ---------------------------------------------------------------------------


class TestThreadSafety:
    def test_thread_safety(self):
        cfg = EvolutionConfig()
        errors: list[Exception] = []

        def writer(idx: int) -> None:
            try:
                for i in range(50):
                    cfg.set("max_retries", idx * 100 + i)
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        def reader() -> None:
            try:
                for _ in range(50):
                    _ = cfg.get("max_retries")
                    _ = cfg.thresholds
                    _ = cfg.get_version()
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=writer, args=(i,)) for i in range(4)]
        threads += [threading.Thread(target=reader) for _ in range(4)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        assert not errors, f"Thread errors: {errors}"
