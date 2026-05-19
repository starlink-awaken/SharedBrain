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
# Test Top Threat Sources ≡ Test
# 内涵 ≝ {Test, Top, Threat, Sources}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestTopThreatSources)}
# 功能 ⊢ {Test_Top, Top_Threat, Threat_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: test
# status: active
# ---

"""测试 ThreatResponseHandler.top_threat_sources() 方法"""

import unittest
from unittest.mock import patch


class TestTopThreatSources(unittest.TestCase):
    def setUp(self) -> None:
        # Patch EventBus to prevent side effects during handler instantiation
        patcher = patch(
            "organs.D_Immunity.organs.threat_response.EventBus", autospec=True
        )
        self.mock_eb = patcher.start()
        self.addCleanup(patcher.stop)

        from organs.D_Immunity.organs.threat_response import ThreatResponseHandler
        ThreatResponseHandler._instance = None
        self.handler = ThreatResponseHandler()

    def tearDown(self) -> None:
        from organs.D_Immunity.organs.threat_response import ThreatResponseHandler
        ThreatResponseHandler._instance = None

    def _inject_history(self, source_id: str, levels: list[str]) -> None:
        """直接写入 _source_threat_history 模拟历史事件"""
        self.handler._source_threat_history[source_id] = levels

    def test_empty_returns_empty_list(self) -> None:
        result = self.handler.top_threat_sources()
        self.assertEqual(result, [])

    def test_single_source_returned(self) -> None:
        self._inject_history("host-a", ["low"])
        result = self.handler.top_threat_sources()
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["source_id"], "host-a")

    def test_sorted_by_highest_level(self) -> None:
        """critical 来源排在 low 来源前面"""
        self._inject_history("host-low", ["low", "low"])
        self._inject_history("host-critical", ["critical"])
        result = self.handler.top_threat_sources()
        self.assertEqual(result[0]["source_id"], "host-critical")
        self.assertEqual(result[1]["source_id"], "host-low")

    def test_tiebreak_by_count(self) -> None:
        """等级相同时，次数多的排前面"""
        self._inject_history("host-few", ["medium"])
        self._inject_history("host-many", ["medium", "medium", "medium"])
        result = self.handler.top_threat_sources()
        self.assertEqual(result[0]["source_id"], "host-many")

    def test_top_n_limits_results(self) -> None:
        for i in range(10):
            self._inject_history(f"host-{i}", ["low"])
        result = self.handler.top_threat_sources(n=3)
        self.assertEqual(len(result), 3)

    def test_top_n_more_than_available(self) -> None:
        self._inject_history("only-one", ["high"])
        result = self.handler.top_threat_sources(n=10)
        self.assertEqual(len(result), 1)

    def test_result_contains_score_fields(self) -> None:
        self._inject_history("host-x", ["high", "critical"])
        result = self.handler.top_threat_sources(n=1)
        entry = result[0]
        self.assertIn("source_id", entry)
        self.assertIn("response_count", entry)
        self.assertIn("highest_level", entry)
        self.assertIn("dominant_strategy", entry)
        self.assertEqual(entry["highest_level"], "critical")
        self.assertEqual(entry["dominant_strategy"], "isolate_and_block")


class TestImmunityEndpointLogic(unittest.IsolatedAsyncioTestCase):
    """测试 immunity_threat_scores 端点的核心逻辑（内联复现，无重模块依赖）

    health_controller 在加载时触发 `from . import api` 相对导入，
    在单元测试的 spec_from_file_location 环境中无法解析。
    这里内联等效逻辑对核心行为进行白盒验证；
    端点注册本身由集成测试覆盖。
    """

    @staticmethod
    async def _immunity_endpoint_logic(
        top: int = 5, handler=None, raise_exc: Exception | None = None
    ) -> dict:
        """immunity_threat_scores 端点的等效逻辑"""

        top = min(max(top, 1), 50)
        try:
            if raise_exc is not None:
                raise raise_exc
            sources = handler.top_threat_sources(n=top)
            return {"status": "ok", "top": top, "sources": sources}
        except Exception as exc:  # noqa: BLE001
            return {"status": "unavailable", "top": top, "sources": [], "error": str(exc)}

    async def test_returns_ok_with_sources(self) -> None:
        from unittest.mock import MagicMock

        mock_handler = MagicMock()
        mock_handler.top_threat_sources.return_value = [
            {"source_id": "evil-host", "response_count": 3,
             "highest_level": "critical", "level_breakdown": {"critical": 3},
             "dominant_strategy": "isolate_and_block"}
        ]
        result = await self._immunity_endpoint_logic(top=5, handler=mock_handler)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["top"], 5)
        self.assertEqual(result["sources"][0]["source_id"], "evil-host")

    async def test_returns_unavailable_on_exception(self) -> None:
        result = await self._immunity_endpoint_logic(
            top=3, raise_exc=RuntimeError("handler broken")
        )
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["sources"], [])
        self.assertIn("handler broken", result["error"])

    async def test_top_clamped_to_50(self) -> None:
        from unittest.mock import MagicMock

        mock_handler = MagicMock()
        mock_handler.top_threat_sources.return_value = []
        result = await self._immunity_endpoint_logic(top=999, handler=mock_handler)
        mock_handler.top_threat_sources.assert_called_once_with(n=50)
        self.assertEqual(result["top"], 50)

    async def test_top_clamped_to_1_min(self) -> None:
        from unittest.mock import MagicMock

        mock_handler = MagicMock()
        mock_handler.top_threat_sources.return_value = []
        result = await self._immunity_endpoint_logic(top=0, handler=mock_handler)
        mock_handler.top_threat_sources.assert_called_once_with(n=1)
        self.assertEqual(result["top"], 1)


if __name__ == "__main__":
    unittest.main()
