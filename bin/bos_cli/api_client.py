"""
---
Type: Tool
Status: ACTIVE
Version: 1.1.0
Owner: "@Builder"
Layer: L0
Summary: HTTP client for communicating with the B-OS daemon REST API.
Tags:
  - cli
  - http-client
  - daemon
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

import json
import os
import sys
import urllib.error
import urllib.request

from .ui import print_error

_BOS_API_PORT = int(os.environ.get("BOS_API_PORT", "7420"))
DAEMON_URL = os.environ.get("BOS_DAEMON_URL", f"http://127.0.0.1:{_BOS_API_PORT}")

class DaemonConnectionError(Exception):
    pass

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
            print_error(f"Daemon API Error {e.code}: {error_data.get('message', e.reason)}")
        except Exception:
            print_error(f"Daemon Error {e.code}: {e.reason}")
        sys.exit(1)
    except urllib.error.URLError as e:
        raise DaemonConnectionError(f"Could not connect to B-OS Daemon at {DAEMON_URL}. Is it running?") from e
    except Exception as e:
        if os.environ.get("BOS_DEBUG"):
            import traceback
            traceback.print_exc()
        print_error(f"Unexpected error communicating with daemon: {e}")
        sys.exit(1)

def bos_call(uri: str, payload: dict = None) -> dict:
    return make_request("/call", method="POST", payload={"uri": uri, "payload": payload or {}})

