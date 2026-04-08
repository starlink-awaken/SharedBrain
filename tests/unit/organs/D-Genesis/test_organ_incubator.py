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
# Test Organ Incubator ≡ Test
# 内涵 ≝ {Test, Organ, Incubator}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestOrganIncubator)}
# 功能 ⊢ {Test_Organ, Organ_Incubator, Incubator_Init}
# =============================================================================

"""
Unit tests for OrganIncubator — D-Genesis lifecycle engine.

Tests follow the AAA (Arrange / Act / Assert) pattern and use only the
standard library + pytest so they run without any external dependencies.
"""

import builtins
import importlib
import sys

import pytest

from organs.D_Genesis.organs.organ_incubator import OrganDescriptor, OrganIncubator, OrganState

# ---------------------------------------------------------------------------
# Test fixtures / helper stubs
# ---------------------------------------------------------------------------


class _SimpleOrgan:
    """Minimal organ stub: no lifecycle hooks."""

    def __init__(self, name: str = "simple") -> None:
        self.name = name


class _HookedOrgan:
    """Organ stub with initialize / stop / dispose / describe hooks."""

    def __init__(self) -> None:
        self.initialized = False
        self.stopped = False
        self.disposed = False

    def initialize(self) -> None:
        self.initialized = True

    def stop(self) -> None:
        self.stopped = True

    def dispose(self) -> None:
        self.disposed = True

    def describe(self) -> str:
        return "HookedOrgan running"

    def validate_internal_state(self) -> bool:
        return True


class _BrokenOrgan:
    """Organ whose constructor always raises."""

    def __init__(self) -> None:
        raise RuntimeError("construction failed")


class _BrokenDisposeOrgan:
    """Organ whose dispose() raises."""

    def dispose(self) -> None:
        raise RuntimeError("disposal failed")


@pytest.fixture()
def incubator() -> OrganIncubator:
    return OrganIncubator()


def test_import_fails_fast_without_base_membrane(monkeypatch: pytest.MonkeyPatch) -> None:
    module_name = "organs.D_Genesis.organs.organ_incubator"
    base_module = "nucleus.Z_Microkernel.organs.base_membrane"
    original_import = builtins.__import__

    def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == base_module:
            raise ModuleNotFoundError("simulated missing BaseMembrane")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.delitem(sys.modules, module_name, raising=False)
    monkeypatch.delitem(sys.modules, base_module, raising=False)
    monkeypatch.setattr(builtins, "__import__", guarded_import)

    with pytest.raises(ModuleNotFoundError, match="simulated missing BaseMembrane"):
        importlib.import_module(module_name)


# ---------------------------------------------------------------------------
# 1. register
# ---------------------------------------------------------------------------


def test_register_organ_class(incubator: OrganIncubator) -> None:
    """Registering a class returns a REGISTERED descriptor."""
    desc = incubator.register("simple", _SimpleOrgan, metadata={"version": "1.0"})

    assert isinstance(desc, OrganDescriptor)
    assert desc.organ_id == "simple"
    assert desc.organ_class is _SimpleOrgan
    assert desc.state == OrganState.REGISTERED
    assert desc.metadata["version"] == "1.0"
    assert desc.instance is None


def test_register_duplicate_raises(incubator: OrganIncubator) -> None:
    """Registering the same organ_id twice raises ValueError."""
    incubator.register("dup", _SimpleOrgan)
    with pytest.raises(ValueError, match="already registered"):
        incubator.register("dup", _SimpleOrgan)


def test_register_non_class_raises(incubator: OrganIncubator) -> None:
    """Registering a non-class raises TypeError."""
    with pytest.raises(TypeError):
        incubator.register("bad", "not_a_class")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# 2. incubate
# ---------------------------------------------------------------------------


def test_incubate_creates_instance(incubator: OrganIncubator) -> None:
    """incubate() creates and returns a live instance."""
    incubator.register("simple", _SimpleOrgan)
    instance = incubator.incubate("simple", name="test")

    assert isinstance(instance, _SimpleOrgan)
    assert instance.name == "test"


def test_incubate_unknown_organ_returns_none(incubator: OrganIncubator) -> None:
    """incubate() returns None for an unregistered organ_id."""
    result = incubator.incubate("ghost")
    assert result is None


def test_incubate_calls_initialize_hook(incubator: OrganIncubator) -> None:
    """incubate() calls initialize() if the organ exposes it."""
    incubator.register("hooked", _HookedOrgan)
    instance = incubator.incubate("hooked")

    assert isinstance(instance, _HookedOrgan)
    assert instance.initialized is True


def test_incubate_broken_organ_returns_none_and_fails(incubator: OrganIncubator) -> None:
    """incubate() returns None and sets state to FAILED when constructor raises."""
    incubator.register("broken", _BrokenOrgan)
    result = incubator.incubate("broken")

    assert result is None
    assert incubator.get_status("broken") == OrganState.FAILED


# ---------------------------------------------------------------------------
# 3. get_status
# ---------------------------------------------------------------------------


def test_get_status_registered(incubator: OrganIncubator) -> None:
    """get_status() returns REGISTERED for a freshly registered organ."""
    incubator.register("s", _SimpleOrgan)
    assert incubator.get_status("s") == OrganState.REGISTERED


def test_get_status_running_after_incubate(incubator: OrganIncubator) -> None:
    """get_status() returns RUNNING after a successful incubate()."""
    incubator.register("r", _SimpleOrgan)
    incubator.incubate("r")
    assert incubator.get_status("r") == OrganState.RUNNING


def test_get_status_unknown_returns_none(incubator: OrganIncubator) -> None:
    """get_status() returns None for an unregistered organ_id."""
    assert incubator.get_status("nobody") is None


# ---------------------------------------------------------------------------
# 4. list_organs
# ---------------------------------------------------------------------------


def test_list_organs_returns_all(incubator: OrganIncubator) -> None:
    """list_organs() returns one entry per registered organ."""
    incubator.register("a", _SimpleOrgan)
    incubator.register("b", _HookedOrgan)

    organs = incubator.list_organs()
    ids = {o["organ_id"] for o in organs}

    assert ids == {"a", "b"}


def test_list_organs_empty(incubator: OrganIncubator) -> None:
    """list_organs() returns an empty list when nothing is registered."""
    assert incubator.list_organs() == []


def test_list_organs_serialisable(incubator: OrganIncubator) -> None:
    """Each entry in list_organs() is a plain dict (JSON-serialisable types)."""
    incubator.register("x", _SimpleOrgan, metadata={"key": "val"})
    entry = incubator.list_organs()[0]

    assert isinstance(entry, dict)
    assert entry["organ_class"] == "_SimpleOrgan"
    assert entry["state"] == OrganState.REGISTERED.value


# ---------------------------------------------------------------------------
# 5. dispose
# ---------------------------------------------------------------------------


def test_dispose_changes_state(incubator: OrganIncubator) -> None:
    """dispose() transitions a RUNNING organ to DISPOSED."""
    incubator.register("d", _HookedOrgan)
    instance: _HookedOrgan = incubator.incubate("d")  # type: ignore[assignment]

    ok = incubator.dispose("d")

    assert ok is True
    assert incubator.get_status("d") == OrganState.DISPOSED
    assert instance.stopped is True
    assert instance.disposed is True


def test_dispose_idempotent(incubator: OrganIncubator) -> None:
    """Calling dispose() twice does not raise and returns True both times."""
    incubator.register("idem", _SimpleOrgan)
    incubator.incubate("idem")
    assert incubator.dispose("idem") is True
    assert incubator.dispose("idem") is True


def test_dispose_unknown_returns_false(incubator: OrganIncubator) -> None:
    """dispose() returns False for an unregistered organ_id."""
    assert incubator.dispose("nobody") is False


def test_dispose_broken_sets_failed(incubator: OrganIncubator) -> None:
    """dispose() sets FAILED state when the organ's dispose() raises."""
    incubator.register("bd", _BrokenDisposeOrgan)
    incubator.incubate("bd")
    ok = incubator.dispose("bd")

    assert ok is False
    assert incubator.get_status("bd") == OrganState.FAILED


# ---------------------------------------------------------------------------
# 6. health_check
# ---------------------------------------------------------------------------


def test_health_check_running_organ(incubator: OrganIncubator) -> None:
    """health_check() on a RUNNING organ reports healthy=True."""
    incubator.register("hc", _HookedOrgan)
    incubator.incubate("hc")

    result = incubator.health_check("hc")

    assert result["healthy"] is True
    assert result["state"] == OrganState.RUNNING.value
    assert "describe()" in result["details"]


def test_health_check_not_running(incubator: OrganIncubator) -> None:
    """health_check() on a REGISTERED organ reports healthy=False."""
    incubator.register("nr", _SimpleOrgan)

    result = incubator.health_check("nr")

    assert result["healthy"] is False
    assert result["state"] == OrganState.REGISTERED.value


def test_health_check_unknown_organ(incubator: OrganIncubator) -> None:
    """health_check() on an unknown organ reports healthy=False."""
    result = incubator.health_check("unknown")

    assert result["healthy"] is False
    assert result["state"] is None


def test_health_check_validate_internal_state(incubator: OrganIncubator) -> None:
    """health_check() invokes validate_internal_state() when present."""
    incubator.register("vis", _HookedOrgan)
    incubator.incubate("vis")

    result = incubator.health_check("vis")

    assert "validate_internal_state()" in result["details"]
    assert result["healthy"] is True


@pytest.mark.parametrize(
    ("hook_name", "error_type", "message", "expected_fragment"),
    [
        (
            "describe",
            RuntimeError,
            "describe runtime failure",
            "describe() raised describe runtime failure",
        ),
        (
            "describe",
            ValueError,
            "describe value failure",
            "describe() raised describe value failure",
        ),
        (
            "validate_internal_state",
            TypeError,
            "validate type failure",
            "validate_internal_state() raised validate type failure",
        ),
    ],
)
def test_health_check_preserves_healthy_running_status_for_supported_optional_hook_errors(
    incubator: OrganIncubator,
    hook_name: str,
    error_type: type[Exception],
    message: str,
    expected_fragment: str,
) -> None:
    """Supported optional hook failures are recorded without flipping health to false."""

    class _OptionalHookFailureOrgan:
        def describe(self) -> str:
            if hook_name == "describe":
                raise error_type(message)
            return "HookedOrgan running"

        def validate_internal_state(self) -> bool:
            if hook_name == "validate_internal_state":
                raise error_type(message)
            return True

    incubator.register("optional-hook-failure", _OptionalHookFailureOrgan)
    incubator.incubate("optional-hook-failure")

    result = incubator.health_check("optional-hook-failure")

    assert result["healthy"] is True
    assert result["state"] == OrganState.RUNNING.value
    assert expected_fragment in result["details"]


@pytest.mark.parametrize("hook_name", ["describe", "validate_internal_state"])
def test_health_check_propagates_unsupported_optional_hook_exceptions(
    incubator: OrganIncubator,
    hook_name: str,
) -> None:
    """Unsupported optional hook exceptions must escape health_check()."""

    class UnsupportedHealthHookError(Exception):
        pass

    class _UnsupportedHookFailureOrgan:
        def describe(self) -> str:
            if hook_name == "describe":
                raise UnsupportedHealthHookError("unsupported describe failure")
            return "HookedOrgan running"

        def validate_internal_state(self) -> bool:
            if hook_name == "validate_internal_state":
                raise UnsupportedHealthHookError("unsupported validation failure")
            return True

    incubator.register("unsupported-hook-failure", _UnsupportedHookFailureOrgan)
    incubator.incubate("unsupported-hook-failure")

    with pytest.raises(UnsupportedHealthHookError):
        incubator.health_check("unsupported-hook-failure")
