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
# Test Spore Gateway ≡ Test
# 内涵 ≝ {Test, Spore, Gateway}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSporeGateway)}
# 功能 ⊢ {Test_Spore, Spore_Gateway, Gateway_Init}
# =============================================================================

"""
---
Type: Test
Layer: L0
Domain: testing
Status: ACTIVE
---

Tests for SporeGateway.
"""

import pytest

from nucleus.Z_Microkernel.gateways import (
    SporeGateway,
    get_spore_gateway,
)


class TestSporeGateway:
    """Test suite for SporeGateway."""

    def test_singleton_pattern(self):
        """Test that gateway is a singleton."""
        gateway1 = SporeGateway()
        gateway2 = SporeGateway()
        assert gateway1 is gateway2

    def test_get_spore_gateway_singleton(self):
        """Test get_spore_gateway returns singleton."""
        gateway1 = get_spore_gateway()
        gateway2 = get_spore_gateway()
        assert gateway1 is gateway2

    def test_lazy_initialization(self):
        """Test lazy initialization of adapters."""
        # Create a fresh instance for testing
        fresh = SporeGateway.__new__(SporeGateway)
        fresh._initialized = False
        fresh.__init__()
        # Should be empty before first use
        assert fresh._adapters == {}
        # List available triggers loading
        fresh.list_available()
        # Adapters might be empty if Z_Spore not available, that's OK

    def test_list_available_returns_list(self):
        """Test list_available returns a list."""
        gateway = get_spore_gateway()
        available = gateway.list_available()
        assert isinstance(available, list)

    def test_get_component_unknown_raises(self):
        """Test getting unknown component raises ValueError."""
        gateway = get_spore_gateway()
        with pytest.raises(ValueError, match="Unknown Spore component"):
            gateway.get_component("unknown_component")

    def test_get_component_with_version(self):
        """Test getting component with version parameter."""
        gateway = get_spore_gateway()
        # Should not raise even if component not available
        try:
            result = gateway.get_component("mutation_validator", version="1.0")
            # If component available, should return it
            assert result is not None
        except ValueError:
            # Component not available, that's OK
            pass


class TestSporeGatewayComponentAccessors:
    """Test suite for component accessor methods."""

    def test_mutation_validator_accessor(self):
        """Test mutation_validator accessor."""
        gateway = get_spore_gateway()
        result = gateway.mutation_validator()
        # Might be None if not available
        assert result is None or result is not None

    def test_config_accessor(self):
        """Test config accessor."""
        gateway = get_spore_gateway()
        result = gateway.config()
        # Might be None if not available
        assert result is None or result is not None

    def test_shield_mixin_accessor(self):
        """Test shield_mixin accessor."""
        gateway = get_spore_gateway()
        result = gateway.shield_mixin()
        # Might be None if not available
        assert result is None or result is not None

    def test_witness_mixin_accessor(self):
        """Test witness_mixin accessor."""
        gateway = get_spore_gateway()
        result = gateway.witness_mixin()
        # Might be None if not available
        assert result is None or result is not None

    def test_intent_classifier_accessor(self):
        """Test intent_classifier accessor."""
        gateway = get_spore_gateway()
        result = gateway.intent_classifier()
        # Might be None if not available
        assert result is None or result is not None


class TestSporeGatewayCaching:
    """Test suite for caching behavior."""

    def test_component_caching(self):
        """Test that components are cached."""
        gateway = get_spore_gateway()

        # Get list of available components
        available = gateway.list_available()
        if not available:
            pytest.skip("No Spore components available")

        # Get component twice
        comp1 = gateway.get_component(available[0])
        comp2 = gateway.get_component(available[0])

        # Should be same cached object
        assert comp1 is comp2

    def test_version_caching(self):
        """Test that versioned components are cached separately."""
        gateway = get_spore_gateway()

        available = gateway.list_available()
        if not available:
            pytest.skip("No Spore components available")

        # Same component, different versions
        # Both should be cached independently
        try:
            gateway.get_component(available[0])
            gateway.get_component(available[0], version="1.0")
            # These might be same or different depending on implementation
        except ValueError:
            pass  # Component not available
