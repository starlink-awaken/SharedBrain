#!/usr/bin/env python3
"""
SharedBrain MCP Server — exposes brain organs and identity as MCP tools.

Usage:
    python3 server/mcp_server.py                     # stdio (default)
    python3 server/mcp_server.py --transport sse      # SSE on :8000
    python3 server/mcp_server.py --host 0.0.0.0 --port 7421 --transport sse
"""

from __future__ import annotations

import argparse
import os
import pathlib
import shutil
from datetime import datetime, timezone

from fastmcp import FastMCP

BRAIN_ROOT = pathlib.Path(__file__).resolve().parent.parent
ORGANS_DIR = BRAIN_ROOT / "organs"

mcp = FastMCP("SharedBrain", instructions="SharedBrain B-OS MCP interface — inspect organs, identity, and brain status.")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_organ_dirs() -> list[pathlib.Path]:
    """Return D_* directories in organs/ (real dirs only, not symlinks)."""
    if not ORGANS_DIR.exists():
        return []
    return sorted(
        p for p in ORGANS_DIR.iterdir()
        if p.is_dir() and p.name.startswith("D_") and not p.is_symlink()
    )


def _count_files(directory: pathlib.Path) -> int:
    return sum(1 for _ in directory.rglob("*") if _.is_file())


def _get_organ_description(organ_dir: pathlib.Path) -> str:
    """Read first meaningful line from AGENTS.md or README.md."""
    for name in ("AGENTS.md", "README.md"):
        f = organ_dir / name
        if f.exists():
            try:
                text = f.read_text(encoding="utf-8", errors="replace")
                for line in text.splitlines():
                    stripped = line.strip()
                    if stripped and not stripped.startswith("#") and not stripped.startswith("---"):
                        return stripped[:120]
            except OSError:
                pass
    return "No description available."


def _organ_size(organ_dir: pathlib.Path) -> str:
    """Human-readable size of the organ directory."""
    total = sum(f.stat().st_size for f in organ_dir.rglob("*") if f.is_file())
    if total < 1024:
        return f"{total} B"
    elif total < 1024**2:
        return f"{total / 1024:.1f} KB"
    else:
        return f"{total / 1024**2:.1f} MB"


# ---------------------------------------------------------------------------
# MCP Tools
# ---------------------------------------------------------------------------


@mcp.tool()
def list_organs() -> list[dict]:
    """List all active brain organ directories."""
    result = []
    for d in _get_organ_dirs():
        result.append({
            "name": d.name,
            "description": _get_organ_description(d),
            "file_count": _count_files(d),
            "size": _organ_size(d),
        })
    return result


@mcp.tool()
def get_organ_info(name: str) -> dict:
    """Return detailed info about a specific organ by directory name (e.g. 'D_Memory')."""
    organ_dir = ORGANS_DIR / name
    if not organ_dir.is_dir():
        return {"error": f"Organ '{name}' not found in {ORGANS_DIR}", "found": False}
    return {
        "name": name,
        "path": str(organ_dir),
        "size": _organ_size(organ_dir),
        "file_count": _count_files(organ_dir),
        "description": _get_organ_description(organ_dir),
        "found": True,
    }


@mcp.tool()
def brain_status() -> dict:
    """Return overall brain health — organ count, disk usage, timestamp."""
    organs = _get_organ_dirs()
    # Disk usage of the whole SharedBrain directory
    usage = shutil.disk_usage(BRAIN_ROOT)
    return {
        "organ_count": len(organs),
        "organ_names": [d.name for d in organs],
        "disk_usage": {
            "total_gb": round(usage.total / (1024**3), 2),
            "used_gb": round(usage.used / (1024**3), 2),
            "free_gb": round(usage.free / (1024**3), 2),
            "used_pct": round(usage.used / usage.total * 100, 1),
        },
        "brain_root": str(BRAIN_ROOT),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@mcp.tool()
def get_identity(agent_id: str) -> dict:
    """Map an agent ID to an A1 AgentIdentity via the identity bridge."""
    try:
        from nucleus.interfaces.identity_bridge import (
            map_role_to_identity,
            validate_identity,
        )
    except ImportError as exc:
        return {
            "error": f"Identity bridge unavailable: {exc}",
            "agent_id": agent_id,
            "available": False,
        }

    identity = map_role_to_identity(agent_id)
    validation = validate_identity(identity)
    return {
        "agent_id": agent_id,
        "identity": {
            "id": identity.id,
            "name": identity.name,
            "role": identity.role,
            "sovereignty_level": identity.sovereignty_level,
            "capabilities": [{"id": c.id, "description": c.description} for c in identity.capabilities],
        },
        "validation": validation,
        "available": True,
    }


@mcp.tool()
def search_knowledge(query: str) -> dict:
    """Search brain knowledge (simulated stub — returns placeholder)."""
    return {
        "query": query,
        "results": [],
        "message": "Knowledge search is not yet connected to a backend. "
                   "To enable, configure a vector store in D_Memory.",
        "stub": True,
    }


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="SharedBrain MCP Server")
    parser.add_argument("--host", default="0.0.0.0", help="Bind address (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="Port for SSE transport (default: 8000)")
    parser.add_argument("--transport", choices=["stdio", "sse"], default="stdio", help="MCP transport (default: stdio)")
    args = parser.parse_args()

    if args.transport == "sse":
        print(f"🧠 SharedBrain MCP Server starting on http://{args.host}:{args.port} (SSE)", flush=True)
        mcp.run(transport="sse", host=args.host, port=args.port)
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
