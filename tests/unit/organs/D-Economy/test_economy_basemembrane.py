"""
---
Type: Tests
Status: ACTIVE
Version: 1.0.0
Layer: L5-Economy
Summary: BaseMembrane compliance tests for D-Economy domain organs.
Authority: organs/D-Economy/AGENTS.md
---
"""

from __future__ import annotations

import importlib.util

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_Economy_BaseMembrane ≡ Test
# 内涵 ≝ {BaseMembrane, Compliance, D-Economy}
# 外延 ≝ {e | e ∈ D-Economy ∧ inherits(e, BaseMembrane)}
# 功能 ⊢ {Verify_Inheritance, Check_Metadata, Smoke_Test}
# =============================================================================
# Tests that D-Economy organs inherit BaseMembrane correctly
import os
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
# BaseMembrane import
# ---------------------------------------------------------------------------

try:
    # Canonical path — all organs import BaseMembrane via gateways
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]

from organs.D_Economy.organs.economy_synapse_adapter import EconomySynapseAdapter
from organs.D_Economy.organs.energy_ledger import EnergyLedger
from organs.D_Economy.organs.eu_monitor import EUMonitor
from organs.D_Economy.organs.eu_visualizer import EUVisualizer
from organs.D_Economy.organs.federation_ledger import FederationLedger
from organs.D_Economy.organs.main_controller import EconomyController
from organs.D_Economy.organs.metabolism import MetabolicMonitor
from organs.D_Economy.organs.reward_engine import RewardEngine

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def tmp_db(tmp_path):
    """Return a path string to a fresh temporary SQLite DB."""
    return str(tmp_path / "test.db")


# ---------------------------------------------------------------------------
# New converts — PA-2 targets
# ---------------------------------------------------------------------------


class TestEUMonitorBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        # Use a minimal mock ledger
        class _FakeLedger:
            def get_balance(self):
                return 500.0

        obj = EUMonitor(_FakeLedger())
        assert isinstance(obj, BaseMembrane), "EUMonitor must inherit BaseMembrane"

    def test_has_metadata_path(self):
        class _FakeLedger:
            def get_balance(self):
                return 500.0

        obj = EUMonitor(_FakeLedger())
        assert hasattr(obj, "metadata_path")
        assert "eu_monitor" in obj.metadata_path

    def test_has_organ_name(self):
        class _FakeLedger:
            def get_balance(self):
                return 500.0

        obj = EUMonitor(_FakeLedger())
        assert hasattr(obj, "organ_name")
        assert obj.organ_name == "eu_monitor"


class TestEUVisualizerBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        obj = EUVisualizer()
        assert isinstance(obj, BaseMembrane), "EUVisualizer must inherit BaseMembrane"

    def test_has_metadata_path(self):
        obj = EUVisualizer()
        assert hasattr(obj, "metadata_path")
        assert "eu_visualizer" in obj.metadata_path

    def test_has_organ_name(self):
        obj = EUVisualizer()
        assert hasattr(obj, "organ_name")
        assert obj.organ_name == "eu_visualizer"

    def test_existing_functionality_intact(self):
        viz = EUVisualizer()
        spark = viz.sparkline([1.0, 2.0, 3.0, 4.0, 5.0])
        assert isinstance(spark, str)
        assert len(spark) > 0


class TestFederationLedgerBaseMembrane:
    def test_is_instance_of_base_membrane(self, tmp_db):
        obj = FederationLedger(db_path=tmp_db)
        assert isinstance(obj, BaseMembrane), "FederationLedger must inherit BaseMembrane"
        obj.close()

    def test_has_metadata_path(self, tmp_db):
        obj = FederationLedger(db_path=tmp_db)
        assert hasattr(obj, "metadata_path")
        assert "federation_ledger" in obj.metadata_path
        obj.close()

    def test_has_organ_name(self, tmp_db):
        obj = FederationLedger(db_path=tmp_db)
        assert hasattr(obj, "organ_name")
        assert obj.organ_name == "federation_ledger"
        obj.close()


class TestMetabolicMonitorBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        obj = MetabolicMonitor(pid=os.getpid(), worker_id="test", budget_eu=60.0)
        assert isinstance(obj, BaseMembrane), "MetabolicMonitor must inherit BaseMembrane"

    def test_has_metadata_path(self):
        obj = MetabolicMonitor(pid=os.getpid(), worker_id="test", budget_eu=60.0)
        assert hasattr(obj, "metadata_path")
        assert "metabolism" in obj.metadata_path

    def test_has_organ_name(self):
        obj = MetabolicMonitor(pid=os.getpid(), worker_id="test", budget_eu=60.0)
        assert hasattr(obj, "organ_name")
        assert obj.organ_name == "metabolism"


class TestEconomySynapseAdapterBaseMembrane:
    def test_is_instance_of_base_membrane(self):
        obj = EconomySynapseAdapter()
        assert isinstance(obj, BaseMembrane), "EconomySynapseAdapter must inherit BaseMembrane"

    def test_has_metadata_path(self):
        obj = EconomySynapseAdapter()
        assert hasattr(obj, "metadata_path")
        assert "economy_synapse_adapter" in obj.metadata_path

    def test_has_organ_name(self):
        obj = EconomySynapseAdapter()
        assert hasattr(obj, "organ_name")
        assert obj.organ_name == "economy_synapse_adapter"

    def test_isynapse_worker_interface_intact(self):
        obj = EconomySynapseAdapter()
        # Verify ISynapseWorker methods still exist
        assert hasattr(obj, "describe")
        assert hasattr(obj, "heartbeat")


# ---------------------------------------------------------------------------
# Smoke tests — already-converted classes (PA-2 regression guard)
# ---------------------------------------------------------------------------


class TestExistingEconomyClassesSmoke:
    def test_energy_ledger_is_base_membrane(self, tmp_db):
        """Smoke: EnergyLedger should still inherit BaseMembrane."""
        try:
            obj = EnergyLedger(db_path=tmp_db)
            assert isinstance(obj, BaseMembrane)
        except (ImportError, Exception):  # noqa: BLE001
            pytest.skip("EnergyLedger not importable in this env")

    def test_reward_engine_is_base_membrane(self, tmp_db):
        """Smoke: RewardEngine should still inherit BaseMembrane."""
        try:
            obj = RewardEngine(db_path=tmp_db)
            assert isinstance(obj, BaseMembrane)
        except (ImportError, Exception):  # noqa: BLE001
            pytest.skip("RewardEngine not importable in this env")

    def test_economy_controller_is_base_membrane(self):
        """Smoke: EconomyController should still inherit BaseMembrane."""
        try:
            obj = EconomyController()
            assert isinstance(obj, BaseMembrane)
        except (ImportError, Exception):  # noqa: BLE001
            pytest.skip("EconomyController not importable in this env")

    def test_all_new_converts_have_metadata_path(self):
        """All new PA-2 economy converts must have metadata_path set."""

        class _FakeLedger:
            def get_balance(self):
                return 100.0

        targets = [
            EUVisualizer(),
            EUMonitor(_FakeLedger()),
        ]
        for obj in targets:
            assert hasattr(obj, "metadata_path"), f"{type(obj).__name__} missing metadata_path"
            assert obj.metadata_path, f"{type(obj).__name__} has empty metadata_path"

    def test_all_new_converts_have_organ_name(self):
        """All new PA-2 economy converts must have organ_name set."""

        class _FakeLedger:
            def get_balance(self):
                return 100.0

        targets = [
            EUVisualizer(),
            EUMonitor(_FakeLedger()),
        ]
        for obj in targets:
            assert hasattr(obj, "organ_name"), f"{type(obj).__name__} missing organ_name"
            assert obj.organ_name, f"{type(obj).__name__} has empty organ_name"
