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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---

from .adapters import (
    AppleICloudAdapter,
    BaseCalendarAdapter,
    GoogleCalendarAdapter,
    OutlookCalendarAdapter,
    create_adapter,
)
from .mcp_handlers import (
    tool_calendar_check_conflicts,
    tool_calendar_create_event,
    tool_calendar_delete_event,
    tool_calendar_get_events,
    tool_calendar_list_calendars,
    tool_calendar_update_event,
)
from .models import Calendar, CalendarEvent
from .tool import CalendarTool

__all__ = [
    "CalendarTool",
    "BaseCalendarAdapter",
    "AppleICloudAdapter",
    "GoogleCalendarAdapter",
    "OutlookCalendarAdapter",
    "CalendarEvent",
    "Calendar",
    "create_adapter",
    "tool_calendar_list_calendars",
    "tool_calendar_get_events",
    "tool_calendar_create_event",
    "tool_calendar_update_event",
    "tool_calendar_delete_event",
    "tool_calendar_check_conflicts",
]
