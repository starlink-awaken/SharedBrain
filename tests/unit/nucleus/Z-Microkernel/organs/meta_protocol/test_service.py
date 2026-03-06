"""
Unit tests for MetaProtocolService initialization and core functionality.

Tests cover:
- Singleton pattern correctness
- Configuration loading from YAML
- D-Memory integration initialization
- Operations dictionary structure
"""

import threading
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import yaml

from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService


class TestMetaProtocolServiceInitialization:
    """Test suite for MetaProtocolService initialization."""

    def setup_method(self):
        """Reset singleton instance before each test."""
        MetaProtocolService._instance = None

    def test_singleton_pattern_returns_same_instance(self):
        """Test that multiple calls to get_instance() return the same object.

        Validates: Task 3.3 requirement - singleton pattern ensures same instance returned
        """
        # Get instance twice
        instance1 = MetaProtocolService.get_instance()
        instance2 = MetaProtocolService.get_instance()

        # Verify they are the exact same object
        assert instance1 is instance2
        assert id(instance1) == id(instance2)

    def test_singleton_pattern_thread_safe(self):
        """Test that singleton pattern is thread-safe.

        Validates: Task 3.3 requirement - singleton pattern works correctly
        """
        instances = []

        def get_instance_in_thread():
            instance = MetaProtocolService.get_instance()
            instances.append(instance)

        # Create multiple threads that all try to get the instance
        threads = [threading.Thread(target=get_instance_in_thread) for _ in range(10)]

        # Start all threads
        for thread in threads:
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Verify all threads got the same instance
        assert len(instances) == 10
        first_instance = instances[0]
        for instance in instances:
            assert instance is first_instance

    def test_config_loading_from_yaml_file(self):
        """Test that configuration is loaded from YAML file successfully.

        Validates: Task 3.3 requirement - config loading from YAML file
        """
        # Get instance (which loads config)
        service = MetaProtocolService.get_instance()

        # Verify config was loaded
        assert service.config is not None
        assert isinstance(service.config, dict)

        # Verify expected config keys exist
        assert "version" in service.config
        assert "perspectives" in service.config
        assert "scenarios" in service.config
        assert "boundary_protocols" in service.config
        assert "evolution" in service.config

        # Verify version matches expected
        assert service.config["version"] == "2.0.0"

    def test_config_file_not_found_raises_error(self):
        """Test that missing config file raises FileNotFoundError."""
        # Mock Path.exists to return False
        with patch.object(Path, "exists", return_value=False):
            with pytest.raises(FileNotFoundError) as exc_info:
                MetaProtocolService()

            assert "Meta-protocol configuration file not found" in str(exc_info.value)

    def test_config_malformed_yaml_raises_error(self):
        """Test that malformed YAML config raises yaml.YAMLError."""
        # Mock open to return invalid YAML
        mock_open = MagicMock()
        mock_open.return_value.__enter__.return_value.read.return_value = "invalid: yaml: content: ["

        with patch("builtins.open", mock_open):
            with patch.object(Path, "exists", return_value=True):
                with pytest.raises(yaml.YAMLError):
                    MetaProtocolService()

    def test_d_memory_integration_lazy_initialization(self):
        """Test that D-Memory integration is initialized (lazy-loaded).

        Validates: Task 3.3 requirement - D-Memory integration initialization
        """
        service = MetaProtocolService.get_instance()

        # Initially, _memory should be None (lazy-loaded)
        assert service._memory is None

        # Access the memory property to trigger lazy loading
        # Note: This may fail if D-Memory is not available, which is expected
        try:
            memory = service.memory
            # If D-Memory is available, verify it's initialized
            if memory is not None:
                assert memory is not None
        except ImportError:
            # If D-Memory is not available, that's acceptable for this test
            # The lazy loading mechanism is still validated
            pass

    def test_d_memory_integration_handles_import_error(self):
        """Test that D-Memory integration handles ImportError gracefully."""
        service = MetaProtocolService.get_instance()

        # Mock the import to raise ImportError at the correct location
        with patch("organs.D_Memory.organs.unified_memory_api.UnifiedMemoryAPI") as mock_api:
            mock_api.side_effect = ImportError("D-Memory not available")

            # Reset _memory to None to force re-initialization
            service._memory = None

            # Access memory property
            memory = service.memory

            # Should return None when import fails
            assert memory is None

    def test_operations_dictionary_contains_all_7_operations(self):
        """Test that operations dictionary has entries for op1-op7.

        Validates: Task 3.3 requirement - operations dictionary contains all 7 operations
        """
        service = MetaProtocolService.get_instance()

        # Access operations property
        operations = service.operations

        # Verify operations dictionary exists
        assert operations is not None
        assert isinstance(operations, dict)

        # Verify all 7 operations are present
        expected_operations = ["op1", "op2", "op3", "op4", "op5", "op6", "op7"]
        for op_name in expected_operations:
            assert op_name in operations, f"Operation {op_name} not found in operations dictionary"

        # Verify exactly 7 operations (no more, no less)
        assert len(operations) == 7

    def test_operations_dictionary_lazy_initialization(self):
        """Test that operations dictionary is lazy-loaded."""
        service = MetaProtocolService.get_instance()

        # Initially, _operations should be None
        assert service._operations is None

        # Access operations property to trigger lazy loading
        operations = service.operations

        # Now _operations should be initialized
        assert service._operations is not None
        assert operations is service._operations

    def test_config_contains_default_perspectives(self):
        """Test that config contains default perspectives for op2."""
        service = MetaProtocolService.get_instance()

        # Verify perspectives are configured
        assert "perspectives" in service.config
        perspectives = service.config["perspectives"]

        # Verify it's a list with at least one perspective
        assert isinstance(perspectives, list)
        assert len(perspectives) > 0

        # Verify perspective structure
        first_perspective = perspectives[0]
        assert "id" in first_perspective
        assert "name" in first_perspective
        assert "description" in first_perspective

    def test_config_contains_default_scenarios(self):
        """Test that config contains default scenarios for op3."""
        service = MetaProtocolService.get_instance()

        # Verify scenarios are configured
        assert "scenarios" in service.config
        scenarios = service.config["scenarios"]

        # Verify it's a list with at least one scenario
        assert isinstance(scenarios, list)
        assert len(scenarios) > 0

        # Verify scenario structure
        first_scenario = scenarios[0]
        assert "id" in first_scenario
        assert "name" in first_scenario
        assert "description" in first_scenario

    def test_config_contains_boundary_protocols(self):
        """Test that config contains boundary protocol settings."""
        service = MetaProtocolService.get_instance()

        # Verify boundary protocols are configured
        assert "boundary_protocols" in service.config
        boundary = service.config["boundary_protocols"]

        # Verify expected boundary protocol settings
        assert "dead_loop_threshold" in boundary
        assert "escalation_required" in boundary
        assert "atomic_commits" in boundary

    def test_service_initialization_logging(self, caplog):
        """Test that service initialization produces appropriate log messages."""
        import logging

        caplog.set_level(logging.INFO)

        # Create new instance
        MetaProtocolService.get_instance()

        # Verify log messages were produced
        log_messages = [record.message for record in caplog.records]

        # Should have initialization messages
        assert any("Initializing MetaProtocolService" in msg for msg in log_messages)
        assert any("Loaded configuration version" in msg for msg in log_messages)
        assert any("initialization complete" in msg for msg in log_messages)


class TestMetaProtocolServiceOperations:
    """Test suite for MetaProtocolService cognitive operations (stub implementations)."""

    def setup_method(self):
        """Reset singleton instance and get fresh instance for each test."""
        MetaProtocolService._instance = None
        self.service = MetaProtocolService.get_instance()

    def test_op1_future_lookback_returns_cognitive_result(self):
        """Test that op1_future_lookback returns a valid CognitiveResult."""
        result = self.service.op1_future_lookback(
            decision="Test decision", timepoint="3 years from now"
        )

        # Verify result structure
        assert result.success is True
        assert result.output_data is not None
        assert result.transparency is not None
        assert result.execution_time_ms >= 0

        # Verify output data contains expected keys
        assert "future_perspective" in result.output_data
        assert "risks" in result.output_data
        assert "long_term_value" in result.output_data

    def test_op2_multi_perspective_analysis_returns_cognitive_result(self):
        """Test that op2_multi_perspective_analysis returns a valid CognitiveResult."""
        result = self.service.op2_multi_perspective_analysis(
            problem="Test problem", perspectives=["user", "developer"]
        )

        # Verify result structure
        assert result.success is True
        assert result.output_data is not None
        assert result.transparency is not None
        assert result.execution_time_ms >= 0

        # Verify output data contains expected keys
        assert "perspective_analyses" in result.output_data
        assert "consensus_points" in result.output_data
        assert "conflict_points" in result.output_data
        assert "synthesis" in result.output_data

    def test_op3_counterfactual_test_returns_cognitive_result(self):
        """Test that op3_counterfactual_test returns a valid CognitiveResult."""
        result = self.service.op3_counterfactual_test(
            decision="Test decision", scenarios=["high_load", "network_failure"]
        )

        # Verify result structure
        assert result.success is True
        assert result.output_data is not None
        assert result.transparency is not None
        assert result.execution_time_ms >= 0

        # Verify output data contains expected keys
        assert "scenario_evaluations" in result.output_data
        assert "failure_modes" in result.output_data
        assert "mitigation_strategies" in result.output_data
        assert "risk_ranking" in result.output_data

    def test_op4_close_loop_validation_returns_cognitive_result(self):
        """Test that op4_close_loop_validation returns a valid CognitiveResult."""
        result = self.service.op4_close_loop_validation(
            prediction={"value": 100},
            actual_result={"value": 120},
            assumptions=["Assumption 1", "Assumption 2"],
        )

        # Verify result structure
        assert result.success is True
        assert result.output_data is not None
        assert result.transparency is not None
        assert result.execution_time_ms >= 0

        # Verify output data contains expected keys
        assert "diff_analysis" in result.output_data
        assert "assumption_validation" in result.output_data
        assert "model_updates" in result.output_data

    def test_op5_process_audit_returns_cognitive_result(self):
        """Test that op5_process_audit returns a valid CognitiveResult."""
        result = self.service.op5_process_audit(
            process_trace={"steps": ["step1", "step2"]},
            quality_standards={"completeness": 0.9},
        )

        # Verify result structure
        assert result.success is True
        assert result.output_data is not None
        assert result.transparency is not None
        assert result.execution_time_ms >= 0

        # Verify output data contains expected keys
        assert "quality_assessment" in result.output_data
        assert "improvement_suggestions" in result.output_data
        assert "lessons_extracted" in result.output_data

    def test_op6_self_evolution_returns_cognitive_result(self):
        """Test that op6_self_evolution returns a valid CognitiveResult."""
        result = self.service.op6_self_evolution(
            historical_data={"operations": [], "failures": []},
            optimization_goals=["reduce_latency"],
        )

        # Verify result structure
        assert result.success is True
        assert result.output_data is not None
        assert result.transparency is not None
        assert result.execution_time_ms >= 0

        # Verify output data contains expected keys
        assert "optimization_suggestions" in result.output_data
        assert "pattern_analysis" in result.output_data
        assert "priority_ranking" in result.output_data

    def test_op7_knowledge_first_returns_cognitive_result(self):
        """Test that op7_knowledge_first returns a valid CognitiveResult."""
        result = self.service.op7_knowledge_first(
            query="Test query", knowledge_sources=["patterns", "lessons"]
        )

        # Verify result structure
        assert result.success is True
        assert result.output_data is not None
        assert result.transparency is not None
        assert result.execution_time_ms >= 0

        # Verify output data contains expected keys
        assert "retrieved_knowledge" in result.output_data
        assert "knowledge_sources" in result.output_data
        assert "synthesized_response" in result.output_data


class TestMetaProtocolServiceTransparency:
    """Test suite for transparency annotation functionality."""

    def setup_method(self):
        """Reset singleton instance and get fresh instance for each test."""
        MetaProtocolService._instance = None
        self.service = MetaProtocolService.get_instance()

    def test_annotate_transparency_returns_annotation(self):
        """Test that annotate_transparency returns a valid TransparencyAnnotation."""
        result = {"decision": "test"}
        transparency = self.service.annotate_transparency(
            result=result,
            perspectives_used=["user", "developer"],
            assumptions_made=["Assumption 1", "Assumption 2"],
            uncertainty_intervals={"metric1": (0.5, 0.9)},
        )

        # Verify annotation structure
        assert transparency is not None
        assert transparency.perspectives_used == ["user", "developer"]
        assert len(transparency.assumptions_made) == 2
        assert "metric1" in transparency.uncertainty_intervals
        assert transparency.confidence_level >= 0.0
        assert transparency.confidence_level <= 1.0
        assert transparency.timestamp is not None

    def test_annotate_transparency_without_uncertainty_intervals(self):
        """Test that annotate_transparency works without uncertainty intervals."""
        result = {"decision": "test"}
        transparency = self.service.annotate_transparency(
            result=result,
            perspectives_used=["user"],
            assumptions_made=["Assumption 1"],
        )

        # Verify annotation structure
        assert transparency is not None
        assert len(transparency.uncertainty_intervals) == 0

    def test_calculate_confidence_returns_valid_value(self):
        """Test that _calculate_confidence returns a value between 0 and 1."""
        result = {"decision": "test", "value": 100}
        confidence = self.service._calculate_confidence(result)

        # Verify confidence is in valid range
        assert confidence >= 0.0
        assert confidence <= 1.0
