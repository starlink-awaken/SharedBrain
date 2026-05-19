from __future__ import annotations

#!/usr/bin/env python3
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
# Detect Api Drift ≡ API
# 内涵 ≝ {Detect, Api, Drift}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, DetectApiDrift)}
# 功能 ⊢ {Detect_Api, Api_Drift, Drift_Init}
# =============================================================================

"""
detect_api_drift.py

Detect differences between the BOS-URI v1 HTTP endpoints implemented in the
FastAPI daemon (rpc_dispatcher / control_plane / health_controller / dashboard)
and the OpenAPI 3.1 spec at docs/02-developers/03-api/openapi.yaml.

Exit codes:
  0 — no drift detected (all implemented endpoints are in openapi.yaml)
  1 — drift detected (missing or extra endpoints found)

Usage:
  python3 scripts/detect_api_drift.py
  python3 scripts/detect_api_drift.py --openapi-path docs/02-developers/03-api/openapi.yaml
  python3 scripts/detect_api_drift.py --repo-root /path/to/repo
"""


import argparse
import os
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. Source files that register FastAPI router endpoints
# ---------------------------------------------------------------------------

SOURCE_FILES = [
    "nucleus/Z-Microkernel/infrastructure/bos_daemon/rpc_dispatcher.py",
    "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
    "nucleus/Z-Microkernel/infrastructure/bos_daemon/health_controller.py",
    "nucleus/Z-Microkernel/infrastructure/bos_daemon/dashboard.py",
]

# Regex to match FastAPI @router decorators.
# Handles positional path: @router.get("/path", ...)
ROUTER_DECORATOR_RE = re.compile(
    r'@router\.(get|post|put|patch|delete|options|head)\s*\(\s*["\']([^"\']+)["\']'
)


def extract_endpoints_from_file(root: Path, rel_path: str) -> list[tuple[str, str]]:
    """Return list of (method_upper, /path) pairs from a single source file."""
    file_path = root / rel_path
    if not file_path.exists():
        return []
    content = file_path.read_text(encoding="utf-8")
    endpoints: list[tuple[str, str]] = []
    for m in ROUTER_DECORATOR_RE.finditer(content):
        method = m.group(1).upper()
        path = m.group(2)
        if not path.startswith("/"):
            path = "/" + path
        endpoints.append((method, path))
    return endpoints


def get_all_implemented_endpoints(repo_root: Path) -> set[tuple[str, str]]:
    """Return the full set of (METHOD, /path) pairs implemented in the daemon."""
    endpoints: set[tuple[str, str]] = set()
    for rel_path in SOURCE_FILES:
        for method, path in extract_endpoints_from_file(repo_root, rel_path):
            endpoints.add((method, path))
    return endpoints


# ---------------------------------------------------------------------------
# 2. Extract documented endpoints from openapi.yaml (no yaml parser needed)
# ---------------------------------------------------------------------------

def extract_openapi_endpoints(yaml_content: str) -> set[tuple[str, str]]:
    """
    Lightweight YAML endpoint extraction without a yaml parser dependency.
    Returns set of (METHOD_UPPER, /path).
    """
    endpoints: set[tuple[str, str]] = set()
    lines = yaml_content.splitlines()

    # Match path stanzas: "  /path:\n" — [^:\s]* (not +) so / matches too
    path_stanza_re = re.compile(r'^  (/[^:\s]*):\s*$', re.MULTILINE)
    method_re = re.compile(r'^\s+(get|post|put|patch|delete|options|head):\s*$', re.MULTILINE)

    i = 0
    while i < len(lines):
        line = lines[i]
        m = path_stanza_re.match(line)
        if m:
            path = m.group(1)
            j = i + 1
            # Scan following indented lines for HTTP method keys
            while j < len(lines) and lines[j] and lines[j][0] in "  ":
                method_m = method_re.match(lines[j])
                if method_m:
                    endpoints.add((method_m.group(1).upper(), path))
                    # Skip the rest of this method's indented block
                    indent = len(lines[j]) - len(lines[j].lstrip())
                    j += 1
                    while j < len(lines) and lines[j] and (len(lines[j]) - len(lines[j].lstrip())) > indent:
                        j += 1
                    continue
                j += 1
            i = j
            continue
        i += 1

    return endpoints


# ---------------------------------------------------------------------------
# 3. Drift detection
# ---------------------------------------------------------------------------

# FastAPI auto-registered paths that are not part of the v1 API surface
# Also excludes MCP tool endpoints registered by the separate MCP server subsystem
KNOWN_EXCLUDED: set[tuple[str, str]] = {
    ("GET", "/openapi.json"),
    ("GET", "/docs"),
    ("GET", "/redoc"),
    ("GET", "/tools/list"),
    ("POST", "/tools/call"),
}


def detect_drift(
    implemented: set[tuple[str, str]],
    documented: set[tuple[str, str]],
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """
    Compare implemented vs documented endpoints.

    Drift detection philosophy:
    - Missing (implemented but not in spec): always an error (unstable API)
    - Extra (in spec but not scanned): not an error, may be from separate
      subsystems (MCP server, future v2 paths) not covered by current scan.
    """
    implemented_clean = implemented - KNOWN_EXCLUDED
    missing = sorted(implemented_clean - documented)
    extra = sorted(documented - implemented_clean)
    return missing, extra


# ---------------------------------------------------------------------------
# 4. Reporting
# ---------------------------------------------------------------------------

_NO_COLOR = os.environ.get("NO_COLOR", "") or os.environ.get("TERM", "") == "dumb"

C_R = "\033[91m"  # red
C_Y = "\033[93m"  # yellow
C_G = "\033[92m"  # green
C_Z = "\033[0m"   # reset


def color(code: str, text: str) -> str:
    return f"{code}{text}{C_Z}" if not _NO_COLOR else text


# ---------------------------------------------------------------------------
# 5. CLI entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Detect drift between BOS-URI v1 API implementation and OpenAPI spec."
    )
    parser.add_argument(
        "--openapi-path",
        default="docs/02-developers/03-api/openapi.yaml",
        help="Path to openapi.yaml (relative to repo root)",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).parent.parent,
        help="Repository root path",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Verbose output"
    )
    args = parser.parse_args()

    repo_root: Path = args.repo_root
    openapi_path = repo_root / args.openapi_path

    if not openapi_path.exists():
        print(f"ERROR: openapi.yaml not found at {openapi_path}", file=sys.stderr)
        sys.exit(1)

    # Extract endpoints
    implemented = get_all_implemented_endpoints(repo_root)
    documented_raw = openapi_path.read_text(encoding="utf-8")
    documented = extract_openapi_endpoints(documented_raw)

    # Detect drift
    missing, extra = detect_drift(implemented, documented)
    implemented_clean = implemented - KNOWN_EXCLUDED

    # Report
    print("=" * 60)
    print("BOS-URI v1 API Drift Detection")
    print("=" * 60)
    print(f"  Implemented endpoints: {len(implemented_clean)}")
    print(f"  Documented in openapi.yaml: {len(documented)}")

    if missing:
        print(color(C_R, "\n  DRIFT DETECTED — implemented endpoints missing from spec:"))
        for method, path in missing:
            print(f"    {method:8s} {path}")
        print()
        sys.exit(1)

    if extra:
        print(color(C_Y, "\n  Note: extra endpoints in openapi.yaml (may be MCP/v2 — not scanned):"))
        for method, path in extra:
            print(f"    {method:8s} {path}")

    print(color(C_G, "\n  No drift — all implemented endpoints documented."))
    print()
    sys.exit(0)


if __name__ == "__main__":
    main()
