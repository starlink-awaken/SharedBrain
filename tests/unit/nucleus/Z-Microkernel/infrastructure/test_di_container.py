from __future__ import annotations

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
# Test Di Container ≡ Test
# 内涵 ≝ {Test, Di, Container}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDiContainer)}
# 功能 ⊢ {Test_Di, Di_Container, Container_Init}
# =============================================================================

"""
Tests for nucleus.Z-Microkernel.infrastructure.di_container

Coverage for the lightweight DI container in infrastructure layer.
"""


import threading

import pytest

from nucleus.Z_Microkernel.infrastructure.di_container import (
    DIContainer,
    get_container,
    register_service,
    register_singleton_service,
    resolve_service,
)

# =============================================================================
# Test Fixtures
# =============================================================================


@pytest.fixture(autouse=True)
def reset_di_container():
    """Reset DIContainer singleton before each test."""
    DIContainer.reset()
    yield
    DIContainer.reset()


# =============================================================================
# Test Classes
# =============================================================================


class MockService:
    """Mock service for testing."""

    def __init__(self, value: str = "default"):
        self.value = value


class AnotherService:
    """Another mock service."""

    def __init__(self):
        self.initialized = True


class FailingFactory:
    """Factory that raises an exception."""

    def __call__(self):
        raise ValueError("Factory failure")


# =============================================================================
# Singleton Pattern Tests
# =============================================================================


class TestDIContainerSingleton:
    """Test singleton pattern implementation."""

    def test_get_instance_returns_same_instance(self):
        """Test get_instance always returns the same instance."""
        instance1 = DIContainer.get_instance()
        instance2 = DIContainer.get_instance()

        assert instance1 is instance2
        assert isinstance(instance1, DIContainer)

    def test_multiple_threads_get_same_instance(self):
        """Test thread-safe singleton creation."""
        instances = []

        def get_instance():
            instances.append(DIContainer.get_instance())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # All instances should be the same
        assert len(set(instances)) == 1
        assert all(isinstance(i, DIContainer) for i in instances)


# =============================================================================
# Registration Tests
# =============================================================================


class TestRegistration:
    """Test service registration."""

    def test_register_direct_instance(self):
        """Test registering a direct instance."""
        container = DIContainer()
        service = MockService("test_value")

        container.register(MockService, service)

        assert container.is_registered(MockService)
        resolved = container.resolve(MockService)
        assert resolved is service
        assert resolved.value == "test_value"

    def test_register_overwrites_existing(self):
        """Test that re-registering overwrites existing registration."""
        container = DIContainer()
        service1 = MockService("first")
        service2 = MockService("second")

        container.register(MockService, service1)
        container.register(MockService, service2)

        resolved = container.resolve(MockService)
        assert resolved is service2
        assert resolved.value == "second"

    def test_register_singleton_factory(self):
        """Test registering a singleton factory."""
        container = DIContainer()
        call_count = 0

        def factory():
            nonlocal call_count
            call_count += 1
            return MockService(f"call_{call_count}")

        container.register_singleton(MockService, factory)

        assert container.is_registered(MockService)

        # First resolve creates instance
        resolved1 = container.resolve(MockService)
        assert call_count == 1
        assert resolved1.value == "call_1"

        # Second resolve returns cached instance
        resolved2 = container.resolve(MockService)
        assert call_count == 1  # No new call
        assert resolved2 is resolved1

    def test_register_singleton_and_direct_coexist(self):
        """Test that singleton factory registration doesn't replace direct registration in registry."""
        container = DIContainer()
        service = MockService("direct")

        container.register(MockService, service)

        def factory():
            return MockService("factory")

        container.register_singleton(MockService, factory)

        # Direct registration takes precedence (checked first in resolve)
        resolved = container.resolve(MockService)
        assert resolved.value == "direct"
        assert resolved is service

        # Both are registered
        stats = container.get_stats()
        assert stats["direct_registrations"] == 1
        assert stats["factory_registrations"] == 1


# =============================================================================
# Resolution Tests
# =============================================================================


class TestResolution:
    """Test service resolution."""

    def test_resolve_direct_instance(self):
        """Test resolving a directly registered instance."""
        container = DIContainer()
        service = MockService()

        container.register(MockService, service)
        resolved = container.resolve(MockService)

        assert resolved is service

    def test_resolve_singleton_factory(self):
        """Test resolving a singleton factory."""
        container = DIContainer()

        container.register_singleton(MockService, lambda: MockService("singleton"))
        resolved = container.resolve(MockService)

        assert isinstance(resolved, MockService)
        assert resolved.value == "singleton"

    def test_resolve_not_registered_raises(self):
        """Test resolving unregistered service raises ValueError."""
        container = DIContainer()

        with pytest.raises(ValueError, match="No registration found for MockService"):
            container.resolve(MockService)

    def test_resolve_factory_failure_raises_runtime_error(self):
        """Test that factory failure raises RuntimeError."""
        container = DIContainer()

        container.register_singleton(MockService, FailingFactory())

        with pytest.raises(RuntimeError, match="Factory failed for MockService"):
            container.resolve(MockService)

    def test_resolve_returns_cached_instance_after_factory_call(self):
        """Test that subsequent resolves return cached instance."""
        container = DIContainer()
        call_count = 0

        def factory():
            nonlocal call_count
            call_count += 1
            return MockService(f"call_{call_count}")

        container.register_singleton(MockService, factory)

        # First resolve
        container.resolve(MockService)
        assert call_count == 1

        # Second resolve - should use cache
        container.resolve(MockService)
        assert call_count == 1  # No increment


# =============================================================================
# is_registered Tests
# =============================================================================


class TestIsRegistered:
    """Test is_registered method."""

    def test_is_registered_returns_true_for_direct(self):
        """Test is_registered returns True for directly registered service."""
        container = DIContainer()
        container.register(MockService, MockService())

        assert container.is_registered(MockService) is True

    def test_is_registered_returns_true_for_factory(self):
        """Test is_registered returns True for factory-registered service."""
        container = DIContainer()
        container.register_singleton(MockService, lambda: MockService())

        assert container.is_registered(MockService) is True

    def test_is_registered_returns_false_when_not_registered(self):
        """Test is_registered returns False for unregistered service."""
        container = DIContainer()

        assert container.is_registered(MockService) is False


# =============================================================================
# get_stats Tests
# =============================================================================


class TestGetStats:
    """Test get_stats method."""

    def test_get_stats_empty_container(self):
        """Test get_stats on empty container."""
        container = DIContainer()
        stats = container.get_stats()

        assert stats["direct_registrations"] == 0
        assert stats["factory_registrations"] == 0
        assert stats["total_registrations"] == 0
        assert stats["registered_types"] == []

    def test_get_stats_with_direct_registration(self):
        """Test get_stats with direct registration."""
        container = DIContainer()
        container.register(MockService, MockService())

        stats = container.get_stats()

        assert stats["direct_registrations"] == 1
        assert stats["factory_registrations"] == 0
        assert stats["total_registrations"] == 1
        assert "MockService" in stats["registered_types"]

    def test_get_stats_with_factory_registration(self):
        """Test get_stats with factory registration."""
        container = DIContainer()
        container.register_singleton(MockService, lambda: MockService())

        stats = container.get_stats()

        assert stats["direct_registrations"] == 0
        assert stats["factory_registrations"] == 1
        assert stats["total_registrations"] == 1
        assert "MockService" in stats["registered_types"]

    def test_get_stats_with_mixed_registrations(self):
        """Test get_stats with both direct and factory registrations."""
        container = DIContainer()
        container.register(MockService, MockService())
        container.register_singleton(AnotherService, lambda: AnotherService())

        stats = container.get_stats()

        assert stats["direct_registrations"] == 1
        assert stats["factory_registrations"] == 1
        assert stats["total_registrations"] == 2
        assert "MockService" in stats["registered_types"]
        assert "AnotherService" in stats["registered_types"]


# =============================================================================
# Reset Tests
# =============================================================================


class TestReset:
    """Test reset class method."""

    def test_reset_clears_all_registrations(self):
        """Test that reset clears all registrations."""
        container = DIContainer.get_instance()
        container.register(MockService, MockService())
        container.register_singleton(AnotherService, lambda: AnotherService())

        # Verify registrations
        assert container.is_registered(MockService)
        assert container.is_registered(AnotherService)

        # Reset
        DIContainer.reset()

        # Get new instance (old one was cleared)
        new_container = DIContainer.get_instance()
        assert new_container is not container
        assert not new_container.is_registered(MockService)
        assert not new_container.is_registered(AnotherService)

    def test_reset_when_no_instance_exists(self):
        """Test reset when no instance exists (should not raise)."""
        # Ensure no instance
        DIContainer.reset()

        # Should not raise
        DIContainer.reset()


# =============================================================================
# Global Convenience Functions Tests
# =============================================================================


class TestGlobalConvenienceFunctions:
    """Test global convenience functions."""

    def test_get_container_returns_singleton(self):
        """Test get_container returns the global singleton."""
        container1 = get_container()
        container2 = get_container()

        assert container1 is container2
        assert isinstance(container1, DIContainer)

    def test_register_service(self):
        """Test register_service convenience function."""
        service = MockService("convenience")

        register_service(MockService, service)

        container = get_container()
        resolved = container.resolve(MockService)
        assert resolved is service

    def test_register_singleton_service(self):
        """Test register_singleton_service convenience function."""
        call_count = 0

        def factory():
            nonlocal call_count
            call_count += 1
            return MockService(f"call_{call_count}")

        register_singleton_service(MockService, factory)

        container = get_container()
        container.resolve(MockService)

        assert call_count == 1

    def test_resolve_service(self):
        """Test resolve_service convenience function."""
        service = MockService("global")

        register_service(MockService, service)
        resolved = resolve_service(MockService)

        assert resolved is service


# =============================================================================
# Thread Safety Tests
# =============================================================================


class TestThreadSafety:
    """Test thread-safe operations."""

    def test_concurrent_registrations(self):
        """Test thread-safe concurrent registrations."""
        container = DIContainer()
        errors = []

        def register_service_thread(service_class):
            try:
                container.register(service_class, service_class())
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [
            threading.Thread(target=register_service_thread, args=(MockService,)) for _ in range(5)
        ]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # Should not have any errors
        assert len(errors) == 0

    def test_concurrent_resolves(self):
        """Test thread-safe concurrent resolves."""
        container = DIContainer()
        container.register_singleton(MockService, lambda: MockService())

        instances = []
        errors = []

        def resolve_thread():
            try:
                instances.append(container.resolve(MockService))
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=resolve_thread) for _ in range(10)]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # All should resolve successfully
        assert len(errors) == 0
        assert len(instances) == 10

        # All should be the same singleton instance
        assert len(set(instances)) == 1
