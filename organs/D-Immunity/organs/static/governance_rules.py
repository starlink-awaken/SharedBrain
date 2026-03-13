"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Immunity/AGENTS.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Governance Rules ≡ Module
# 内涵 ≝ {Governance, Rules}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, GovernanceRules)}
# 功能 ⊢ {Governance_Rules, Init_Governance, Validate_Rules}
# =============================================================================

"""
---
Type: Guard
Status: Active
Layer: L3
Summary: Codified architecture governance rules with threat level mappings
Owner: bos-core
Version: 1.0.0
module: governance_rules
organ: D-Immunity
---

Governance Rules Component

This module provides the GovernanceRules class that codifies architecture rules
derived from ARCHITECTURE_GOVERNANCE.md. It loads configuration from YAML files
and provides methods to query threat levels, justifications, and fix instructions
for architecture violations.

Key Features:
- YAML-based configuration loading
- Threat level mapping (TL1-TL5) for violation types
- SACRED path protection checking
- Fix instructions and justification retrieval
"""

import logging
from pathlib import Path

import yaml

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

_log = logging.getLogger(__name__)


class GovernanceRules(BaseMembrane):
    """Codified architecture governance rules."""

    def __init__(self, config: dict):
        """Initialize with configuration dictionary.

        super().__init__()
        Args:
            config: Configuration dictionary loaded from YAML
        """
        self.config = config
        self.threat_mappings = config.get("threat_mappings", {})
        self.sacred_paths = config.get("sacred_paths", [])
        self.compliance_thresholds = config.get("compliance_thresholds", {})
        self.performance = config.get("performance", {})
        self.automated_responses = config.get("automated_responses", {})

        _log.info(f"Loaded governance rules with {len(self.threat_mappings)} threat mappings")

    @classmethod
    def load(cls, config_path: Path | None = None) -> GovernanceRules:
        """Load rules from YAML configuration.

        Args:
            config_path: Path to governance_rules.yaml. If None, uses default location.

        Returns:
            GovernanceRules instance

        Raises:
            FileNotFoundError: If config file not found
            yaml.YAMLError: If config file is malformed
        """
        if config_path is None:
            # Default location
            config_path = Path(__file__).parent.parent.parent / "rules" / "governance_rules.yaml"

        try:
            with open(config_path) as f:
                config = yaml.safe_load(f)

            if not config:
                _log.warning(f"Empty configuration file at {config_path}, using defaults")
                return cls.get_defaults()

            _log.info(f"Loaded governance rules from {config_path}")
            return cls(config)

        except FileNotFoundError:
            _log.warning(f"Configuration file not found at {config_path}, using defaults")
            return cls.get_defaults()
        except yaml.YAMLError as e:
            _log.error(f"Failed to parse YAML configuration: {e}")
            _log.warning("Using default configuration")
            return cls.get_defaults()

    @classmethod
    def get_defaults(cls) -> GovernanceRules:
        """Get default governance rules configuration.

        Returns:
            GovernanceRules instance with default configuration
        """
        default_config = {
            "version": "1.0",
            "enabled": True,
            "threat_mappings": {
                "NUCLEUS_CONTAMINATION": {
                    "threat_level": 5,
                    "category": "nucleus_purity",
                    "justification": "Violates microkernel isolation principle (R0-ACT-SYS-AX01)",
                    "fix_instructions": "Move organ to organs/ directory"
                },
                "CORE_INTERFACE_VIOLATION": {
                    "threat_level": 5,
                    "category": "nucleus_purity",
                    "justification": "Breaks system-wide contracts in nucleus/interfaces/",
                    "fix_instructions": "Maintain backward compatibility or provide migration path"
                },
                "MISSING_BACKWARD_COMPAT": {
                    "threat_level": 4,
                    "category": "backward_compatibility",
                    "justification": "Module relocation without redirect breaks existing imports",
                    "fix_instructions": "Create redirect module with DeprecationWarning"
                },
                "BREAKING_CHANGE_NO_MIGRATION": {
                    "threat_level": 4,
                    "category": "backward_compatibility",
                    "justification": "Breaking change without migration path",
                    "fix_instructions": "Provide migration path and documentation"
                },
                "TEST_COLOCATION": {
                    "threat_level": 3,
                    "category": "test_centralization",
                    "justification": "Tests in module directories violate test centralization",
                    "fix_instructions": "Move test to tests/ directory maintaining structure"
                },
                "NAMING_VIOLATION": {
                    "threat_level": 3,
                    "category": "naming_conventions",
                    "justification": "Incorrect naming reduces maintainability",
                    "fix_instructions": "Rename to follow naming conventions"
                },
                "DOC_MISPLACEMENT": {
                    "threat_level": 2,
                    "category": "documentation_organization",
                    "justification": "Documentation in wrong location reduces discoverability",
                    "fix_instructions": "Move documentation to docs/ directory"
                },
                "SUBOPTIMAL_ORGANIZATION": {
                    "threat_level": 2,
                    "category": "organization",
                    "justification": "Suboptimal organization reduces maintainability",
                    "fix_instructions": "Reorganize structure according to best practices"
                },
                "STYLE_INCONSISTENCY": {
                    "threat_level": 1,
                    "category": "style",
                    "justification": "Style inconsistency reduces code quality",
                    "fix_instructions": "Apply code formatter and follow style guide"
                }
            },
            "sacred_paths": [
                "nucleus/interfaces/",
                "nucleus/Z-Microkernel/organs/",
                ".agent/workflows/multi_agent_synergy_protocol.md"
            ],
            "compliance_thresholds": {
                "overall_minimum": 0.95,
                "category_minimums": {
                    "nucleus_purity": 1.0,
                    "microkernel_structure": 1.0,
                    "test_centralization": 0.90,
                    "documentation_organization": 0.85
                }
            },
            "performance": {
                "max_validation_time_seconds": 5,
                "max_commit_validation_time_seconds": 10,
                "max_ci_validation_time_seconds": 120
            },
            "automated_responses": {
                "TL5": {
                    "action": "block",
                    "quarantine": True,
                    "notify": ["@architecture-team"]
                },
                "TL4": {
                    "action": "block",
                    "create_issue": True,
                    "notify": ["@architecture-team"]
                },
                "TL3": {
                    "action": "warn",
                    "require_confirmation": True
                },
                "TL2": {
                    "action": "log"
                },
                "TL1": {
                    "action": "log"
                }
            }
        }

        _log.info("Using default governance rules configuration")
        return cls(default_config)

    def get_threat_level(self, violation_type: str) -> int:
        """Map violation type to threat level (TL1-TL5).

        Args:
            violation_type: Type of violation (e.g., "NUCLEUS_CONTAMINATION")

        Returns:
            Threat level (1-5), or 1 if violation type not found
        """
        mapping = self.threat_mappings.get(violation_type)
        if mapping is None:
            _log.warning(f"Unknown violation type: {violation_type}, defaulting to TL1")
            return 1

        return mapping.get("threat_level", 1)

    def get_justification(self, violation_type: str) -> str:
        """Get architectural impact justification for threat level.

        Args:
            violation_type: Type of violation

        Returns:
            Justification string explaining why this threat level was assigned
        """
        mapping = self.threat_mappings.get(violation_type)
        if mapping is None:
            return f"Unknown violation type: {violation_type}"

        return mapping.get("justification", "No justification provided")

    def get_fix_instructions(self, violation_type: str) -> str:
        """Get remediation instructions for violation type.

        Args:
            violation_type: Type of violation

        Returns:
            Fix instructions string
        """
        mapping = self.threat_mappings.get(violation_type)
        if mapping is None:
            return f"No fix instructions available for {violation_type}"

        return mapping.get("fix_instructions", "No fix instructions provided")

    def get_category(self, violation_type: str) -> str:
        """Get category for violation type.

        Args:
            violation_type: Type of violation

        Returns:
            Category string (e.g., "nucleus_purity", "test_centralization")
        """
        mapping = self.threat_mappings.get(violation_type)
        if mapping is None:
            return "unknown"

        return mapping.get("category", "unknown")

    def is_sacred_path(self, path: Path) -> bool:
        """Check if path is in SACRED_PATHS.

        SACRED paths are protected directories that require special authorization
        for modification.

        Args:
            path: File path to check

        Returns:
            True if path is in SACRED_PATHS, False otherwise
        """
        path_str = str(path)

        for sacred_path in self.sacred_paths:
            # Check if path starts with sacred path
            if path_str.startswith(sacred_path):
                return True

            # Also check normalized paths
            if Path(path_str).is_relative_to(Path(sacred_path)):
                return True

        return False

    def get_compliance_threshold(self, category: str | None = None) -> float:
        """Get compliance threshold for category or overall.

        Args:
            category: Category name, or None for overall threshold

        Returns:
            Compliance threshold (0.0 to 1.0)
        """
        if category is None:
            return self.compliance_thresholds.get("overall_minimum", 0.95)

        category_minimums = self.compliance_thresholds.get("category_minimums", {})
        return category_minimums.get(category, 0.90)

    def get_performance_limit(self, operation: str) -> int:
        """Get performance time limit for operation.

        Args:
            operation: Operation type ("validation", "commit", "ci")

        Returns:
            Time limit in seconds
        """
        key_map = {
            "validation": "max_validation_time_seconds",
            "commit": "max_commit_validation_time_seconds",
            "ci": "max_ci_validation_time_seconds"
        }

        key = key_map.get(operation, "max_validation_time_seconds")
        return self.performance.get(key, 5)

    def get_automated_response(self, threat_level: int) -> dict:
        """Get automated response configuration for threat level.

        Args:
            threat_level: Threat level (1-5)

        Returns:
            Response configuration dictionary
        """
        key = f"TL{threat_level}"
        return self.automated_responses.get(key, {"action": "log"})
