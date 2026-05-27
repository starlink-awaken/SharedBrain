from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Focused boundary guards for the canonical operations router and compatibility index.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_operations_readme_routes_observe_diagnose_execute_and_close_as_distinct_surfaces() -> None:
    operations = _read("docs/03-operations/README.md")

    assert "monitoring.md" in operations
    assert "troubleshooting.md" in operations
    assert "runbook.md" in operations
    assert "ops-governance-workflow.md" in operations
    assert "observe / projection" in operations.lower()
    assert "diagnose" in operations.lower()
    assert "execute" in operations.lower()
    assert "close" in operations.lower()
    assert "监控配置" not in operations
    assert "日常运维操作" not in operations


def test_40_operations_readme_stays_compatibility_only_and_points_to_canonical_router() -> None:
    compat = _read("docs/40-operations/README.md")
    compat_lower = compat.lower()

    assert "Type: LeafNavigator" in compat
    assert "Layer:" in compat
    assert "Domain: docs/operations" in compat
    assert "Updated:" in compat
    assert "../03-operations/README.md" in compat
    assert "compatibility-only" in compat_lower
    assert "not the active operator router" in compat_lower
    assert "## 🗺️ 位置与职责" in compat
    assert "## 📁 路由表" in compat
    assert "## ✍️ 操作规范" in compat
    assert "## 🔗 依赖关系" in compat
    assert "## ✅ 验证与测试" in compat
    assert "## 📚 文档位置" in compat
    assert "## 🔄 如何更新本文件" in compat
    assert "operator surface model" not in compat_lower
