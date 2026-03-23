# ---
# domain: D-Governance
# layer: test
# status: active
# ---
from __future__ import annotations

import types
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Governance.organs.uri_registrar import register_governance_routes


class _CapturingRouter:
    def __init__(self) -> None:
        self.routes: dict[str, dict[str, object]] = {}

    def register(self, domain: str, resource: str, handler: object) -> None:
        self.routes.setdefault(domain, {})[resource] = handler


def test_register_governance_routes_includes_cognitive_loop_handler() -> None:
    router = _CapturingRouter()

    register_governance_routes(router)

    assert "governance" in router.routes
    assert "cognitive_loop/run_iteration" in router.routes["governance"]
    assert callable(router.routes["governance"]["cognitive_loop/run_iteration"])
    for route in ("xai/initialize", "xai/start_decision", "xai/record_step", "xai/explain_decision"):
        assert route in router.routes["governance"]
        assert callable(router.routes["governance"][route])


@pytest.mark.asyncio
async def test_cognitive_loop_handler_runs_iteration_and_serializes() -> None:
    router = _CapturingRouter()
    fake_loop = MagicMock()
    fake_loop.run_iteration.return_value = types.SimpleNamespace(
        id="iter-1",
        phase=types.SimpleNamespace(value="learn"),
        inputs={"signal": "alert"},
        outputs={"learn": {"retrospective_id": "retro-1"}},
        started_at="2026-03-22T00:00:00Z",
        completed_at="2026-03-22T00:00:01Z",
        duration_ms=1.0,
    )

    fake_module = types.ModuleType("fake_cognitive_loop")
    fake_module.CognitiveLoop = MagicMock(return_value=fake_loop)

    with patch(
        "organs.D_Governance.organs.uri_registrar.importlib.import_module",
        return_value=fake_module,
    ):
        register_governance_routes(router)
        handler = router.routes["governance"]["cognitive_loop/run_iteration"]
        result = await handler(
            "bos://governance/cognitive_loop/run_iteration",
            {"observation": {"signal": "alert"}},
        )

    fake_module.CognitiveLoop.assert_called_once_with()
    fake_loop.run_iteration.assert_called_once_with({"signal": "alert"})
    assert result["status"] == "success"
    assert result["iteration"]["id"] == "iter-1"
    assert result["iteration"]["phase"] == "learn"
    assert result["iteration"]["outputs"]["learn"]["retrospective_id"] == "retro-1"


@pytest.mark.asyncio
async def test_xai_handlers_share_framework_instance_and_dispatch() -> None:
    router = _CapturingRouter()
    fake_framework = MagicMock()
    fake_framework.initialize.return_value = True
    fake_framework.start_decision.return_value = "dec-1"
    fake_framework.explain_decision.return_value = types.SimpleNamespace(
        to_dict=lambda: {"summary": "synthetic explanation"}
    )

    fake_module = types.ModuleType("fake_xai_framework")
    fake_module.XAIFramework = MagicMock(return_value=fake_framework)

    with patch(
        "organs.D_Governance.organs.uri_registrar.importlib.import_module",
        return_value=fake_module,
    ):
        register_governance_routes(router)
        init_handler = router.routes["governance"]["xai/initialize"]
        start_handler = router.routes["governance"]["xai/start_decision"]
        record_handler = router.routes["governance"]["xai/record_step"]
        explain_handler = router.routes["governance"]["xai/explain_decision"]

        init_result = await init_handler("bos://governance/xai/initialize", {})
        start_result = start_handler(
            "bos://governance/xai/start_decision",
            {"decision_type": "anomaly_detection", "input_data": {"metric": "cpu"}},
        )
        record_result = record_handler(
            "bos://governance/xai/record_step",
            {
                "decision_id": "dec-1",
                "component": "MetricCollector",
                "input_data": {"metric": "cpu"},
                "output_data": {"value": 90},
                "metadata": {"action": "collected"},
            },
        )
        explain_result = explain_handler(
            "bos://governance/xai/explain_decision",
            {
                "decision_id": "dec-1",
                "output_data": {"is_anomaly": True},
                "confidence": 0.9,
            },
        )

    fake_module.XAIFramework.assert_called_once_with()
    fake_framework.start_decision.assert_called_once_with(
        "anomaly_detection",
        {"metric": "cpu"},
    )
    fake_framework.record_step.assert_called_once_with(
        "dec-1",
        "MetricCollector",
        {"metric": "cpu"},
        {"value": 90},
        {"action": "collected"},
    )
    fake_framework.explain_decision.assert_called_once_with(
        "dec-1",
        {"is_anomaly": True},
        0.9,
    )
    assert init_result == {"status": "success", "initialized": True}
    assert start_result == {"status": "success", "decision_id": "dec-1"}
    assert record_result == {"status": "success"}
    assert explain_result == {
        "status": "success",
        "explanation": {"summary": "synthetic explanation"},
    }
