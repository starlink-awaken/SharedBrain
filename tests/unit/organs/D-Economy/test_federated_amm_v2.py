"""
---
Type: Tests
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: L0
Summary: >
  Unit tests for FederatedAMM — cross-node consensus pricing,
  congestion surcharges, arbitrage detection, and stale-report pruning.
---
"""

from __future__ import annotations

import importlib.util
import time
from importlib import import_module
from pathlib import Path

import pytest

# ── Bootstrap (identical to sibling test modules) ─────────────────────────────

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

from organs.D_Economy.organs.amm_controller import AMMPool
from organs.D_Economy.organs.federated_amm import (
    CongestionPricing,
    FederatedAMM,
    FederatedPrice,
    NodePriceReport,
)

# ── Fixtures ──────────────────────────────────────────────────────────────────


@pytest.fixture()
def pool_factory(tmp_path: Path):
    counter = 0

    def _build(
        token_name: str = "Reputation",
        *,
        reserve_eu: float = 10_000.0,
        reserve_token: float = 10_000.0,
        fee_rate: float = AMMPool.DEFAULT_FEE_RATE,
        energy_ledger: object | None = None,
    ) -> AMMPool:
        nonlocal counter
        db_path = tmp_path / f"federated_amm_pool_{counter}.db"
        counter += 1
        return AMMPool(
            token_name,
            reserve_eu=reserve_eu,
            reserve_token=reserve_token,
            fee_rate=fee_rate,
            energy_ledger=energy_ledger,
            db_path=str(db_path),
        )

    return _build


@pytest.fixture()
def pool(pool_factory) -> AMMPool:
    """Balanced 10k/10k Reputation pool."""
    return pool_factory("Reputation")


@pytest.fixture()
def isolated_federated_factory(tmp_path: Path, monkeypatch):
    counter = 0
    federated_amm_module = import_module("organs.D_Economy.organs.federated_amm")

    def _isolated_pool(*args, **kwargs):
        nonlocal counter
        kwargs.setdefault("db_path", str(tmp_path / f"federated_default_pool_{counter}.db"))
        counter += 1
        return AMMPool(*args, **kwargs)

    monkeypatch.setattr(federated_amm_module, "AMMPool", _isolated_pool)

    def _build(**kwargs) -> FederatedAMM:
        return FederatedAMM(**kwargs)

    return _build


@pytest.fixture()
def fed(pool: AMMPool) -> FederatedAMM:
    """FederatedAMM wrapping the balanced pool."""
    return FederatedAMM(local_pool=pool, node_id="node-A", price_staleness_threshold=60.0)


# ── NodePriceReport ──────────────────────────────────────────────────────────


class TestNodePriceReport:
    """NodePriceReport dataclass creation and immutability."""

    def test_create_report(self) -> None:
        ts = time.time()
        r = NodePriceReport(
            node_id="n1",
            token_name="Reputation",
            spot_price=1.0,
            reserve_eu=10_000.0,
            reserve_token=10_000.0,
            timestamp=ts,
            load_factor=0.5,
        )
        assert r.node_id == "n1"
        assert r.token_name == "Reputation"
        assert r.spot_price == 1.0
        assert r.reserve_eu == 10_000.0
        assert r.reserve_token == 10_000.0
        assert r.timestamp == ts
        assert r.load_factor == 0.5

    def test_report_is_frozen(self) -> None:
        r = NodePriceReport("n1", "Reputation", 1.0, 1000, 1000, time.time(), 0.0)
        with pytest.raises(AttributeError):
            r.spot_price = 2.0  # type: ignore[misc]


# ── report_local_price ───────────────────────────────────────────────────────


class TestReportLocalPrice:
    """report_local_price snapshots the local pool correctly."""

    def test_snapshot_matches_pool(self, fed: FederatedAMM, pool: AMMPool) -> None:
        report = fed.report_local_price("Reputation")
        assert report.node_id == "node-A"
        assert report.token_name == "Reputation"
        assert report.spot_price == pytest.approx(pool.spot_price_eu_per_token)
        assert report.reserve_eu == pytest.approx(pool.reserve_eu)
        assert report.reserve_token == pytest.approx(pool.reserve_token)
        assert report.load_factor == 0.0

    def test_snapshot_after_swap(self, fed: FederatedAMM, pool: AMMPool) -> None:
        pool.swap_eu_for_token(1_000.0)
        report = fed.report_local_price("Reputation")
        assert report.spot_price == pytest.approx(pool.spot_price_eu_per_token)
        assert report.spot_price > 1.0  # EU went in → price rose

    def test_load_factor_clamped(self, fed: FederatedAMM) -> None:
        r1 = fed.report_local_price("Reputation", load_factor=-0.5)
        assert r1.load_factor == 0.0
        r2 = fed.report_local_price("Reputation", load_factor=1.5)
        assert r2.load_factor == 1.0

    def test_report_auto_ingested(self, fed: FederatedAMM) -> None:
        """report_local_price should automatically store the report."""
        fed.report_local_price("Reputation")
        status = fed.get_federation_status()
        assert "Reputation" in status["tokens"]
        nodes = status["tokens"]["Reputation"]["nodes"]
        assert any(n["node_id"] == "node-A" for n in nodes)


# ── receive_price_report ─────────────────────────────────────────────────────


class TestReceivePriceReport:
    """receive_price_report stores remote reports."""

    def test_store_single_report(self, fed: FederatedAMM) -> None:
        r = NodePriceReport("n2", "Reputation", 1.1, 8_000, 7_272, time.time(), 0.3)
        fed.receive_price_report(r)
        status = fed.get_federation_status()
        assert status["tokens"]["Reputation"]["node_count"] >= 1
        node_ids = [n["node_id"] for n in status["tokens"]["Reputation"]["nodes"]]
        assert "n2" in node_ids

    def test_overwrites_same_node(self, fed: FederatedAMM) -> None:
        r1 = NodePriceReport("n2", "Reputation", 1.0, 8_000, 8_000, time.time(), 0.0)
        r2 = NodePriceReport("n2", "Reputation", 1.2, 8_000, 6_667, time.time(), 0.1)
        fed.receive_price_report(r1)
        fed.receive_price_report(r2)
        status = fed.get_federation_status()
        n2_nodes = [n for n in status["tokens"]["Reputation"]["nodes"] if n["node_id"] == "n2"]
        assert len(n2_nodes) == 1
        assert n2_nodes[0]["spot_price"] == pytest.approx(1.2)


# ── compute_consensus_price ──────────────────────────────────────────────────


class TestConsensusPrice:
    """Weighted consensus across multiple nodes."""

    def test_single_node_consensus(self, fed: FederatedAMM) -> None:
        fed.report_local_price("Reputation")
        fp = fed.compute_consensus_price("Reputation")
        assert isinstance(fp, FederatedPrice)
        assert fp.consensus_price == pytest.approx(1.0, abs=0.01)
        assert fp.price_spread == 0.0
        assert len(fp.price_reports) == 1

    def test_multiple_nodes_weighted(self, fed: FederatedAMM) -> None:
        now = time.time()
        # Local: price 1.0, reserve 10k
        fed.report_local_price("Reputation")
        # Remote node with larger reserves and higher price
        r = NodePriceReport("n2", "Reputation", 1.5, 20_000, 13_333, now, 0.0)
        fed.receive_price_report(r)

        fp = fed.compute_consensus_price("Reputation")
        # Weighted toward n2 (larger reserves), so consensus > 1.0
        assert fp.consensus_price > 1.0
        assert fp.consensus_price < 1.5
        assert fp.price_spread > 0.0
        assert len(fp.price_reports) == 2

    def test_stale_reports_downweighted(self, fed: FederatedAMM) -> None:
        now = time.time()
        # Fresh local report
        fed.report_local_price("Reputation")
        # Very old remote report
        old = NodePriceReport("n-old", "Reputation", 2.0, 10_000, 5_000, now - 300, 0.0)
        fed.receive_price_report(old)

        fp = fed.compute_consensus_price("Reputation")
        # Old report heavily downweighted — consensus ≈ local (1.0)
        assert fp.consensus_price == pytest.approx(1.0, abs=0.15)

    def test_no_reports_fallback(self, fed: FederatedAMM) -> None:
        """No reports at all → fallback to local pool price."""
        fp = fed.compute_consensus_price("Reputation")
        assert fp.consensus_price == pytest.approx(1.0)
        assert fp.confidence == 0.0
        assert fp.price_reports == []

    def test_confidence_range(self, fed: FederatedAMM) -> None:
        fed.report_local_price("Reputation")
        fp = fed.compute_consensus_price("Reputation")
        assert 0.0 <= fp.confidence <= 1.0


# ── compute_congestion_price ─────────────────────────────────────────────────


class TestCongestionPricing:
    """Load-aware pricing with quadratic surcharge."""

    def test_zero_load_no_surcharge(self, fed: FederatedAMM) -> None:
        cp = fed.compute_congestion_price(base_price=10.0, current_load=0.0)
        assert isinstance(cp, CongestionPricing)
        assert cp.effective_price == pytest.approx(10.0)
        assert cp.congestion_surcharge == pytest.approx(0.0)
        assert cp.load_multiplier == pytest.approx(1.0)

    def test_full_load_50pct_surcharge(self, fed: FederatedAMM) -> None:
        cp = fed.compute_congestion_price(base_price=10.0, current_load=1.0)
        assert cp.load_multiplier == pytest.approx(1.5)
        assert cp.congestion_surcharge == pytest.approx(5.0)
        assert cp.effective_price == pytest.approx(15.0)

    def test_half_load(self, fed: FederatedAMM) -> None:
        cp = fed.compute_congestion_price(base_price=100.0, current_load=0.5)
        # multiplier = 1 + 0.25 * 0.5 = 1.125
        assert cp.load_multiplier == pytest.approx(1.125)
        assert cp.effective_price == pytest.approx(112.5)

    def test_load_clamped_above_1(self, fed: FederatedAMM) -> None:
        cp = fed.compute_congestion_price(base_price=10.0, current_load=2.0)
        # Clamped to 1.0 → same as full load
        assert cp.load_multiplier == pytest.approx(1.5)

    def test_load_clamped_below_0(self, fed: FederatedAMM) -> None:
        cp = fed.compute_congestion_price(base_price=10.0, current_load=-0.5)
        assert cp.load_multiplier == pytest.approx(1.0)


# ── sync_reserves ────────────────────────────────────────────────────────────


class TestSyncReserves:
    """Reserve-adjustment suggestions to align with target price."""

    def test_target_equals_current(self, fed: FederatedAMM) -> None:
        """If target = current price, deltas ≈ 0."""
        result = fed.sync_reserves(target_price=1.0)
        assert result["target_price"] == 1.0
        assert result["eu_delta"] == pytest.approx(0.0, abs=1e-6)
        assert result["token_delta"] == pytest.approx(0.0, abs=1e-6)

    def test_target_higher_price(self, fed: FederatedAMM) -> None:
        """Raising target → more EU needed, fewer tokens."""
        result = fed.sync_reserves(target_price=2.0)
        assert result["eu_delta"] > 0
        assert result["token_delta"] < 0
        # k stays constant
        k_before = fed.local_pool.invariant
        k_after = result["suggested_reserve_eu"] * result["suggested_reserve_token"]
        assert k_after == pytest.approx(k_before, rel=1e-9)

    def test_target_lower_price(self, fed: FederatedAMM) -> None:
        result = fed.sync_reserves(target_price=0.5)
        assert result["eu_delta"] < 0
        assert result["token_delta"] > 0


# ── get_arbitrage_opportunity ────────────────────────────────────────────────


class TestArbitrageDetection:
    """Detect exploitable price divergence between nodes."""

    def test_no_opportunity_single_node(self, fed: FederatedAMM) -> None:
        fed.report_local_price()
        assert fed.get_arbitrage_opportunity() is None

    def test_no_opportunity_small_spread(self, fed: FederatedAMM) -> None:
        now = time.time()
        fed.report_local_price()
        r = NodePriceReport("n2", "Reputation", 1.02, 10_000, 9_804, now, 0.0)
        fed.receive_price_report(r)
        assert fed.get_arbitrage_opportunity() is None  # 2 % < 5 % threshold

    def test_opportunity_large_spread(self, fed: FederatedAMM) -> None:
        now = time.time()
        fed.report_local_price()  # price = 1.0
        r = NodePriceReport("n-expensive", "Reputation", 1.20, 10_000, 8_333, now, 0.0)
        fed.receive_price_report(r)

        opp = fed.get_arbitrage_opportunity()
        assert opp is not None
        assert opp["buy_node"] == "node-A"
        assert opp["sell_node"] == "n-expensive"
        assert opp["spread"] > 0.05
        assert opp["spread_pct"] > 5.0

    def test_no_reports_returns_none(self, fed: FederatedAMM) -> None:
        assert fed.get_arbitrage_opportunity("Nectar") is None


# ── prune_stale_reports ──────────────────────────────────────────────────────


class TestPruneStaleReports:
    """Removal of old price reports."""

    def test_prune_removes_old(self, fed: FederatedAMM) -> None:
        now = time.time()
        old = NodePriceReport("n-old", "Reputation", 1.0, 1_000, 1_000, now - 120, 0.0)
        fresh = NodePriceReport("n-fresh", "Reputation", 1.0, 1_000, 1_000, now, 0.0)
        fed.receive_price_report(old)
        fed.receive_price_report(fresh)

        pruned = fed.prune_stale_reports()  # default threshold = 60s
        assert pruned == 1

        status = fed.get_federation_status()
        node_ids = [n["node_id"] for n in status["tokens"]["Reputation"]["nodes"]]
        assert "n-old" not in node_ids
        assert "n-fresh" in node_ids

    def test_prune_custom_max_age(self, fed: FederatedAMM) -> None:
        now = time.time()
        r = NodePriceReport("n1", "Reputation", 1.0, 1_000, 1_000, now - 10, 0.0)
        fed.receive_price_report(r)
        # With a 5-second window, the 10-second-old report should be pruned
        pruned = fed.prune_stale_reports(max_age=5.0)
        assert pruned == 1

    def test_prune_nothing_when_fresh(self, fed: FederatedAMM) -> None:
        fed.report_local_price()
        pruned = fed.prune_stale_reports()
        assert pruned == 0


# ── Edge cases ───────────────────────────────────────────────────────────────


class TestEdgeCases:
    """Single node and all-stale scenarios."""

    def test_single_node_local_only(self, pool_factory) -> None:
        """Federation with only the local node functions correctly."""
        pool = pool_factory("Reputation", reserve_eu=5_000.0, reserve_token=5_000.0)
        fed = FederatedAMM(local_pool=pool, node_id="solo")
        fed.report_local_price()

        fp = fed.compute_consensus_price()
        assert fp.consensus_price == pytest.approx(1.0, abs=0.01)
        assert len(fp.price_reports) == 1
        assert fed.get_arbitrage_opportunity() is None

    def test_all_reports_stale(self, isolated_federated_factory) -> None:
        """All reports are stale → prune clears everything, fallback to pool."""
        fed = isolated_federated_factory(node_id="alone", price_staleness_threshold=10.0)
        now = time.time()
        for i in range(3):
            r = NodePriceReport(f"n{i}", "Reputation", 1.0 + i * 0.1, 1_000, 1_000, now - 100, 0.0)
            fed.receive_price_report(r)

        pruned = fed.prune_stale_reports()
        assert pruned == 3

        fp = fed.compute_consensus_price()
        # After pruning all, fallback → local pool
        assert fp.consensus_price == pytest.approx(fed.local_pool.spot_price_eu_per_token)
        assert fp.confidence == 0.0

    def test_default_pool_created(self, isolated_federated_factory) -> None:
        """When no local_pool is passed, a default pool is created."""
        fed = isolated_federated_factory()
        assert fed.local_pool is not None
        assert fed.local_pool.reserve_eu == 10_000.0
        assert fed.local_pool.reserve_token == 10_000.0

    def test_call_unknown_action(self, isolated_federated_factory) -> None:
        fed = isolated_federated_factory()
        result = fed.call("nonexistent", {})
        assert result["status"] == "error"


# ── BOS-URI call handler ─────────────────────────────────────────────────────


class TestCallHandler:
    """BOS-URI integration via call()."""

    def test_call_consensus_price(self, fed: FederatedAMM) -> None:
        fed.report_local_price()
        result = fed.call("consensus_price", {"token_name": "Reputation"})
        assert result["status"] == "success"
        assert "consensus_price" in result
        assert result["report_count"] == 1

    def test_call_congestion_price(self, fed: FederatedAMM) -> None:
        result = fed.call("congestion_price", {"base_price": 10.0, "load": 0.5})
        assert result["status"] == "success"
        assert result["effective_price"] == pytest.approx(11.25)

    def test_call_report_price(self, fed: FederatedAMM) -> None:
        result = fed.call("report_price", {"token_name": "Reputation", "load_factor": 0.3})
        assert result["status"] == "success"
        assert result["node_id"] == "node-A"

    def test_call_prune(self, fed: FederatedAMM) -> None:
        result = fed.call("prune", {})
        assert result["status"] == "success"
        assert result["pruned"] == 0
