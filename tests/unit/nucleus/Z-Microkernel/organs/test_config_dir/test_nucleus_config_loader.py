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
# Test Config Loader ≡ Test
# 内涵 ≝ {Test, Config, Loader}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConfigLoader)}
# 功能 ⊢ {Test_Config, Config_Loader, Loader_Init}
# =============================================================================

"""
Unit tests for ConfigLoader (env-var singleton) in
nucleus.Z-Microkernel.organs.config.config_loader.

Coverage targets
----------------
1.  Singleton pattern – get_instance() always returns the same object.
2.  Env-var override – os.environ value wins over schema default.
3.  Required field (call-site) – ConfigValidationError raised when absent.
4.  Required field (schema) – ConfigValidationError raised via schema.required.
5.  Type casting – int/float/bool casts are applied correctly.
6.  Default fallback – schema default returned when env var absent.
7.  validate() – returns list of error strings for missing required keys.
8.  get_all() – returns dict of all registered keys with resolved values.
9.  Bool cast edge-cases – "true", "1", "yes", "on" → True; others → False.
10. Cache invalidation – register_schema() clears stale cached value.
"""

import os
from unittest.mock import patch

import pytest

from nucleus.Z_Microkernel.organs.config.config_loader import (
    BOS_CONFIG_SCHEMA,
    ConfigLoader,
    ConfigSchema,
    ConfigValidationError,
)
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def fresh_loader() -> ConfigLoader:
    """Return a brand-new ConfigLoader (bypassing singleton for isolation)."""
    loader = ConfigLoader.__new__(ConfigLoader)
    ConfigLoader.__init__(loader)
    return loader


# ---------------------------------------------------------------------------
# Test 1 – Singleton pattern
# ---------------------------------------------------------------------------


class TestSingleton:
    def test_same_instance_returned(self) -> None:
        """get_instance() must return the identical object on every call."""
        a = ConfigLoader.get_instance()
        b = ConfigLoader.get_instance()
        assert a is b, "get_instance() should return the same singleton object"

    def test_reset_creates_new_instance(self) -> None:
        """_reset() should allow a fresh singleton to be created (test helper)."""
        ConfigLoader._reset()
        a = ConfigLoader.get_instance()
        ConfigLoader._reset()
        b = ConfigLoader.get_instance()
        assert a is not b, "_reset() should allow a new singleton to be created"


# ---------------------------------------------------------------------------
# Test 2 – Env-var override
# ---------------------------------------------------------------------------


class TestEnvVarOverride:
    def test_env_var_wins_over_schema_default(self) -> None:
        """An env var must override the registered schema default."""
        loader = fresh_loader()
        loader.register_schema(
            ConfigSchema(
                key="TEST_OVERRIDE_KEY",
                type=str,
                default="schema_default",
                description="test key",
            )
        )
        with patch.dict(os.environ, {"TEST_OVERRIDE_KEY": "env_value"}):
            result = loader.get("TEST_OVERRIDE_KEY")
        assert result == "env_value"

    def test_env_var_used_when_no_schema_registered(self) -> None:
        """get() should read an env var even when no schema is registered."""
        loader = fresh_loader()
        with patch.dict(os.environ, {"UNREGISTERED_VAR": "hello"}):
            result = loader.get("UNREGISTERED_VAR")
        assert result == "hello"


# ---------------------------------------------------------------------------
# Test 3 – Required field (call-site)
# ---------------------------------------------------------------------------


class TestRequiredField:
    def test_required_kwarg_raises_when_missing(self) -> None:
        """get(..., required=True) must raise ConfigValidationError when absent."""
        loader = fresh_loader()
        with patch.dict(os.environ, {}, clear=False):
            # Ensure the key is not in env
            env = {k: v for k, v in os.environ.items() if k != "REQUIRED_MISSING_KEY"}
            with patch.dict(os.environ, env, clear=True):
                with pytest.raises(ConfigValidationError) as exc_info:
                    loader.get("REQUIRED_MISSING_KEY", required=True)
        assert "REQUIRED_MISSING_KEY" in str(exc_info.value)

    def test_required_schema_raises_when_missing(self) -> None:
        """Schema with required=True and no default should fail validate()."""
        loader = fresh_loader()
        loader.register_schema(
            ConfigSchema(
                key="REQUIRED_SCHEMA_KEY",
                type=str,
                default=None,
                description="mandatory key",
                required=True,
            )
        )
        env = {k: v for k, v in os.environ.items() if k != "REQUIRED_SCHEMA_KEY"}
        with patch.dict(os.environ, env, clear=True):
            errors = loader.validate()
        assert any("REQUIRED_SCHEMA_KEY" in e for e in errors)


# ---------------------------------------------------------------------------
# Test 4 – Type casting
# ---------------------------------------------------------------------------


class TestTypeCasting:
    def test_int_cast(self) -> None:
        """cast=int should convert string env vars to integers."""
        loader = fresh_loader()
        with patch.dict(os.environ, {"CAST_INT_KEY": "42"}):
            result = loader.get("CAST_INT_KEY", cast=int)
        assert result == 42
        assert isinstance(result, int)

    def test_float_cast(self) -> None:
        """cast=float should convert string env vars to floats."""
        loader = fresh_loader()
        with patch.dict(os.environ, {"CAST_FLOAT_KEY": "3.14"}):
            result = loader.get("CAST_FLOAT_KEY", cast=float)
        assert abs(result - 3.14) < 1e-9
        assert isinstance(result, float)

    def test_schema_type_used_as_default_cast(self) -> None:
        """When no explicit cast is given, schema.type is used for casting."""
        loader = fresh_loader()
        loader.register_schema(
            ConfigSchema(
                key="SCHEMA_INT_KEY",
                type=int,
                default=99,
                description="integer key",
            )
        )
        with patch.dict(os.environ, {"SCHEMA_INT_KEY": "7"}):
            result = loader.get("SCHEMA_INT_KEY")
        assert result == 7
        assert isinstance(result, int)


# ---------------------------------------------------------------------------
# Test 5 – Default fallback
# ---------------------------------------------------------------------------


class TestDefaultFallback:
    def test_schema_default_returned_when_env_absent(self) -> None:
        """Schema default is returned when env var is not set."""
        loader = fresh_loader()
        loader.register_schema(
            ConfigSchema(
                key="FALLBACK_KEY",
                type=str,
                default="fallback_value",
                description="key with default",
            )
        )
        env = {k: v for k, v in os.environ.items() if k != "FALLBACK_KEY"}
        with patch.dict(os.environ, env, clear=True):
            result = loader.get("FALLBACK_KEY")
        assert result == "fallback_value"

    def test_get_default_arg_used_when_no_schema(self) -> None:
        """Call-site default= argument is used when there is no env var or schema."""
        loader = fresh_loader()
        env = {k: v for k, v in os.environ.items() if k != "NO_SCHEMA_KEY"}
        with patch.dict(os.environ, env, clear=True):
            result = loader.get("NO_SCHEMA_KEY", default="my_default")
        assert result == "my_default"


# ---------------------------------------------------------------------------
# Test 6 – validate()
# ---------------------------------------------------------------------------


class TestValidate:
    def test_validate_empty_loader_returns_no_errors(self) -> None:
        """A loader with no required keys should validate cleanly."""
        loader = fresh_loader()
        assert loader.validate() == []

    def test_validate_optional_key_missing_is_ok(self) -> None:
        """Missing optional keys (required=False) should not produce errors."""
        loader = fresh_loader()
        loader.register_schema(
            ConfigSchema(
                key="OPTIONAL_KEY",
                type=str,
                default=None,
                description="optional",
                required=False,
            )
        )
        env = {k: v for k, v in os.environ.items() if k != "OPTIONAL_KEY"}
        with patch.dict(os.environ, env, clear=True):
            errors = loader.validate()
        assert errors == []

    def test_validate_collects_all_missing_required(self) -> None:
        """validate() should report ALL missing required keys at once."""
        loader = fresh_loader()
        for key in ("REQ_A", "REQ_B", "REQ_C"):
            loader.register_schema(
                ConfigSchema(key=key, type=str, default=None, description="req", required=True)
            )
        env = {k: v for k, v in os.environ.items() if k not in ("REQ_A", "REQ_B", "REQ_C")}
        with patch.dict(os.environ, env, clear=True):
            errors = loader.validate()
        assert len(errors) == 3


# ---------------------------------------------------------------------------
# Test 7 – get_all()
# ---------------------------------------------------------------------------


class TestGetAll:
    def test_get_all_returns_registered_keys(self) -> None:
        """get_all() should include keys whose values can be resolved."""
        loader = fresh_loader()
        loader.register_schema(
            ConfigSchema(
                key="GET_ALL_KEY",
                type=str,
                default="default_val",
                description="for get_all test",
            )
        )
        env = {k: v for k, v in os.environ.items() if k != "GET_ALL_KEY"}
        with patch.dict(os.environ, env, clear=True):
            snapshot = loader.get_all()
        assert "GET_ALL_KEY" in snapshot
        assert snapshot["GET_ALL_KEY"] == "default_val"

    def test_get_all_excludes_missing_required(self) -> None:
        """get_all() should skip required keys that have no value."""
        loader = fresh_loader()
        loader.register_schema(
            ConfigSchema(
                key="REQUIRED_ABSENT",
                type=str,
                default=None,
                description="required no default",
                required=True,
            )
        )
        env = {k: v for k, v in os.environ.items() if k != "REQUIRED_ABSENT"}
        with patch.dict(os.environ, env, clear=True):
            snapshot = loader.get_all()
        assert "REQUIRED_ABSENT" not in snapshot


# ---------------------------------------------------------------------------
# Test 8 – Bool cast edge-cases
# ---------------------------------------------------------------------------


class TestBoolCast:
    @pytest.mark.parametrize(
        "raw,expected",
        [
            ("true", True),
            ("1", True),
            ("yes", True),
            ("on", True),
            ("True", True),
            ("false", False),
            ("0", False),
            ("no", False),
            ("off", False),
            ("", False),
        ],
    )
    def test_bool_cast_from_string(self, raw: str, expected: bool) -> None:
        loader = fresh_loader()
        with patch.dict(os.environ, {"BOOL_KEY": raw}):
            result = loader.get("BOOL_KEY", cast=bool)
        assert result is expected, f"Expected {expected!r} for raw={raw!r}"


# ---------------------------------------------------------------------------
# Test 9 – Cache invalidation on re-register
# ---------------------------------------------------------------------------


class TestCacheInvalidation:
    def test_register_schema_clears_cached_value(self) -> None:
        """Re-registering a schema should drop the previously cached value."""
        loader = fresh_loader()
        loader.register_schema(
            ConfigSchema(key="CACHE_KEY", type=str, default="v1", description="cached")
        )
        env = {k: v for k, v in os.environ.items() if k != "CACHE_KEY"}
        with patch.dict(os.environ, env, clear=True):
            first = loader.get("CACHE_KEY")

        # Re-register with new default
        loader.register_schema(
            ConfigSchema(key="CACHE_KEY", type=str, default="v2", description="updated")
        )
        with patch.dict(os.environ, env, clear=True):
            second = loader.get("CACHE_KEY")

        assert first == "v1"
        assert second == "v2"


# ---------------------------------------------------------------------------
# Test 10 – BOS_CONFIG_SCHEMA bootstrap
# ---------------------------------------------------------------------------


class TestBootstrap:
    def test_bos_config_schema_has_expected_keys(self) -> None:
        """BOS_CONFIG_SCHEMA must include the 15 key env vars."""
        registered_keys = {s.key for s in BOS_CONFIG_SCHEMA}
        expected = {
            "BOS_ROOT",
            "BOS_SECURITY_GATEWAY",
            "BOS_REGISTRY_DB",
            "BOS_ROUTER_DB",
            "BOS_AGENT_QUOTA_BYTES",
            "BOS_CLUSTER_KEY",
            "BOS_MEMORY_URI",
            "BOS_MEMORY_TOKEN",
            "BOS_ROLE_NAME",
            "BOS_DEBUG",
            "BOS_WORKSPACE_URI",
            "BOS_LOG_LEVEL",
            "BOS_WORKSPACE",
            "EU_BUDGET_DEFAULT",
            "WORKER_TIMEOUT_SECONDS",
        }
        assert expected.issubset(registered_keys), f"Missing keys: {expected - registered_keys}"

    def test_singleton_has_bos_root_schema(self) -> None:
        """The global singleton should have BOS_ROOT registered after import."""
        loader = ConfigLoader.get_instance()
        assert "BOS_ROOT" in loader._schema

    def test_runtime_db_defaults_resolve_into_core_db_dir(self) -> None:
        """BOS runtime DB defaults should resolve under data/db/core."""
        loader = fresh_loader()
        for schema in BOS_CONFIG_SCHEMA:
            loader.register_schema(schema)
        env = {
            key: value
            for key, value in os.environ.items()
            if key not in {"BOS_REGISTRY_DB", "BOS_ROUTER_DB"}
        }

        with patch.dict(os.environ, env, clear=True):
            assert loader.get("BOS_REGISTRY_DB") == str(ProjectPaths.get_core_db_path("registry.db"))
            assert loader.get("BOS_ROUTER_DB") == str(ProjectPaths.get_core_db_path("messages.db"))
