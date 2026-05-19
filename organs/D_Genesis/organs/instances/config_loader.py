from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Team-Alpha'
Authority: MASTER-BLUEPRINT.md
Layer: L3
Summary: 'ConfigLoader — template configuration loader and inheritance manager.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Config Loader ≡ Loader
# 内涵 ≝ {Config, Loader}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ConfigLoader)}
# 功能 ⊢ {Config_Loader, Init_Config, Validate_Loader}
# =============================================================================



import logging
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ValidationError

_logger = logging.getLogger(__name__)


class InstanceConfig(BaseModel):
    """Configuration for a B-OS instance template."""

    docker_image: str
    environment: dict[str, str] = {}
    resource_limits: dict[str, str] = {}
    port_mappings: dict[str, int] = {}
    capabilities: list[str] = []
    metadata: dict[str, Any] = {}


class TemplateNotFoundError(Exception):
    """Raised when a requested template does not exist."""

    def __init__(self, template_name: str) -> None:
        super().__init__(f"Template '{template_name}' not found")
        self.template_name = template_name


class ConfigLoader:
    """Load and manage instance template configurations.

    Responsibilities
    ----------------
    1. Load YAML templates from ``conf/instances/templates/``
    2. Validate configuration schemas
    3. Merge parent configurations with overrides
    4. Provide default configuration fallbacks
    """

    def __init__(self, templates_dir: str | None = None) -> None:
        """Initialize the config loader.

        Parameters
        ----------
        templates_dir:
            Path to templates directory. Defaults to ``conf/instances/templates/``.
        """
        if templates_dir is None:
            templates_dir = "conf/instances/templates"

        self._templates_dir = Path(templates_dir)
        self._cache: dict[str, InstanceConfig] = {}

        if not self._templates_dir.exists():
            _logger.warning("Templates directory does not exist: %s", self._templates_dir)

    def load_template(self, template_name: str, parent_id: str | None = None) -> InstanceConfig:
        """Load a template configuration by name.

        Parameters
        ----------
        template_name:
            Name of the template file (without .yaml extension).
        parent_id:
            Optional parent instance ID for configuration inheritance.

        Returns
        -------
        InstanceConfig
            The validated configuration object.

        Raises
        ------
        TemplateNotFoundError
            If the template file does not exist.
        ValidationError
            If the template YAML is invalid.
        """
        cache_key = f"{template_name}:{parent_id or 'none'}"

        if cache_key in self._cache:
            return self._cache[cache_key]

        template_path = self._templates_dir / f"{template_name}.yaml"

        if not template_path.exists():
            _logger.error("Template not found: %s", template_path)
            raise TemplateNotFoundError(template_name)

        try:
            with open(template_path) as f:
                data = yaml.safe_load(f)
        except yaml.YAMLError as exc:
            _logger.error("Failed to parse YAML %s: %s", template_path, exc)
            raise ValidationError(f"Invalid YAML in {template_path}") from exc

        # Apply parent configuration inheritance
        if parent_id:
            data = self._apply_parent_inheritance(data, parent_id)

        try:
            config = InstanceConfig(**data)
        except ValidationError as exc:
            _logger.error("Config validation failed for %s: %s", template_name, exc)
            raise

        self._cache[cache_key] = config
        return config

    def _apply_parent_inheritance(self, data: dict[str, Any], parent_id: str) -> dict[str, Any]:
        """Recursively merge parent configuration.

        Parameters
        ----------
        data:
            Child configuration data.
        parent_id:
            Parent instance ID to inherit from.

        Returns
        -------
        dict[str, Any]
            Merged configuration dictionary.
        """
        parent_path = self._templates_dir / f"parent_{parent_id}.yaml"

        if not parent_path.exists():
            _logger.warning("Parent config not found: %s, using defaults", parent_id)
            return data

        try:
            with open(parent_path) as f:
                parent_data = yaml.safe_load(f) or {}
        except yaml.YAMLError as exc:
            _logger.error("Failed to load parent config: %s", exc)
            return data

        # Deep merge: parent -> child (child overrides)
        merged = self._deep_merge(parent_data, data)
        return merged

    def _deep_merge(self, base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
        """Deep merge two dictionaries.

        Parameters
        ----------
        base:
            Base dictionary (lower priority).
        override:
            Override dictionary (higher priority).

        Returns
        -------
        dict[str, Any]
            Merged dictionary with override values taking precedence.
        """
        result = base.copy()

        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value

        return result

    def apply_overrides(
        self, config: InstanceConfig, overrides: dict[str, Any] | None
    ) -> InstanceConfig:
        """Apply configuration overrides to a template.

        Parameters
        ----------
        config:
            Base configuration object.
        overrides:
            Dictionary of override values.

        Returns
        -------
        InstanceConfig
            New configuration with overrides applied.
        """
        if not overrides:
            return config

        config_dict = config.model_dump()
        merged = self._deep_merge(config_dict, overrides)

        try:
            return InstanceConfig(**merged)
        except ValidationError as exc:
            _logger.error("Override validation failed: %s", exc)
            raise
