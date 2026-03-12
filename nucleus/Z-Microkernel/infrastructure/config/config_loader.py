"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] 12-FACTOR_CONFIGURATION_WITH_ENV_OVERRIDE"
Summary: 'ConfigLoader — The configuration loading system of the microkernel'
Tags:
- config
- 12-factor
- environment
- loader
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Config Loader ≡ Loader
# 内涵 ≝ {Config, Loader}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ConfigLoader)}
# 功能 ⊢ {Config_Loader, Init_Config, Validate_Loader}
# =============================================================================
# ⚙️ ConfigLoader - The configuration loading system
# Purpose: Manage microkernel configuration with 12-Factor app compliance
import logging
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)
if "BOS_ROOT" in os.environ:
    pass

# Import Interface
if "BOS_ROOT" in os.environ:
    _bos_root = os.environ.get("BOS_ROOT", "")
    if _bos_root:
        sys.path.insert(0, _bos_root)
else:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

import logging

from nucleus.interfaces import IOrgan

_log = logging.getLogger(__name__)



@dataclass
class MicrokernelConfig:
    """
    Microkernel system configuration with 12-Factor compliance.

    Configuration hierarchy (lower overrides higher):
    1. Code defaults (dataclass defaults)
    2. YAML config file (configs/microkernel/default.yaml)
    3. Environment variables (highest priority)
    """

    # Environment variable mappings for override
    ENV_MAPPINGS: dict[str, tuple] = field(
        default_factory=lambda: {
            # General settings
            "MICROKERNEL_DEBUG": ("debug",),
            "MICROKERNEL_LOG_LEVEL": ("log_level",),
            # Core settings
            "CORE_THREAD_POOL_SIZE": ("core", "thread_pool_size"),
            "CORE_MAX_WORKERS": ("core", "max_workers"),
        }
    )

    debug: bool = False
    log_level: str = "INFO"

    # Core settings
    core: dict[str, Any] = field(default_factory=dict)

    _config_path: Path | None = field(default=None, repr=False)
    _raw_config: dict[str, Any] = field(default_factory=dict, repr=False)

    @classmethod
    def load(
        cls, config_path: str | Path | None = None, env_prefix: str = "MICROKERNEL_"
    ) -> MicrokernelConfig:
        """
        Load configuration from YAML file with environment variable override.

        Args:
            config_path: Path to YAML config file. Defaults to configs/microkernel/default.yaml
            env_prefix: Prefix for environment variable filtering

        Returns:
            Loaded MicrokernelConfig instance

        Raises:
            FileNotFoundError: If config file doesn't exist and BOS_STRICT_CONFIG is set
            yaml.YAMLError: If YAML parsing fails
        """
        instance = cls()

        # Determine config path
        if config_path is None:
            bos_root = os.environ.get("BOS_ROOT", ".")
            config_path = Path(bos_root) / "configs" / "microkernel" / "default.yaml"
        else:
            config_path = Path(config_path)

        instance._config_path = config_path

        # Load from YAML if exists
        if config_path.exists():
            instance._load_yaml(config_path)
        elif os.environ.get("BOS_STRICT_CONFIG", "false").lower() == "true":
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        # Apply environment variable overrides
        instance._apply_env_overrides()

        return instance

    def _load_yaml(self, config_path: Path) -> None:
        """Load configuration from YAML file"""
        try:
            import yaml
        except ImportError:
            raise ImportError(
                "PyYAML is required for configuration loading. " "Install with: pip install pyyaml"
            ) from None

        with open(config_path, encoding="utf-8") as f:
            content = f.read()

        # Expand environment variables in YAML content
        content = self._expand_env_vars(content)

        self._raw_config = yaml.safe_load(content) or {}

        # Apply YAML values to dataclass fields
        microkernel_config = self._raw_config.get("microkernel", {})
        self._apply_yaml_values(microkernel_config)

    def _expand_env_vars(self, content: str) -> str:
        """
        Expand environment variable placeholders in format ${VAR:-default}

        Supports:
        - ${VAR} - Required variable, raises if not set
        - ${VAR:-default} - Default value if not set
        - ${VAR:=default} - Set and use default if not set
        """
        pattern = r"\$\{([^}]+)\}"

        def expand_match(match: re.Match) -> str:
            var_expr = match.group(1)

            if ":=" in var_expr:
                var_name, default = var_expr.split("=", 1)
                var_name = var_name.rstrip(":")
                value = os.environ.get(var_name)
                if value is None:
                    os.environ[var_name] = default
                    value = default
                return value
            elif ":-" in var_expr:
                var_name, default = var_expr.split(":-", 1)
                return os.environ.get(var_name, default)
            else:
                var_name = var_expr
                value = os.environ.get(var_name)
                if value is None:
                    raise ValueError(f"Required environment variable not set: {var_name}")
                return value

        return re.sub(pattern, expand_match, content)

    def _apply_yaml_values(self, config: dict[str, Any]) -> None:
        """Apply YAML configuration values to dataclass fields"""
        for section_name, section_config in config.items():
            if not hasattr(self, section_name):
                continue

            if section_name == "core":
                # Special handling for core dict
                if isinstance(section_config, dict):
                    self.core.update(section_config)
                continue

            section_obj = getattr(self, section_name)
            if not isinstance(section_config, dict):
                continue

            self._recursive_set(section_obj, section_config)

    def _recursive_set(self, obj: Any, config: dict[str, Any]) -> None:
        """Recursively set configuration values on object"""
        for key, value in config.items():
            if not hasattr(obj, key):
                continue

            current_val = getattr(obj, key)

            # Recurse into nested dataclasses
            if hasattr(current_val, "__dataclass_fields__"):
                if isinstance(value, dict):
                    self._recursive_set(current_val, value)
            else:
                # Type conversion for primitive types
                if isinstance(current_val, bool) and isinstance(value, str):
                    value = value.lower() in ("true", "1", "yes", "on")
                elif isinstance(current_val, int) and isinstance(value, str):
                    try:
                        value = int(value)
                    except ValueError:
                        continue
                elif isinstance(current_val, float) and isinstance(value, str):
                    try:
                        value = float(value)
                    except ValueError:
                        continue

                setattr(obj, key, value)

    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides"""
        for env_var, path in self.ENV_MAPPINGS.items():
            value = os.environ.get(env_var)
            if value is None:
                continue

            # Navigate to target object
            obj = self
            for attr in path[:-1]:
                if attr == "core":
                    # Special handling for core dict
                    continue
                obj = getattr(obj, attr)

            # Get target attribute name
            target_attr = path[-1]
            if target_attr == "core":
                # Handle core configuration
                if target_attr in path[:-1]:
                    continue
                else:
                    # Update core settings from environment
                    core_key = path[-1] if len(path) > 1 else target_attr
                    if isinstance(self.core, dict):
                        if isinstance(value, bool):
                            self.core[core_key] = value.lower() in ("true", "1", "yes", "on")
                        elif isinstance(value, int):
                            try:
                                self.core[core_key] = int(value)
                            except ValueError:
                                continue
                        elif isinstance(value, float):
                            try:
                                self.core[core_key] = float(value)
                            except ValueError:
                                continue
                        else:
                            self.core[core_key] = value
            else:
                if not hasattr(obj, target_attr):
                    continue

                # Type conversion
                current_val = getattr(obj, target_attr)
                if isinstance(current_val, bool):
                    value = value.lower() in ("true", "1", "yes", "on")
                elif isinstance(current_val, int):
                    try:
                        value = int(value)
                    except ValueError:
                        continue
                elif isinstance(current_val, float):
                    try:
                        value = float(value)
                    except ValueError:
                        continue

                setattr(obj, target_attr, value)

        # Also check for generic MICROKERNEL_* environment variables
        self._apply_generic_env_overrides()

    def _apply_generic_env_overrides(self) -> None:
        """Apply generic MICROKERNEL_* environment variable overrides"""
        for key, value in os.environ.items():
            if not key.startswith("MICROKERNEL_"):
                continue

            # Parse MICROKERNEL_SECTION_SUBSECTION_KEY format
            parts = key[len("MICROKERNEL_") :].lower().split("_")
            if len(parts) < 2:
                continue

            # Try to find matching attribute path
            obj = self
            for i, part in enumerate(parts[:-1]):
                if hasattr(obj, part):
                    obj = getattr(obj, part)
                else:
                    # Try to match partial path
                    remaining = "_".join(parts[i:])
                    if hasattr(obj, remaining):
                        setattr(obj, remaining, value)
                    break
            else:
                # All parts matched as nested attributes
                target_attr = parts[-1]
                if hasattr(obj, target_attr):
                    current_val = getattr(obj, target_attr)
                    # Type conversion
                    if isinstance(current_val, bool):
                        value = value.lower() in ("true", "1", "yes", "on")
                    elif isinstance(current_val, int):
                        try:
                            value = int(value)
                        except ValueError:
                            pass
                    elif isinstance(current_val, float):
                        try:
                            value = float(value)
                        except ValueError:
                            pass
                    setattr(obj, target_attr, value)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-notation key.

        Args:
            key: Dot-notation key (e.g., "core.thread_pool_size")
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        parts = key.split(".")
        obj = self

        try:
            for part in parts:
                if isinstance(obj, dict):
                    obj = obj[part]
                else:
                    obj = getattr(obj, part)
            return obj
        except (AttributeError, KeyError, IndexError):
            return default

    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value by dot-notation key.

        Args:
            key: Dot-notation key
            value: Value to set
        """
        parts = key.split(".")
        obj = self

        for part in parts[:-1]:
            if isinstance(obj, dict):
                obj = obj[part]
            else:
                obj = getattr(obj, part)

        if isinstance(obj, dict):
            obj[parts[-1]] = value
        else:
            setattr(obj, parts[-1], value)

    def to_dict(self) -> dict[str, Any]:
        """Convert configuration to dictionary"""
        from dataclasses import asdict

        result = asdict(self)
        # Remove non-serializable fields
        result.pop("_config_path", None)
        result.pop("_raw_config", None)
        return result

    def validate(self) -> tuple[bool, list[str]]:
        """
        Validate configuration values.

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        # Add validation rules here
        if self.log_level not in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            errors.append("log_level must be one of: DEBUG, INFO, WARNING, ERROR, CRITICAL")

        return len(errors) == 0, errors

    def reload(self) -> None:
        """Reload configuration from file"""
        if self._config_path and self._config_path.exists():
            self._load_yaml(self._config_path)
            self._apply_env_overrides()


class ConfigLoader(IOrgan):
    """
    The configuration loading system of the microkernel.

    Responsibilities:
    - Load system configuration
    - Apply environment variable overrides
    - Validate configuration values
    - Provide access to configuration
    """

    def __init__(self, config: dict[str, any] | None = None):
        """
        Initialize the ConfigLoader.

        Args:
            config: Optional configuration dictionary
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/config_loader.py"
        self.organ_name = "ConfigLoader"
        self.organ_id = f"CL-{id(self):x}"
        self.status = "INITIALIZING"

        # Initialize config
        self.config = config or {}

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the config loader."""
        self.status = "ACTIVE"
        _log.info("[ConfigLoader] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the config loader."""
        self.status = "SHUTDOWN"
        _log.info("[ConfigLoader] {self.organ_id} shutdown")

    def load_config(self, config_path: str | Path | None = None) -> MicrokernelConfig:
        """Load configuration from file."""
        return MicrokernelConfig.load(config_path)


def get_config_loader(config: dict[str, any] | None = None) -> ConfigLoader:
    """Get a ConfigLoader instance."""
    return ConfigLoader(config)
