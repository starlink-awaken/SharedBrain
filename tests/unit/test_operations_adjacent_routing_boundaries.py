from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Focused boundary guards for adjacent operations routing cleanup.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_adjacent_docs_route_deployment_and_directory_readers_to_canonical_operations_surfaces() -> None:
    detailed_start = _read("docs/01-users/01-getting-started/detailed-start.md")
    bos_uri_reference = _read("docs/BOS_URI_REFERENCE.md")

    assert "部署请转到 `docs/03-operations/README.md`" in detailed_start
    assert "部署请转到 `docs/40-operations/`" not in detailed_start

    assert (
        "| `03-operations/` | 当前运维入口、监控与操作路由 | Operator / SRE 当前路径 |"
        in bos_uri_reference
    )
    assert (
        "| `40-operations/` | 历史兼容运维路径 | 旧 public path / compatibility redirect |"
        in bos_uri_reference
    )
    assert "| `40-operations/` | 运维、部署、故障排查 | 生产运维 |" not in bos_uri_reference
