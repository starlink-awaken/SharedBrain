from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.2.0
Owner: "@Builder"
Layer: L0
Summary: HTTP client for communicating with the B-OS daemon REST API.
Tags:
  - cli
  - http-client
  - daemon
  - preflight
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Api Client ≡ Client
# 内涵 ≝ {Api, Client}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ApiClient)}
# 功能 ⊢ {Api_Client, Init_Api, Validate_Client}
# =============================================================================
import functools
import json
import os
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from typing import Any, ParamSpec, TypeVar

from nucleus.Z_Microkernel.infrastructure.bos_daemon.execution_contract import (
    CONTROL_PLANE_MODE_SESSION_GATE,
    describe_bos_uri_contract,
)

from .ui import print_warning

_BOS_API_PORT = int(os.environ.get("BOS_API_PORT", "7420"))
DAEMON_URL = os.environ.get("BOS_DAEMON_URL", f"http://127.0.0.1:{_BOS_API_PORT}")
DAEMON_START_HINT = (
    'PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" '
    "uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420"
)
_SESSION_FILE = ".bos_session"
_P = ParamSpec("_P")
_R = TypeVar("_R")


def _error_payload(
    code: str,
    message: str,
    *,
    hint: str = "",
    retryable: bool = False,
    detail: dict[str, Any] | None = None,
    component: str = "bos_cli.api_client",
) -> dict[str, Any]:
    return {
        "status": "error",
        "message": message,
        "error": {
            "code": code,
            "component": component,
            "message": message,
            "hint": hint,
            "retryable": retryable,
            "detail": detail or {},
        },
    }


class DaemonConnectionError(Exception):
    def __init__(self, message: str, *, url: str = DAEMON_URL) -> None:
        super().__init__(message)
        self.message = message
        self.url = url

    def to_payload(self) -> dict[str, Any]:
        return _error_payload(
            "daemon_unreachable",
            self.message,
            hint=f"Run `{DAEMON_START_HINT}` in another terminal.",
            retryable=True,
            detail={"url": self.url},
        )


def daemon_preflight(timeout_s: float = 2.0) -> tuple[bool, float | None]:
    """Quick health check against the running B-OS daemon.

    Sends a GET to ``/health`` on :data:`DAEMON_URL` with *timeout_s* seconds.

    Returns:
        ``(True, latency_ms)`` when the daemon responds successfully.
        ``(False, None)`` when the daemon is unreachable or times out.
    """
    port = int(os.environ.get("BOS_API_PORT", "7420"))
    base = os.environ.get("BOS_DAEMON_URL", f"http://127.0.0.1:{port}")
    url = f"{base}/health"
    try:
        t0 = time.monotonic()
        with urllib.request.urlopen(url, timeout=timeout_s):
            latency_ms = (time.monotonic() - t0) * 1000.0
        return True, latency_ms
    except (OSError, ValueError):
        return False, None


def daemon_guard(offline_ok: bool = False) -> Callable[[Callable[_P, _R]], Callable[_P, _R | None]]:
    """Decorator factory that gates a CLI handler behind a daemon preflight check.

    Args:
        offline_ok: When ``True`` the decorated handler runs even if the daemon
            is offline (OFFLINE_CAPABLE commands).  When ``False`` (default) an
            offline daemon causes an early exit with a human-readable message.

    Usage::

        @daemon_guard()
        def handle_some_command(args):
            ...

        @daemon_guard(offline_ok=True)
        def handle_offline_command(args):
            ...
    """

    def decorator(fn: Callable[_P, _R]) -> Callable[_P, _R | None]:
        @functools.wraps(fn)
        def wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _R | None:
            is_online, _latency = daemon_preflight()
            if not is_online and not offline_ok:
                print_warning(
                    "Daemon offline — run: bos daemon start\n"
                    "[offline mode] Some features unavailable."
                )
                return None
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def _load_active_session_metadata() -> dict[str, str] | None:
    session_path = os.path.join(os.getcwd(), _SESSION_FILE)
    try:
        with open(session_path, encoding="utf-8") as handle:
            raw = json.load(handle)
    except (OSError, ValueError, json.JSONDecodeError):
        return None
    if not isinstance(raw, dict):
        return None
    session_id = raw.get("session_id")
    role_id = raw.get("role_id")
    if not isinstance(session_id, str) or not session_id:
        return None
    if not isinstance(role_id, str) or not role_id:
        return None
    return {"session_id": session_id, "role_id": role_id}


def _derive_session_policies(role_id: str, soul: dict[str, Any] | None) -> list[dict[str, Any]]:
    raw_constraints: list[Any] = []
    if isinstance(soul, dict):
        root_constraints = soul.get("constraints", [])
        if isinstance(root_constraints, list):
            raw_constraints.extend(root_constraints)
        characteristics = soul.get("characteristics")
        if isinstance(characteristics, dict):
            nested_constraints = characteristics.get("constraints", [])
            if isinstance(nested_constraints, list):
                raw_constraints.extend(nested_constraints)

    policies: list[dict[str, Any]] = []
    for item in raw_constraints:
        if not isinstance(item, dict):
            continue
        effect = item.get("effect")
        if effect not in {"allow", "deny", "require_approval", "observe_only"}:
            continue
        resource = item.get("resource", "bos://execution/*")
        if not isinstance(resource, str) or not resource:
            continue
        raw_actions = item.get("actions", item.get("action", ["call"]))
        if isinstance(raw_actions, str):
            actions = [raw_actions]
        elif isinstance(raw_actions, list):
            actions = [action for action in raw_actions if isinstance(action, str) and action]
        else:
            actions = ["call"]
        if not actions:
            actions = ["call"]
        for action in actions:
            policy = {
                "role_id": role_id,
                "resource": resource,
                "action": action,
                "effect": effect,
                "reason": item.get("reason", "session-derived role policy"),
            }
            approval_type = item.get("required_approval_type")
            if isinstance(approval_type, str) and approval_type:
                policy["required_approval_type"] = approval_type
            policies.append(policy)

    if policies:
        return policies

    return [
        {
            "role_id": role_id,
            "resource": "bos://execution/*",
            "action": "call",
            "effect": "allow",
            "reason": "active possession session",
        }
    ]


def _build_session_control_plane(uri: str) -> dict[str, Any] | None:
    contract = describe_bos_uri_contract(uri)
    if contract["control_plane_mode"] != CONTROL_PLANE_MODE_SESSION_GATE:
        return None

    session = _load_active_session_metadata()
    if session is None:
        return None

    role_id = session["role_id"]
    session_id = session["session_id"]
    soul: dict[str, Any] | None = None
    try:
        session_payload = make_request(f"/bos/session/{session_id}")
    except DaemonConnectionError:
        session_payload = None
    if isinstance(session_payload, dict) and session_payload.get("status") == "success":
        maybe_soul = session_payload.get("soul")
        if isinstance(maybe_soul, dict):
            soul = maybe_soul
            identity = soul.get("identity")
            if isinstance(identity, dict):
                remote_role_id = identity.get("role_id")
                if isinstance(remote_role_id, str) and remote_role_id:
                    role_id = remote_role_id

    return {
        "role_state": {
            "role_id": role_id,
            "binding_strategy": "on_demand",
            "current_worker": None,
            "current_task_id": None,
            "session_id": session_id,
            "last_active": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "accumulated_load": 0.0,
            "version": 1,
        },
        "policies": _derive_session_policies(role_id, soul),
    }


def make_request(path: str, method: str = "GET", payload: dict = None) -> dict:
    url = f"{DAEMON_URL}{path}"
    data = None
    headers = {"Accept": "application/json"}

    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req, timeout=5.0) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        try:
            error_data = json.loads(e.read().decode())
            if isinstance(error_data, dict) and error_data.get("status") == "error":
                payload_data = dict(error_data)
                payload_data.setdefault(
                    "error",
                    {
                        "code": "daemon_http_error",
                        "component": "bos_daemon.http",
                        "message": payload_data.get("message", e.reason),
                        "hint": "",
                        "retryable": False,
                        "detail": {"http_status": e.code},
                    },
                )
                payload_data["error"].setdefault("detail", {})
                payload_data["error"]["detail"].setdefault("http_status", e.code)
                return payload_data
            return _error_payload(
                "daemon_http_error",
                str(error_data.get("message", e.reason)),
                detail={"http_status": e.code},
                component="bos_daemon.http",
            )
        except (json.JSONDecodeError, ValueError, OSError):
            return _error_payload(
                "daemon_http_error",
                f"Daemon Error {e.code}: {e.reason}",
                detail={"http_status": e.code},
                component="bos_daemon.http",
            )
        finally:
            e.close()
    except urllib.error.URLError as e:
        raise DaemonConnectionError(
            f"Could not connect to B-OS Daemon at {DAEMON_URL}. Is it running?",
            url=DAEMON_URL,
        ) from e
    except (OSError, ValueError) as e:
        if os.environ.get("BOS_DEBUG"):
            import traceback

            traceback.print_exc()
        return _error_payload(
            "daemon_client_error",
            f"Unexpected error communicating with daemon: {e}",
            component="bos_cli.api_client",
        )


def bos_call(
    uri: str,
    payload: dict | None = None,
    *,
    control_plane: dict[str, Any] | None = None,
) -> dict:
    params = dict(payload or {})
    if control_plane is None:
        control_plane = _build_session_control_plane(uri)
    if control_plane is not None:
        params["_control_plane"] = control_plane
    return make_request("/bos/rpc", method="POST", payload={"uri": uri, "params": params})


def submit_approval(
    proposal_id: str,
    *,
    approver: str,
    reason: str,
    decision: str = "approve",
) -> dict:
    return make_request(
        "/approval/submit",
        method="POST",
        payload={
            "proposal_id": proposal_id,
            "decision": decision,
            "approver": approver,
            "reason": reason,
        },
    )


def list_pending_approvals(*, limit: int = 20) -> dict:
    return make_request(f"/approval/pending?limit={limit}")


def get_pending_approval(proposal_id: str) -> dict:
    return make_request(f"/approval/pending/{proposal_id}")
