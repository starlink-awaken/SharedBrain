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
from __future__ import annotations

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
from typing import Any

import click

from .ui import print_warning

_BOS_API_PORT = int(os.environ.get("BOS_API_PORT", "7420"))
DAEMON_URL = os.environ.get("BOS_DAEMON_URL", f"http://127.0.0.1:{_BOS_API_PORT}")
DAEMON_START_HINT = (
    'PYTHONPATH="$PWD/nucleus/Z-Microkernel/infrastructure:$PWD" '
    "uvicorn bos_daemon.api:app --host 127.0.0.1 --port 7420"
)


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
    except Exception:  # noqa: BLE001
        return False, None


def daemon_guard(offline_ok: bool = False) -> Callable[[Any], Any]:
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

    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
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
        except Exception:  # noqa: BLE001
            return _error_payload(
                "daemon_http_error",
                f"Daemon Error {e.code}: {e.reason}",
                detail={"http_status": e.code},
                component="bos_daemon.http",
            )
    except urllib.error.URLError as e:
        # UX-02: actionable error message with explicit next step
        click.echo("❌ Cannot connect to B-OS daemon")
        click.echo("   → Run: bos daemon start")
        click.echo(f"   → Expected: http://127.0.0.1:{_BOS_API_PORT}")
        raise DaemonConnectionError(
            f"Could not connect to B-OS Daemon at {DAEMON_URL}. Is it running?",
            url=DAEMON_URL,
        ) from e
    except Exception as e:  # noqa: BLE001
        if os.environ.get("BOS_DEBUG"):
            import traceback
            traceback.print_exc()
        return _error_payload(
            "daemon_client_error",
            f"Unexpected error communicating with daemon: {e}",
            component="bos_cli.api_client",
        )

def bos_call(uri: str, payload: dict = None) -> dict:
    return make_request("/bos/rpc", method="POST", payload={"uri": uri, "params": payload or {}})
