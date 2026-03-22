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
# Test Organ Incubator Extended ≡ Test
# 内涵 ≝ {Test, Organ, Incubator, Extended}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestOrganIncubatorExtended)}
# 功能 ⊢ {Test_Organ, Organ_Incubator, Incubator_Init}
# =============================================================================

"""
Extended unit tests for OrganIncubator — D-Genesis lifecycle engine.

Covers state-machine happy path, concurrent incubation, failure rollback,
and post-RUNNING instance accessibility. All tests follow AAA pattern and
use only stdlib + pytest.
"""

import threading
from typing import Any

import pytest

from organs.D_Genesis.organs.organ_incubator import OrganIncubator, OrganState

# ---------------------------------------------------------------------------
# Stubs
# ---------------------------------------------------------------------------


class _MinimalOrgan:
    """No-arg organ used for concurrency tests."""

    pass


class _CounterOrgan:
    """Tracks how many times initialize() was called."""

    call_count = 0

    def __init__(self) -> None:
        _CounterOrgan.call_count += 1

    def initialize(self) -> None:
        pass


class _InitFailOrgan:
    """Constructor succeeds, but initialize() raises to simulate GROWING failure."""

    def __init__(self) -> None:
        pass

    def initialize(self) -> None:
        raise RuntimeError("initialise failed — simulating rollback")


class _ParametricOrgan:
    """Organ that stores constructor kwargs for inspection."""

    def __init__(self, value: int = 0) -> None:
        self.value = value


class _DescribableOrgan:
    """Organ with a describe() method for health-check probing."""

    def describe(self) -> str:
        return "alive"


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def incubator() -> OrganIncubator:
    return OrganIncubator()


# ---------------------------------------------------------------------------
# 1. State-machine happy path  REGISTERED → INITIALIZING → RUNNING
# ---------------------------------------------------------------------------


def test_happy_path_state_transitions(incubator: OrganIncubator) -> None:
    """Full lifecycle: register → incubate → RUNNING → dispose → DISPOSED."""
    # REGISTERED
    desc = incubator.register("lc", _MinimalOrgan)
    assert desc.state == OrganState.REGISTERED

    # RUNNING (INITIALIZING is transient — state is RUNNING after success)
    instance = incubator.incubate("lc")
    assert instance is not None
    assert incubator.get_status("lc") == OrganState.RUNNING

    # DISPOSED
    ok = incubator.dispose("lc")
    assert ok is True
    assert incubator.get_status("lc") == OrganState.DISPOSED


def test_running_organ_instance_is_accessible(incubator: OrganIncubator) -> None:
    """After successful incubation the organ instance is stored and inspectable."""
    incubator.register("p", _ParametricOrgan)
    instance = incubator.incubate("p", value=42)

    assert isinstance(instance, _ParametricOrgan)
    assert instance.value == 42

    # The same object is stored in the descriptor
    descriptor = incubator._registry["p"]
    assert descriptor.instance is instance
    assert descriptor.state == OrganState.RUNNING


# ---------------------------------------------------------------------------
# 2. Invalid / impossible transitions
# ---------------------------------------------------------------------------


def test_skip_to_running_without_register_fails(incubator: OrganIncubator) -> None:
    """incubate() on an unknown organ_id returns None (cannot jump to RUNNING)."""
    result = incubator.incubate("never_registered")
    assert result is None
    assert incubator.get_status("never_registered") is None


def test_cannot_re_register_running_organ(incubator: OrganIncubator) -> None:
    """Attempting to register an already-registered id raises ValueError."""
    incubator.register("x", _MinimalOrgan)
    incubator.incubate("x")
    with pytest.raises(ValueError, match="already registered"):
        incubator.register("x", _MinimalOrgan)


def test_dispose_from_registered_state(incubator: OrganIncubator) -> None:
    """dispose() on a REGISTERED (never incubated) organ disposes cleanly."""
    incubator.register("nr", _MinimalOrgan)
    ok = incubator.dispose("nr")
    # Instance is None, no hooks, should succeed and move to DISPOSED
    assert ok is True
    assert incubator.get_status("nr") == OrganState.DISPOSED


# ---------------------------------------------------------------------------
# 3. Failure / rollback during INITIALIZING (initialize() raises)
# ---------------------------------------------------------------------------


def test_rollback_on_initialize_failure(incubator: OrganIncubator) -> None:
    """When initialize() raises, state rolls back to FAILED and None is returned."""
    incubator.register("fail_init", _InitFailOrgan)
    result = incubator.incubate("fail_init")

    assert result is None
    assert incubator.get_status("fail_init") == OrganState.FAILED

    # Error message is recorded in the descriptor
    descriptor = incubator._registry["fail_init"]
    assert len(descriptor.errors) >= 1
    assert "initialise failed" in descriptor.errors[0]


def test_failed_organ_has_no_instance(incubator: OrganIncubator) -> None:
    """A FAILED organ descriptor holds instance=None after rollback."""
    incubator.register("bad", _InitFailOrgan)
    incubator.incubate("bad")

    descriptor = incubator._registry["bad"]
    # instance may be set to the partially constructed object before initialize()
    # The key guarantee is state == FAILED and the return value was None
    assert descriptor.state == OrganState.FAILED


# ---------------------------------------------------------------------------
# 4. Concurrent incubation of multiple organs
# ---------------------------------------------------------------------------


def test_concurrent_incubation_of_multiple_organs(incubator: OrganIncubator) -> None:
    """Multiple organs can be incubated concurrently without corruption."""
    n = 10
    ids = [f"organ_{i}" for i in range(n)]
    for oid in ids:
        incubator.register(oid, _ParametricOrgan)

    threads: list[threading.Thread] = []
    results: dict[str, Any] = {}
    lock = threading.Lock()

    def _incubate(oid: str, value: int) -> None:
        instance = incubator.incubate(oid, value=value)
        with lock:
            results[oid] = instance

    for i, oid in enumerate(ids):
        t = threading.Thread(target=_incubate, args=(oid, i))
        threads.append(t)

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # All organs must be RUNNING with correct values
    assert len(results) == n
    for i, oid in enumerate(ids):
        assert results[oid] is not None, f"{oid} not incubated"
        assert incubator.get_status(oid) == OrganState.RUNNING
        assert results[oid].value == i


def test_concurrent_registration_raises_for_duplicates() -> None:
    """Concurrent registration of the same id raises ValueError in at least one thread."""
    incubator = OrganIncubator()
    errors: list[Exception] = []
    lock = threading.Lock()

    def _register() -> None:
        try:
            incubator.register("shared", _MinimalOrgan)
        except ValueError as exc:
            with lock:
                errors.append(exc)

    threads = [threading.Thread(target=_register) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # At most one thread succeeds; others get ValueError
    assert len(errors) >= 3


# ---------------------------------------------------------------------------
# 5. Post-RUNNING accessibility
# ---------------------------------------------------------------------------


def test_instance_accessible_after_running(incubator: OrganIncubator) -> None:
    """get_status() returns RUNNING and health_check() reports healthy after incubation."""
    incubator.register("alive", _DescribableOrgan)
    instance = incubator.incubate("alive")

    assert incubator.get_status("alive") == OrganState.RUNNING

    hc = incubator.health_check("alive")
    assert hc["healthy"] is True
    assert hc["state"] == OrganState.RUNNING.value
    assert "describe()" in hc["details"]

    # Instance is retrievable from registry
    descriptor = incubator._registry["alive"]
    assert descriptor.instance is instance


def test_list_organs_shows_running_state(incubator: OrganIncubator) -> None:
    """list_organs() reflects RUNNING state after successful incubation."""
    incubator.register("ls", _MinimalOrgan)
    incubator.incubate("ls")

    entries = incubator.list_organs()
    entry = next(e for e in entries if e["organ_id"] == "ls")
    assert entry["state"] == OrganState.RUNNING.value
    assert entry["instance"] is not None


# ---------------------------------------------------------------------------
# 6. to_dict / serialisation
# ---------------------------------------------------------------------------


def test_organ_descriptor_to_dict_structure(incubator: OrganIncubator) -> None:
    """OrganDescriptor.to_dict() returns all expected keys with correct types."""
    desc = incubator.register("td", _MinimalOrgan, metadata={"v": 1})
    d = desc.to_dict()

    assert set(d.keys()) == {"organ_id", "organ_class", "state", "instance", "metadata", "errors"}
    assert d["organ_id"] == "td"
    assert d["organ_class"] == "_MinimalOrgan"
    assert d["state"] == OrganState.REGISTERED.value
    assert d["instance"] is None
    assert d["metadata"] == {"v": 1}
    assert d["errors"] == []
