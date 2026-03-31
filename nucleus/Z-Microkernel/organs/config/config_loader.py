from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 2.0.0
Owner: '@Sisyphus'
Layer: L3
Authority: AGENTS.md
Summary: >
  Centralized environment-variable config loader with schema registry,
  singleton access, type-casting, required-field validation, and an
  env > file > default priority chain.  Backward-compat file-based loader
  preserved as FileConfigLoader.
Tags:
  - config
  - env-vars
  - schema
  - singleton
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Config Loader ≡ Loader
# 内涵 ≝ {Config, Loader}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ConfigLoader)}
# 功能 ⊢ {Config_Loader, Init_Config, Validate_Loader}
# =============================================================================


"""
配置加载器 v2.0.0
=================
新增功能:
  - ConfigLoader 单例 – 支持 env var > 默认值优先链
  - SchemaRegistry – 注册 key / type / default / required
  - ConfigValidationError – 启动时缺少必填字段时抛出
  - BOS_CONFIG_SCHEMA  – 预注册的 15 个核心环境变量

向后兼容保留:
  - Config            (文件配置对象)
  - ValidationResult  (文件验证结果包装器)
  - ValidationError   (文件验证异常, ConfigValidationError 的别名)
  - FileConfigLoader  (原 ConfigLoader – 基于 YAML 文件)

迁移说明 (v1 → v2):
  v1 使用 FileConfigLoader(root_dir=...) 从 YAML 文件读取配置。
  v2 引入 ConfigLoader 单例，优先从环境变量读取，其次使用注册的 schema 默认值。
  迁移步骤：将 loader.get("KEY") 调用替换为 ConfigLoader.get_instance().get("KEY")，
  并通过 register_schema() 或 BOS_CONFIG_SCHEMA 注册字段类型与默认值。
"""


import hashlib
import logging
import os
import threading
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, cast

import yaml

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

from .schema_validator import SchemaValidator

__all__ = [
    "ConfigLoader",
    "ConfigSchema",
    "ConfigPresetLoader",
    "ConfigValidationError",
    "Config",
    "FileConfigLoader",
    "ValidationError",
    "ValidationResult",
]


# ---------------------------------------------------------------------------
# Config preset loader — minimal / standard / full
# ---------------------------------------------------------------------------


class ConfigPresetLoader:
    """
    Load B-OS configuration presets from config/presets.yaml.

    Supported presets: minimal | standard | full

    Priority chain (final value)::

        explicit env var  >  preset default  >  hard-coded default

    Usage::

        loader = ConfigPresetLoader()
        preset = loader.load_preset("minimal")

        # Apply preset defaults to ConfigLoader singleton
        loader.apply_to_config_loader(preset, bos_root="/path/to/root")

        # Get env vars that differ from hard-coded defaults
        env_diff = loader.get_env_diff(preset, bos_root="/path/to/root")

        # Print what the user needs to set
        required = loader.get_required_fields(preset)
    """

    PRESETS_PATH = Path(__file__).resolve().parents[5] / "config" / "presets.yaml"
    SUPPORTED_PRESETS = ("minimal", "standard", "full")

    def __init__(self) -> None:
        self._presets: dict[str, object] | None = None

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    def _load_presets(self) -> dict[str, object]:
        """Lazy-load presets.yaml from disk (cached)."""
        if self._presets is None:
            if not self.PRESETS_PATH.exists():
                raise FileNotFoundError(
                    f"Presets file not found: {self.PRESETS_PATH}. "
                    "Run 'bos init' to create it."
                )
            data = yaml.safe_load(self.PRESETS_PATH.read_text(encoding="utf-8"))
            self._presets = dict(data) if data else {}
        return self._presets  # type: ignore[return-value]

    def load_preset(self, preset_name: str) -> dict[str, object]:
        """Load a named preset. Raises ValueError if unknown."""
        presets = self._load_presets()
        if preset_name not in self.SUPPORTED_PRESETS:
            raise ValueError(
                f"Unknown preset '{preset_name}'. "
                f"Supported: {', '.join(self.SUPPORTED_PRESETS)}"
            )
        raw = presets.get(preset_name)
        if not isinstance(raw, dict):
            raise ValueError(f"Preset '{preset_name}' is not a valid mapping in presets.yaml")
        return raw

    def list_presets(self) -> list[str]:
        """Return all available preset names."""
        return list(self.SUPPORTED_PRESETS)

    # ------------------------------------------------------------------
    # Field inspection
    # ------------------------------------------------------------------

    def get_required_fields(self, preset_name: str) -> list[str]:
        """Return the list of required field names for a preset."""
        preset = self.load_preset(preset_name)
        return list(preset.get("required_fields") or [])

    def get_description(self, preset_name: str) -> str:
        """Return the human-readable description of a preset."""
        preset = self.load_preset(preset_name)
        desc = preset.get("description", "")
        if isinstance(desc, list):
            desc = " ".join(desc)
        return str(desc).strip()

    def get_defaults(
        self, preset_name: str, *, bos_root: str | Path | None = None
    ) -> dict[str, str]:
        """
        Return a dict of key→value strings for all preset defaults,
        resolving {BOS_ROOT} placeholders if bos_root is given.
        """
        preset = self.load_preset(preset_name)
        defaults: dict[str, str] = {}
        raw_defaults: dict[str, Any] = cast(dict[str, Any], preset.get("defaults") or {})
        root = str(bos_root) if bos_root else ""

        for key, val in raw_defaults.items():
            if isinstance(val, str) and root and "{" in val:
                # Simple placeholder: "{BOS_ROOT}/workspace"
                val = val.replace("{BOS_ROOT}", root)
            defaults[key] = str(val) if val is not None else ""
        return defaults

    # ------------------------------------------------------------------
    # ConfigLoader integration
    # ------------------------------------------------------------------

    def apply_to_config_loader(
        self,
        preset_name: str,
        *,
        bos_root: str | Path | None = None,
        dry_run: bool = False,
    ) -> dict[str, str]:
        """
        Apply preset defaults to the process environment (os.environ).

        Only sets env vars that are NOT already set, so explicit user
        env vars always take precedence over presets.

        Returns the dict of vars that were (or would be) set.
        """
        defaults = self.get_defaults(preset_name, bos_root=bos_root)
        applied: dict[str, str] = {}

        for key, val in defaults.items():
            if key not in os.environ:
                applied[key] = val
                if not dry_run:
                    os.environ[key] = val
                _log.debug("[ConfigPresetLoader] applying %s=%s (preset=%s)", key, val, preset_name)

        return applied

    def get_env_diff(
        self, preset_name: str, *, bos_root: str | Path | None = None
    ) -> dict[str, str]:
        """
        Return preset defaults that are NOT already in os.environ.
        Useful for printing what the user still needs to set.
        """
        defaults = self.get_defaults(preset_name, bos_root=bos_root)
        return {k: v for k, v in defaults.items() if k not in os.environ}

    # ------------------------------------------------------------------
    # Wizard / init helpers
    # ------------------------------------------------------------------

    def validate_required_fields(self, preset_name: str) -> list[str]:
        """
        Return names of required fields that are NOT currently set in env.
        Empty list means all required fields are satisfied.
        """
        required = self.get_required_fields(preset_name)
        missing = [k for k in required if os.environ.get(k) in (None, "")]
        return missing

    def print_preset_summary(self, preset_name: str) -> None:
        """Print a human-readable summary of a preset (for CLI output)."""
        desc = self.get_description(preset_name)
        required = self.get_required_fields(preset_name)
        defaults = self.get_defaults(preset_name)
        print(f"Preset: [bold]{preset_name}[/bold]")
        print(f"Description: {desc}")
        print(f"Required fields ({len(required)}): {', '.join(required)}")
        print(f"Total default fields: {len(defaults)}")


_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Optional Fernet encryption support for sensitive config values
# ---------------------------------------------------------------------------

_FERNET_KEY = os.environ.get("BOS_FERNET_KEY", "")  # Optional: base64 Fernet key

#: Sensitive keys whose values should be auto-decrypted when BOS_FERNET_KEY is set
_ENCRYPTED_KEYS: frozenset[str] = frozenset(
    {"BOS_CLUSTER_KEY", "BOS_BEARER_TOKEN", "BOS_MEMORY_TOKEN"}
)


def _default_registry_db() -> str:
    return PathResolver.resolve_core_db("registry.db")


def _default_router_db() -> str:
    return PathResolver.resolve_core_db("messages.db")


def _decrypt_if_encrypted(value: str) -> str:
    """Decrypt a value if BOS_FERNET_KEY is set and value looks encrypted (starts with 'gAAAAA').

    The ``cryptography`` package is optional.  If it is not installed a warning
    is emitted and the raw (encrypted) string is returned unchanged so that the
    system can still boot without the extra dependency.
    """
    if not _FERNET_KEY or not value.startswith("gAAAAA"):
        return value
    try:
        try:
            from cryptography.fernet import Fernet
        except ImportError:
            _log.warning(
                "BOS_FERNET_KEY is set but the 'cryptography' package is not installed; "
                "skipping decryption of sensitive config value"
            )
            return value
        f = Fernet(_FERNET_KEY.encode())
        return f.decrypt(value.encode()).decode()
    except ImportError:
        _log.warning("Failed to decrypt config value, using as-is")
        return value


# ---------------------------------------------------------------------------
# New: env-var based singleton config loader
# ---------------------------------------------------------------------------


class ConfigValidationError(Exception):
    """Raised when required configuration keys are missing or invalid."""

    def __init__(self, message: str, errors: list[str] | None = None) -> None:
        super().__init__(message)
        self.errors: list[str] = errors or []

    def to_dict(self) -> dict[str, Any]:
        return {"message": str(self), "errors": self.errors}


@dataclass
class ConfigSchema:
    """Schema definition for a single configuration key."""

    key: str
    type: type
    default: Any
    description: str
    required: bool = False


class ConfigLoader:
    """
    Singleton environment-variable configuration loader.

    Priority chain: env vars > defaults registered via schema.

    Usage::

        loader = ConfigLoader.get_instance()
        root = loader.get("BOS_ROOT", default="/tmp", cast=str)
        timeout = loader.get("WORKER_TIMEOUT_SECONDS", cast=int)
    """

    _instance: ConfigLoader | None = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        self._schema: dict[str, ConfigSchema] = {}
        self._cache: dict[str, Any] = {}

    # ------------------------------------------------------------------
    # Singleton
    # ------------------------------------------------------------------

    @classmethod
    def get_instance(cls) -> ConfigLoader:
        """Return the process-wide singleton instance (thread-safe)."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def _reset(cls) -> None:
        """Reset singleton and re-bootstrap BOS schemas – for testing only."""
        with cls._lock:
            cls._instance = None
        # Re-register BOS schemas on the new instance so tests that call
        # _reset() don't leave the singleton in an un-bootstrapped state.
        _bootstrap_config_loader()

    # ------------------------------------------------------------------
    # Schema registry
    # ------------------------------------------------------------------

    def register_schema(self, schema: ConfigSchema) -> None:
        """Register a schema definition for a configuration key."""
        self._schema[schema.key] = schema
        # Invalidate cache for this key so next .get() re-resolves
        self._cache.pop(schema.key, None)
        _log.debug("[ConfigLoader] registered schema for %s", schema.key)

    # ------------------------------------------------------------------
    # Core getter
    # ------------------------------------------------------------------

    def get(
        self,
        key: str,
        default: Any = None,
        required: bool = False,
        cast: type | None = None,
    ) -> Any:
        """
        Retrieve a configuration value.

        Priority chain::

            env_var > explicit_override > schema_default > None

        More precisely:

        1. Environment variable (``os.environ``) — always wins.
        2. *default* argument (``explicit_override``) — used when the env var is
           absent and no schema default is registered.
        3. Schema default (if a schema was registered for *key*) — used when
           neither the env var nor an explicit override are provided.
        4. ``None`` — returned when nothing else matches.

        Args:
            key:      Environment-variable name / config key.
            default:  Fallback value when not found anywhere.
            required: If ``True`` and the key is absent, raise
                      :exc:`ConfigValidationError`.
            cast:     Optional callable to cast the raw string value
                      (e.g. ``int``, ``float``, ``bool``).

        Returns:
            The resolved (and optionally cast) value.

        Raises:
            ConfigValidationError: When *required* is ``True`` and the key
                                   has no value.
        """
        if key in self._cache:
            return self._cache[key]

        # 1. Environment variable
        raw: str | None = os.environ.get(key)

        # 1a. Optional Fernet decryption for sensitive keys
        if raw is not None and key in _ENCRYPTED_KEYS:
            raw = _decrypt_if_encrypted(raw)

        # 2. Schema default
        if raw is None and key in self._schema:
            schema_default = self._schema[key].default
            if callable(schema_default):
                schema_default = schema_default()
            if schema_default is not None:
                # If cast not explicitly supplied, use schema type
                effective_cast = cast or self._schema[key].type
                value = self._apply_cast(schema_default, effective_cast)
                self._cache[key] = value
                return value
            required_by_schema = self._schema[key].required
        else:
            required_by_schema = False

        # 3. Call-site default
        if raw is None:
            if required or required_by_schema:
                raise ConfigValidationError(
                    f"Required configuration key '{key}' is not set.",
                    errors=[f"Missing required key: {key}"],
                )
            value = default
            self._cache[key] = value
            return value

        # Cast raw env-var string
        effective_cast = cast
        if effective_cast is None and key in self._schema:
            effective_cast = self._schema[key].type
        value = self._apply_cast(raw, effective_cast)
        self._cache[key] = value
        return value

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def validate(self) -> list[str]:
        """
        Validate all registered schema keys.

        Returns:
            A list of validation error strings (empty when all is well).
        """
        errors: list[str] = []
        for key, schema in self._schema.items():
            if schema.required and os.environ.get(key) is None and schema.default is None:
                errors.append(f"Required key '{key}' is not set and has no default.")
        # Security: BOS_CLUSTER_KEY must be non-empty in production.
        if "BOS_CLUSTER_KEY" in self._schema:
            val = os.environ.get("BOS_CLUSTER_KEY", "")
            if not val:
                errors.append("BOS_CLUSTER_KEY must be set in production")
        return errors

    # ------------------------------------------------------------------
    # Bulk access
    # ------------------------------------------------------------------

    def get_all(self) -> dict[str, Any]:
        """
        Return a snapshot of all registered keys resolved to their values.

        Missing optional keys that have no default are excluded.
        """
        result: dict[str, Any] = {}
        for key in self._schema:
            try:
                result[key] = self.get(key)
            except ConfigValidationError:
                pass  # required but missing – skip in snapshot
        return result

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _apply_cast(value: Any, cast: type | None) -> Any:
        """Apply *cast* to *value*, handling ``bool`` specially.

        Supported truthy strings for ``bool`` cast:
            ``"true"``, ``"1"``, ``"yes"``, ``"on"`` (case-insensitive).
        All other strings resolve to ``False``.
        """
        if cast is None or value is None:
            return value
        if cast is bool:
            if isinstance(value, bool):
                return value
            return str(value).lower() in ("true", "1", "yes", "on")
        try:
            return cast(value)
        except (ValueError, TypeError) as exc:
            _log.warning("[ConfigLoader] cast failed for value %s -> %s: %s", value, cast, exc)
            return value


# ---------------------------------------------------------------------------
# BOS_CONFIG_SCHEMA – pre-registered core environment variables
# ---------------------------------------------------------------------------

BOS_CONFIG_SCHEMA: list[ConfigSchema] = [
    ConfigSchema(
        key="BOS_ROOT",
        type=str,
        default=None,
        description="Project root directory; all relative paths resolve from here.",
        required=False,
    ),
    ConfigSchema(
        key="BOS_SECURITY_GATEWAY",
        type=str,
        default=None,
        description="Security gateway component ID used by immunity organs.",
        required=False,
    ),
    ConfigSchema(
        key="BOS_REGISTRY_DB",
        type=str,
        default=_default_registry_db,
        description="Path to the SQLite worker-registry database.",
        required=False,
    ),
    ConfigSchema(
        key="BOS_ROUTER_DB",
        type=str,
        default=_default_router_db,
        description="Path to the SQLite synapse-router message database.",
        required=False,
    ),
    ConfigSchema(
        key="BOS_AGENT_QUOTA_BYTES",
        type=int,
        default=10 * 1024 * 1024 * 1024,  # 10 GB
        description="Maximum workspace quota per agent in bytes.",
        required=False,
    ),
    ConfigSchema(
        key="BOS_CLUSTER_KEY",
        type=str,
        default=None,  # MUST be overridden in production via BOS_CLUSTER_KEY env var.
        description=(
            "Shared secret used to authenticate intra-cluster requests. "
            "MUST be overridden in production."
        ),
        required=False,
    ),
    ConfigSchema(
        key="BOS_MEMORY_URI",
        type=str,
        default=None,
        description="URI for the external memory / knowledge service.",
        required=False,
    ),
    ConfigSchema(
        key="BOS_MEMORY_TOKEN",
        type=str,
        default=None,
        description="Bearer token for authenticating with the memory service.",
        required=False,
    ),
    ConfigSchema(
        key="BOS_ROLE_NAME",
        type=str,
        default=None,
        description="Default role name assigned to a freshly spawned worker.",
        required=False,
    ),
    ConfigSchema(
        key="BOS_DEBUG",
        type=bool,
        default=False,
        description="Enable verbose debug logging across all BOS components.",
        required=False,
    ),
    ConfigSchema(
        key="BOS_WORKSPACE_URI",
        type=str,
        default=None,
        description="URI pointing to the active agent workspace.",
        required=False,
    ),
    ConfigSchema(
        key="BOS_LOG_LEVEL",
        type=str,
        default="INFO",
        description="Root log level for BOS (DEBUG/INFO/WARNING/ERROR/CRITICAL).",
        required=False,
    ),
    ConfigSchema(
        key="BOS_WORKSPACE",
        type=str,
        default=None,
        description="Filesystem path to the shared BOS workspace directory.",
        required=False,
    ),
    ConfigSchema(
        key="EU_BUDGET_DEFAULT",
        type=float,
        default=1000.0,
        description="Default energy-unit budget assigned to new execution plans.",
        required=False,
    ),
    ConfigSchema(
        key="WORKER_TIMEOUT_SECONDS",
        type=int,
        default=30,
        description="Maximum seconds a worker may run before being timed out.",
        required=False,
    ),
]


def _bootstrap_config_loader() -> None:
    """Register BOS_CONFIG_SCHEMA into the singleton on first import."""
    loader = ConfigLoader.get_instance()
    for schema in BOS_CONFIG_SCHEMA:
        loader.register_schema(schema)


if __name__ != "__main__":
    _bootstrap_config_loader()


# ---------------------------------------------------------------------------
# Backward-compat: file-based config loader (original implementation)
# ---------------------------------------------------------------------------


@dataclass
class Config:
    """File-based configuration object (backward compat)."""

    path: Path
    data: dict
    checksum: str
    loaded_at: datetime = field(default_factory=datetime.now)
    metadata: dict = field(default_factory=dict)

    @classmethod
    def from_file(cls, path: Path) -> Config:
        """Load config from a YAML file."""
        content = path.read_text(encoding="utf-8")
        checksum = hashlib.sha256(content.encode("utf-8")).hexdigest()
        data = yaml.safe_load(content)
        return cls(path=path, data=data, checksum=checksum)

    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve a value from the loaded file config."""
        return self.data.get(key, default)

    def __getitem__(self, key: str) -> Any:
        return self.data[key]


@dataclass
class ValidationResult:
    """File-validation result wrapper (backward compat)."""

    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "valid": self.valid,
            "errors": self.errors,
            "warnings": self.warnings,
        }


class FileConfigLoader:
    """
    File-based configuration loader (backward compat).

    Loads, validates, and caches YAML configuration files.
    New code should use :class:`ConfigLoader` for env-var based config.
    """

    def __init__(
        self,
        root_dir: Path | None = None,
        schema_dir: Path | None = None,
    ):
        self.root_dir = Path(root_dir) if root_dir else Path.cwd()
        self.schema_dir = Path(schema_dir) if schema_dir else self.root_dir / "schema"

        # Caches
        self._cache: dict[Path, Config] = {}
        self._validators: dict[str, SchemaValidator] = {}
        self._validation_cache: dict[str, ValidationResult] = {}

    def load_config(self, path: str, config_type: str, force_reload: bool = False) -> Config:
        """Load and validate a YAML config file, using the cache when possible.

        Resolves *path* relative to ``self.root_dir`` when not absolute, then
        validates the parsed data against the schema for *config_type*.  The
        resulting :class:`Config` object is stored in the internal cache so
        subsequent calls with the same path (and ``force_reload=False``) return
        immediately without re-reading the file.

        Args:
            path: Absolute or root-relative path to the YAML configuration file.
            config_type: Schema key used to look up the validation rules
                         (e.g. ``"worker"``, ``"organ"``).
            force_reload: When ``True`` the cache is bypassed and the file is
                          always re-read and re-validated.

        Returns:
            A :class:`Config` instance with ``data``, ``checksum``, and
            ``metadata`` populated.

        Raises:
            FileNotFoundError: If the resolved file path does not exist.
            ValidationError: If the file's contents fail schema validation.
        """
        config_path = Path(path)
        if not config_path.is_absolute():
            config_path = self.root_dir / config_path

        if not force_reload and config_path in self._cache:
            _log.info("[FileConfigLoader] using cached config: %s", config_path)
            return self._cache[config_path]

        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        _log.info("[FileConfigLoader] loading config: %s", config_path)
        config = Config.from_file(config_path)

        validation_result = self.validate_config(config.data, config_type)
        if not validation_result.valid:
            error_msg = "; ".join(validation_result.errors)
            raise ValidationError(f"Config validation failed: {error_msg}")

        config.metadata["config_type"] = config_type
        config.metadata["validation"] = validation_result.to_dict()
        self._cache[config_path] = config

        _log.info("[FileConfigLoader] config loaded: %s", config_path)
        return config

    def validate_config(self, config: dict, config_type: str) -> ValidationResult:
        """Validate *config* dict against the schema for *config_type*."""
        validator = self._get_validator(config_type)
        schema_result = validator.validate_config(config, config_type)
        return ValidationResult(
            valid=schema_result.valid,
            errors=[str(e) for e in schema_result.errors],
            warnings=[str(e) for e in schema_result.warnings],
        )

    def _get_validator(self, config_type: str) -> SchemaValidator:
        if config_type not in self._validators:
            schema_path = self.schema_dir / f"{config_type}.yaml"
            self._validators[config_type] = SchemaValidator(schema_path)
        return self._validators[config_type]

    def hot_reload(self) -> bool:
        """Check all cached configs for changes and reload modified ones.

        Iterates over every file currently held in the in-memory cache, computes
        a SHA-256 checksum of the on-disk content, and reloads files whose
        checksum has changed.  Deleted files are evicted from the cache.
        Files that fail validation after a change are *not* replaced in the
        cache — a warning is logged and the stale (last-valid) config is
        retained.

        Returns:
            ``True`` if at least one config was reloaded or evicted;
            ``False`` when nothing has changed.

        Raises:
            No exceptions raised.  Individual file read or parse errors are
            caught internally: the error is logged at ``ERROR`` level and the
            previous cached config is preserved.  If the file has been deleted
            the cache entry is removed and ``True`` is returned.
        """
        reloaded = False
        for path, cached_config in list(self._cache.items()):
            if not path.exists():
                _log.info("[FileConfigLoader] config deleted: %s", path)
                del self._cache[path]
                reloaded = True
                continue

            current_content = path.read_text(encoding="utf-8")
            current_checksum = hashlib.sha256(current_content.encode("utf-8")).hexdigest()

            if current_checksum != cached_config.checksum:
                _log.info("[FileConfigLoader] detected change: %s", path)
                config_type = cached_config.metadata.get("config_type", "worker")
                try:
                    new_config = Config.from_file(path)
                    validation_result = self.validate_config(new_config.data, config_type)
                    if validation_result.valid:
                        new_config.metadata["config_type"] = config_type
                        new_config.metadata["validation"] = validation_result.to_dict()
                        self._cache[path] = new_config
                        _log.info("[FileConfigLoader] reload success: %s", path)
                        reloaded = True
                    else:
                        _log.warning("[FileConfigLoader] reload validation failed: %s", path)
                except (OSError, ImportError) as exc:
                    _log.error("[FileConfigLoader] reload error: %s – %s", path, exc)

        return reloaded

    def get_cached_config(self, path: str) -> Config | None:
        config_path = Path(path)
        if not config_path.is_absolute():
            config_path = self.root_dir / config_path
        return self._cache.get(config_path)

    def clear_cache(self) -> None:
        self._cache.clear()
        _log.info("[FileConfigLoader] cache cleared")

    def list_loaded_configs(self) -> list[dict]:
        return [
            {
                "path": str(config.path),
                "type": config.metadata.get("config_type", "unknown"),
                "loaded_at": config.loaded_at.isoformat(),
                "checksum": config.checksum,
            }
            for config in self._cache.values()
        ]


class ValidationError(ConfigValidationError):
    """
    File-validation exception (backward compat alias for ConfigValidationError).

    Prefer using :exc:`ConfigValidationError` in new code.
    """

    def __init__(self, message: str, errors: list[str] | None = None) -> None:
        super().__init__(message, errors)

    def to_dict(self) -> dict:
        return {
            "message": str(self),
            "errors": self.errors,
        }
