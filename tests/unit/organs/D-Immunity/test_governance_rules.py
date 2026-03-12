"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Governance Rules ≡ Test
# 内涵 ≝ {Test, Governance, Rules}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestGovernanceRules)}
# 功能 ⊢ {Test_Governance, Governance_Rules, Rules_Init}
# =============================================================================

"""
Unit tests for GovernanceRules component.

Tests YAML loading and validation, threat level mapping consistency,
SACRED path detection, and configuration error handling.

Requirements: 20.1, 20.6
"""

from pathlib import Path

import yaml

from organs.D_Immunity.organs.static.governance_rules import GovernanceRules


class TestGovernanceRulesLoading:
    """Test YAML configuration loading and validation."""

    def test_load_from_default_location(self):
        """Test loading rules from default location."""
        # Act
        rules = GovernanceRules.load()

        # Assert
        assert rules is not None
        assert isinstance(rules.config, dict)
        assert len(rules.threat_mappings) > 0
        assert len(rules.sacred_paths) > 0

    def test_load_from_custom_path(self, tmp_path):
        """Test loading rules from custom YAML file."""
        # Arrange
        config_file = tmp_path / "custom_rules.yaml"
        config_data = {
            "version": "1.0",
            "enabled": True,
            "threat_mappings": {
                "TEST_VIOLATION": {
                    "threat_level": 3,
                    "category": "test_category",
                    "justification": "Test justification",
                    "fix_instructions": "Test fix"
                }
            },
            "sacred_paths": ["test/path/"],
            "compliance_thresholds": {"overall_minimum": 0.90},
            "performance": {"max_validation_time_seconds": 10},
            "automated_responses": {"TL3": {"action": "warn"}}
        }
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)

        # Act
        rules = GovernanceRules.load(config_file)

        # Assert
        assert rules.config["version"] == "1.0"
        assert "TEST_VIOLATION" in rules.threat_mappings
        assert rules.threat_mappings["TEST_VIOLATION"]["threat_level"] == 3
        assert "test/path/" in rules.sacred_paths

    def test_load_with_missing_file_uses_defaults(self, tmp_path):
        """Test that missing config file falls back to defaults."""
        # Arrange
        nonexistent_path = tmp_path / "nonexistent.yaml"

        # Act
        rules = GovernanceRules.load(nonexistent_path)

        # Assert - should load defaults
        assert rules is not None
        assert "NUCLEUS_CONTAMINATION" in rules.threat_mappings
        assert rules.get_threat_level("NUCLEUS_CONTAMINATION") == 5

    def test_load_with_malformed_yaml_uses_defaults(self, tmp_path):
        """Test that malformed YAML falls back to defaults."""
        # Arrange
        config_file = tmp_path / "malformed.yaml"
        with open(config_file, 'w') as f:
            f.write("invalid: yaml: content: [unclosed")

        # Act
        rules = GovernanceRules.load(config_file)

        # Assert - should load defaults
        assert rules is not None
        assert "NUCLEUS_CONTAMINATION" in rules.threat_mappings

    def test_load_with_empty_file_uses_defaults(self, tmp_path):
        """Test that empty config file falls back to defaults."""
        # Arrange
        config_file = tmp_path / "empty.yaml"
        config_file.touch()

        # Act
        rules = GovernanceRules.load(config_file)

        # Assert - should load defaults
        assert rules is not None
        assert len(rules.threat_mappings) > 0

    def test_get_defaults_returns_valid_config(self):
        """Test that get_defaults returns a valid configuration."""
        # Act
        rules = GovernanceRules.get_defaults()

        # Assert
        assert rules is not None
        assert rules.config["version"] == "1.0"
        assert rules.config["enabled"] is True
        assert len(rules.threat_mappings) == 9  # All default violation types
        assert len(rules.sacred_paths) == 3  # Default SACRED paths


class TestThreatLevelMapping:
    """Test threat level mapping consistency."""

    def test_get_threat_level_for_all_default_violations(self):
        """Test threat level retrieval for all default violation types."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        expected_mappings = {
            "NUCLEUS_CONTAMINATION": 5,
            "CORE_INTERFACE_VIOLATION": 5,
            "MISSING_BACKWARD_COMPAT": 4,
            "BREAKING_CHANGE_NO_MIGRATION": 4,
            "TEST_COLOCATION": 3,
            "NAMING_VIOLATION": 3,
            "DOC_MISPLACEMENT": 2,
            "SUBOPTIMAL_ORGANIZATION": 2,
            "STYLE_INCONSISTENCY": 1
        }

        # Act & Assert
        for violation_type, expected_level in expected_mappings.items():
            actual_level = rules.get_threat_level(violation_type)
            assert actual_level == expected_level, \
                f"{violation_type} should be TL{expected_level}, got TL{actual_level}"

    def test_get_threat_level_consistency(self):
        """Test that threat level is consistent across multiple calls."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        level1 = rules.get_threat_level("NUCLEUS_CONTAMINATION")
        level2 = rules.get_threat_level("NUCLEUS_CONTAMINATION")
        level3 = rules.get_threat_level("NUCLEUS_CONTAMINATION")

        # Assert
        assert level1 == level2 == level3 == 5

    def test_get_threat_level_for_unknown_violation(self):
        """Test that unknown violation types default to TL1."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        level = rules.get_threat_level("UNKNOWN_VIOLATION_TYPE")

        # Assert
        assert level == 1  # Should default to TL1

    def test_get_threat_level_bounds(self):
        """Test that all threat levels are within valid range (1-5)."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act & Assert
        for violation_type in rules.threat_mappings.keys():
            level = rules.get_threat_level(violation_type)
            assert 1 <= level <= 5, f"{violation_type} has invalid threat level {level}"

    def test_get_justification_for_all_violations(self):
        """Test justification retrieval for all violation types."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act & Assert
        for violation_type in rules.threat_mappings.keys():
            justification = rules.get_justification(violation_type)
            assert justification is not None
            assert len(justification) > 0
            assert "Unknown violation type" not in justification

    def test_get_justification_for_unknown_violation(self):
        """Test justification for unknown violation type."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        justification = rules.get_justification("UNKNOWN_VIOLATION")

        # Assert
        assert "Unknown violation type" in justification

    def test_get_fix_instructions_for_all_violations(self):
        """Test fix instructions retrieval for all violation types."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act & Assert
        for violation_type in rules.threat_mappings.keys():
            instructions = rules.get_fix_instructions(violation_type)
            assert instructions is not None
            assert len(instructions) > 0
            assert "No fix instructions available" not in instructions

    def test_get_fix_instructions_for_unknown_violation(self):
        """Test fix instructions for unknown violation type."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        instructions = rules.get_fix_instructions("UNKNOWN_VIOLATION")

        # Assert
        assert "No fix instructions available" in instructions

    def test_get_category_for_all_violations(self):
        """Test category retrieval for all violation types."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        expected_categories = {
            "NUCLEUS_CONTAMINATION": "nucleus_purity",
            "CORE_INTERFACE_VIOLATION": "nucleus_purity",
            "MISSING_BACKWARD_COMPAT": "backward_compatibility",
            "BREAKING_CHANGE_NO_MIGRATION": "backward_compatibility",
            "TEST_COLOCATION": "test_centralization",
            "NAMING_VIOLATION": "naming_conventions",
            "DOC_MISPLACEMENT": "documentation_organization",
            "SUBOPTIMAL_ORGANIZATION": "organization",
            "STYLE_INCONSISTENCY": "style"
        }

        # Act & Assert
        for violation_type, expected_category in expected_categories.items():
            actual_category = rules.get_category(violation_type)
            assert actual_category == expected_category, \
                f"{violation_type} should be in category {expected_category}, got {actual_category}"

    def test_get_category_for_unknown_violation(self):
        """Test category for unknown violation type."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        category = rules.get_category("UNKNOWN_VIOLATION")

        # Assert
        assert category == "unknown"


class TestSacredPathDetection:
    """Test SACRED path detection functionality."""

    def test_is_sacred_path_for_default_paths(self):
        """Test SACRED path detection for default protected paths."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        sacred_paths = [
            "nucleus/interfaces/",
            "nucleus/Z-Microkernel/organs/",
            ".agent/workflows/multi_agent_synergy_protocol.md"
        ]

        # Act & Assert
        for path in sacred_paths:
            assert rules.is_sacred_path(Path(path)), f"{path} should be SACRED"

    def test_is_sacred_path_with_subdirectories(self):
        """Test SACRED path detection for files within SACRED directories."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        test_paths = [
            "nucleus/interfaces/base_membrane.py",
            "nucleus/interfaces/subdir/file.py",
            "nucleus/Z-Microkernel/organs/immunity_guard.py",
            "nucleus/Z-Microkernel/organs/static/validator.py"
        ]

        # Act & Assert
        for path in test_paths:
            assert rules.is_sacred_path(Path(path)), \
                f"{path} should be SACRED (within SACRED directory)"

    def test_is_sacred_path_for_non_sacred_paths(self):
        """Test that non-SACRED paths are correctly identified."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        non_sacred_paths = [
            "organs/D-Test/test_file.py",
            "tests/unit/test_something.py",
            "bin/devtools/script.py",
            "docs/README.md",
            "nucleus/Z-Core/core_file.py"  # Not in SACRED subdirectory
        ]

        # Act & Assert
        for path in non_sacred_paths:
            assert not rules.is_sacred_path(Path(path)), \
                f"{path} should NOT be SACRED"

    def test_is_sacred_path_with_absolute_paths(self):
        """Test SACRED path detection with absolute paths."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act & Assert
        # Absolute paths should still work if they contain the SACRED path
        assert rules.is_sacred_path(Path("nucleus/interfaces/file.py"))

    def test_is_sacred_path_with_path_objects(self):
        """Test SACRED path detection with Path objects."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act & Assert
        assert rules.is_sacred_path(Path("nucleus/interfaces/base.py"))
        assert rules.is_sacred_path(Path("nucleus/Z-Microkernel/organs/guard.py"))
        assert not rules.is_sacred_path(Path("organs/D-Test/file.py"))

    def test_is_sacred_path_empty_list(self, tmp_path):
        """Test SACRED path detection with empty sacred_paths list."""
        # Arrange
        config_file = tmp_path / "no_sacred.yaml"
        config_data = {
            "version": "1.0",
            "threat_mappings": {},
            "sacred_paths": []  # Empty list
        }
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        rules = GovernanceRules.load(config_file)

        # Act & Assert
        assert not rules.is_sacred_path(Path("nucleus/interfaces/file.py"))
        assert not rules.is_sacred_path(Path("any/path/file.py"))


class TestComplianceThresholds:
    """Test compliance threshold retrieval."""

    def test_get_compliance_threshold_overall(self):
        """Test overall compliance threshold retrieval."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        threshold = rules.get_compliance_threshold()

        # Assert
        assert threshold == 0.95

    def test_get_compliance_threshold_by_category(self):
        """Test category-specific compliance threshold retrieval."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        expected_thresholds = {
            "nucleus_purity": 1.0,
            "microkernel_structure": 1.0,
            "test_centralization": 0.90,
            "documentation_organization": 0.85
        }

        # Act & Assert
        for category, expected in expected_thresholds.items():
            actual = rules.get_compliance_threshold(category)
            assert actual == expected, \
                f"Category {category} should have threshold {expected}, got {actual}"

    def test_get_compliance_threshold_unknown_category(self):
        """Test compliance threshold for unknown category defaults to 0.90."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        threshold = rules.get_compliance_threshold("unknown_category")

        # Assert
        assert threshold == 0.90  # Default for unknown categories


class TestPerformanceLimits:
    """Test performance limit retrieval."""

    def test_get_performance_limit_validation(self):
        """Test performance limit for validation operation."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        limit = rules.get_performance_limit("validation")

        # Assert
        assert limit == 5

    def test_get_performance_limit_commit(self):
        """Test performance limit for commit operation."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        limit = rules.get_performance_limit("commit")

        # Assert
        assert limit == 10

    def test_get_performance_limit_ci(self):
        """Test performance limit for CI operation."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        limit = rules.get_performance_limit("ci")

        # Assert
        assert limit == 120

    def test_get_performance_limit_unknown_operation(self):
        """Test performance limit for unknown operation defaults to validation limit."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        limit = rules.get_performance_limit("unknown_operation")

        # Assert
        assert limit == 5  # Defaults to validation limit


class TestAutomatedResponses:
    """Test automated response configuration retrieval."""

    def test_get_automated_response_tl5(self):
        """Test automated response for TL5 violations."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        response = rules.get_automated_response(5)

        # Assert
        assert response["action"] == "block"
        assert response["quarantine"] is True
        assert "@architecture-team" in response["notify"]

    def test_get_automated_response_tl4(self):
        """Test automated response for TL4 violations."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        response = rules.get_automated_response(4)

        # Assert
        assert response["action"] == "block"
        assert response["create_issue"] is True
        assert "@architecture-team" in response["notify"]

    def test_get_automated_response_tl3(self):
        """Test automated response for TL3 violations."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        response = rules.get_automated_response(3)

        # Assert
        assert response["action"] == "warn"
        assert response["require_confirmation"] is True

    def test_get_automated_response_tl2(self):
        """Test automated response for TL2 violations."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        response = rules.get_automated_response(2)

        # Assert
        assert response["action"] == "log"

    def test_get_automated_response_tl1(self):
        """Test automated response for TL1 violations."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        response = rules.get_automated_response(1)

        # Assert
        assert response["action"] == "log"

    def test_get_automated_response_unknown_level(self):
        """Test automated response for unknown threat level defaults to log."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        response = rules.get_automated_response(99)

        # Assert
        assert response["action"] == "log"


class TestConfigurationErrorHandling:
    """Test configuration error handling."""

    def test_initialization_with_minimal_config(self):
        """Test initialization with minimal configuration."""
        # Arrange
        minimal_config = {
            "version": "1.0"
        }

        # Act
        rules = GovernanceRules(minimal_config)

        # Assert
        assert rules.config == minimal_config
        assert rules.threat_mappings == {}
        assert rules.sacred_paths == []
        assert rules.compliance_thresholds == {}
        assert rules.performance == {}
        assert rules.automated_responses == {}

    def test_initialization_with_partial_config(self):
        """Test initialization with partial configuration."""
        # Arrange
        partial_config = {
            "version": "1.0",
            "threat_mappings": {
                "TEST_VIOLATION": {
                    "threat_level": 3
                }
            }
        }

        # Act
        rules = GovernanceRules(partial_config)

        # Assert
        assert len(rules.threat_mappings) == 1
        assert rules.sacred_paths == []

    def test_get_threat_level_with_missing_threat_level_field(self, tmp_path):
        """Test threat level retrieval when threat_level field is missing."""
        # Arrange
        config_file = tmp_path / "incomplete.yaml"
        config_data = {
            "threat_mappings": {
                "INCOMPLETE_VIOLATION": {
                    "category": "test",
                    # Missing threat_level field
                }
            }
        }
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        rules = GovernanceRules.load(config_file)

        # Act
        level = rules.get_threat_level("INCOMPLETE_VIOLATION")

        # Assert
        assert level == 1  # Should default to 1

    def test_get_justification_with_missing_field(self, tmp_path):
        """Test justification retrieval when justification field is missing."""
        # Arrange
        config_file = tmp_path / "no_justification.yaml"
        config_data = {
            "threat_mappings": {
                "NO_JUSTIFICATION": {
                    "threat_level": 3
                    # Missing justification field
                }
            }
        }
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        rules = GovernanceRules.load(config_file)

        # Act
        justification = rules.get_justification("NO_JUSTIFICATION")

        # Assert
        assert justification == "No justification provided"

    def test_get_fix_instructions_with_missing_field(self, tmp_path):
        """Test fix instructions retrieval when field is missing."""
        # Arrange
        config_file = tmp_path / "no_fix.yaml"
        config_data = {
            "threat_mappings": {
                "NO_FIX": {
                    "threat_level": 3
                    # Missing fix_instructions field
                }
            }
        }
        with open(config_file, 'w') as f:
            yaml.dump(config_data, f)
        rules = GovernanceRules.load(config_file)

        # Act
        instructions = rules.get_fix_instructions("NO_FIX")

        # Assert
        assert instructions == "No fix instructions provided"


class TestConfigurationIntegrity:
    """Test configuration integrity and consistency."""

    def test_all_threat_levels_have_required_fields(self):
        """Test that all default threat mappings have required fields."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        required_fields = ["threat_level", "category", "justification", "fix_instructions"]

        # Act & Assert
        for violation_type, mapping in rules.threat_mappings.items():
            for field in required_fields:
                assert field in mapping, \
                    f"{violation_type} missing required field: {field}"
                assert mapping[field] is not None, \
                    f"{violation_type}.{field} is None"
                if isinstance(mapping[field], str):
                    assert len(mapping[field]) > 0, \
                        f"{violation_type}.{field} is empty"

    def test_threat_level_severity_ordering(self):
        """Test that threat levels follow expected severity ordering."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Critical violations should be TL5
        critical = ["NUCLEUS_CONTAMINATION", "CORE_INTERFACE_VIOLATION"]
        for violation in critical:
            assert rules.get_threat_level(violation) == 5

        # High severity should be TL4
        high = ["MISSING_BACKWARD_COMPAT", "BREAKING_CHANGE_NO_MIGRATION"]
        for violation in high:
            assert rules.get_threat_level(violation) == 4

        # Medium severity should be TL3
        medium = ["TEST_COLOCATION", "NAMING_VIOLATION"]
        for violation in medium:
            assert rules.get_threat_level(violation) == 3

        # Low severity should be TL2
        low = ["DOC_MISPLACEMENT", "SUBOPTIMAL_ORGANIZATION"]
        for violation in low:
            assert rules.get_threat_level(violation) == 2

        # Advisory should be TL1
        advisory = ["STYLE_INCONSISTENCY"]
        for violation in advisory:
            assert rules.get_threat_level(violation) == 1

    def test_sacred_paths_are_valid(self):
        """Test that all SACRED paths are valid path strings."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act & Assert
        for path in rules.sacred_paths:
            assert isinstance(path, str)
            assert len(path) > 0
            # Should not have leading/trailing whitespace
            assert path == path.strip()

    def test_compliance_thresholds_are_valid_percentages(self):
        """Test that all compliance thresholds are valid percentages (0.0-1.0)."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act & Assert
        overall = rules.get_compliance_threshold()
        assert 0.0 <= overall <= 1.0

        for category in ["nucleus_purity", "microkernel_structure",
                        "test_centralization", "documentation_organization"]:
            threshold = rules.get_compliance_threshold(category)
            assert 0.0 <= threshold <= 1.0, \
                f"Category {category} has invalid threshold {threshold}"

    def test_performance_limits_are_positive(self):
        """Test that all performance limits are positive integers."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act & Assert
        for operation in ["validation", "commit", "ci"]:
            limit = rules.get_performance_limit(operation)
            assert isinstance(limit, int)
            assert limit > 0, f"Performance limit for {operation} must be positive"

    def test_automated_responses_have_valid_actions(self):
        """Test that all automated responses have valid action types."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        valid_actions = ["block", "warn", "log"]

        # Act & Assert
        for level in [1, 2, 3, 4, 5]:
            response = rules.get_automated_response(level)
            assert "action" in response
            assert response["action"] in valid_actions, \
                f"TL{level} has invalid action: {response['action']}"
