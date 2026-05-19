from __future__ import annotations

"""
# ---
# Type: Test
# Status: ACTIVE
# Version: 1.0.0
# Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
# Layer: tests/unit
# Domain: nucleus/bos_daemon
# ---
"""

import ast
from pathlib import Path

from nucleus.Z_Microkernel.infrastructure.bos_daemon.event_stream_health import (
    check_event_stream_component,
    load_event_stream_snapshot,
)

ROOT = Path(__file__).resolve().parents[4]
HEALTH_CONTROLLER_PATH = (
    ROOT / "nucleus" / "Z-Microkernel" / "infrastructure" / "bos_daemon" / "health_controller.py"
)


def _function_call_names(function_name: str) -> set[str]:
    module = ast.parse(HEALTH_CONTROLLER_PATH.read_text(encoding="utf-8"))
    function = next(
        node
        for node in module.body
        if isinstance(node, ast.FunctionDef) and node.name == function_name
    )
    return {
        node.func.id
        for node in ast.walk(function)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }


def test_event_stream_health_logic_lives_in_helper_module() -> None:
    assert "load_event_stream_snapshot" in _function_call_names("_load_event_stream_snapshot")
    assert "check_event_stream_component" in _function_call_names("_check_event_stream")


def test_load_event_stream_snapshot_marks_missing_event_bus_unavailable() -> None:
    snapshot = load_event_stream_snapshot(load_event_bus_class=lambda: None)

    assert snapshot == {
        "status": "unavailable",
        "health": "unavailable",
        "listeners": 0,
        "max_listeners": 0,
        "pending_events": 0,
        "max_queue_depth": 0,
        "max_queue_size": 0,
        "max_queue_fill_ratio": 0.0,
        "saturated_listeners": 0,
        "dropped_events_total": 0,
        "delivery_loss_detected": False,
    }


def test_check_event_stream_component_maps_active_health_to_component_status() -> None:
    component = check_event_stream_component(
        {
            "status": "active",
            "health": "degraded",
            "listeners": 1,
            "max_listeners": 4,
            "pending_events": 8,
            "max_queue_depth": 8,
            "max_queue_size": 10,
            "max_queue_fill_ratio": 0.8,
            "saturated_listeners": 1,
            "dropped_events_total": 2,
            "delivery_loss_detected": True,
        }
    )

    assert component["status"] == "degraded"
    assert component["listeners"] == 1
    assert component["delivery_loss_detected"] is True
