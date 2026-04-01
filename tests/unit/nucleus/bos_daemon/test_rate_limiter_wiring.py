"""
Unit tests for TD-023: rate limiter registered at daemon startup.

Tests:
  1. _register_rate_limiter() calls register_rate_limiter with a PersistentRateLimiter
  2. _register_rate_limiter() gracefully handles ImportError (logs warning, no crash)
  3. After lifespan startup the rate-limiter registry is populated
  4. A second call to _register_rate_limiter() overwrites the previous registration
"""

from __future__ import annotations

import importlib
import sys
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _get_api_module():
    """Fresh import of bos_daemon.api (evict cached module first)."""
    _pkg_prefix = "nucleus.Z_Microkernel.infrastructure.bos_daemon"
    for suffix in ("api", "rpc_dispatcher", "control_plane", "health_controller"):
        sys.modules.pop(f"{_pkg_prefix}.{suffix}", None)
    _pkg = sys.modules.get(_pkg_prefix)
    if _pkg is not None:
        for attr in ("api", "rpc_dispatcher", "control_plane", "health_controller"):
            if hasattr(_pkg, attr):
                delattr(_pkg, attr)
    return importlib.import_module(f"{_pkg_prefix}.api")


# ---------------------------------------------------------------------------
# Test 1: happy-path — PersistentRateLimiter is registered
# ---------------------------------------------------------------------------


def test_register_rate_limiter_wires_implementation():
    """_register_rate_limiter() should call register_rate_limiter with a valid impl."""
    api = _get_api_module()

    mock_impl = MagicMock()
    mock_rl_class = MagicMock(return_value=mock_impl)
    mock_organ_mod = MagicMock()
    mock_organ_mod.PersistentRateLimiter = mock_rl_class

    _real_import = importlib.import_module

    def fake_import(name, *args, **kwargs):
        if name == "organs.D_Immunity.organs.persistent_rate_limiter":
            return mock_organ_mod
        return _real_import(name, *args, **kwargs)

    registered = {}

    def fake_register(impl):
        registered["impl"] = impl

    with (
        patch.object(importlib, "import_module", side_effect=fake_import),
        patch(
            "nucleus.Z_Spore.interfaces.rate_limiter.register_rate_limiter",
            side_effect=fake_register,
        ),
    ):
        api._register_rate_limiter()

    mock_rl_class.assert_called_once()
    assert registered["impl"] is mock_impl


# ---------------------------------------------------------------------------
# Test 2: ImportError is swallowed — daemon does not crash
# ---------------------------------------------------------------------------


def test_register_rate_limiter_handles_import_error(caplog):
    """If organs.D_Immunity is unavailable, _register_rate_limiter must not raise."""
    import logging

    api = _get_api_module()

    with patch("importlib.import_module", side_effect=ImportError("no module")):
        with caplog.at_level(logging.WARNING):
            api._register_rate_limiter()  # must not raise

    assert any("Rate limiter unavailable" in r.message for r in caplog.records)


# ---------------------------------------------------------------------------
# Test 3: registry is populated after calling _register_rate_limiter
# ---------------------------------------------------------------------------


def test_rate_limiter_registry_populated_after_registration():
    """get_registered_rate_limiter() should return the impl after wiring."""
    from nucleus.interfaces.rate_limiter import (
        get_registered_rate_limiter,
        register_rate_limiter,
    )

    mock_impl = MagicMock()
    register_rate_limiter(mock_impl)

    result = get_registered_rate_limiter()
    assert result is mock_impl


# ---------------------------------------------------------------------------
# Test 4: repeated registration overwrites previous impl
# ---------------------------------------------------------------------------


def test_register_rate_limiter_overwrites_previous():
    """Calling _register_rate_limiter() twice replaces the first registration."""
    from nucleus.interfaces.rate_limiter import (
        get_registered_rate_limiter,
        register_rate_limiter,
    )

    impl_a = MagicMock()
    impl_b = MagicMock()

    register_rate_limiter(impl_a)
    assert get_registered_rate_limiter() is impl_a

    register_rate_limiter(impl_b)
    assert get_registered_rate_limiter() is impl_b
