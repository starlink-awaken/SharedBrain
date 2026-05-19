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
# Adapters ≡ Module
# 内涵 ≝ {Adapters}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Adapters)}
# 功能 ⊢ {Init_Adapters, Execute_Adapters, Validate_Adapters}
# =============================================================================

# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---

import json
import logging
import uuid
from datetime import datetime
from typing import Any

from .models import Calendar, CalendarEvent

_log = logging.getLogger(__name__)


class BaseCalendarAdapter:
    """Base class for CalDAV platform adapters."""

    def list_calendars(self) -> list[Calendar]:
        """Return all accessible calendars."""
        return []

    def get_events(
        self, start: datetime, end: datetime, calendar_id: str | None = None
    ) -> list[CalendarEvent]:
        """Fetch events in the given time range."""
        return []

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
        return CalendarEvent(
            event_id="",
            calendar_id=calendar_id or "",
            title=title,
            start=start,
            end=end,
            description=description,
            location=location,
            attendees=attendees or [],
        )

    def update_event(self, event_id: str, updates: dict[str, Any]) -> CalendarEvent:
        """Update an existing event."""
        return CalendarEvent(
            event_id=event_id,
            calendar_id=updates.get("calendar_id", ""),
            title=updates.get("title", ""),
            start=updates.get("start", datetime.now(datetime.UTC)),
            end=updates.get("end", datetime.now(datetime.UTC)),
            description=updates.get("description", ""),
            location=updates.get("location", ""),
        )

    def delete_event(self, event_id: str) -> bool:
        """Delete an event by ID."""
        return True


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
        _log.warning("iCloud event update not yet implemented (event_id=%s)", event_id)
        raise RuntimeError("iCloud event update not yet implemented")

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

    def _get_service(self) -> object:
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
        import urllib.error  # noqa: F401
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
        import urllib.error  # noqa: F401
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


_PLATFORM_ADAPTERS: dict[str, type[BaseCalendarAdapter]] = {
    "icloud": AppleICloudAdapter,
    "google": GoogleCalendarAdapter,
    "outlook": OutlookCalendarAdapter,
}


def create_adapter(
    platform: str,
    **kwargs: object,
) -> BaseCalendarAdapter:
    """Factory: create a calendar adapter by platform name."""
    cls = _PLATFORM_ADAPTERS.get(platform.lower())
    if cls is None:
        raise ValueError(
            f"Unknown calendar platform: '{platform}'. "
            f"Supported: {list(_PLATFORM_ADAPTERS.keys())}"
        )
    return cls(**kwargs)
