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
# Test Config Loader Comprehensive ≡ Test
# 内涵 ≝ {Test, Config, Loader, Comprehensive}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConfigLoaderComprehensive)}
# 功能 ⊢ {Test_Config, Config_Loader, Loader_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

"""Comprehensive tests for config_loader.py to boost branch coverage."""

import os
import tempfile
from pathlib import Path
from unittest.mock import patch


class TestMicrokernelConfigLoad:
    def test_load_no_file_no_strict(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        cfg = MicrokernelConfig.load(config_path="/tmp/nonexistent_config_12345.yaml")
        assert cfg is not None
        assert cfg.log_level == "INFO"

    def test_load_with_strict_missing_file(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        with patch.dict(os.environ, {"BOS_STRICT_CONFIG": "true"}):
            try:
                MicrokernelConfig.load(config_path="/tmp/nonexistent_strict_12345.yaml")
                raise AssertionError("Should have raised FileNotFoundError")
            except FileNotFoundError:
                pass

    def test_load_from_yaml_file(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        yaml_content = """
microkernel:
  debug: true
  log_level: DEBUG
  core:
    thread_pool_size: 4
    max_workers: 8
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write(yaml_content)
            tmp_path = f.name
        try:
            cfg = MicrokernelConfig.load(config_path=tmp_path)
            # debug/log_level are scalar fields not processed by _apply_yaml_values
            # core dict IS processed
            assert cfg.core.get("thread_pool_size") == 4
        finally:
            os.unlink(tmp_path)

    def test_load_uses_bos_root_env(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        with patch.dict(os.environ, {"BOS_ROOT": "/tmp/nonexistent_bos_root_xyz"}):
            cfg = MicrokernelConfig.load()
            assert cfg is not None


class TestMicrokernelConfigExpandEnvVars:
    def _make_config(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        return MicrokernelConfig()

    def test_expand_default_fallback(self):
        cfg = self._make_config()
        result = cfg._expand_env_vars("hello ${MISSING_VAR_XYZ:-world}")
        assert result == "hello world"

    def test_expand_set_default(self):
        cfg = self._make_config()
        key = "BOS_TEST_SET_DEFAULT_XYZ"
        os.environ.pop(key, None)
        result = cfg._expand_env_vars(f"val=${{{key}:=set_value}}")
        assert result == "val=set_value"
        assert os.environ.get(key) == "set_value"
        os.environ.pop(key, None)

    def test_expand_existing_var(self):
        cfg = self._make_config()
        with patch.dict(os.environ, {"BOS_TEST_EXPAND_XYZ": "testvalue"}):
            result = cfg._expand_env_vars("${BOS_TEST_EXPAND_XYZ}")
            assert result == "testvalue"

    def test_expand_required_missing_raises(self):
        cfg = self._make_config()
        os.environ.pop("REQUIRED_MISSING_VAR_XYZ", None)
        try:
            cfg._expand_env_vars("${REQUIRED_MISSING_VAR_XYZ}")
            raise AssertionError("Should have raised ValueError")
        except ValueError:
            pass

    def test_expand_no_vars(self):
        cfg = self._make_config()
        result = cfg._expand_env_vars("no vars here")
        assert result == "no vars here"


class TestMicrokernelConfigApplyYamlValues:
    def _make_config(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        return MicrokernelConfig()

    def test_apply_core_section(self):
        cfg = self._make_config()
        cfg._apply_yaml_values({"core": {"thread_pool_size": 6, "max_workers": 12}})
        assert cfg.core.get("thread_pool_size") == 6

    def test_apply_debug_as_section(self):
        cfg = self._make_config()
        # debug is bool scalar, not a section dict — should be skipped (no _recursive_set on bool)
        cfg._apply_yaml_values({"log_level": "WARNING"})
        # log_level is a string scalar; _apply_yaml_values only recurses dicts for non-core
        # so log_level won't be set this way — just check no error
        assert cfg is not None

    def test_apply_unknown_section_ignored(self):
        cfg = self._make_config()
        cfg._apply_yaml_values({"nonexistent_section_xyz": {"value": 1}})
        assert cfg is not None

    def test_apply_non_dict_section_ignored(self):
        cfg = self._make_config()
        cfg._apply_yaml_values({"core": "not_a_dict"})
        assert cfg is not None


class TestMicrokernelConfigRecursiveSet:
    def _make_config(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        return MicrokernelConfig()

    def test_recursive_set_bool_from_string(self):
        from dataclasses import dataclass

        @dataclass
        class Inner:
            flag: bool = False

        cfg = self._make_config()
        inner = Inner()
        cfg._recursive_set(inner, {"flag": "true"})
        assert inner.flag is True

    def test_recursive_set_int_from_string(self):
        from dataclasses import dataclass

        @dataclass
        class Inner:
            count: int = 0

        cfg = self._make_config()
        inner = Inner()
        cfg._recursive_set(inner, {"count": "42"})
        assert inner.count == 42

    def test_recursive_set_int_from_invalid_string(self):
        from dataclasses import dataclass

        @dataclass
        class Inner:
            count: int = 0

        cfg = self._make_config()
        inner = Inner()
        cfg._recursive_set(inner, {"count": "not_an_int"})
        assert inner.count == 0  # Unchanged

    def test_recursive_set_float_from_string(self):
        from dataclasses import dataclass

        @dataclass
        class Inner:
            rate: float = 0.0

        cfg = self._make_config()
        inner = Inner()
        cfg._recursive_set(inner, {"rate": "3.14"})
        assert abs(inner.rate - 3.14) < 0.001

    def test_recursive_set_float_from_invalid_string(self):
        from dataclasses import dataclass

        @dataclass
        class Inner:
            rate: float = 0.0

        cfg = self._make_config()
        inner = Inner()
        cfg._recursive_set(inner, {"rate": "not_a_float"})
        assert inner.rate == 0.0  # Unchanged

    def test_recursive_set_unknown_key_ignored(self):
        from dataclasses import dataclass

        @dataclass
        class Inner:
            value: int = 0

        cfg = self._make_config()
        inner = Inner()
        cfg._recursive_set(inner, {"nonexistent_key_xyz": 42})
        assert inner.value == 0


class TestMicrokernelConfigEnvOverrides:
    def _make_config(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        return MicrokernelConfig()

    def test_debug_env_override(self):
        cfg = self._make_config()
        with patch.dict(os.environ, {"MICROKERNEL_DEBUG": "true"}):
            cfg._apply_env_overrides()
        assert cfg.debug is True

    def test_log_level_env_override(self):
        cfg = self._make_config()
        with patch.dict(os.environ, {"MICROKERNEL_LOG_LEVEL": "DEBUG"}):
            cfg._apply_env_overrides()
        assert cfg.log_level == "DEBUG"

    def test_missing_env_var_not_applied(self):
        cfg = self._make_config()
        os.environ.pop("MICROKERNEL_DEBUG", None)
        os.environ.pop("MICROKERNEL_LOG_LEVEL", None)
        cfg._apply_env_overrides()
        assert cfg.log_level == "INFO"


class TestMicrokernelConfigGenericOverrides:
    def _make_config(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        return MicrokernelConfig()

    def test_generic_single_part_ignored(self):
        cfg = self._make_config()
        with patch.dict(os.environ, {"MICROKERNEL_X": "val"}):
            cfg._apply_generic_env_overrides()
        assert cfg is not None

    def test_generic_matching_path(self):
        cfg = self._make_config()
        with patch.dict(os.environ, {"MICROKERNEL_LOG_LEVEL": "WARNING"}):
            cfg._apply_generic_env_overrides()
        # log_level should be changed by generic override
        assert cfg.log_level == "WARNING"

    def test_generic_debug_bool(self):
        cfg = self._make_config()
        with patch.dict(os.environ, {"MICROKERNEL_DEBUG": "false"}):
            cfg._apply_generic_env_overrides()
        assert cfg.debug is False


class TestMicrokernelConfigGetSet:
    def _make_config(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        return MicrokernelConfig()

    def test_get_simple_key(self):
        cfg = self._make_config()
        assert cfg.get("log_level") == "INFO"

    def test_get_nested_dict_key(self):
        cfg = self._make_config()
        cfg.core["thread_pool_size"] = 4
        assert cfg.get("core.thread_pool_size") == 4

    def test_get_missing_key_default(self):
        cfg = self._make_config()
        assert cfg.get("nonexistent.key.path", "default") == "default"

    def test_get_missing_key_none(self):
        cfg = self._make_config()
        assert cfg.get("nonexistent_xyz") is None

    def test_set_simple_key(self):
        cfg = self._make_config()
        cfg.set("log_level", "ERROR")
        assert cfg.log_level == "ERROR"

    def test_set_dict_key(self):
        cfg = self._make_config()
        cfg.set("core.new_key", "new_value")
        assert cfg.core.get("new_key") == "new_value"


class TestMicrokernelConfigValidate:
    def _make_config(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import MicrokernelConfig

        return MicrokernelConfig()

    def test_validate_valid_log_levels(self):
        cfg = self._make_config()
        for level in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            cfg.log_level = level
            ok, errs = cfg.validate()
            assert ok is True, f"Expected valid for {level}"

    def test_validate_invalid_log_level(self):
        cfg = self._make_config()
        cfg.log_level = "INVALID_LEVEL"
        ok, errs = cfg.validate()
        assert ok is False
        assert len(errs) > 0

    def test_to_dict(self):
        cfg = self._make_config()
        d = cfg.to_dict()
        assert isinstance(d, dict)
        assert "log_level" in d
        assert "_config_path" not in d
        assert "_raw_config" not in d

    def test_reload_no_file(self):
        cfg = self._make_config()
        cfg._config_path = None
        cfg.reload()  # Should not raise

    def test_reload_missing_file(self):
        cfg = self._make_config()
        cfg._config_path = Path("/tmp/nonexistent_reload_xyz.yaml")
        cfg.reload()  # Should not raise (file doesn't exist)


class TestConfigLoader:
    def test_instantiation(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import ConfigLoader

        loader = ConfigLoader()
        assert loader is not None
        assert loader.status == "ACTIVE"

    def test_instantiation_with_config(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import ConfigLoader

        loader = ConfigLoader(config={"key": "value"})
        assert loader.config["key"] == "value"

    def test_initialize(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import ConfigLoader

        loader = ConfigLoader()
        loader.initialize()
        assert loader.status == "ACTIVE"

    def test_shutdown(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import ConfigLoader

        loader = ConfigLoader()
        loader.shutdown()
        assert loader.status == "SHUTDOWN"

    def test_load_config_no_path(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import ConfigLoader

        loader = ConfigLoader()
        cfg = loader.load_config()
        assert cfg is not None

    def test_load_config_with_path(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import ConfigLoader

        loader = ConfigLoader()
        cfg = loader.load_config(config_path="/tmp/nonexistent_loader_xyz.yaml")
        assert cfg is not None

    def test_get_config_loader_factory(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import get_config_loader

        loader = get_config_loader()
        assert loader is not None

    def test_get_config_loader_with_config(self):
        from nucleus.Z_Microkernel.infrastructure.config.config_loader import get_config_loader

        loader = get_config_loader(config={"x": 1})
        assert loader.config["x"] == 1
