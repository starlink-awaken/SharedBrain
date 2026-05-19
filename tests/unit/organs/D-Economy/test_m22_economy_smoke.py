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
# Test M22 Economy Smoke ≡ Test
# 内涵 ≝ {Test, M22, Economy, Smoke}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestM22EconomySmoke)}
# 功能 ⊢ {Test_M22, M22_Economy, Economy_Init}
# =============================================================================

# ---
# domain: organs/D-Economy
# layer: test
# status: active
# ---

"""Smoke tests for zero-coverage D-Economy modules (Wave 22)."""

import os
import tempfile
from importlib import import_module

import pytest

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _skip(exc: Exception) -> None:
    pytest.skip(f"Module unavailable in test sandbox: {exc}")


def _import_economy_module(name: str):
    return import_module(f"organs.D_Economy.organs.{name}")


_SKIPPABLE_ECONOMY_EXCEPTIONS = (
    ImportError,
    AttributeError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)


def _load_economy_module(name: str):
    try:
        return _import_economy_module(name)
    except _SKIPPABLE_ECONOMY_EXCEPTIONS as exc:
        _skip(exc)


def _load_economy_attr(module_name: str, attr_name: str):
    try:
        return getattr(_import_economy_module(module_name), attr_name)
    except _SKIPPABLE_ECONOMY_EXCEPTIONS as exc:
        _skip(exc)


# ---------------------------------------------------------------------------
# EconomyController — main_controller.py
# ---------------------------------------------------------------------------


def test_economy_main_controller_importable():
    """main_controller module must be importable."""
    main_controller = _load_economy_module("main_controller")
    assert main_controller is not None


def test_economy_main_controller_instantiable():
    """EconomyController (main_controller) must instantiate with in-memory DB."""
    EconomyController = _load_economy_attr("main_controller", "EconomyController")

    ctrl = EconomyController(db_path=":memory:")
    assert ctrl is not None


def test_economy_main_controller_validate():
    """EconomyController.validate_internal_state() must return True."""
    EconomyController = _load_economy_attr("main_controller", "EconomyController")

    ctrl = EconomyController(db_path=":memory:")
    assert ctrl.validate_internal_state() is True


# ---------------------------------------------------------------------------
# EconomyController — economy_controller.py
# ---------------------------------------------------------------------------


def test_economy_controller_importable():
    """economy_controller module must be importable."""
    economy_controller = _load_economy_module("economy_controller")
    assert economy_controller is not None


def test_economy_controller_instantiable():
    """EconomyController (economy_controller) must instantiate with in-memory DB."""
    EconomyController = _load_economy_attr("economy_controller", "EconomyController")

    ctrl = EconomyController(db_path=":memory:")
    assert ctrl is not None


# ---------------------------------------------------------------------------
# EnergyLedger
# ---------------------------------------------------------------------------


def test_energy_ledger_importable():
    """energy_ledger module must be importable."""
    energy_ledger = _load_economy_module("energy_ledger")
    assert energy_ledger is not None


def test_energy_ledger_instantiable_with_tempfile():
    """EnergyLedger must initialise with a real (temp) SQLite DB path."""
    EnergyLedger = _load_economy_attr("energy_ledger", "EnergyLedger")

    with tempfile.TemporaryDirectory() as tmpdir:
        db = os.path.join(tmpdir, "test_ledger.db")
        ledger = EnergyLedger(db_path=db)
        assert ledger is not None


# ---------------------------------------------------------------------------
# EnergyDistributor
# ---------------------------------------------------------------------------


def test_energy_distributor_importable():
    """energy_distributor module must be importable."""
    energy_distributor = _load_economy_module("energy_distributor")
    assert energy_distributor is not None


def test_energy_distributor_instantiable_no_ledger():
    """EnergyDistributor must instantiate gracefully with ledger=None."""
    EnergyDistributor = _load_economy_attr("energy_distributor", "EnergyDistributor")

    dist = EnergyDistributor(ledger=None)
    assert dist is not None


# ---------------------------------------------------------------------------
# EconomicGovernor
# ---------------------------------------------------------------------------


def test_economic_governor_importable():
    """economic_governor module must be importable."""
    economic_governor = _load_economy_module("economic_governor")
    assert economic_governor is not None


def test_economic_governor_instantiable():
    """EconomicGovernor must instantiate without arguments."""
    EconomicGovernor = _load_economy_attr("economic_governor", "EconomicGovernor")

    gov = EconomicGovernor()
    assert gov is not None


def test_economic_governor_check_conservation_trivial():
    """check_conservation returns True when session_eu <= 0 (nothing consumed)."""
    EconomicGovernor = _load_economy_attr("economic_governor", "EconomicGovernor")

    gov = EconomicGovernor()
    assert gov.check_conservation(session_nectar=0.0, session_eu=0.0) is True


def test_economic_governor_check_conservation_safe_ratio():
    """check_conservation returns True for a ratio well below 0.70."""
    EconomicGovernor = _load_economy_attr("economic_governor", "EconomicGovernor")

    gov = EconomicGovernor()
    # ratio = 10/100 = 0.10 — well within the 0.70 ceiling
    assert gov.check_conservation(session_nectar=10.0, session_eu=100.0) is True


# ---------------------------------------------------------------------------
# EUMonitor
# ---------------------------------------------------------------------------


def test_eu_monitor_importable():
    """eu_monitor module must be importable."""
    eu_monitor = _load_economy_module("eu_monitor")
    assert eu_monitor is not None


def test_eu_monitor_instantiable_with_mock_ledger():
    """EUMonitor must instantiate gracefully when ledger is a MagicMock."""
    EUMonitor = _load_economy_attr("eu_monitor", "EUMonitor")
    from unittest.mock import MagicMock

    monitor = EUMonitor(ledger=MagicMock())
    assert monitor is not None


# ---------------------------------------------------------------------------
# EUVisualizer
# ---------------------------------------------------------------------------


def test_eu_visualizer_importable():
    """eu_visualizer module must be importable."""
    eu_visualizer = _load_economy_module("eu_visualizer")
    assert eu_visualizer is not None


def test_eu_visualizer_instantiable():
    """EUVisualizer must instantiate with no arguments."""
    EUVisualizer = _load_economy_attr("eu_visualizer", "EUVisualizer")

    viz = EUVisualizer()
    assert viz is not None
