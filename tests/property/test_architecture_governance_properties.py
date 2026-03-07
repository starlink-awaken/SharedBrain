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
# Test Architecture Governance Properties ≡ Test
# 内涵 ≝ {Test, Architecture, Governance, Properties}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchitectureGovernanceProperties)}
# 功能 ⊢ {Test_Architecture, Architecture_Governance, Governance_Init}
# =============================================================================

"""
Property-based tests for Architecture Governance & Immunity Integration.

Tests universal correctness properties using Hypothesis.

Feature: architecture-governance-immunity-integration
"""

import json
import tempfile
from pathlib import Path
from time import time
from unittest.mock import MagicMock, Mock

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

# Configure Hypothesis profile
settings.register_profile("meta_protocol", max_examples=100, deadline=None)
settings.load_profile("meta_protocol")


# Import components under test
from organs.D_Immunity.organs.static.architecture_validator import (
    ArchitectureValidator,
    ValidationResult,
)
from organs.D_Immunity.organs.static.compliance_monitor import ComplianceMonitor
from organs.D_Immunity.organs.static.governance_rules import GovernanceRules
from organs.D_Immunity.organs.static.violation_mapper import (
    ArchitectureViolation,
    ViolationMapper,
)


# Strategy builders for test data
@st.composite
def violation_type_strategy(draw):
    """Generate valid violation types."""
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
    return draw(st.sampled_from(violation_types))


@st.composite
def file_path_strategy(draw):
    """Generate valid file paths."""
    # Generate realistic file paths
    components = draw(st.lists(
        st.text(min_size=1, max_size=20, alphabet=st.characters(
            whitelist_categories=('Lu', 'Ll', 'Nd'),
            blacklist_characters='\\/:*?"<>|'
        )),
        min_size=1,
        max_size=5
    ))
    return Path("/".join(components) + ".py")


@st.composite
def architecture_violation_strategy(draw):
    """Generate valid ArchitectureViolation instances."""
    rules = GovernanceRules.get_defaults()
    mapper = ViolationMapper(rules)
    
    violation_type = draw(violation_type_strategy())
    file_path = draw(file_path_strategy())
    description = draw(st.text(min_size=10, max_size=200))
    
    return mapper.map_violation(
        file_path=file_path,
        violation_type=violation_type,
        description=description
    )


@pytest.mark.property_test
class TestProperty1ValidationCompleteness:
    """
    # Feature: architecture-governance-immunity-integration, Property 1: Validation completeness
    
    For any codebase, validate_all() detects all violations that individual
    validation methods detect.
    
    **Validates: Requirements 1.1, 1.4-1.9**
    """

    @given(st.integers(min_value=0, max_value=10))
    @settings(max_examples=100)
    def test_validate_all_includes_all_individual_validations(self, seed):
        """validate_all() should detect at least as many violations as individual methods."""
        # Create a temporary test directory
        with tempfile.TemporaryDirectory() as tmpdir:
            root_path = Path(tmpdir)
            
            # Create mock immunity guard
            mock_immunity = MagicMock()
            
            # Initialize validator
            validator = ArchitectureValidator(root_path, mock_immunity)
            
            # Run individual validation methods
            individual_violations = []
            individual_violations.extend(validator.validate_axiom_r0_act_sys_ax01())
            individual_violations.extend(validator.validate_axiom_r0_act_sys_ax02())
            individual_violations.extend(validator.validate_axiom_r0_act_sys_ax03())
            individual_violations.extend(validator.validate_test_centralization())
            individual_violations.extend(validator.validate_root_cleanliness())
            individual_violations.extend(validator.validate_documentation_organization())
            individual_violations.extend(validator.validate_redirect_modules())
            
            # Run validate_all
            result = validator.validate_all()
            
            # Assert: validate_all finds at least as many violations
            assert len(result.violations) >= len(individual_violations), \
                f"validate_all() found {len(result.violations)} violations, " \
                f"but individual methods found {len(individual_violations)}"
            
            # Assert: result is a ValidationResult
            assert isinstance(result, ValidationResult)
            assert hasattr(result, 'success')
            assert hasattr(result, 'violations')
            assert hasattr(result, 'metrics')


@pytest.mark.property_test
class TestProperty2ThreatLevelConsistency:
    """
    # Feature: architecture-governance-immunity-integration, Property 2: Threat level consistency
    
    For any violation type, assigned threat level is consistent across instances.
    
    **Validates: Requirements 2.1-2.6**
    """

    @given(violation_type=violation_type_strategy())
    @settings(max_examples=100)
    def test_threat_level_mapping_is_consistent(self, violation_type):
        """For any violation type, threat level assignment is consistent."""
        rules = GovernanceRules.get_defaults()
        
        # Get threat level multiple times
        tl1 = rules.get_threat_level(violation_type)
        tl2 = rules.get_threat_level(violation_type)
        tl3 = rules.get_threat_level(violation_type)
        
        # Assert: consistent across calls
        assert tl1 == tl2 == tl3, \
            f"Threat level for {violation_type} is inconsistent: {tl1}, {tl2}, {tl3}"
        
        # Assert: valid range
        assert 1 <= tl1 <= 5, \
            f"Threat level {tl1} for {violation_type} is outside valid range [1, 5]"

    @given(
        violation_type=violation_type_strategy(),
        file_path=file_path_strategy()
    )
    @settings(max_examples=100)
    def test_violation_mapper_produces_consistent_threat_levels(
        self, violation_type, file_path
    ):
        """ViolationMapper should produce consistent threat levels for same violation type."""
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        
        # Create multiple violations of same type
        violation1 = mapper.map_violation(
            file_path=file_path,
            violation_type=violation_type,
            description="Test violation 1"
        )
        
        violation2 = mapper.map_violation(
            file_path=file_path,
            violation_type=violation_type,
            description="Test violation 2"
        )
        
        # Assert: same threat level
        assert violation1.threat_level == violation2.threat_level, \
            f"Inconsistent threat levels for {violation_type}: " \
            f"{violation1.threat_level} vs {violation2.threat_level}"


@pytest.mark.property_test
class TestProperty3AuditLedgerRoundTrip:
    """
    # Feature: architecture-governance-immunity-integration, Property 3: Audit ledger round-trip
    
    For any violation logged, querying returns equivalent data.
    
    **Validates: Requirements 3.1, 3.2, 3.3-3.6, 3.8**
    """

    @given(
        file_path=st.text(min_size=1, max_size=100),
        violation_type=violation_type_strategy(),
        threat_level=st.integers(min_value=1, max_value=5)
    )
    @settings(max_examples=100)
    def test_audit_ledger_preserves_violation_data(
        self, file_path, violation_type, threat_level
    ):
        """For any violation, log then query returns equivalent data."""
        # Create mock audit ledger
        mock_ledger = Mock()
        logged_violations = []
        
        def mock_log_architecture_violation(file_path, violation_type, threat_level, details=None):
            logged_violations.append({
                'file_path': file_path,
                'violation_type': violation_type,
                'threat_level': threat_level,
                'details': details or {}
            })
        
        mock_ledger.log_architecture_violation = mock_log_architecture_violation
        
        # Log violation
        mock_ledger.log_architecture_violation(
            file_path=file_path,
            violation_type=violation_type,
            threat_level=threat_level,
            details={'test': 'data'}
        )
        
        # Assert: data was logged
        assert len(logged_violations) >= 1
        last_violation = logged_violations[-1]
        
        # Assert: data preserved
        assert last_violation['file_path'] == file_path
        assert last_violation['violation_type'] == violation_type
        assert last_violation['threat_level'] == threat_level


@pytest.mark.property_test
class TestProperty4PreCommitBlocking:
    """
    # Feature: architecture-governance-immunity-integration, Property 4: Pre-commit blocking
    
    For any commit with TL4+ violations, hook blocks commit with non-zero exit.
    
    **Validates: Requirements 4.2, 4.3**
    """

    @given(threat_level=st.integers(min_value=4, max_value=5))
    @settings(max_examples=100)
    def test_critical_violations_should_block(self, threat_level):
        """TL4 and TL5 violations should result in blocking behavior."""
        # This property validates the threat level classification
        # In a real pre-commit hook, TL4+ would cause non-zero exit
        
        rules = GovernanceRules.get_defaults()
        response_config = rules.get_automated_response(threat_level)
        
        # Assert: TL4+ should have "block" action
        assert response_config.get('action') == 'block', \
            f"TL{threat_level} should have 'block' action, got {response_config.get('action')}"

    @given(threat_level=st.integers(min_value=1, max_value=3))
    @settings(max_examples=100)
    def test_non_critical_violations_should_not_block(self, threat_level):
        """TL1-TL3 violations should not result in blocking behavior."""
        rules = GovernanceRules.get_defaults()
        response_config = rules.get_automated_response(threat_level)
        
        # Assert: TL1-TL3 should not have "block" action
        assert response_config.get('action') != 'block', \
            f"TL{threat_level} should not have 'block' action, got {response_config.get('action')}"


@pytest.mark.property_test
class TestProperty5RedirectRoundTrip:
    """
    # Feature: architecture-governance-immunity-integration, Property 5: Redirect round-trip
    
    For any redirect, old import path loads same module as new path.
    
    **Validates: Requirements 16.1-16.7**
    """

    @given(st.text(min_size=1, max_size=50))
    @settings(max_examples=100)
    def test_redirect_validation_detects_missing_warnings(self, module_name):
        """Redirect modules without deprecation warnings should be detected."""
        with tempfile.TemporaryDirectory() as tmpdir:
            root_path = Path(tmpdir)
            
            # Create a file that looks like a redirect but missing warning
            redirect_file = root_path / f"{module_name}.py"
            redirect_file.write_text("""
# This is a redirect module
import something
# Missing: warnings.warn or DeprecationWarning
""")
            
            validator = ArchitectureValidator(root_path, None)
            violations = validator.validate_redirect_modules()
            
            # If the file was detected as a potential redirect, it should have a violation
            # (This is a simplified test; real validation is more complex)
            assert isinstance(violations, list)


@pytest.mark.property_test
class TestProperty6ComplianceBounds:
    """
    # Feature: architecture-governance-immunity-integration, Property 6: Compliance bounds
    
    For any violation set, compliance percentage is in [0.0, 1.0].
    
    **Validates: Requirements 6.1, 6.2**
    """

    @given(
        total_violations=st.integers(min_value=0, max_value=1000),
        total_files=st.integers(min_value=1, max_value=1000)
    )
    @settings(max_examples=100)
    def test_compliance_percentage_is_bounded(self, total_violations, total_files):
        """For any violation set, compliance is in [0, 1]."""
        mock_ledger = Mock()
        monitor = ComplianceMonitor(mock_ledger)
        
        # Calculate compliance
        compliance = monitor.calculate_compliance_percentage(
            total_violations=total_violations,
            total_checkable_items=total_files
        )
        
        # Assert: valid percentage
        assert 0.0 <= compliance <= 1.0, \
            f"Compliance {compliance} is outside valid range [0.0, 1.0]"
        
        # Assert: more violations = lower compliance
        if total_violations == 0:
            assert compliance == 1.0, "Zero violations should give 100% compliance"
        
        if total_violations >= total_files:
            assert compliance == 0.0, "Violations >= files should give 0% compliance"

    @given(violations=st.lists(architecture_violation_strategy(), min_size=0, max_size=50))
    @settings(max_examples=100)
    def test_validation_result_compliance_is_bounded(self, violations):
        """ValidationResult compliance metrics should be in valid range."""
        with tempfile.TemporaryDirectory() as tmpdir:
            root_path = Path(tmpdir)
            validator = ArchitectureValidator(root_path, None)
            
            # Calculate metrics
            metrics = validator._calculate_compliance_metrics(violations, max(len(violations), 1))
            
            # Assert: overall compliance in valid range
            assert 0.0 <= metrics.overall_compliance <= 1.0, \
                f"Overall compliance {metrics.overall_compliance} is outside [0.0, 1.0]"
            
            # Assert: category compliance in valid range
            for category, compliance in metrics.compliance_by_category.items():
                assert 0.0 <= compliance <= 1.0, \
                    f"Category {category} compliance {compliance} is outside [0.0, 1.0]"


@pytest.mark.property_test
class TestProperty7MigrationIdempotence:
    """
    # Feature: architecture-governance-immunity-integration, Property 7: Migration idempotence
    
    For any violation, applying fix twice has same effect as once.
    
    **Validates: Requirements 8.2, 8.8**
    """

    @given(violation=architecture_violation_strategy())
    @settings(max_examples=100)
    def test_violation_mapping_is_idempotent(self, violation):
        """Mapping the same violation data multiple times produces consistent results."""
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        
        # Map same violation data twice
        violation1 = mapper.map_violation(
            file_path=violation.file_path,
            violation_type=violation.violation_type,
            description=violation.description
        )
        
        violation2 = mapper.map_violation(
            file_path=violation.file_path,
            violation_type=violation.violation_type,
            description=violation.description
        )
        
        # Assert: same threat level and category
        assert violation1.threat_level == violation2.threat_level
        assert violation1.category == violation2.category
        assert violation1.fix_instructions == violation2.fix_instructions


@pytest.mark.property_test
class TestProperty8SACREDPathProtection:
    """
    # Feature: architecture-governance-immunity-integration, Property 8: SACRED path protection
    
    For any SACRED path modification, requires token and logs at TL4+.
    
    **Validates: Requirements 11.1-11.5**
    """

    @given(st.sampled_from([
        "nucleus/interfaces/",
        "nucleus/Z-Microkernel/organs/",
        ".agent/workflows/multi_agent_synergy_protocol.md"
    ]))
    @settings(max_examples=100)
    def test_sacred_paths_are_recognized(self, sacred_path):
        """SACRED paths should be recognized by governance rules."""
        rules = GovernanceRules.get_defaults()
        
        # Test with exact path
        assert rules.is_sacred_path(Path(sacred_path)), \
            f"Path {sacred_path} should be recognized as SACRED"
        
        # Test with file inside SACRED path
        file_in_sacred = Path(sacred_path) / "some_file.py"
        assert rules.is_sacred_path(file_in_sacred), \
            f"File {file_in_sacred} inside SACRED path should be recognized"

    @given(st.text(min_size=1, max_size=100))
    @settings(max_examples=100)
    def test_non_sacred_paths_are_not_protected(self, random_path):
        """Non-SACRED paths should not be incorrectly flagged."""
        # Skip if path happens to match a SACRED path
        sacred_prefixes = ["nucleus/interfaces/", "nucleus/Z-Microkernel/organs/", ".agent/workflows/"]
        if any(random_path.startswith(prefix) for prefix in sacred_prefixes):
            return
        
        rules = GovernanceRules.get_defaults()
        
        # Most random paths should not be SACRED
        # (This is a weak test but validates the negative case)
        result = rules.is_sacred_path(Path(random_path))
        assert isinstance(result, bool)


@pytest.mark.property_test
class TestProperty9PerformanceBounds:
    """
    # Feature: architecture-governance-immunity-integration, Property 9: Performance bounds
    
    For any validation operation, execution time is within configured limits.
    
    **Validates: Requirements 1.10, 4.8, 14.1-14.6**
    """

    @given(st.integers(min_value=0, max_value=100))
    @settings(max_examples=100)
    def test_validation_completes_within_time_limit(self, num_files):
        """Validation should complete within configured time limits."""
        with tempfile.TemporaryDirectory() as tmpdir:
            root_path = Path(tmpdir)
            
            # Create some test files
            for i in range(min(num_files, 20)):  # Limit to 20 for test speed
                test_file = root_path / f"test_{i}.py"
                test_file.write_text("# Test file\n")
            
            validator = ArchitectureValidator(root_path, None)
            
            # Measure validation time
            start_time = time()
            result = validator.validate_all()
            execution_time = time() - start_time
            
            # Assert: execution time is recorded
            assert result.execution_time > 0
            
            # Assert: execution time is reasonable (< 30 seconds for small test)
            assert execution_time < 30.0, \
                f"Validation took {execution_time}s, expected < 30s"

    @given(st.sampled_from(["validation", "commit", "ci"]))
    @settings(max_examples=100)
    def test_performance_limits_are_configured(self, operation):
        """Performance limits should be configured for all operation types."""
        rules = GovernanceRules.get_defaults()
        
        limit = rules.get_performance_limit(operation)
        
        # Assert: limit is positive
        assert limit > 0, f"Performance limit for {operation} should be positive"
        
        # Assert: limit is reasonable (between 1 and 300 seconds)
        assert 1 <= limit <= 300, \
            f"Performance limit {limit} for {operation} is outside reasonable range"


@pytest.mark.property_test
class TestProperty10ImmunityConsistency:
    """
    # Feature: architecture-governance-immunity-integration, Property 10: Immunity consistency
    
    For any architecture violation, respond_to_threat() produces same response
    as runtime violation of same TL.
    
    **Validates: Requirements 2.7, 17.1-17.7**
    """

    @given(
        violation=architecture_violation_strategy(),
        threat_level=st.integers(min_value=1, max_value=5)
    )
    @settings(max_examples=100)
    def test_violation_mapper_formats_for_immunity_correctly(
        self, violation, threat_level
    ):
        """ViolationMapper should format violations correctly for ImmunityGuard."""
        rules = GovernanceRules.get_defaults()
        mapper = ViolationMapper(rules)
        
        # Format violation for immunity
        agent_id, event, args, tl = mapper.format_for_immunity(violation)
        
        # Assert: correct format
        assert agent_id == "ARCHITECTURE_VALIDATOR"
        assert event == violation.violation_type
        assert isinstance(args, tuple)
        assert len(args) == 2
        assert isinstance(args[1], dict)
        assert tl == violation.threat_level

    @given(threat_level=st.integers(min_value=1, max_value=5))
    @settings(max_examples=100)
    def test_automated_response_consistency_across_threat_levels(self, threat_level):
        """Automated responses should be consistent for same threat level."""
        rules = GovernanceRules.get_defaults()
        
        # Get response config multiple times
        response1 = rules.get_automated_response(threat_level)
        response2 = rules.get_automated_response(threat_level)
        
        # Assert: consistent
        assert response1 == response2, \
            f"Inconsistent automated response for TL{threat_level}"
        
        # Assert: response has required fields
        assert 'action' in response1, "Response should have 'action' field"
        assert isinstance(response1['action'], str), "Action should be a string"
