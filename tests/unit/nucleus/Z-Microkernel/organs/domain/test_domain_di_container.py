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
# Test Domain Di Container ≡ Test
# 内涵 ≝ {Test, Domain, Di, Container}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDomainDiContainer)}
# 功能 ⊢ {Test_Domain, Domain_Di, Di_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

import threading

import pytest

from nucleus.Z_Microkernel.organs.domain.di_container import DIContainer, Lifecycle


class CustomDisposeError(Exception):
    """Custom disposal failure that should not be swallowed."""


class _DisposableService:
    def __init__(self, error: Exception | None = None) -> None:
        self._error = error
        self.dispose_calls = 0

    def dispose(self) -> None:
        self.dispose_calls += 1
        if self._error is not None:
            raise self._error


class _TrackingLock:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self.depth = 0

    def __enter__(self) -> _TrackingLock:
        self._lock.acquire()
        self.depth += 1
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.depth -= 1
        self._lock.release()

    def is_held(self) -> bool:
        return self.depth > 0


class _LockAwareScopeMap(dict[str, dict[str, _DisposableService]]):
    def __init__(self, lock: _TrackingLock, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._lock = lock

    def _assert_locked(self) -> None:
        if not self._lock.is_held():
            raise RuntimeError("scope map accessed without container lock")

    def __contains__(self, key: object) -> bool:
        self._assert_locked()
        return super().__contains__(key)

    def __getitem__(self, key: str) -> dict[str, _DisposableService]:
        self._assert_locked()
        return super().__getitem__(key)

    def __delitem__(self, key: str) -> None:
        self._assert_locked()
        super().__delitem__(key)


def test_dispose_tolerates_supported_singleton_cleanup_failures_and_clears_state() -> None:
    container = DIContainer()
    failing_singleton = _DisposableService(RuntimeError("singleton dispose failed"))
    healthy_singleton = _DisposableService()

    container.register("failing-singleton", failing_singleton, Lifecycle.SINGLETON)
    container.register("healthy-singleton", healthy_singleton, Lifecycle.SINGLETON)

    container.dispose()

    assert failing_singleton.dispose_calls == 1
    assert healthy_singleton.dispose_calls == 1
    assert container._singletons == {}
    assert container._scoped_services == {}
    assert container._services == {}
    assert container._lifecycle == {}
    assert container._disposed is True


def test_dispose_tolerates_supported_scoped_cleanup_failures_and_clears_state() -> None:
    container = DIContainer()
    failing_scoped = _DisposableService(RuntimeError("scoped dispose failed"))
    healthy_scoped = _DisposableService()
    lifecycle = container.lifecycle("request")

    container.register("failing-scoped", lambda: failing_scoped, Lifecycle.SCOPED)
    container.register("healthy-scoped", lambda: healthy_scoped, Lifecycle.SCOPED)

    lifecycle.__enter__()
    lifecycle.resolve("failing-scoped")
    lifecycle.resolve("healthy-scoped")

    container.dispose()

    assert failing_scoped.dispose_calls == 1
    assert healthy_scoped.dispose_calls == 1
    assert container._singletons == {}
    assert container._scoped_services == {}
    assert container._services == {}
    assert container._lifecycle == {}
    assert container._disposed is True


def test_unregister_tolerates_supported_singleton_cleanup_failures_and_removes_service() -> None:
    container = DIContainer()
    failing_singleton = _DisposableService(RuntimeError("singleton dispose failed"))

    container.register("singleton", failing_singleton, Lifecycle.SINGLETON)

    assert container.unregister("singleton") is True
    assert failing_singleton.dispose_calls == 1
    assert container.is_registered("singleton") is False
    assert "singleton" not in container._singletons
    assert "singleton" not in container._lifecycle


def test_scoped_manager_exit_tolerates_supported_cleanup_failures_and_restores_scope() -> None:
    container = DIContainer()
    failing_scoped = _DisposableService(RuntimeError("scoped dispose failed"))
    healthy_scoped = _DisposableService()
    container._current_scope = "outer"
    lifecycle = container.lifecycle("request")

    container.register("failing-scoped", lambda: failing_scoped, Lifecycle.SCOPED)
    container.register("healthy-scoped", lambda: healthy_scoped, Lifecycle.SCOPED)

    lifecycle.__enter__()
    lifecycle.resolve("failing-scoped")
    lifecycle.resolve("healthy-scoped")
    lifecycle.__exit__(None, None, None)

    assert failing_scoped.dispose_calls == 1
    assert healthy_scoped.dispose_calls == 1
    assert "request" not in container._scoped_services
    assert container._current_scope == "outer"


def test_dispose_propagates_unsupported_custom_cleanup_failures() -> None:
    container = DIContainer()
    failing_singleton = _DisposableService(CustomDisposeError("unsupported dispose failed"))
    healthy_singleton = _DisposableService()
    failing_scoped = _DisposableService(CustomDisposeError("unsupported scoped dispose failed"))
    healthy_scoped = _DisposableService()

    container.register("singleton", failing_singleton, Lifecycle.SINGLETON)
    container.register("healthy-singleton", healthy_singleton, Lifecycle.SINGLETON)
    container.register("failing-scoped", lambda: failing_scoped, Lifecycle.SCOPED)
    container.register("healthy-scoped", lambda: healthy_scoped, Lifecycle.SCOPED)
    lifecycle = container.lifecycle("request")
    lifecycle.__enter__()
    lifecycle.resolve("failing-scoped")
    lifecycle.resolve("healthy-scoped")

    with pytest.raises(CustomDisposeError, match="unsupported dispose failed"):
        container.dispose()

    assert failing_singleton.dispose_calls == 1
    assert healthy_singleton.dispose_calls == 1
    assert failing_scoped.dispose_calls == 1
    assert healthy_scoped.dispose_calls == 1
    assert container._singletons == {}
    assert container._scoped_services == {}
    assert container._services == {}
    assert container._lifecycle == {}
    assert container._disposed is True


def test_unregister_propagates_unsupported_custom_cleanup_failures_after_removing_service() -> None:
    container = DIContainer()
    failing_singleton = _DisposableService(
        CustomDisposeError("unsupported unregister dispose failed")
    )

    container.register("singleton", failing_singleton, Lifecycle.SINGLETON)

    with pytest.raises(CustomDisposeError, match="unsupported unregister dispose failed"):
        container.unregister("singleton")

    assert failing_singleton.dispose_calls == 1
    assert container.is_registered("singleton") is False
    assert "singleton" not in container._singletons
    assert "singleton" not in container._lifecycle


def test_scoped_manager_exit_propagates_unsupported_custom_cleanup_failures_after_restoring_scope() -> (
    None
):
    container = DIContainer()
    failing_scoped = _DisposableService(
        CustomDisposeError("unsupported scoped exit dispose failed")
    )
    healthy_scoped = _DisposableService()
    container._current_scope = "outer"
    lifecycle = container.lifecycle("request")

    container.register("failing-scoped", lambda: failing_scoped, Lifecycle.SCOPED)
    container.register("healthy-scoped", lambda: healthy_scoped, Lifecycle.SCOPED)

    lifecycle.__enter__()
    lifecycle.resolve("failing-scoped")
    lifecycle.resolve("healthy-scoped")

    with pytest.raises(CustomDisposeError, match="unsupported scoped exit dispose failed"):
        lifecycle.__exit__(None, None, None)

    assert failing_scoped.dispose_calls == 1
    assert healthy_scoped.dispose_calls == 1
    assert "request" not in container._scoped_services
    assert container._current_scope == "outer"


def test_scoped_manager_exit_accesses_scope_state_under_container_lock() -> None:
    container = DIContainer()
    tracking_lock = _TrackingLock()
    scoped_service = _DisposableService()
    lifecycle = container.lifecycle("request")

    container._lock = tracking_lock
    container.register("scoped", lambda: scoped_service, Lifecycle.SCOPED)
    lifecycle.__enter__()
    lifecycle.resolve("scoped")
    container._scoped_services = _LockAwareScopeMap(
        tracking_lock,
        container._scoped_services,
    )

    lifecycle.__exit__(None, None, None)

    assert scoped_service.dispose_calls == 1
    assert dict(container._scoped_services) == {}
