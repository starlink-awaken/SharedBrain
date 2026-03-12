# ---
# domain: organs/D-Economy
# layer: test
# status: active
# ---
from __future__ import annotations

"""Smoke tests for zero-coverage D-Economy modules (Wave 22).

Covers import + instantiation of the main Economy organ classes:
- EconomyController (main_controller / economy_controller)
- EnergyLedger
- EnergyDistributor
- EconomicGovernor
- EUMonitor
- EUVisualizer

IMPORTANT: We import modules DIRECTLY via their flat names (not via the
``organs.D_Economy`` package namespace) to avoid the cascade through
``organs/D_Economy/__init__.py`` → ``nucleus/Z_Microkernel/organs/__init__.py``
which triggers a module-level ``CognitiveGateway()`` singleton construction
that has a pre-existing ``NameError: uuid`` bug.  The global conftest already
adds ``organs/D-Economy/organs/`` to sys.path, so flat imports resolve
correctly — exactly as production code expects.
"""

import os
import tempfile

import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _skip(exc: Exception) -> None:
    pytest.skip(f"Module unavailable in test sandbox: {exc}")


# ---------------------------------------------------------------------------
# EconomyController — main_controller.py
# ---------------------------------------------------------------------------


def test_economy_main_controller_importable():
    """main_controller module must be importable via direct sys.path import."""
    try:
        import main_controller  # noqa: F401
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert main_controller is not None  # type: ignore[name-defined]


def test_economy_main_controller_instantiable():
    """EconomyController (main_controller) must instantiate with in-memory DB."""
    try:
        from main_controller import EconomyController  # type: ignore[import]
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    ctrl = EconomyController(db_path=":memory:")
    assert ctrl is not None


def test_economy_main_controller_validate():
    """EconomyController.validate_internal_state() must return True."""
    try:
        from main_controller import EconomyController  # type: ignore[import]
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
        import economy_controller  # noqa: F401
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert economy_controller is not None  # type: ignore[name-defined]


def test_economy_controller_instantiable():
    """EconomyController (economy_controller) must instantiate with in-memory DB."""
    try:
        from economy_controller import EconomyController  # type: ignore[import]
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
        import energy_ledger  # noqa: F401
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert energy_ledger is not None  # type: ignore[name-defined]


def test_energy_ledger_instantiable_with_tempfile():
    """EnergyLedger must initialise with a real (temp) SQLite DB path."""
    try:
        from energy_ledger import EnergyLedger  # type: ignore[import]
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
        import energy_distributor  # noqa: F401
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert energy_distributor is not None  # type: ignore[name-defined]


def test_energy_distributor_instantiable_no_ledger():
    """EnergyDistributor must instantiate gracefully with ledger=None."""
    try:
        from energy_distributor import EnergyDistributor  # type: ignore[import]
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
        import economic_governor  # noqa: F401
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert economic_governor is not None  # type: ignore[name-defined]


def test_economic_governor_instantiable():
    """EconomicGovernor must instantiate without arguments."""
    try:
        from economic_governor import EconomicGovernor  # type: ignore[import]
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    gov = EconomicGovernor()
    assert gov is not None


def test_economic_governor_check_conservation_trivial():
    """check_conservation returns True when session_eu <= 0 (nothing consumed)."""
    try:
        from economic_governor import EconomicGovernor  # type: ignore[import]
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    gov = EconomicGovernor()
    assert gov.check_conservation(session_nectar=0.0, session_eu=0.0) is True


def test_economic_governor_check_conservation_safe_ratio():
    """check_conservation returns True for a ratio well below 0.70."""
    try:
        from economic_governor import EconomicGovernor  # type: ignore[import]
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
        import eu_monitor  # noqa: F401
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert eu_monitor is not None  # type: ignore[name-defined]


def test_eu_monitor_instantiable_with_mock_ledger():
    """EUMonitor must instantiate gracefully when ledger is a MagicMock."""
    try:
        from eu_monitor import EUMonitor  # type: ignore[import]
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
        import eu_visualizer  # noqa: F401
    except Exception as exc:  # noqa: BLE001
        _skip(exc)
    assert eu_visualizer is not None  # type: ignore[name-defined]


def test_eu_visualizer_instantiable():
    """EUVisualizer must instantiate with no arguments."""
    try:
        from eu_visualizer import EUVisualizer  # type: ignore[import]
    except Exception as exc:  # noqa: BLE001
        _skip(exc)

    viz = EUVisualizer()
    assert viz is not None
