# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---
from __future__ import annotations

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
