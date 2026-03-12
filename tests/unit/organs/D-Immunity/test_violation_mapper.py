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
# Test Violation Mapper ≡ Test
# 内涵 ≝ {Test, Violation, Mapper}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestViolationMapper)}
# 功能 ⊢ {Test_Violation, Violation_Mapper, Mapper_Init}
# =============================================================================

"""
Unit tests for ViolationMapper component.

Tests violation to threat level mapping, immunity format conversion,
and justification generation.

Requirements: 20.1, 20.6
"""

from pathlib import Path
from time import time

from organs.D_Immunity.organs.static.governance_rules import GovernanceRules
from organs.D_Immunity.organs.static.violation_mapper import (
    ArchitectureViolation,
    ViolationMapper,
)


class TestArchitectureViolation:
    """Test ArchitectureViolation dataclass."""

    def test_architecture_violation_creation(self):
        """Test creating an ArchitectureViolation with all fields."""
        # Arrange
        violation_id = "test-uuid-123"
        timestamp = time()
        file_path = Path("test/file.py")
        violation_type = "TEST_VIOLATION"
        threat_level = 3
        category = "test_category"
        description = "Test description"
        fix_instructions = "Test fix"
        justification = "Test justification"
        line_number = 42
        context = {"key": "value"}

        # Act
        violation = ArchitectureViolation(
            violation_id=violation_id,
            timestamp=timestamp,
            file_path=file_path,
            violation_type=violation_type,
            threat_level=threat_level,
            category=category,
            description=description,
            fix_instructions=fix_instructions,
            justification=justification,
            line_number=line_number,
            context=context,
        )

        # Assert
        assert violation.violation_id == violation_id
        assert violation.timestamp == timestamp
        assert violation.file_path == file_path
        assert violation.violation_type == violation_type
        assert violation.threat_level == threat_level
        assert violation.category == category
        assert violation.description == description
        assert violation.fix_instructions == fix_instructions
        assert violation.justification == justification
        assert violation.line_number == line_number
        assert violation.context == context

    def test_architecture_violation_with_minimal_fields(self):
        """Test creating an ArchitectureViolation with only required fields."""
        # Arrange & Act
        violation = ArchitectureViolation(
            violation_id="test-id",
            timestamp=time(),
            file_path=Path("test.py"),
            violation_type="TEST",
            threat_level=2,
            category="test",
            description="Test",
            fix_instructions="Fix",
            justification="Just",
        )

        # Assert
        assert violation.line_number is None
        assert violation.context == {}

    def test_architecture_violation_threat_level_clamping_high(self):
        """Test that threat level above 5 is clamped to 5."""
        # Arrange & Act
        violation = ArchitectureViolation(
            violation_id="test-id",
            timestamp=time(),
            file_path=Path("test.py"),
            violation_type="TEST",
            threat_level=10,  # Invalid, should be clamped
            category="test",
            description="Test",
            fix_instructions="Fix",
            justification="Just",
        )

        # Assert
        assert violation.threat_level == 5

    def test_architecture_violation_threat_level_clamping_low(self):
        """Test that threat level below 1 is clamped to 1."""
        # Arrange & Act
        violation = ArchitectureViolation(
            violation_id="test-id",
            timestamp=time(),
            file_path=Path("test.py"),
            violation_type="TEST",
            threat_level=0,  # Invalid, should be clamped
            category="test",
            description="Test",
            fix_instructions="Fix",
            justification="Just",
        )

        # Assert
        assert violation.threat_level == 1

    def test_architecture_violation_file_path_conversion(self):
        """Test that string file paths are converted to Path objects."""
        # Arrange & Act
        violation = ArchitectureViolation(
            violation_id="test-id",
            timestamp=time(),
            file_path="test/file.py",  # String instead of Path
            violation_type="TEST",
            threat_level=2,
            category="test",
            description="Test",
            fix_instructions="Fix",
            justification="Just",
        )

        # Assert
        assert isinstance(violation.file_path, Path)
        assert str(violation.file_path) == "test/file.py"

    def test_architecture_violation_none_context_conversion(self):
        """Test that None context is converted to empty dict."""
        # Arrange & Act
        violation = ArchitectureViolation(
            violation_id="test-id",
            timestamp=time(),
            file_path=Path("test.py"),
            violation_type="TEST",
            threat_level=2,
            category="test",
            description="Test",
            fix_instructions="Fix",
            justification="Just",
            context=None,
        )

        # Assert
        assert violation.context == {}


class TestViolationMapperInitialization:
    """Test ViolationMapper initialization."""

    def test_violation_mapper_initialization(self):
        """Test ViolationMapper initialization with GovernanceRules."""
        # Arrange
        rules = GovernanceRules.get_defaults()

        # Act
        mapper = ViolationMapper(rules)

        # Assert
        assert mapper.rules is rules

    def test_violation_mapper_with_custom_rules(self, tmp_path):
        """Test ViolationMapper initialization with custom rules."""
        # Arrange
        import yaml

        config_file = tmp_path / "custom.yaml"
        config_data = {
            "threat_mappings": {
                "CUSTOM_VIOLATION": {
                    "threat_level": 4,
                    "category": "custom",
                    "justification": "Custom justification",
                    "fix_instructions": "Custom fix",
                }
            }
        }
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)
        rules = GovernanceRules.load(config_file)

        # Act
        mapper = ViolationMapper(rules)

        # Assert
        assert mapper.rules is rules
        assert "CUSTOM_VIOLATION" in mapper.rules.threat_mappings


class TestMapViolation:
    """Test violation mapping to threat levels."""

    def test_map_violation_nucleus_contamination(self):
        """Test mapping NUCLEUS_CONTAMINATION violation (TL5)."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        file_path = Path("nucleus/D-BadOrgan/bad.py")
        violation_type = "NUCLEUS_CONTAMINATION"
        description = "Organ found in nucleus directory"

        # Act
        violation = mapper.map_violation(file_path, violation_type, description)

        # Assert
        assert violation.violation_type == violation_type
        assert violation.threat_level == 5
        assert violation.category == "nucleus_purity"
        assert violation.file_path == file_path
        assert violation.description == description
        assert "microkernel isolation" in violation.justification.lower()
        assert "Move organ to organs/" in violation.fix_instructions

    def test_map_violation_test_colocation(self):
        """Test mapping TEST_COLOCATION violation (TL3)."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        file_path = Path("organs/D-Test/test_something.py")
        violation_type = "TEST_COLOCATION"
        description = "Test file in module directory"

        # Act
        violation = mapper.map_violation(file_path, violation_type, description)

        # Assert
        assert violation.violation_type == violation_type
        assert violation.threat_level == 3
        assert violation.category == "test_centralization"
        assert violation.file_path == file_path
        assert violation.description == description
        assert "test centralization" in violation.justification.lower()
        assert "Move test to tests/" in violation.fix_instructions

    def test_map_violation_doc_misplacement(self):
        """Test mapping DOC_MISPLACEMENT violation (TL2)."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        file_path = Path("nucleus/Z-Core/README.md")
        violation_type = "DOC_MISPLACEMENT"
        description = "Documentation in wrong location"

        # Act
        violation = mapper.map_violation(file_path, violation_type, description)

        # Assert
        assert violation.violation_type == violation_type
        assert violation.threat_level == 2
        assert violation.category == "documentation_organization"
        assert violation.file_path == file_path
        assert violation.description == description
        assert "discoverability" in violation.justification.lower()
        assert "Move documentation to docs/" in violation.fix_instructions

    def test_map_violation_style_inconsistency(self):
        """Test mapping STYLE_INCONSISTENCY violation (TL1)."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        file_path = Path("organs/D-Test/module.py")
        violation_type = "STYLE_INCONSISTENCY"
        description = "Code style inconsistency"

        # Act
        violation = mapper.map_violation(file_path, violation_type, description)

        # Assert
        assert violation.violation_type == violation_type
        assert violation.threat_level == 1
        assert violation.category == "style"
        assert violation.file_path == file_path
        assert violation.description == description
        assert "code quality" in violation.justification.lower()
        assert "code formatter" in violation.fix_instructions.lower()

    def test_map_violation_with_line_number(self):
        """Test mapping violation with line number."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        file_path = Path("test.py")
        violation_type = "TEST_COLOCATION"
        description = "Test"
        line_number = 42

        # Act
        violation = mapper.map_violation(
            file_path, violation_type, description, line_number=line_number
        )

        # Assert
        assert violation.line_number == 42

    def test_map_violation_with_context(self):
        """Test mapping violation with context information."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        file_path = Path("test.py")
        violation_type = "TEST_COLOCATION"
        description = "Test"
        context = {"expected": "tests/", "actual": "organs/"}

        # Act
        violation = mapper.map_violation(
            file_path, violation_type, description, context=context
        )

        # Assert
        assert violation.context == context
        assert violation.context["expected"] == "tests/"
        assert violation.context["actual"] == "organs/"

    def test_map_violation_generates_unique_ids(self):
        """Test that each mapped violation gets a unique ID."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        file_path = Path("test.py")
        violation_type = "TEST_COLOCATION"
        description = "Test"

        # Act
        violation1 = mapper.map_violation(file_path, violation_type, description)
        violation2 = mapper.map_violation(file_path, violation_type, description)

        # Assert
        assert violation1.violation_id != violation2.violation_id

    def test_map_violation_sets_timestamp(self):
        """Test that mapped violations have timestamps."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        file_path = Path("test.py")
        violation_type = "TEST_COLOCATION"
        description = "Test"
        before = time()

        # Act
        violation = mapper.map_violation(file_path, violation_type, description)
        after = time()

        # Assert
        assert before <= violation.timestamp <= after

    def test_map_violation_all_default_types(self):
        """Test mapping all default violation types."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        violation_types = [
            "NUCLEUS_CONTAMINATION",
            "CORE_INTERFACE_VIOLATION",
            "MISSING_BACKWARD_COMPAT",
            "BREAKING_CHANGE_NO_MIGRATION",
            "TEST_COLOCATION",
            "NAMING_VIOLATION",
            "DOC_MISPLACEMENT",
            "SUBOPTIMAL_ORGANIZATION",
            "STYLE_INCONSISTENCY",
        ]

        # Act & Assert
        for violation_type in violation_types:
            violation = mapper.map_violation(
                Path("test.py"), violation_type, f"Test {violation_type}"
            )
            assert violation.violation_type == violation_type
            assert 1 <= violation.threat_level <= 5
            assert len(violation.category) > 0
            assert len(violation.justification) > 0
            assert len(violation.fix_instructions) > 0

    def test_map_violation_unknown_type(self):
        """Test mapping unknown violation type defaults to TL1."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        file_path = Path("test.py")
        violation_type = "UNKNOWN_VIOLATION_TYPE"
        description = "Unknown violation"

        # Act
        violation = mapper.map_violation(file_path, violation_type, description)

        # Assert
        assert violation.violation_type == violation_type
        assert violation.threat_level == 1  # Should default to TL1
        assert violation.category == "unknown"


class TestFormatForImmunity:
    """Test formatting violations for ImmunityGuard."""

    def test_format_for_immunity_basic(self):
        """Test basic immunity format conversion."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", "Test violation"
        )

        # Act
        agent_id, event, args, threat_level = mapper.format_for_immunity(violation)

        # Assert
        assert agent_id == "ARCHITECTURE_VALIDATOR"
        assert event == "TEST_COLOCATION"
        assert threat_level == 3
        assert isinstance(args, tuple)
        assert len(args) == 2

    def test_format_for_immunity_args_structure(self):
        """Test that args tuple has correct structure (file_path, details)."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", "Test violation"
        )

        # Act
        agent_id, event, args, threat_level = mapper.format_for_immunity(violation)

        # Assert
        file_path, details = args
        assert file_path == "test.py"
        assert isinstance(details, dict)

    def test_format_for_immunity_details_content(self):
        """Test that details dict contains all required fields."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", "Test violation"
        )

        # Act
        agent_id, event, args, threat_level = mapper.format_for_immunity(violation)
        file_path, details = args

        # Assert
        assert "violation_id" in details
        assert "timestamp" in details
        assert "file_path" in details
        assert "category" in details
        assert "description" in details
        assert "fix_instructions" in details
        assert "justification" in details
        assert details["violation_id"] == violation.violation_id
        assert details["timestamp"] == violation.timestamp
        assert details["file_path"] == str(violation.file_path)
        assert details["category"] == violation.category
        assert details["description"] == violation.description
        assert details["fix_instructions"] == violation.fix_instructions
        assert details["justification"] == violation.justification

    def test_format_for_immunity_with_line_number(self):
        """Test immunity format includes line number when present."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", "Test", line_number=42
        )

        # Act
        agent_id, event, args, threat_level = mapper.format_for_immunity(violation)
        file_path, details = args

        # Assert
        assert "line_number" in details
        assert details["line_number"] == 42

    def test_format_for_immunity_without_line_number(self):
        """Test immunity format excludes line number when not present."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", "Test", line_number=None
        )

        # Act
        agent_id, event, args, threat_level = mapper.format_for_immunity(violation)
        file_path, details = args

        # Assert
        assert "line_number" not in details

    def test_format_for_immunity_with_context(self):
        """Test immunity format includes context when present."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        context = {"key": "value", "expected": "tests/"}
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", "Test", context=context
        )

        # Act
        agent_id, event, args, threat_level = mapper.format_for_immunity(violation)
        file_path, details = args

        # Assert
        assert "context" in details
        assert details["context"] == context
        assert details["context"]["key"] == "value"

    def test_format_for_immunity_without_context(self):
        """Test immunity format excludes context when empty."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", "Test", context={}
        )

        # Act
        agent_id, event, args, threat_level = mapper.format_for_immunity(violation)
        file_path, details = args

        # Assert
        # Empty context should not be included
        assert "context" not in details or details["context"] == {}

    def test_format_for_immunity_all_threat_levels(self):
        """Test immunity format for all threat levels."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        test_cases = [
            ("NUCLEUS_CONTAMINATION", 5),
            ("MISSING_BACKWARD_COMPAT", 4),
            ("TEST_COLOCATION", 3),
            ("DOC_MISPLACEMENT", 2),
            ("STYLE_INCONSISTENCY", 1),
        ]

        # Act & Assert
        for violation_type, expected_level in test_cases:
            violation = mapper.map_violation(
                Path("test.py"), violation_type, f"Test {violation_type}"
            )
            agent_id, event, args, threat_level = mapper.format_for_immunity(violation)

            assert agent_id == "ARCHITECTURE_VALIDATOR"
            assert event == violation_type
            assert threat_level == expected_level

    def test_format_for_immunity_preserves_file_path(self):
        """Test that file path is preserved correctly in immunity format."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        test_paths = [
            Path("simple.py"),
            Path("organs/D-Test/module.py"),
            Path("nucleus/interfaces/base.py"),
            Path("tests/unit/test_something.py"),
        ]

        # Act & Assert
        for file_path in test_paths:
            violation = mapper.map_violation(file_path, "TEST_COLOCATION", "Test")
            agent_id, event, args, threat_level = mapper.format_for_immunity(violation)
            formatted_path, details = args

            assert formatted_path == str(file_path)
            assert details["file_path"] == str(file_path)


class TestJustificationGeneration:
    """Test justification generation for violations."""

    def test_justification_for_critical_violations(self):
        """Test justifications for TL5 (critical) violations."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        critical_violations = [
            "NUCLEUS_CONTAMINATION",
            "CORE_INTERFACE_VIOLATION",
        ]

        # Act & Assert
        for violation_type in critical_violations:
            violation = mapper.map_violation(
                Path("test.py"), violation_type, f"Test {violation_type}"
            )
            # Critical violations should have strong justifications
            assert len(violation.justification) > 20
            assert (
                "violate" in violation.justification.lower()
                or "break" in violation.justification.lower()
            )

    def test_justification_for_high_violations(self):
        """Test justifications for TL4 (high) violations."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        high_violations = [
            "MISSING_BACKWARD_COMPAT",
            "BREAKING_CHANGE_NO_MIGRATION",
        ]

        # Act & Assert
        for violation_type in high_violations:
            violation = mapper.map_violation(
                Path("test.py"), violation_type, f"Test {violation_type}"
            )
            # High violations should mention breaking or compatibility
            assert len(violation.justification) > 15
            assert (
                "break" in violation.justification.lower()
                or "compat" in violation.justification.lower()
            )

    def test_justification_for_medium_violations(self):
        """Test justifications for TL3 (medium) violations."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        medium_violations = ["TEST_COLOCATION", "NAMING_VIOLATION"]

        # Act & Assert
        for violation_type in medium_violations:
            violation = mapper.map_violation(
                Path("test.py"), violation_type, f"Test {violation_type}"
            )
            # Medium violations should have clear justifications
            assert len(violation.justification) > 10

    def test_justification_consistency(self):
        """Test that justifications are consistent for same violation type."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)

        # Act
        violation1 = mapper.map_violation(
            Path("file1.py"), "TEST_COLOCATION", "Test 1"
        )
        violation2 = mapper.map_violation(
            Path("file2.py"), "TEST_COLOCATION", "Test 2"
        )

        # Assert
        assert violation1.justification == violation2.justification


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_map_violation_with_empty_description(self):
        """Test mapping violation with empty description."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)

        # Act
        violation = mapper.map_violation(Path("test.py"), "TEST_COLOCATION", "")

        # Assert
        assert violation.description == ""
        assert violation.violation_type == "TEST_COLOCATION"

    def test_map_violation_with_very_long_description(self):
        """Test mapping violation with very long description."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        long_description = "A" * 10000

        # Act
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", long_description
        )

        # Assert
        assert violation.description == long_description

    def test_map_violation_with_special_characters_in_path(self):
        """Test mapping violation with special characters in file path."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        special_path = Path("test/file-with-dashes_and_underscores.py")

        # Act
        violation = mapper.map_violation(
            special_path, "TEST_COLOCATION", "Test"
        )

        # Assert
        assert violation.file_path == special_path

    def test_map_violation_with_negative_line_number(self):
        """Test mapping violation with negative line number."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)

        # Act
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", "Test", line_number=-1
        )

        # Assert
        assert violation.line_number == -1  # Should accept as-is

    def test_map_violation_with_zero_line_number(self):
        """Test mapping violation with zero line number."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)

        # Act
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", "Test", line_number=0
        )

        # Assert
        assert violation.line_number == 0

    def test_format_for_immunity_with_complex_context(self):
        """Test immunity format with complex nested context."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        complex_context = {
            "nested": {"key": "value", "list": [1, 2, 3]},
            "string": "test",
            "number": 42,
        }
        violation = mapper.map_violation(
            Path("test.py"), "TEST_COLOCATION", "Test", context=complex_context
        )

        # Act
        agent_id, event, args, threat_level = mapper.format_for_immunity(violation)
        file_path, details = args

        # Assert
        assert details["context"] == complex_context
        assert details["context"]["nested"]["key"] == "value"
        assert details["context"]["nested"]["list"] == [1, 2, 3]


class TestIntegrationWithGovernanceRules:
    """Test integration between ViolationMapper and GovernanceRules."""

    def test_mapper_uses_rules_threat_levels(self):
        """Test that mapper correctly uses threat levels from rules."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)

        # Act & Assert
        for violation_type in rules.threat_mappings.keys():
            expected_level = rules.get_threat_level(violation_type)
            violation = mapper.map_violation(
                Path("test.py"), violation_type, "Test"
            )
            assert violation.threat_level == expected_level

    def test_mapper_uses_rules_categories(self):
        """Test that mapper correctly uses categories from rules."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)

        # Act & Assert
        for violation_type in rules.threat_mappings.keys():
            expected_category = rules.get_category(violation_type)
            violation = mapper.map_violation(
                Path("test.py"), violation_type, "Test"
            )
            assert violation.category == expected_category

    def test_mapper_uses_rules_fix_instructions(self):
        """Test that mapper correctly uses fix instructions from rules."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)

        # Act & Assert
        for violation_type in rules.threat_mappings.keys():
            expected_instructions = rules.get_fix_instructions(violation_type)
            violation = mapper.map_violation(
                Path("test.py"), violation_type, "Test"
            )
            assert violation.fix_instructions == expected_instructions

    def test_mapper_uses_rules_justifications(self):
        """Test that mapper correctly uses justifications from rules."""
        # Arrange
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)

        # Act & Assert
        for violation_type in rules.threat_mappings.keys():
            expected_justification = rules.get_justification(violation_type)
            violation = mapper.map_violation(
                Path("test.py"), violation_type, "Test"
            )
            assert violation.justification == expected_justification

    def test_mapper_with_custom_rules(self, tmp_path):
        """Test mapper with custom governance rules."""
        # Arrange
        import yaml

        config_file = tmp_path / "custom.yaml"
        config_data = {
            "threat_mappings": {
                "CUSTOM_VIOLATION": {
                    "threat_level": 4,
                    "category": "custom_category",
                    "justification": "Custom justification text",
                    "fix_instructions": "Custom fix instructions",
                }
            }
        }
        with open(config_file, "w") as f:
            yaml.dump(config_data, f)
        rules = GovernanceRules.load(config_file)
        mapper = ViolationMapper(rules)

        # Act
        violation = mapper.map_violation(
            Path("test.py"), "CUSTOM_VIOLATION", "Custom test"
        )

        # Assert
        assert violation.threat_level == 4
        assert violation.category == "custom_category"
        assert violation.justification == "Custom justification text"
        assert violation.fix_instructions == "Custom fix instructions"
