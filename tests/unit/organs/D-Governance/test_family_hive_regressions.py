"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: EC-7/PB-3
Domain: D-Governance
Keywords: [family-hive, cross-twin, fact-graph, regression]
---
"""

from __future__ import annotations

import builtins
import importlib.util
import logging
import sqlite3
from dataclasses import dataclass, field
from importlib import import_module
from pathlib import Path
from typing import Any

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

from organs.D_Governance.organs import family_hive
from organs.D_Governance.organs.family_hive import (
    AccessLevel,
    CrossTwinMemory,
    FamilyHiveNetwork,
)


@dataclass
class _RaisingFactGraph:
    error: Exception
    calls: list[dict[str, Any]] = field(default_factory=list)

    def add_fact(self, **kwargs: Any) -> None:
        self.calls.append(kwargs)
        raise self.error


@pytest.mark.parametrize(
    ("error", "expected_message"),
    [
        (OSError("fact graph unavailable"), "fact graph unavailable"),
        (RuntimeError("fact graph busy"), "fact graph busy"),
        (sqlite3.OperationalError("fact graph sqlite busy"), "fact graph sqlite busy"),
    ],
    ids=["oserror", "runtimeerror", "sqliteerror"],
)
def test_register_member_degrades_on_operational_fact_graph_failures(
    error: Exception,
    expected_message: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    network = FamilyHiveNetwork()
    fact_graph = _RaisingFactGraph(error)
    network._fact_graph = fact_graph
    caplog.set_level(logging.WARNING, logger=family_hive.__name__)

    node = network.register_member("twin-alpha", "Alice", role="parent")

    assert node.twin_id == "twin-alpha"
    assert network.get_member("twin-alpha") == node
    assert len(fact_graph.calls) == 1
    assert "[FamilyHive] FactGraph persistence degraded for twin-alpha" in caplog.text
    assert expected_message in caplog.text


def test_register_member_bubbles_programming_errors_from_fact_graph() -> None:
    network = FamilyHiveNetwork()
    network._fact_graph = _RaisingFactGraph(TypeError("bad fact graph contract"))

    with pytest.raises(TypeError, match="bad fact graph contract"):
        network.register_member("twin-alpha", "Alice")


@pytest.mark.parametrize(
    ("error", "expected_message"),
    [
        (OSError("fact graph unavailable"), "fact graph unavailable"),
        (RuntimeError("fact graph busy"), "fact graph busy"),
        (sqlite3.OperationalError("fact graph sqlite busy"), "fact graph sqlite busy"),
    ],
    ids=["oserror", "runtimeerror", "sqliteerror"],
)
def test_share_memory_degrades_on_operational_fact_graph_failures(
    error: Exception,
    expected_message: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    memory = CrossTwinMemory()
    fact_graph = _RaisingFactGraph(error)
    memory._fact_graph = fact_graph
    caplog.set_level(logging.WARNING, logger=family_hive.__name__)

    result = memory.share_memory("twin-alpha", "twin-beta", "memory-1", AccessLevel.WRITE)

    assert result is True
    assert memory.get_accessible_memories("twin-beta") == [
        {
            "source": "twin-alpha",
            "target": "twin-beta",
            "memory_id": "memory-1",
            "access_level": AccessLevel.WRITE.value,
            "shared_at": memory.get_accessible_memories("twin-beta")[0]["shared_at"],
        }
    ]
    assert len(fact_graph.calls) == 1
    assert "[CrossTwin] FactGraph persistence degraded for twin-alpha -> twin-beta" in caplog.text
    assert expected_message in caplog.text


def test_share_memory_bubbles_programming_errors_from_fact_graph() -> None:
    memory = CrossTwinMemory()
    memory._fact_graph = _RaisingFactGraph(TypeError("bad fact graph contract"))

    with pytest.raises(TypeError, match="bad fact graph contract"):
        memory.share_memory("twin-alpha", "twin-beta", "memory-1")


def test_fact_graph_import_fallback_remains_optional(monkeypatch: pytest.MonkeyPatch) -> None:
    network = FamilyHiveNetwork()
    original_import = builtins.__import__

    def _raising_import(
        name: str,
        globals_dict: dict[str, Any] | None = None,
        locals_dict: dict[str, Any] | None = None,
        fromlist: tuple[str, ...] = (),
        level: int = 0,
    ) -> Any:
        if name == "organs.D_Memory.organs.fact_graph":
            raise ImportError("fact graph unavailable")
        return original_import(name, globals_dict, locals_dict, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", _raising_import)

    assert network._get_fact_graph() is None
    assert network._fact_graph is True
