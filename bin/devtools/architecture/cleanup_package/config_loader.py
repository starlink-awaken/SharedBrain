"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Config Loader ≡ Loader
# 内涵 ≝ {Config, Loader}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ConfigLoader)}
# 功能 ⊢ {Config_Loader, Init_Config, Validate_Loader}
# =============================================================================

"""
---
Type: Module
Status: Active
Version: 1.0.0
Owner: '@Architect'
Layer: Scripts
Summary: 'Configuration loader for cleanup operations'
---

Loads and validates cleanup configuration from YAML files.
"""

import logging
from pathlib import Path

import yaml

from .models import CleanupConfig, Operation, OperationType, Phase

_log = logging.getLogger(__name__)

_CONFIG_LOADER_PARSE_ERRORS = (
    AttributeError,
    LookupError,
    TypeError,
    ValueError,
)
_CONFIG_LOADER_SUPPORTED_ERROR_MODULE_PREFIXES = ("builtins",)


def _is_supported_config_loader_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _CONFIG_LOADER_SUPPORTED_ERROR_MODULE_PREFIXES
    )


class ConfigLoader:
    """Loads cleanup configuration from YAML files."""

    def __init__(self, config_path: Path | str):
        """Initialize config loader with path to config file."""
        self.config_path = Path(config_path)
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

    def load(self) -> CleanupConfig:
        """Load and parse cleanup configuration."""
        _log.info(f"Loading configuration from {self.config_path}")

        with open(self.config_path) as f:
            data = yaml.safe_load(f)

        if not data:
            raise ValueError("Empty configuration file")

        config = CleanupConfig(
            dry_run=data.get('options', {}).get('dry_run', False),
            create_backups=data.get('options', {}).get('create_backups', True),
            run_tests_after_each_op=data.get('options', {}).get('run_tests', True)
        )

        # Load phase operations
        phases_data = data.get('phases', {})

        if 'P0' in phases_data:
            config.p0_operations = self._parse_operations(phases_data['P0'], Phase.P0)

        if 'P1' in phases_data:
            config.p1_operations = self._parse_operations(phases_data['P1'], Phase.P1)

        if 'P2' in phases_data:
            config.p2_operations = self._parse_operations(phases_data['P2'], Phase.P2)

        _log.info(
            f"Loaded configuration: "
            f"P0={len(config.p0_operations)} ops, "
            f"P1={len(config.p1_operations)} ops, "
            f"P2={len(config.p2_operations)} ops"
        )

        return config

    def _parse_operations(self, ops_data: list, phase: Phase) -> list[Operation]:
        """Parse operations from YAML data."""
        operations = []

        for op_data in ops_data:
            try:
                op_type = OperationType(op_data['operation'])

                operation = Operation(
                    type=op_type,
                    source=Path(op_data['source']),
                    destination=Path(op_data['destination']) if op_data.get('destination') else None,
                    description=op_data.get('description', ''),
                    create_redirect=op_data.get('create_redirect', True),
                    deprecation_message=op_data.get('deprecation_message', '')
                )

                operations.append(operation)
                _log.debug(f"Parsed {phase.value} operation: {operation.description}")

            except _CONFIG_LOADER_PARSE_ERRORS as e:
                if not _is_supported_config_loader_error(e):
                    raise
                _log.error(f"Failed to parse operation in {phase.value}: {e}")
                raise

        return operations

    def validate(self, config: CleanupConfig) -> list[str]:
        """Validate configuration and return list of errors."""
        errors = []

        # Validate all operations
        for phase in [Phase.P0, Phase.P1, Phase.P2]:
            operations = config.get_operations(phase)
            for op in operations:
                # Validate source exists for MOVE and MERGE
                if op.type in [OperationType.MOVE, OperationType.MERGE]:
                    if not op.source.exists():
                        errors.append(
                            f"{phase.value}: Source does not exist: {op.source}"
                        )

                # Validate destination is provided for MOVE and MERGE
                if op.type in [OperationType.MOVE, OperationType.MERGE]:
                    if op.destination is None:
                        errors.append(
                            f"{phase.value}: Destination required for {op.type.value}: {op.source}"
                        )

                # Validate destination doesn't exist for MOVE
                if op.type == OperationType.MOVE and op.destination:
                    if op.destination.exists():
                        errors.append(
                            f"{phase.value}: Destination already exists: {op.destination}"
                        )

        return errors
