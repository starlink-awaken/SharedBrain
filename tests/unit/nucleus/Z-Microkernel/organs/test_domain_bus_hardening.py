"""
---
Type: Test
Status: ACTIVE
Version: 0.1.0
Owner: '@Copilot'
Layer: Z-Microkernel
Summary: DomainBus hardening tests — malformed BOS-URI targets, unknown domains,
         invalid methods, and input edge cases for call()
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Domain Bus Hardening ≡ Test
# 内涵 ≝ {Test, Domain, Bus, Hardening}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDomainBusHardening)}
# 功能 ⊢ {Test_Domain, Domain_Bus, Bus_Init}
# =============================================================================


import pytest

from nucleus.Z_Microkernel.organs.domain.domain_bus import DomainBus

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def bus():
    b = DomainBus(max_workers=4, default_timeout=5.0)
    yield b
    b.shutdown()


# ---------------------------------------------------------------------------
# 1. call() with unknown domain raises KeyError
# ---------------------------------------------------------------------------


def test_call_unknown_domain_raises_key_error(bus: DomainBus) -> None:
    """Calling an unregistered BOS-URI target must raise KeyError immediately."""
    with pytest.raises(KeyError, match="bos://memory/nonexistent"):
        bus.call("bos://memory/nonexistent", "read", {})


# ---------------------------------------------------------------------------
# 2. call() with known domain but unknown method raises KeyError
# ---------------------------------------------------------------------------


def test_call_known_target_unknown_method_raises_key_error(bus: DomainBus) -> None:
    """Registering a target but calling an absent method must raise KeyError."""
    bus.register_rpc_handler("bos://tool/git", "commit", lambda p: {"ok": True})
    with pytest.raises(KeyError):
        bus.call("bos://tool/git", "nonexistent_method", {})


# ---------------------------------------------------------------------------
# 3. Malformed BOS-URI (empty string target) raises KeyError
# ---------------------------------------------------------------------------


def test_call_empty_target_raises_key_error(bus: DomainBus) -> None:
    """An empty string target has no registered handlers — must raise KeyError."""
    with pytest.raises(KeyError):
        bus.call("", "read", {})


# ---------------------------------------------------------------------------
# 4. Malformed BOS-URI (None-like string) raises KeyError
# ---------------------------------------------------------------------------


def test_call_whitespace_target_raises_key_error(bus: DomainBus) -> None:
    """A whitespace-only target has no registered handlers — must raise KeyError."""
    with pytest.raises(KeyError):
        bus.call("   ", "read", {})


# ---------------------------------------------------------------------------
# 5. register_rpc_handler with non-callable raises TypeError
# ---------------------------------------------------------------------------


def test_register_non_callable_handler_raises_type_error(bus: DomainBus) -> None:
    """Registering a non-callable as an RPC handler must raise TypeError."""
    with pytest.raises(TypeError):
        bus.register_rpc_handler("bos://memory/facts", "store", "not_a_function")  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# 6. call() with valid BOS-URI target + method returns handler result
# ---------------------------------------------------------------------------


def test_call_valid_bos_uri_returns_result(bus: DomainBus) -> None:
    """A registered BOS-URI handler must be invoked and its result returned."""
    expected = {"data": "hello"}
    bus.register_rpc_handler("bos://memory/ltm", "read", lambda p: expected)
    result = bus.call("bos://memory/ltm", "read", {"key": "x"})
    assert result == expected


# ---------------------------------------------------------------------------
# 7. call() timeout raises TimeoutError
# ---------------------------------------------------------------------------


def test_call_slow_handler_raises_timeout_error(bus: DomainBus) -> None:
    """A handler that blocks longer than the timeout must raise TimeoutError."""
    import time

    def slow_handler(p: dict):
        time.sleep(2)
        return {}

    bus.register_rpc_handler("bos://execution/slow", "run", slow_handler)
    with pytest.raises(TimeoutError):
        bus.call("bos://execution/slow", "run", {}, timeout=0.05)


# ---------------------------------------------------------------------------
# 8. Handler exception is wrapped in RuntimeError
# ---------------------------------------------------------------------------


def test_call_handler_exception_wrapped_in_runtime_error(bus: DomainBus) -> None:
    """If the RPC handler raises, call() must wrap it in RuntimeError."""

    def exploding_handler(p: dict):
        raise ValueError("boom")

    bus.register_rpc_handler("bos://tool/explode", "trigger", exploding_handler)
    with pytest.raises(RuntimeError, match="boom"):
        bus.call("bos://tool/explode", "trigger", {})


# ---------------------------------------------------------------------------
# 9. Multiple BOS-URI handlers coexist without interference
# ---------------------------------------------------------------------------


def test_multiple_bos_uri_handlers_coexist(bus: DomainBus) -> None:
    """Two different BOS-URI targets must dispatch independently."""
    bus.register_rpc_handler("bos://memory/wm", "get", lambda p: {"src": "wm"})
    bus.register_rpc_handler("bos://memory/ltm", "get", lambda p: {"src": "ltm"})

    wm_result = bus.call("bos://memory/wm", "get", {})
    ltm_result = bus.call("bos://memory/ltm", "get", {})

    assert wm_result == {"src": "wm"}
    assert ltm_result == {"src": "ltm"}


# ---------------------------------------------------------------------------
# 10. BOS-URI with special chars is rejected gracefully (no crash)
# ---------------------------------------------------------------------------


def test_call_bos_uri_special_chars_raises_key_error(bus: DomainBus) -> None:
    """A BOS-URI containing path-traversal chars must not crash the bus."""
    with pytest.raises(KeyError):
        bus.call("bos://../../etc/passwd", "read", {})
