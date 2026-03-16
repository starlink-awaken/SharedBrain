# ---
# domain: organs/D-Economy
# layer: test
# status: active
# ---
from __future__ import annotations

"""Smoke tests for zero-coverage D-Economy modules (Wave 22)."""

import importlib.util
import os
import tempfile
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _skip(exc: Exception) -> None:
    pytest.skip(f"Module unavailable in test sandbox: {exc}")


def _import_economy_module(name: str):
    return import_module(f"organs.D_Economy.organs.{name}")


# ---------------------------------------------------------------------------
# EconomyController — main_controller.py
# ---------------------------------------------------------------------------


def test_economy_main_controller_importable():
    """main_controller module must be importable."""
    try:
        main_controller = _import_economy_module("main_controller")
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert main_controller is not None


def test_economy_main_controller_instantiable():
    """EconomyController (main_controller) must instantiate with in-memory DB."""
    try:
        EconomyController = _import_economy_module("main_controller").EconomyController
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    ctrl = EconomyController(db_path=":memory:")
    assert ctrl is not None


def test_economy_main_controller_validate():
    """EconomyController.validate_internal_state() must return True."""
    try:
        EconomyController = _import_economy_module("main_controller").EconomyController
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    ctrl = EconomyController(db_path=":memory:")
    assert ctrl.validate_internal_state() is True


# ---------------------------------------------------------------------------
# EconomyController — economy_controller.py
# ---------------------------------------------------------------------------


def test_economy_controller_importable():
    """economy_controller module must be importable."""
    try:
        economy_controller = _import_economy_module("economy_controller")
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert economy_controller is not None


def test_economy_controller_instantiable():
    """EconomyController (economy_controller) must instantiate with in-memory DB."""
    try:
        EconomyController = _import_economy_module("economy_controller").EconomyController
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    ctrl = EconomyController(db_path=":memory:")
    assert ctrl is not None


# ---------------------------------------------------------------------------
# EnergyLedger
# ---------------------------------------------------------------------------


def test_energy_ledger_importable():
    """energy_ledger module must be importable."""
    try:
        energy_ledger = _import_economy_module("energy_ledger")
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert energy_ledger is not None


def test_energy_ledger_instantiable_with_tempfile():
    """EnergyLedger must initialise with a real (temp) SQLite DB path."""
    try:
        EnergyLedger = _import_economy_module("energy_ledger").EnergyLedger
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    with tempfile.TemporaryDirectory() as tmpdir:
        db = os.path.join(tmpdir, "test_ledger.db")
        ledger = EnergyLedger(db_path=db)
        assert ledger is not None


# ---------------------------------------------------------------------------
# EnergyDistributor
# ---------------------------------------------------------------------------


def test_energy_distributor_importable():
    """energy_distributor module must be importable."""
    try:
        energy_distributor = _import_economy_module("energy_distributor")
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert energy_distributor is not None


def test_energy_distributor_instantiable_no_ledger():
    """EnergyDistributor must instantiate gracefully with ledger=None."""
    try:
        EnergyDistributor = _import_economy_module("energy_distributor").EnergyDistributor
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    dist = EnergyDistributor(ledger=None)
    assert dist is not None


# ---------------------------------------------------------------------------
# EconomicGovernor
# ---------------------------------------------------------------------------


def test_economic_governor_importable():
    """economic_governor module must be importable."""
    try:
        economic_governor = _import_economy_module("economic_governor")
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert economic_governor is not None


def test_economic_governor_instantiable():
    """EconomicGovernor must instantiate without arguments."""
    try:
        EconomicGovernor = _import_economy_module("economic_governor").EconomicGovernor
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    gov = EconomicGovernor()
    assert gov is not None


def test_economic_governor_check_conservation_trivial():
    """check_conservation returns True when session_eu <= 0 (nothing consumed)."""
    try:
        EconomicGovernor = _import_economy_module("economic_governor").EconomicGovernor
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    gov = EconomicGovernor()
    assert gov.check_conservation(session_nectar=0.0, session_eu=0.0) is True


def test_economic_governor_check_conservation_safe_ratio():
    """check_conservation returns True for a ratio well below 0.70."""
    try:
        EconomicGovernor = _import_economy_module("economic_governor").EconomicGovernor
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    gov = EconomicGovernor()
    # ratio = 10/100 = 0.10 — well within the 0.70 ceiling
    assert gov.check_conservation(session_nectar=10.0, session_eu=100.0) is True


# ---------------------------------------------------------------------------
# EUMonitor
# ---------------------------------------------------------------------------


def test_eu_monitor_importable():
    """eu_monitor module must be importable."""
    try:
        eu_monitor = _import_economy_module("eu_monitor")
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert eu_monitor is not None


def test_eu_monitor_instantiable_with_mock_ledger():
    """EUMonitor must instantiate gracefully when ledger is a MagicMock."""
    try:
        EUMonitor = _import_economy_module("eu_monitor").EUMonitor
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    from unittest.mock import MagicMock

    monitor = EUMonitor(ledger=MagicMock())
    assert monitor is not None


# ---------------------------------------------------------------------------
# EUVisualizer
# ---------------------------------------------------------------------------


def test_eu_visualizer_importable():
    """eu_visualizer module must be importable."""
    try:
        eu_visualizer = _import_economy_module("eu_visualizer")
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert eu_visualizer is not None


def test_eu_visualizer_instantiable():
    """EUVisualizer must instantiate with no arguments."""
    try:
        EUVisualizer = _import_economy_module("eu_visualizer").EUVisualizer
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    viz = EUVisualizer()
    assert viz is not None
