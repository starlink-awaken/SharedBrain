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
# Mcp Handlers ≡ Handler
# 内涵 ≝ {Mcp, Handlers}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, McpHandlers)}
# 功能 ⊢ {Mcp_Handlers, Init_Mcp, Validate_Handlers}
# =============================================================================

# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---

import os
from datetime import datetime

from ...interfaces.tool_interface_contract import ToolRequest
from .tool import CalendarTool


def _parse_calendar_dates(params: dict) -> tuple[datetime, datetime]:
    from dateutil.parser import parse as parse_dt

    start_str = params.get("start_date", params.get("start"))
    end_str = params.get("end_date", params.get("end"))
    if not start_str or not end_str:
        raise ValueError("start_date and end_date are required")
    return parse_dt(start_str), parse_dt(end_str)


def _detect_platform() -> str:
    for candidate in ("icloud", "google", "outlook"):
        if os.environ.get(f"BOS_CALENDAR_{candidate.upper()}_ENABLED"):
            return candidate
    return "icloud"


def tool_calendar_list_calendars(params: dict, ctx: object) -> dict:  # noqa: ARG001
    try:
        tool = CalendarTool(platform=_detect_platform())
        tool.initialize()
        result = tool.execute(
            ToolRequest(tool_name="calendar", action="list_calendars", params={})
        )
        return {
            "calendars": result.data,
            "count": result.metadata.get("count", 0),
            "success": result.success,
        }
    except Exception as exc:  # noqa: BLE001
        return {"calendars": [], "count": 0, "success": False, "error": str(exc)}


def tool_calendar_get_events(params: dict, ctx: object) -> dict:  # noqa: ARG001
    try:
        start, end = _parse_calendar_dates(params)
        tool = CalendarTool(platform=_detect_platform())
        tool.initialize()
        result = tool.execute(
            ToolRequest(
                tool_name="calendar",
                action="get_events",
                params={
                    "start_date": start.isoformat(),
                    "end_date": end.isoformat(),
                    "calendar_id": params.get("calendar_id"),
                },
            )
        )
        return {
            "events": result.data,
            "count": result.metadata.get("count", 0),
            "success": result.success,
        }
    except ValueError as exc:
        return {"events": [], "count": 0, "success": False, "error": str(exc)}
    except Exception as exc:  # noqa: BLE001
        return {"events": [], "count": 0, "success": False, "error": str(exc)}


def tool_calendar_create_event(params: dict, ctx: object) -> dict:  # noqa: ARG001
    try:
        from dateutil.parser import parse as parse_dt

        start = parse_dt(params["start"])
        end = parse_dt(params["end"])
        tool = CalendarTool(platform=_detect_platform())
        tool.initialize()
        result = tool.execute(
            ToolRequest(
                tool_name="calendar",
                action="create_event",
                params={
                    "title": params.get("title", "Untitled Event"),
                    "start": start.isoformat(),
                    "end": end.isoformat(),
                    "description": params.get("description", ""),
                    "attendees": params.get("attendees", []),
                    "location": params.get("location", ""),
                    "calendar_id": params.get("calendar_id"),
                },
            )
        )
        return {"event": result.data, "success": result.success, "error": result.error}
    except (KeyError, ValueError) as exc:
        return {"event": None, "success": False, "error": str(exc)}
    except Exception as exc:  # noqa: BLE001
        return {"event": None, "success": False, "error": str(exc)}


def tool_calendar_update_event(params: dict, ctx: object) -> dict:  # noqa: ARG001
    try:
        tool = CalendarTool(platform=_detect_platform())
        tool.initialize()
        result = tool.execute(
            ToolRequest(tool_name="calendar", action="update_event", params=params)
        )
        return {"event": result.data, "success": result.success, "error": result.error}
    except Exception as exc:  # noqa: BLE001
        return {"event": None, "success": False, "error": str(exc)}


def tool_calendar_delete_event(params: dict, ctx: object) -> dict:  # noqa: ARG001
    try:
        tool = CalendarTool(platform=_detect_platform())
        tool.initialize()
        result = tool.execute(
            ToolRequest(
                tool_name="calendar",
                action="delete_event",
                params={"event_id": params.get("event_id")},
            )
        )
        return {
            "deleted": result.success,
            "success": result.success,
            "error": result.error,
        }
    except Exception as exc:  # noqa: BLE001
        return {"deleted": False, "success": False, "error": str(exc)}


def tool_calendar_check_conflicts(params: dict, ctx: object) -> dict:  # noqa: ARG001
    try:
        start, end = _parse_calendar_dates(params)
        tool = CalendarTool(platform=_detect_platform())
        tool.initialize()
        result = tool.execute(
            ToolRequest(
                tool_name="calendar",
                action="check_conflicts",
                params={"start": start.isoformat(), "end": end.isoformat()},
            )
        )
        return {
            "has_conflicts": bool(
                result.data and result.data.get("has_conflicts")
            ),
            "conflicts": result.data.get("conflicts", []) if result.data else [],
            "count": result.data.get("count", 0) if result.data else 0,
            "success": result.success,
        }
    except ValueError as exc:
        return {
            "has_conflicts": False,
            "conflicts": [],
            "count": 0,
            "success": False,
            "error": str(exc),
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "has_conflicts": False,
            "conflicts": [],
            "count": 0,
            "success": False,
            "error": str(exc),
        }
