from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Focused regression guards for the unified product overview, runtime boundary companion, and top-level truth stack.
Authority: docs/AGENTS.md
---
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _read(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_overview_hub_and_boundary_companion_define_runtime_core_and_growth_surfaces() -> None:
    overview = _read("docs/00-overview/product-architecture-overview.md")
    boundary = _read("docs/00-overview/runtime-core-vs-growth-surfaces.md")
    architecture = _read("ARCHITECTURE.md")

    assert "# SharedBrain B-OS - Unified Product Architecture and Core Journeys" in overview
    assert "## Runtime core vs growth surfaces" in overview
    assert "[Runtime core vs growth surfaces](runtime-core-vs-growth-surfaces.md)" in overview
    assert "first-success / newcomer" in overview
    assert "operator / on-call" in overview
    assert "builder / integrator" in overview

    assert "# SharedBrain Runtime Core vs Growth Surfaces" in boundary
    assert "## Runtime core" in boundary
    assert "CLI / daemon / BOS-URI / result-home loop" in boundary
    assert "## Growth surfaces" in boundary
    assert "MCP / plugin / federation" in boundary
    assert "## Common misreads" in boundary
    assert "`bos daemon start` runs the runtime core" in boundary
    assert "`bos mcp start` is explicit" in boundary

    assert "# SharedBrain Runtime Architecture" in architecture
    assert "## Runtime core" in architecture
    assert "CLI -> daemon / control plane -> BOS-URI routing -> execution / swarm / workers" in architecture
    assert "## Growth surfaces" in architecture
    assert "bos mcp start" in architecture
    assert "7-Chakra" not in architecture


def test_root_and_user_entry_surfaces_route_readers_to_the_new_truth_stack() -> None:
    readme = _read("README.md")
    agents = _read("AGENTS.md")
    users = _read("docs/01-users/README.md")

    assert (
        "[Unified product architecture and core journeys](./docs/00-overview/product-architecture-overview.md)"
        in readme
    )
    assert (
        "[Runtime core vs growth surfaces](./docs/00-overview/runtime-core-vs-growth-surfaces.md)"
        in readme
    )
    assert "growth surfaces" in readme.lower()

    assert "`docs/00-overview/product-architecture-overview.md`" in agents
    assert "`docs/00-overview/runtime-core-vs-growth-surfaces.md`" in agents
    assert "`docs/03-operations/README.md`" in agents

    assert "[统一产品架构与核心旅程](../00-overview/product-architecture-overview.md)" in users
    assert "本页继续用户任务路径，不是重复产品总览" in users
