# ---
# domain: D-Gateway
# layer: tools
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P5 digital twin core loop
# ---
"""
CalendarTool — CalDAV 适配器 + MCP 暴露.

支持多平台：Apple iCloud / Google Calendar / Outlook
RFC 4791 CalDAV 协议封装。
"""

from __future__ import annotations

import json
import logging
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from ..interfaces.base_tool import BaseTool
from ..interfaces.tool_interface_contract import ToolConfig, ToolRequest, ToolResult, ToolStatus

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Platform adapters (CalDAV-backed)
# ---------------------------------------------------------------------------


@dataclass
class CalendarEvent:
    """Represents a calendar event."""

    event_id: str
    calendar_id: str
    title: str
    start: datetime
    end: datetime
    description: str = ""
    location: str = ""
    attendees: list[str] = field(default_factory=list)
    organizer: str = ""
    recurrence: str = ""
    uid: str = ""
    raw_ics: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "calendar_id": self.calendar_id,
            "title": self.title,
            "start": self.start.isoformat(),
            "end": self.end.isoformat(),
            "description": self.description,
            "location": self.location,
            "attendees": self.attendees,
            "organizer": self.organizer,
            "recurrence": self.recurrence,
            "uid": self.uid,
        }


@dataclass
class Calendar:
    """Represents a calendar resource."""

    calendar_id: str
    name: str
    description: str = ""
    color: str = ""
    read_only: bool = False
    ctag: str = ""
    supported_components: list[str] = field(default_factory=list)


class BaseCalendarAdapter(ABC):
    """Abstract base for CalDAV platform adapters."""

    @abstractmethod
    def list_calendars(self) -> list[Calendar]:
        """Return all accessible calendars."""
        raise NotImplementedError

    @abstractmethod
    def get_events(
        self, start: datetime, end: datetime, calendar_id: str | None = None
    ) -> list[CalendarEvent]:
        """Fetch events in the given time range."""
        raise NotImplementedError

    @abstractmethod
    def create_event(
        self,
        title: str,
        start: datetime,
        end: datetime,
        description: str = "",
        attendees: list[str] | None = None,
        location: str = "",
        calendar_id: str | None = None,
    ) -> CalendarEvent:
        """Create a new calendar event."""
        raise NotImplementedError

    @abstractmethod
    def update_event(self, event_id: str, updates: dict[str, Any]) -> CalendarEvent:
        """Update an existing event."""
        raise NotImplementedError

    @abstractmethod
    def delete_event(self, event_id: str) -> bool:
        """Delete an event by ID."""
        raise NotImplementedError


class _CalDAVClient:
    """Minimal CalDAV client using stdlib (RFC 4791)."""

    def __init__(
        self,
        server_url: str,
        username: str,
        password: str,
        principal_path: str = "/principals/users/",
    ) -> None:
        self.server_url = server_url.rstrip("/")
        self.username = username
        self.password = password
        self.principal_path = principal_path

    def _get_auth(self) -> str:
        import base64

        creds = f"{self.username}:{self.password}"
        return f"Basic {base64.b64encode(creds.encode()).decode()}"

    def _http(
        self, method: str, url: str, headers: dict | None = None, body: str | None = None
    ) -> tuple[int, str]:
        import urllib.error
        import urllib.request

        req_headers = dict(headers) if headers else {}
        if body and "Content-Type" not in req_headers:
            req_headers["Content-Type"] = "text/xml; charset=utf-8"
        req_headers["Accept"] = "application/xml, text/xml"

        try:
            req = urllib.request.Request(url, data=body.encode() if body else None, headers=req_headers)
            req.get_method = lambda: method  # type: ignore[method-assign,return-value]
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, resp.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read().decode("utf-8") if exc.fp else ""
        except urllib.error.URLError as exc:
            return 0, str(exc.reason)


class AppleICloudAdapter(BaseCalendarAdapter):
    """Apple iCloud CalDAV adapter."""

    def __init__(
        self,
        apple_id: str,
        app_password: str,
        calendars: list[dict[str, str]] | None = None,
    ) -> None:
        self.apple_id = apple_id
        self.app_password = app_password
        self.calendars = calendars or []
        self._client = _CalDAVClient(
            server_url="https://caldav.icloud.com",
            username=apple_id,
            password=app_password,
        )
        self._cache: dict[str, list[CalendarEvent]] = {}

    def list_calendars(self) -> list[Calendar]:
        if self.calendars:
            return [
                Calendar(
                    calendar_id=c.get("id", c.get("calendar_id", "")),
                    name=c.get("name", ""),
                    description=c.get("description", ""),
                    color=c.get("color", ""),
                    supported_components=["VEVENT"],
                )
                for c in self.calendars
            ]
        return []

    def get_events(
        self, start: datetime, end: datetime, calendar_id: str | None = None
    ) -> list[CalendarEvent]:
        return self._query_caldav(start, end, calendar_id)

    def create_event(
        self,
        title: str,
        start: datetime,
        end: datetime,
        description: str = "",
        attendees: list[str] | None = None,
        location: str = "",
        calendar_id: str | None = None,
    ) -> CalendarEvent:
        cal_id: str = calendar_id or (self.calendars[0].get("id", "") if self.calendars else "")
        uid = f"{uuid.uuid4().hex}@icloud"
        ics = self._build_ics(uid, title, start, end, description, attendees or [], location)
        path = f"/calendars/users/{self.apple_id}/calendar/{uid}.ics"
        status, _ = self._client._http("PUT", self._client.server_url + path, body=ics)
        if status not in (201, 204):
            raise RuntimeError(f"Failed to create event on iCloud: status={status}")
        return CalendarEvent(
            event_id=uid,
            calendar_id=cal_id,
            title=title,
            start=start,
            end=end,
            description=description,
            location=location,
            attendees=attendees or [],
            uid=uid,
            raw_ics=ics,
        )

    def update_event(self, event_id: str, updates: dict[str, Any]) -> CalendarEvent:  # noqa: ARG001
        raise NotImplementedError("iCloud event update not yet implemented")

    def delete_event(self, event_id: str) -> bool:
        path = f"/calendars/users/{self.apple_id}/calendar/{event_id}.ics"
        status, _ = self._client._http("DELETE", self._client.server_url + path)
        return status in (200, 204)

    def _query_caldav(
        self, start: datetime, end: datetime, calendar_id: str | None = None
    ) -> list[CalendarEvent]:
        body = (
            '<?xml version="1.0" encoding="utf-8"?>\n'
            '<C:calendar-query xmlns:D="DAV:" xmlns:C="urn:ietf:params:xml:ns:caldav">\n'
            "  <D:prop>\n"
            "    <D:getetag/>\n"
            "    <C:calendar-data/>\n"
            "  </D:prop>\n"
            "  <C:filter>"
            "<C:comp-filter name=\"VCALENDAR\">"
            "<C:comp-filter name=\"VEVENT\">"
            f"<C:time-range start=\"{start.strftime('%Y%m%dT%H%M%SZ')}\" "
            f"end=\"{end.strftime('%Y%m%dT%H%M%SZ')}\"/>"
            "</C:comp-filter>"
            "</C:comp-filter>"
            "</C:filter>\n"
            "</C:calendar-query>"
        )
        url = self._client.server_url + f"/calendars/users/{self.apple_id}/"
        if calendar_id:
            url = self._client.server_url + f"/calendars/users/{self.apple_id}/{calendar_id}/"
        status, body_text = self._client._http("REPORT", url, body=body)
        if status not in (200, 207):
            _log.warning("[iCloud] Calendar query failed: %s", body_text)
            return []
        return self._parse_ics_response(body_text, calendar_id or "")

    def _build_ics(
        self,
        uid: str,
        title: str,
        start: datetime,
        end: datetime,
        description: str,
        attendees: list[str],
        location: str,
    ) -> str:
        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//BOS//Digital Twin//EN",
            "CALSCALE:GREGORIAN",
            "METHOD:REQUEST",
            "BEGIN:VEVENT",
            f"UID:{uid}",
            f"DTSTAMP:{datetime.now(datetime.UTC).strftime('%Y%m%dT%H%M%SZ')}",
            f"DTSTART:{start.strftime('%Y%m%dT%H%M%SZ')}",
            f"DTEND:{end.strftime('%Y%m%dT%H%M%SZ')}",
            f"SUMMARY:{title}",
            f"DESCRIPTION:{description}",
            f"LOCATION:{location}",
        ]
        for att in attendees:
            lines.append(f"ATTENDEE;CN={att}:mailto:{att}")
        lines.extend(["END:VEVENT", "END:VCALENDAR"])
        return "\r\n".join(lines)

    def _parse_ics_response(self, xml_body: str, calendar_id: str) -> list[CalendarEvent]:
        import re

        events: list[CalendarEvent] = []
        try:
            vevents = re.findall(
                r"BEGIN:VEVENT(.*?)END:VEVENT", xml_body, re.DOTALL
            )
            for ve in vevents:
                uid_m = re.search(r"UID:([^\r\n]+)", ve)
                dtstart_m = re.search(r"DTSTART(?::[^:]+)?:([^\r\n]+)", ve)
                dtend_m = re.search(r"DTEND(?::[^:]+)?:([^\r\n]+)", ve)
                summary_m = re.search(r"SUMMARY:([^\r\n]+)", ve)
                desc_m = re.search(r"DESCRIPTION:([^\r\n]+)", ve)
                loc_m = re.search(r"LOCATION:([^\r\n]+)", ve)
                if uid_m and dtstart_m and dtend_m:
                    try:
                        start_dt = self._parse_ical_dt(dtstart_m.group(1))
                        end_dt = self._parse_ical_dt(dtend_m.group(1))
                    except ValueError:
                        continue
                    events.append(
                        CalendarEvent(
                            event_id=uid_m.group(1).strip(),
                            calendar_id=calendar_id,
                            title=summary_m.group(1).strip() if summary_m else "(无标题)",
                            start=start_dt,
                            end=end_dt,
                            description=desc_m.group(1).strip() if desc_m else "",
                            location=loc_m.group(1).strip() if loc_m else "",
                            uid=uid_m.group(1).strip(),
                            raw_ics=ve,
                        )
                    )
        except (TypeError, ValueError, re.error) as exc:
            _log.warning("[iCloud] ICS parse error: %s", exc)
        return events

    def _parse_ical_dt(self, value: str) -> datetime:
        value = value.strip()
        if len(value) == 15 and "T" in value:
            return datetime.strptime(value, "%Y%m%dT%H%M%S").replace(tzinfo=datetime.UTC)
        if len(value) == 8:
            return datetime.strptime(value, "%Y%m%d").replace(tzinfo=datetime.UTC)
        return datetime.fromisoformat(value)


class GoogleCalendarAdapter(BaseCalendarAdapter):
    """Google Calendar API adapter (via google-api-python-client)."""

    def __init__(
        self,
        credentials_path: str | None = None,
        token_path: str | None = None,
        calendars: list[dict[str, str]] | None = None,
    ) -> None:
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.calendars = calendars or [{"id": "primary", "name": "Primary Calendar"}]
        self._service: Any = None

    def _get_service(self) -> Any:
        if self._service is not None:
            return self._service
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from googleapiclient.discovery import build
        except ImportError as exc:
            raise ImportError("google-api-python-client is required for Google Calendar") from exc
        creds = None
        if self.token_path:
            creds = Credentials.from_authorized_user_file(self.token_path)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                raise RuntimeError("No valid Google credentials found")
        self._service = build("calendar", "v3", credentials=creds)
        return self._service

    def list_calendars(self) -> list[Calendar]:
        if self.calendars:
            return [
                Calendar(
                    calendar_id=c.get("id", "primary"),
                    name=c.get("name", "Primary"),
                    description=c.get("description", ""),
                    color=c.get("color", ""),
                    supported_components=["VEVENT"],
                )
                for c in self.calendars
            ]
        return [Calendar(calendar_id="primary", name="Primary Calendar")]

    def get_events(
        self, start: datetime, end: datetime, calendar_id: str | None = None
    ) -> list[CalendarEvent]:
        cal_id = calendar_id or "primary"
        svc = self._get_service()
        resp = (
            svc.events()
            .list(
                calendarId=cal_id,
                timeMin=start.isoformat(),
                timeMax=end.isoformat(),
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        events: list[CalendarEvent] = []
        for item in resp.get("items", []):
            start_str = item.get("start", {}).get("dateTime", item.get("start", {}).get("date", ""))
            end_str = item.get("end", {}).get("dateTime", item.get("end", {}).get("date", ""))
            try:
                start_dt = datetime.fromisoformat(start_str.replace("Z", "+00:00"))
                end_dt = datetime.fromisoformat(end_str.replace("Z", "+00:00"))
            except ValueError:
                continue
            attendees = [
                a.get("email", "") for a in item.get("attendees", []) if a.get("email")
            ]
            events.append(
                CalendarEvent(
                    event_id=item.get("id", ""),
                    calendar_id=cal_id,
                    title=item.get("summary", "(无标题)"),
                    start=start_dt,
                    end=end_dt,
                    description=item.get("description", ""),
                    location=item.get("location", ""),
                    attendees=attendees,
                    organizer=item.get("organizer", {}).get("email", ""),
                    uid=item.get("iCalUID", ""),
                )
            )
        return events

    def create_event(
        self,
        title: str,
        start: datetime,
        end: datetime,
        description: str = "",
        attendees: list[str] | None = None,
        location: str = "",
        calendar_id: str | None = None,
    ) -> CalendarEvent:
        cal_id = calendar_id or "primary"
        svc = self._get_service()
        event: dict[str, Any] = {
            "summary": title,
            "description": description,
            "location": location,
            "start": {"dateTime": start.isoformat()},
            "end": {"dateTime": end.isoformat()},
        }
        if attendees:
            event["attendees"] = [{"email": a} for a in attendees]
        created = svc.events().insert(calendarId=cal_id, body=event).execute()
        return CalendarEvent(
            event_id=created.get("id", ""),
            calendar_id=cal_id,
            title=title,
            start=start,
            end=end,
            description=description,
            location=location,
            attendees=attendees or [],
            organizer=created.get("organizer", {}).get("email", ""),
            uid=created.get("iCalUID", ""),
        )

    def update_event(self, event_id: str, updates: dict[str, Any]) -> CalendarEvent:
        cal_id = updates.get("calendar_id", "primary")
        svc = self._get_service()
        patch: dict[str, Any] = {}
        for k in ("summary", "description", "location"):
            if k in updates:
                patch[k] = updates[k]
        if "start" in updates:
            patch["start"] = {"dateTime": updates["start"].isoformat()}
        if "end" in updates:
            patch["end"] = {"dateTime": updates["end"].isoformat()}
        updated = svc.events().patch(calendarId=cal_id, eventId=event_id, body=patch).execute()
        return CalendarEvent(
            event_id=updated.get("id", ""),
            calendar_id=cal_id,
            title=updated.get("summary", ""),
            start=datetime.fromisoformat(
                updated.get("start", {}).get("dateTime", "").replace("Z", "+00:00")
            ),
            end=datetime.fromisoformat(
                updated.get("end", {}).get("dateTime", "").replace("Z", "+00:00")
            ),
            description=updated.get("description", ""),
            location=updated.get("location", ""),
        )

    def delete_event(self, event_id: str) -> bool:
        cal_id = "primary"
        svc = self._get_service()
        try:
            svc.events().delete(calendarId=cal_id, eventId=event_id).execute()
            return True
        except Exception:  # noqa: BLE001
            return False


class OutlookCalendarAdapter(BaseCalendarAdapter):
    """Microsoft Outlook / Microsoft Graph API adapter."""

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        tenant_id: str = "common",
        calendars: list[dict[str, str]] | None = None,
    ) -> None:
        self.client_id = client_id
        self.client_secret = client_secret
        self.tenant_id = tenant_id
        self.calendars = calendars or [{"id": "primary", "name": "Calendar"}]
        self._access_token: str | None = None

    def _get_token(self) -> str:
        import urllib.error
        import urllib.parse
        import urllib.request

        if self._access_token:
            return self._access_token
        url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        data = urllib.parse.urlencode(
            {
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "scope": "https://graph.microsoft.com/.default",
                "grant_type": "client_credentials",
            }
        ).encode()
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=30) as resp:
            token_data = resp.read().decode()
        token_str: str = json.loads(token_data)["access_token"]
        self._access_token = token_str
        return token_str

    def _graph_request(
        self, path: str, method: str = "GET", body: dict | None = None
    ) -> dict:
        import urllib.error
        import urllib.request

        token = self._get_token()
        url = f"https://graph.microsoft.com/v1.0{path}"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        data = json.dumps(body).encode() if body else None  # type: ignore
        req = urllib.request.Request(url, data=data, headers=headers)
        req.get_method = lambda: method  # type: ignore[method-assign,return-value]
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())

    def list_calendars(self) -> list[Calendar]:
        if self.calendars:
            return [
                Calendar(
                    calendar_id=c.get("id", "primary"),
                    name=c.get("name", "Calendar"),
                    description="",
                    supported_components=["VEVENT"],
                )
                for c in self.calendars
            ]
        return [Calendar(calendar_id="primary", name="Calendar")]

    def get_events(
        self, start: datetime, end: datetime, calendar_id: str | None = None
    ) -> list[CalendarEvent]:
        import urllib.parse

        cal_id = calendar_id or "primary"
        params = urllib.parse.urlencode(
            {
                "$filter": f"start/dateTime ge '{start.isoformat()}' and end/dateTime le '{end.isoformat()}'",
                "$orderby": "start/dateTime",
            }
        )
        resp = self._graph_request(f"/me/calendars/{cal_id}/events?{params}")
        events: list[CalendarEvent] = []
        for item in resp.get("value", []):
            try:
                start_dt = datetime.fromisoformat(
                    item["start"]["dateTime"].replace("Z", "+00:00")
                )
                end_dt = datetime.fromisoformat(item["end"]["dateTime"].replace("Z", "+00:00"))
            except (KeyError, ValueError):
                continue
            events.append(
                CalendarEvent(
                    event_id=item.get("id", ""),
                    calendar_id=cal_id,
                    title=item.get("subject", "(无标题)"),
                    start=start_dt,
                    end=end_dt,
                    description=item.get("bodyPreview", ""),
                    location=item.get("location", {}).get("displayName", ""),
                    attendees=[
                        a.get("emailAddress", {}).get("address", "")
                        for a in item.get("attendees", [])
                    ],
                    organizer=item.get("organizer", {})
                    .get("emailAddress", {})
                    .get("address", ""),
                )
            )
        return events

    def create_event(
        self,
        title: str,
        start: datetime,
        end: datetime,
        description: str = "",
        attendees: list[str] | None = None,
        location: str = "",
        calendar_id: str | None = None,
    ) -> CalendarEvent:
        cal_id = calendar_id or "primary"
        body: dict[str, Any] = {
            "subject": title,
            "body": {"contentType": "text", "content": description},
            "start": {"dateTime": start.isoformat(), "timeZone": "UTC"},
            "end": {"dateTime": end.isoformat(), "timeZone": "UTC"},
            "location": {"displayName": location},
        }
        if attendees:
            body["attendees"] = [
                {"emailAddress": {"address": a, "name": a}} for a in attendees
            ]
        created = self._graph_request(f"/me/calendars/{cal_id}/events", "POST", body)
        return CalendarEvent(
            event_id=created.get("id", ""),
            calendar_id=cal_id,
            title=title,
            start=start,
            end=end,
            description=description,
            location=location,
            attendees=attendees or [],
        )

    def update_event(self, event_id: str, updates: dict[str, Any]) -> CalendarEvent:
        cal_id = updates.get("calendar_id", "primary")
        body: dict[str, Any] = {}
        for k in ("subject", "body", "location"):
            if k in updates:
                body[k] = updates[k]
        updated = self._graph_request(f"/me/calendars/{cal_id}/events/{event_id}", "PATCH", body)
        return CalendarEvent(
            event_id=updated.get("id", event_id),
            calendar_id=cal_id,
            title=updated.get("subject", ""),
            start=datetime.fromisoformat(
                updated.get("start", {}).get("dateTime", "").replace("Z", "+00:00")
            ),
            end=datetime.fromisoformat(
                updated.get("end", {}).get("dateTime", "").replace("Z", "+00:00")
            ),
        )

    def delete_event(self, event_id: str) -> bool:
        try:
            self._graph_request(f"/me/events/{event_id}", "DELETE")
            return True
        except Exception:  # noqa: BLE001
            return False


# ---------------------------------------------------------------------------
# CalDAV factory
# ---------------------------------------------------------------------------

_PLATFORM_ADAPTERS: dict[str, type[BaseCalendarAdapter]] = {
    "icloud": AppleICloudAdapter,
    "google": GoogleCalendarAdapter,
    "outlook": OutlookCalendarAdapter,
}


def create_adapter(
    platform: str,
    **kwargs: Any,
) -> BaseCalendarAdapter:
    """Factory: create a calendar adapter by platform name."""
    cls = _PLATFORM_ADAPTERS.get(platform.lower())
    if cls is None:
        raise ValueError(
            f"Unknown calendar platform: '{platform}'. "
            f"Supported: {list(_PLATFORM_ADAPTERS.keys())}"
        )
    return cls(**kwargs)


# ---------------------------------------------------------------------------
# CalendarTool
# ---------------------------------------------------------------------------


class CalendarTool(BaseTool):
    """
    BOS tool for calendar operations via CalDAV.

    Supported platforms: Apple iCloud, Google Calendar, Microsoft Outlook.
    """

    tool_name = "calendar"

    def __init__(
        self,
        config: ToolConfig | None = None,
        adapter: BaseCalendarAdapter | None = None,
        platform: str = "icloud",
        fact_graph=None,
        **adapter_kwargs: Any,
    ) -> None:
        cfg = config or ToolConfig(
            name="calendar",
            enabled=True,
            mcp_namespace="calendar_events",
        )
        super().__init__(cfg)
        self._adapter = adapter
        self._platform = platform
        self._adapter_kwargs = adapter_kwargs
        self._fact_graph = fact_graph
        self._initialized = False

    def initialize(self) -> None:
        if self._adapter is None:
            self._adapter = create_adapter(self._platform, **self._adapter_kwargs)
        self._initialized = True
        super().initialize()

    def _do_execute(self, request: ToolRequest) -> ToolResult:
        action = request.action
        params = request.params

        if action == "list_calendars":
            return self._list_calendars(params)
        if action == "get_events":
            return self._get_events(params)
        if action == "create_event":
            return self._create_event(params)
        if action == "update_event":
            return self._update_event(params)
        if action == "delete_event":
            return self._delete_event(params)
        if action == "check_conflicts":
            return self._check_conflicts(params)
        if action == "sync_to_factgraph":
            return self._sync_to_factgraph(params)

        return ToolResult(
            success=False,
            error=(
                f"Unknown action: '{action}'. "
                f"Valid actions: list_calendars, get_events, create_event, "
                f"update_event, delete_event, check_conflicts, sync_to_factgraph"
            ),
            status=ToolStatus.FAILURE,
        )

    def _list_calendars(self, params: dict) -> ToolResult:  # noqa: ARG001
        if not self._initialized:
            self.initialize()
        try:
            calendars = self._adapter.list_calendars()  # type: ignore[union-attr]
            return ToolResult(
                success=True,
                data=[cal.__dict__ for cal in calendars],
                metadata={"count": len(calendars)},
                status=ToolStatus.SUCCESS,
            )
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), status=ToolStatus.FAILURE)

    def _get_events(self, params: dict) -> ToolResult:
        if not self._initialized:
            self.initialize()
        from dateutil.parser import parse as parse_dt

        start_str = params.get("start_date", params.get("start"))
        end_str = params.get("end_date", params.get("end"))
        if not start_str or not end_str:
            return ToolResult(
                success=False,
                error="start_date and end_date are required",
                status=ToolStatus.FAILURE,
            )
        try:
            start = parse_dt(start_str)
            end = parse_dt(end_str)
        except (ValueError, TypeError) as exc:
            return ToolResult(
                success=False,
                error=f"Invalid date format: {exc}",
                status=ToolStatus.FAILURE,
            )
        calendar_id = params.get("calendar_id")
        try:
            events = self._adapter.get_events(start, end, calendar_id)  # type: ignore[union-attr]
            return ToolResult(
                success=True,
                data=[e.to_dict() for e in events],
                metadata={"count": len(events), "start": start_str, "end": end_str},
                status=ToolStatus.SUCCESS,
            )
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), status=ToolStatus.FAILURE)

    def _create_event(self, params: dict) -> ToolResult:
        if not self._initialized:
            self.initialize()
        from dateutil.parser import parse as parse_dt

        title = params.get("title", "Untitled Event")
        start_str = params.get("start")
        end_str = params.get("end")
        if not start_str or not end_str:
            return ToolResult(
                success=False,
                error="start and end are required",
                status=ToolStatus.FAILURE,
            )
        try:
            start = parse_dt(start_str)
            end = parse_dt(end_str)
        except (ValueError, TypeError) as exc:
            return ToolResult(
                success=False,
                error=f"Invalid date format: {exc}",
                status=ToolStatus.FAILURE,
            )
        try:
            event = self._adapter.create_event(  # type: ignore[union-attr]
                title=title,
                start=start,
                end=end,
                description=params.get("description", ""),
                attendees=params.get("attendees"),
                location=params.get("location", ""),
                calendar_id=params.get("calendar_id"),
            )
            self._ingest_to_factgraph(event)
            return ToolResult(
                success=True,
                data=event.to_dict(),
                metadata={"event_id": event.event_id},
                status=ToolStatus.SUCCESS,
            )
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), status=ToolStatus.FAILURE)

    def _update_event(self, params: dict) -> ToolResult:
        if not self._initialized:
            self.initialize()
        event_id = params.get("event_id")
        if not event_id:
            return ToolResult(
                success=False,
                error="event_id is required",
                status=ToolStatus.FAILURE,
            )
        try:
            event = self._adapter.update_event(event_id, params)  # type: ignore[union-attr]
            return ToolResult(
                success=True,
                data=event.to_dict(),
                metadata={"event_id": event.event_id},
                status=ToolStatus.SUCCESS,
            )
        except NotImplementedError:
            return ToolResult(
                success=False,
                error="update_event not supported for this platform",
                status=ToolStatus.FAILURE,
            )
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), status=ToolStatus.FAILURE)

    def _delete_event(self, params: dict) -> ToolResult:
        if not self._initialized:
            self.initialize()
        event_id = params.get("event_id")
        if not event_id:
            return ToolResult(
                success=False,
                error="event_id is required",
                status=ToolStatus.FAILURE,
            )
        try:
            deleted = self._adapter.delete_event(event_id)  # type: ignore[union-attr]
            if deleted:
                return ToolResult(
                    success=True,
                    data={"deleted": True, "event_id": event_id},
                    status=ToolStatus.SUCCESS,
                )
            return ToolResult(
                success=False,
                error="Delete operation returned false",
                status=ToolStatus.FAILURE,
            )
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), status=ToolStatus.FAILURE)

    def _check_conflicts(self, params: dict) -> ToolResult:
        if not self._initialized:
            self.initialize()
        from dateutil.parser import parse as parse_dt

        start_str = params.get("start")
        end_str = params.get("end")
        if not start_str or not end_str:
            return ToolResult(
                success=False,
                error="start and end are required",
                status=ToolStatus.FAILURE,
            )
        try:
            start = parse_dt(start_str)
            end = parse_dt(end_str)
            # Normalize to UTC-aware datetimes for comparison
            if start.tzinfo is None:
                start = start.replace(tzinfo=datetime.UTC)
            if end.tzinfo is None:
                end = end.replace(tzinfo=datetime.UTC)
        except (ValueError, TypeError) as exc:
            return ToolResult(
                success=False,
                error=f"Invalid date format: {exc}",
                status=ToolStatus.FAILURE,
            )
        try:
            events = self._adapter.get_events(start, end)  # type: ignore[union-attr]
            conflicts = [e.to_dict() for e in events if e.start < end and e.end > start]
            return ToolResult(
                success=True,
                data={
                    "has_conflicts": len(conflicts) > 0,
                    "conflicts": conflicts,
                    "count": len(conflicts),
                },
                metadata={"checked_start": start_str, "checked_end": end_str},
                status=ToolStatus.SUCCESS,
            )
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), status=ToolStatus.FAILURE)

    def _sync_to_factgraph(self, params: dict) -> ToolResult:
        if not self._initialized:
            self.initialize()
        from dateutil.parser import parse as parse_dt

        start_str = params.get("start_date")
        end_str = params.get("end_date")
        if not start_str or not end_str:
            return ToolResult(
                success=False,
                error="start_date and end_date are required",
                status=ToolStatus.FAILURE,
            )
        try:
            start = parse_dt(start_str)
            end = parse_dt(end_str)
        except (ValueError, TypeError) as exc:
            return ToolResult(
                success=False,
                error=f"Invalid date format: {exc}",
                status=ToolStatus.FAILURE,
            )
        try:
            events = self._adapter.get_events(start, end)  # type: ignore[union-attr]
            for event in events:
                self._ingest_to_factgraph(event)
            return ToolResult(
                success=True,
                data={
                    "synced": len(events),
                    "event_ids": [e.event_id for e in events],
                },
                metadata={"count": len(events)},
                status=ToolStatus.SUCCESS,
            )
        except Exception as exc:  # noqa: BLE001
            return ToolResult(success=False, error=str(exc), status=ToolStatus.FAILURE)

    def _ingest_to_factgraph(self, event: CalendarEvent) -> None:
        """Ingest a calendar event into FactGraph as knowledge triples."""
        if self._fact_graph is None:
            try:
                from ...D_Memory.organs.fact_graph import get_fact_graph

                self._fact_graph = get_fact_graph()
            except ImportError:
                _log.warning(
                    "[CalendarTool] FactGraph not available, skipping ingestion"
                )
                return
        try:
            node = f"event:{event.event_id}"
            self._fact_graph.add_fact(
                sub=node,
                pred="rdf:type",
                obj="cal:Event",
                metadata={"source": "calendar_tool"},
            )
            self._fact_graph.add_fact(
                sub=node,
                pred="cal:title",
                obj=event.title,
                metadata={"source": "calendar_tool"},
            )
            self._fact_graph.add_fact(
                sub=node,
                pred="cal:start",
                obj=event.start.isoformat(),
                metadata={"source": "calendar_tool"},
            )
            self._fact_graph.add_fact(
                sub=node,
                pred="cal:end",
                obj=event.end.isoformat(),
                metadata={"source": "calendar_tool"},
            )
            if event.organizer:
                self._fact_graph.add_fact(
                    sub=node,
                    pred="cal:organizer",
                    obj=event.organizer,
                    metadata={"source": "calendar_tool"},
                )
            for att in event.attendees:
                self._fact_graph.add_fact(
                    sub=node,
                    pred="cal:attendee",
                    obj=att,
                    metadata={"source": "calendar_tool"},
                )
            _log.debug(
                "[CalendarTool] Ingested event %s (%s) into FactGraph",
                event.event_id,
                event.title,
            )
        except Exception as exc:  # noqa: BLE001
            _log.warning("[CalendarTool] FactGraph ingestion failed: %s", exc)


# ---------------------------------------------------------------------------
# MCP handler wrappers (for direct MCP registration)
# ---------------------------------------------------------------------------


def _parse_calendar_dates(params: dict) -> tuple[datetime, datetime]:
    from dateutil.parser import parse as parse_dt

    start_str = params.get("start_date", params.get("start"))
    end_str = params.get("end_date", params.get("end"))
    if not start_str or not end_str:
        raise ValueError("start_date and end_date are required")
    return parse_dt(start_str), parse_dt(end_str)


def _detect_platform() -> str:
    import os

    for candidate in ("icloud", "google", "outlook"):
        if os.environ.get(f"BOS_CALENDAR_{candidate.upper()}_ENABLED"):
            return candidate
    return "icloud"


def tool_calendar_list_calendars(params: dict, ctx: Any) -> dict:  # noqa: ARG001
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


def tool_calendar_get_events(params: dict, ctx: Any) -> dict:  # noqa: ARG001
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


def tool_calendar_create_event(params: dict, ctx: Any) -> dict:  # noqa: ARG001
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


def tool_calendar_update_event(params: dict, ctx: Any) -> dict:  # noqa: ARG001
    try:
        tool = CalendarTool(platform=_detect_platform())
        tool.initialize()
        result = tool.execute(
            ToolRequest(tool_name="calendar", action="update_event", params=params)
        )
        return {"event": result.data, "success": result.success, "error": result.error}
    except Exception as exc:  # noqa: BLE001
        return {"event": None, "success": False, "error": str(exc)}


def tool_calendar_delete_event(params: dict, ctx: Any) -> dict:  # noqa: ARG001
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


def tool_calendar_check_conflicts(params: dict, ctx: Any) -> dict:  # noqa: ARG001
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
