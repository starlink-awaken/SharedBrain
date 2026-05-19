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
# Test Threat Response Score ≡ Test
# 内涵 ≝ {Test, Threat, Response, Score}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestThreatResponseScore)}
# 功能 ⊢ {Test_Threat, Threat_Response, Response_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: test
# status: active
# ---
"""
Tests for ThreatResponseHandler.get_threat_score() API (Round14 新增).
"""

from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture()
def handler():
    """返回一个跳过 EventBus 订阅的 ThreatResponseHandler 实例。"""
    with patch(
        "organs.D_Immunity.organs.threat_response.EventBus",
        return_value=MagicMock(),
    ):
        from organs.D_Immunity.organs.threat_response import ThreatResponseHandler

        ThreatResponseHandler._instance = None  # 清理单例
        h = ThreatResponseHandler.__new__(ThreatResponseHandler)
        h._response_count = {}
        h._source_threat_history = {}
        return h


def _make_event(source_id: str, severity: str) -> MagicMock:
    event = MagicMock()
    event.payload = {"source_id": source_id, "severity": severity}
    return event


class TestGetThreatScoreBasics:
    def test_unknown_source_returns_zero(self, handler):
        score = handler.get_threat_score("unknown-src")
        assert score["response_count"] == 0
        assert score["highest_level"] is None
        assert score["dominant_strategy"] is None

    def test_single_low_threat(self, handler):
        handler._source_threat_history["src-1"] = ["low"]
        score = handler.get_threat_score("src-1")
        assert score["response_count"] == 1
        assert score["highest_level"] == "low"
        assert score["dominant_strategy"] == "log_only"

    def test_escalating_threats_returns_highest(self, handler):
        handler._source_threat_history["src-2"] = ["low", "medium", "high", "low"]
        score = handler.get_threat_score("src-2")
        assert score["highest_level"] == "high"
        assert score["dominant_strategy"] == "block_and_alert"
        assert score["response_count"] == 4

    def test_critical_threat_dominates(self, handler):
        handler._source_threat_history["src-3"] = ["low", "critical", "medium"]
        score = handler.get_threat_score("src-3")
        assert score["highest_level"] == "critical"
        assert score["dominant_strategy"] == "isolate_and_block"

    def test_level_breakdown_counts(self, handler):
        handler._source_threat_history["src-4"] = ["low", "low", "high", "medium"]
        score = handler.get_threat_score("src-4")
        assert score["level_breakdown"] == {"low": 2, "high": 1, "medium": 1}

    def test_source_id_in_result(self, handler):
        score = handler.get_threat_score("src-xyz")
        assert score["source_id"] == "src-xyz"


class TestGetThreatScoreIntegration:
    """通过 _on_threat_detected 走真实事件路径验证 source 记录。"""

    def test_on_threat_detected_records_source_history(self, handler):
        with (
            patch.object(handler, "_block_threat_source"),
            patch.object(handler, "_send_alert"),
            patch.object(handler, "_isolate_and_block"),
            patch.object(handler, "_publish_response_event"),
        ):
            handler._on_threat_detected(_make_event("host-A", "medium"))
            handler._on_threat_detected(_make_event("host-A", "high"))
            handler._on_threat_detected(_make_event("host-B", "low"))

        score_a = handler.get_threat_score("host-A")
        score_b = handler.get_threat_score("host-B")

        assert score_a["response_count"] == 2
        assert score_a["highest_level"] == "high"
        assert score_b["response_count"] == 1
        assert score_b["highest_level"] == "low"

    def test_unknown_severity_treated_as_log_only(self, handler):
        with (
            patch.object(handler, "_publish_response_event"),
        ):
            handler._on_threat_detected(_make_event("host-C", "unknown_level"))

        score = handler.get_threat_score("host-C")
        # 未知 level 的 rank=0，highest_level 为 "unknown_level"
        assert score["response_count"] == 1
        assert score["dominant_strategy"] == "log_only"
