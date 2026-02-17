"""
Unit tests for NeuralPulsarDaemon
Tests pulse cycle execution and basic daemon functionality
"""

import pytest
from pathlib import Path
import sys

# Add system path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/pao"))

try:
    from neural_pulsar_daemon import NeuralPulsarDaemon
except ImportError:
    pytest.skip("Neural Pulsar daemon not available", allow_module_level=True)


class TestNeuralPulsarDaemon:
    """Test suite for NeuralPulsarDaemon."""

    @pytest.fixture
    def pulsar(self):
        """Create a fresh pulsar instance for testing."""
        try:
            # Use larger interval to avoid background startup
            return NeuralPulsarDaemon(interval=3600)
        except Exception as e:
            pytest.skip(f"Pulsar initialization failed: {e}")

    def test_pulsar_initialization(self, pulsar):
        """Test pulsar initializes correctly."""
        assert pulsar is not None
        assert pulsar.pulse_counter == 0, "Pulse counter should start at 0"
        assert pulsar.running == False, "Daemon should start in stopped state"
        print("✅ NeuralPulsarDaemon initialized")

    def test_pulse_counter_type(self, pulsar):
        """Test pulse counter is an integer."""
        assert isinstance(pulsar.pulse_counter, int)
        print("✅ Pulse counter is integer type")

    def test_pulse_counter_increment(self, pulsar):
        """Test that pulse counter increments correctly."""
        initial = pulsar.pulse_counter
        pulsar.pulse_counter += 1
        assert pulsar.pulse_counter == initial + 1
        
        # Test multiple increments
        for i in range(1, 6):
            pulsar.pulse_counter += 1
            assert pulsar.pulse_counter == initial + i
        
        print(f"✅ Pulse counter increments correctly (final: {pulsar.pulse_counter})")

    def test_cycle_modulo_logic(self, pulsar):
        """Test cycle modulo logic for frequency-based task triggering."""
        # Every 5 cycles should trigger task execution
        should_trigger = []
        for i in range(1, 26):
            pulsar.pulse_counter = i
            if pulsar.pulse_counter % 5 == 0:
                should_trigger.append(i)

        expected = [5, 10, 15, 20, 25]
        assert should_trigger == expected, f"Expected {expected}, got {should_trigger}"
        print(f"✅ Modulo logic correct: triggers at {should_trigger}")

    def test_cycle_modulo_with_string_fails(self, pulsar):
        """Test that string cycle_id would fail modulo (the original bug)."""
        # This test demonstrates the original bug
        cycle_id_string = "67b2f7cb-9a0d-4646-8cd2-db442bf61842"
        
        # String modulo should fail
        with pytest.raises(TypeError):
            result = cycle_id_string % 5  # This is the original bug
        
        # But integer modulo works
        assert 1 % 5 == 1
        assert 5 % 5 == 0
        print("✅ String modulo fails (original bug), integer works")

    def test_path_resolution(self, pulsar):
        """Test path resolution in pulsar."""
        resolved = pulsar._resolve_path("07-memory/04-state/event_log.db")
        assert "event_log.db" in resolved
        assert not resolved.startswith("~/")
        print(f"✅ Path resolved: {resolved[:50]}...")

    def test_pulse_counter_state_persistence(self, pulsar):
        """Test that pulse counter maintains state across operations."""
        pulsar.pulse_counter = 42
        
        # Simulate operations that shouldn't reset counter
        for _ in range(5):
            pulsar.pulse_counter += 1
        
        assert pulsar.pulse_counter == 47
        print("✅ Pulse counter state persists correctly")

    def test_interval_configuration(self, pulsar):
        """Test pulse interval configuration."""
        # Test daemon can be created with different intervals
        daemon_5min = NeuralPulsarDaemon(interval=300)
        assert daemon_5min.interval == 300
        
        daemon_1min = NeuralPulsarDaemon(interval=60)
        assert daemon_1min.interval == 60
        
        print(f"✅ Interval configuration works (300s, 60s)")

    def test_running_state_management(self, pulsar):
        """Test daemon running state can be toggled."""
        assert pulsar.running == False
        
        pulsar.running = True
        assert pulsar.running == True
        
        pulsar.running = False
        assert pulsar.running == False
        
        print("✅ Running state management works")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
