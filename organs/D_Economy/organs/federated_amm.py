from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Summary: >
  Federated AMM — cross-node price discovery, consensus pricing,
  congestion-aware surcharges, and arbitrage detection for the
  B-OS Economy domain.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Federated Amm ≡ Module
# 内涵 ≝ {Federated, Amm}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FederatedAmm)}
# 功能 ⊢ {Federated_Amm, Init_Federated, Validate_Amm}
# =============================================================================



import logging
import math
import threading
import time
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Economy.organs.amm_controller import AMMPool

_log = logging.getLogger(__name__)

__all__ = [
    "NodePriceReport",
    "FederatedPrice",
    "CongestionPricing",
    "FederatedAMM",
]


# ── Data transfer objects ────────────────────────────────────────────────────


@dataclass(frozen=True)
class NodePriceReport:
    """Snapshot of a single node's AMM spot price at a point in time."""

    node_id: str
    token_name: str
    spot_price: float
    reserve_eu: float
    reserve_token: float
    timestamp: float
    load_factor: float  # 0.0 – 1.0


@dataclass(frozen=True)
class FederatedPrice:
    """Consensus price computed from multiple nodes' price reports."""

    token_name: str
    consensus_price: float
    price_reports: list[NodePriceReport]
    price_spread: float
    confidence: float  # 0.0 – 1.0
    timestamp: float


@dataclass(frozen=True)
class CongestionPricing:
    """Load-aware effective price after congestion surcharge."""

    base_price: float
    load_multiplier: float
    congestion_surcharge: float
    effective_price: float


# ── Federated AMM ────────────────────────────────────────────────────────────


class FederatedAMM(BaseMembrane):
    """Cross-node price discovery and synchronized pricing.

    Wraps a local ``AMMPool`` and aggregates price reports from remote
    federation nodes to produce a weighted-consensus price.  Supports
    congestion-aware surcharges and arbitrage-opportunity detection.

    Parameters
    ----------
    local_pool:
        Optional local ``AMMPool``.  When *None* a default 10k/10k
        Reputation pool is created.
    node_id:
        Identifier for the local node inside the federation.
    price_staleness_threshold:
        Maximum age (seconds) before a remote price report is
        considered stale and down-weighted / pruned.
    """

    # Congestion tuning
    CONGESTION_FACTOR: float = 0.5  # 50 % max surcharge at full load
    # Arbitrage trigger
    ARBITRAGE_SPREAD_THRESHOLD: float = 0.05  # 5 %

    def __init__(
        self,
        local_pool: AMMPool | None = None,
        node_id: str = "local",
        price_staleness_threshold: float = 60.0,
    ) -> None:
        super().__init__(metadata_path="organs/D-Economy/organs/federated_amm.py")
        self.local_pool: AMMPool = local_pool or AMMPool(
            "Reputation",
            reserve_eu=10_000.0,
            reserve_token=10_000.0,
        )
        self.node_id = node_id
        self.price_staleness_threshold = price_staleness_threshold

        # token_name → node_id → NodePriceReport
        self._price_reports: dict[str, dict[str, NodePriceReport]] = {}
        self._lock = threading.Lock()

        _log.info(
            "FederatedAMM [%s] initialised  staleness=%.1fs",
            node_id,
            price_staleness_threshold,
        )

    # ── Local price reporting ────────────────────────────────────────────

    def report_local_price(
        self,
        token_name: str = "Reputation",
        *,
        load_factor: float = 0.0,
    ) -> NodePriceReport:
        """Snapshot the local pool state as a ``NodePriceReport``.

        The report is automatically ingested into the internal store so
        that ``compute_consensus_price`` includes local data.
        """
        report = NodePriceReport(
            node_id=self.node_id,
            token_name=token_name,
            spot_price=self.local_pool.spot_price_eu_per_token,
            reserve_eu=self.local_pool.reserve_eu,
            reserve_token=self.local_pool.reserve_token,
            timestamp=time.time(),
            load_factor=max(0.0, min(1.0, load_factor)),
        )
        self.receive_price_report(report)
        return report

    # ── Remote price ingestion ───────────────────────────────────────────

    def receive_price_report(self, report: NodePriceReport) -> None:
        """Thread-safe ingestion of a remote (or local) price report."""
        with self._lock:
            token_map = self._price_reports.setdefault(report.token_name, {})
            token_map[report.node_id] = report
        _log.debug(
            "Received price report: node=%s token=%s price=%.6f",
            report.node_id,
            report.token_name,
            report.spot_price,
        )

    # ── Consensus price ──────────────────────────────────────────────────

    def compute_consensus_price(
        self,
        token_name: str = "Reputation",
    ) -> FederatedPrice:
        """Weighted average across all known node prices.

        Weight for node *i*:

            w_i = (reserve_eu_i / max_reserve) × exp(−age_i / staleness)

        Returns a ``FederatedPrice`` including spread and confidence.
        """
        now = time.time()

        with self._lock:
            reports_map = self._price_reports.get(token_name, {})
            reports = list(reports_map.values())

        if not reports:
            # Graceful degradation: use local pool directly
            local_price = self.local_pool.spot_price_eu_per_token
            return FederatedPrice(
                token_name=token_name,
                consensus_price=local_price,
                price_reports=[],
                price_spread=0.0,
                confidence=0.0,
                timestamp=now,
            )

        max_reserve = max(r.reserve_eu for r in reports)
        if max_reserve <= 0:
            max_reserve = 1.0  # guard against division by zero

        weighted_sum = 0.0
        weight_total = 0.0

        for r in reports:
            age = now - r.timestamp
            reserve_weight = r.reserve_eu / max_reserve
            time_weight = math.exp(-age / self.price_staleness_threshold)
            w = reserve_weight * time_weight
            weighted_sum += r.spot_price * w
            weight_total += w

        if weight_total <= 0:
            consensus = reports[0].spot_price
        else:
            consensus = weighted_sum / weight_total

        prices = [r.spot_price for r in reports]
        price_min, price_max = min(prices), max(prices)

        if consensus > 0:
            spread = (price_max - price_min) / consensus
        else:
            spread = 0.0

        # Confidence: ratio of total weight to number of reports
        # (fully fresh, equally-sized pools → confidence ≈ 1.0)
        confidence = min(1.0, weight_total / max(len(reports), 1))

        return FederatedPrice(
            token_name=token_name,
            consensus_price=consensus,
            price_reports=list(reports),
            price_spread=spread,
            confidence=confidence,
            timestamp=now,
        )

    # ── Congestion pricing ───────────────────────────────────────────────

    def compute_congestion_price(
        self,
        base_price: float,
        current_load: float,
    ) -> CongestionPricing:
        """Load-aware pricing: multiplier = 1 + load² × congestion_factor.

        At ``current_load = 1.0`` the surcharge reaches 50 % of
        ``base_price`` (with the default congestion factor).
        """
        clamped_load = max(0.0, min(1.0, current_load))
        load_multiplier = 1.0 + (clamped_load**2) * self.CONGESTION_FACTOR
        surcharge = base_price * (clamped_load**2) * self.CONGESTION_FACTOR
        effective = base_price * load_multiplier

        return CongestionPricing(
            base_price=base_price,
            load_multiplier=load_multiplier,
            congestion_surcharge=surcharge,
            effective_price=effective,
        )

    # ── Reserve sync suggestions ─────────────────────────────────────────

    def sync_reserves(self, target_price: float) -> dict[str, Any]:
        """Suggest reserve adjustments to align local price with *target_price*.

        The suggestion keeps ``k = reserve_eu × reserve_token`` constant
        while changing the reserve ratio so that
        ``reserve_eu / reserve_token ≈ target_price``.

        Returns a dict with current/target prices and suggested reserves.
        """
        current_price = self.local_pool.spot_price_eu_per_token
        k = self.local_pool.invariant

        # Desired: target_price = new_eu / new_token, and new_eu * new_token = k
        # → new_token = sqrt(k / target_price)
        # → new_eu   = sqrt(k * target_price)
        new_token = math.sqrt(k / target_price)
        new_eu = math.sqrt(k * target_price)

        return {
            "current_price": current_price,
            "target_price": target_price,
            "current_reserve_eu": self.local_pool.reserve_eu,
            "current_reserve_token": self.local_pool.reserve_token,
            "suggested_reserve_eu": new_eu,
            "suggested_reserve_token": new_token,
            "eu_delta": new_eu - self.local_pool.reserve_eu,
            "token_delta": new_token - self.local_pool.reserve_token,
        }

    # ── Arbitrage detection ──────────────────────────────────────────────

    def get_arbitrage_opportunity(
        self,
        token_name: str = "Reputation",
    ) -> dict[str, Any] | None:
        """Detect price divergence > threshold between any two nodes.

        Returns the cheapest / most-expensive pair when the spread
        exceeds ``ARBITRAGE_SPREAD_THRESHOLD``, or *None*.
        """
        with self._lock:
            reports_map = self._price_reports.get(token_name, {})
            reports = list(reports_map.values())

        if len(reports) < 2:
            return None

        cheapest = min(reports, key=lambda r: r.spot_price)
        most_expensive = max(reports, key=lambda r: r.spot_price)

        if cheapest.spot_price <= 0:
            return None

        spread = (most_expensive.spot_price - cheapest.spot_price) / cheapest.spot_price

        if spread <= self.ARBITRAGE_SPREAD_THRESHOLD:
            return None

        return {
            "token_name": token_name,
            "buy_node": cheapest.node_id,
            "buy_price": cheapest.spot_price,
            "sell_node": most_expensive.node_id,
            "sell_price": most_expensive.spot_price,
            "spread": spread,
            "spread_pct": round(spread * 100, 2),
        }

    # ── Federation status ────────────────────────────────────────────────

    def get_federation_status(self) -> dict[str, Any]:
        """Summarise all known nodes, prices, and staleness."""
        now = time.time()
        status: dict[str, Any] = {
            "local_node": self.node_id,
            "staleness_threshold": self.price_staleness_threshold,
            "tokens": {},
        }

        with self._lock:
            for token_name, node_map in self._price_reports.items():
                nodes_info = []
                for nid, r in node_map.items():
                    age = now - r.timestamp
                    nodes_info.append(
                        {
                            "node_id": nid,
                            "spot_price": r.spot_price,
                            "reserve_eu": r.reserve_eu,
                            "reserve_token": r.reserve_token,
                            "age_seconds": round(age, 2),
                            "is_stale": age > self.price_staleness_threshold,
                            "load_factor": r.load_factor,
                        }
                    )
                status["tokens"][token_name] = {
                    "node_count": len(nodes_info),
                    "nodes": nodes_info,
                }

        return status

    # ── Prune stale reports ──────────────────────────────────────────────

    def prune_stale_reports(self, max_age: float | None = None) -> int:
        """Remove price reports older than *max_age* seconds.

        Defaults to ``price_staleness_threshold`` when *max_age* is None.
        Returns the number of pruned reports.
        """
        threshold = max_age if max_age is not None else self.price_staleness_threshold
        now = time.time()
        pruned = 0

        with self._lock:
            for token_name in list(self._price_reports):
                node_map = self._price_reports[token_name]
                stale_nodes = [
                    nid for nid, r in node_map.items() if (now - r.timestamp) > threshold
                ]
                for nid in stale_nodes:
                    del node_map[nid]
                    pruned += 1
                # Clean up empty token maps
                if not node_map:
                    del self._price_reports[token_name]

        _log.debug("Pruned %d stale report(s) (max_age=%.1fs)", pruned, threshold)
        return pruned

    # ── BOS-URI handler ──────────────────────────────────────────────────

    def call(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        """BOS-URI entry point for federated AMM operations."""
        try:
            if action == "consensus_price":
                token = params.get("token_name", "Reputation")
                fp = self.compute_consensus_price(token)
                return {
                    "status": "success",
                    "consensus_price": fp.consensus_price,
                    "spread": fp.price_spread,
                    "confidence": fp.confidence,
                    "report_count": len(fp.price_reports),
                }

            if action == "congestion_price":
                bp = float(params.get("base_price", 1.0))
                load = float(params.get("load", 0.0))
                cp = self.compute_congestion_price(bp, load)
                return {
                    "status": "success",
                    "effective_price": cp.effective_price,
                    "load_multiplier": cp.load_multiplier,
                    "surcharge": cp.congestion_surcharge,
                }

            if action == "arbitrage":
                token = params.get("token_name", "Reputation")
                opp = self.get_arbitrage_opportunity(token)
                if opp is None:
                    return {"status": "success", "opportunity": None}
                return {"status": "success", "opportunity": opp}

            if action == "federation_status":
                return {
                    "status": "success",
                    "data": self.get_federation_status(),
                }

            if action == "sync_reserves":
                target = float(params.get("target_price", 1.0))
                return {
                    "status": "success",
                    "data": self.sync_reserves(target),
                }

            if action == "report_price":
                report = self.report_local_price(
                    token_name=params.get("token_name", "Reputation"),
                    load_factor=float(params.get("load_factor", 0.0)),
                )
                return {
                    "status": "success",
                    "spot_price": report.spot_price,
                    "node_id": report.node_id,
                }

            if action == "prune":
                max_age = params.get("max_age")
                if max_age is not None:
                    max_age = float(max_age)
                count = self.prune_stale_reports(max_age)
                return {"status": "success", "pruned": count}

            return {"status": "error", "message": f"Unknown action: {action}"}

        except Exception as exc:  # noqa: BLE001
            _log.exception("FederatedAMM.call failed: action=%s", action)
            return {"status": "error", "message": str(exc)}
