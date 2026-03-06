"""
Unit tests for nucleus/Z-Spore/engine/uri_router.py and ils_engine.py

Covers: URIRouter import/proxy, Router singleton, and ILS engine initialization
with default/custom plugins.
"""

import os
import sys
from pathlib import Path
from unittest.mock import MagicMock

# --- B-OS 神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Spore/engine"))


# ===========================================================================
# URI Router tests
# ===========================================================================

def test_uri_router_module_importable():
    """uri_router module should import without errors."""
    import uri_router  # noqa: F401


def test_uri_router_exports_symbols():
    """uri_router should export URIRouter and Router symbols."""
    import uri_router
    assert hasattr(uri_router, "URIRouter")
    assert hasattr(uri_router, "Router")


def test_uri_router_all_defined():
    """__all__ should include URIRouter and Router."""
    import uri_router
    assert "URIRouter" in uri_router.__all__
    assert "Router" in uri_router.__all__


def test_uri_router_singleton_consistent():
    """Importing uri_router twice gives the same Router instance."""
    import importlib

    import uri_router as r1
    r2 = importlib.import_module("uri_router")
    assert r1.Router is r2.Router


def test_uri_router_type_or_none():
    """Router is either a URIRouter instance or None (graceful degradation)."""
    import uri_router
    if uri_router.URIRouter is not None:
        assert isinstance(uri_router.Router, uri_router.URIRouter) or uri_router.Router is None
    else:
        assert uri_router.Router is None


# ===========================================================================
# ILS Engine tests
# ===========================================================================

def test_ils_engine_module_importable():
    """ils_engine module should import without errors."""
    import ils_engine  # noqa: F401


def test_ils_engine_has_immune_law_system():
    """ImmuneLawSystem class should be exported."""
    import ils_engine
    assert hasattr(ils_engine, "ImmuneLawSystem")


def test_ils_engine_instantiation_with_defaults():
    """ImmuneLawSystem should instantiate with default plugins."""
    from ils_engine import ImmuneLawSystem
    ils = ImmuneLawSystem()
    assert ils is not None
    assert ils.name == "ILS"
    assert ils.version == "1.1"


def test_ils_engine_default_authorizer_not_none():
    """Default authorizer plugin should not be None."""
    from ils_engine import ImmuneLawSystem
    ils = ImmuneLawSystem()
    assert ils.authorizer is not None


def test_ils_engine_default_health_checker_not_none():
    """Default health_checker plugin should not be None."""
    from ils_engine import ImmuneLawSystem
    ils = ImmuneLawSystem()
    assert ils.health_checker is not None


def test_ils_engine_default_event_logger_not_none():
    """Default event_logger plugin should not be None."""
    from ils_engine import ImmuneLawSystem
    ils = ImmuneLawSystem()
    assert ils.event_logger is not None


def test_ils_engine_custom_plugins_injected():
    """Custom plugins should replace defaults."""
    from ils_engine import ImmuneLawSystem
    mock_auth = MagicMock()
    mock_health = MagicMock()
    mock_logger = MagicMock()

    ils = ImmuneLawSystem(
        authorizer=mock_auth,
        health_checker=mock_health,
        event_logger=mock_logger,
    )
    assert ils.authorizer is mock_auth
    assert ils.health_checker is mock_health
    assert ils.event_logger is mock_logger


def test_ils_engine_initialized_at_is_set():
    """initialized_at should be a datetime instance."""
    from datetime import datetime

    from ils_engine import ImmuneLawSystem
    ils = ImmuneLawSystem()
    assert isinstance(ils.initialized_at, datetime)


def test_ils_engine_policy_store_initially_empty():
    """_policy_store should start empty."""
    from ils_engine import ImmuneLawSystem
    ils = ImmuneLawSystem()
    assert isinstance(ils._policy_store, dict)
    assert len(ils._policy_store) == 0


def test_ils_engine_authorize_returns_result():
    """authorize() should return an AuthorizationResult."""
    from ils_engine import ImmuneLawSystem
    from ils_types import AuthorizationResult
    ils = ImmuneLawSystem()
    result = ils.authorize(actor="test_actor", target="test_target", action="read")
    assert isinstance(result, AuthorizationResult)


def test_ils_engine_get_actor_level_returns_int():
    """get_actor_level() should return an integer."""
    from ils_engine import ImmuneLawSystem
    ils = ImmuneLawSystem()
    level = ils.get_actor_level("unknown_actor")
    assert isinstance(level, int)


def test_ils_engine_get_layer_numeric_returns_int():
    """get_layer_numeric() should return an integer."""
    from ils_engine import ImmuneLawSystem
    ils = ImmuneLawSystem()
    level = ils.get_layer_numeric("nucleus/Z-Spore/engine/test.py")
    assert isinstance(level, int)
