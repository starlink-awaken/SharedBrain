# ---
# domain: D-Monitoring
# layer: unit
# status: active
# ---
from __future__ import annotations

import organs.D_Harvest.observability as harvest_observability
from organs.D_Monitoring.organs.unified_metrics_facade import UnifiedMetricsFacade


class _SentinelHarvestCollector:
    def export_prometheus(self) -> str:
        return "harvest_metric 1"


def test_unified_metrics_facade_uses_public_harvest_observability_api(monkeypatch):
    sentinel = _SentinelHarvestCollector()
    monkeypatch.setattr(harvest_observability, "get_global_collector", lambda: sentinel)

    facade = UnifiedMetricsFacade()
    facade._ensure_init()

    assert facade._harvest_collector is sentinel
