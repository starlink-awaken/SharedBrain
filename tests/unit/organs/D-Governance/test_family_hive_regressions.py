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
    TrustLevel,
)


@dataclass
class _RaisingFactGraph:
    error: Exception
    calls: list[dict[str, Any]] = field(default_factory=list)

    def add_fact(self, **kwargs: Any) -> None:
        self.calls.append(kwargs)
        raise self.error


@dataclass
class _RecordingFactGraph:
    facts: list[dict[str, Any]] = field(default_factory=list)
    delete_calls: list[dict[str, Any]] = field(default_factory=list)

    def add_fact(self, **kwargs: Any) -> None:
        self.facts.append(kwargs)

    def delete(
        self,
        sub: str | None = None,
        pred: str | None = None,
        obj: str | None = None,
    ) -> int:
        self.delete_calls.append({"sub": sub, "pred": pred, "obj": obj})
        retained: list[dict[str, Any]] = []
        deleted = 0
        for fact in self.facts:
            matches = (
                (sub is None or fact["sub"] == sub)
                and (pred is None or fact["pred"] == pred)
                and (obj is None or fact["obj"] == obj)
            )
            if matches:
                deleted += 1
                continue
            retained.append(fact)
        self.facts = retained
        return deleted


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


def test_share_memory_keeps_distinct_targets_and_revoke_preserves_unrelated_facts() -> None:
    memory = CrossTwinMemory()
    fact_graph = _RecordingFactGraph(
        facts=[
            {"sub": "twin:twin-alpha", "pred": "custom:note", "obj": "note:1"},
        ]
    )
    memory._fact_graph = fact_graph

    assert memory.share_memory("twin-alpha", "twin-beta", "memory-1")
    assert memory.share_memory("twin-alpha", "twin-gamma", "memory-1")
    assert memory.share_memory("twin-alpha", "twin-beta", "memory-2")

    assert [share["memory_id"] for share in memory.get_accessible_memories("twin-beta")] == [
        "memory-1",
        "memory-2",
    ]
    assert [share["memory_id"] for share in memory.get_accessible_memories("twin-gamma")] == [
        "memory-1"
    ]

    assert memory.revoke_access("twin-alpha", "memory-1") is True

    assert memory.get_accessible_memories("twin-beta") == [
        memory.get_shared_with("twin-alpha")[0]
    ]
    assert memory.get_accessible_memories("twin-gamma") == []
    assert {"sub": "twin:twin-alpha", "pred": "custom:note", "obj": "note:1"} in fact_graph.facts
    assert any(
        fact["sub"] == "twin:twin-alpha"
        and fact["pred"] == "hive:sharesMemoryWith"
        and fact["obj"] == "twin:twin-beta#memory:memory-2"
        for fact in fact_graph.facts
    )


def test_update_trust_level_persists_and_member_removal_keeps_unrelated_facts() -> None:
    network = FamilyHiveNetwork()
    fact_graph = _RecordingFactGraph(
        facts=[
            {"sub": "twin:twin-alpha", "pred": "custom:note", "obj": "note:member"},
        ]
    )
    network._fact_graph = fact_graph

    node = network.register_member("twin-alpha", "Alice", role="parent")

    assert network.update_trust_level("twin-alpha", TrustLevel.TRUSTED) is True
    assert network.get_member("twin-alpha") is not None
    assert network.get_member("twin-alpha").trust_level == TrustLevel.TRUSTED

    trust_facts = [
        fact
        for fact in fact_graph.facts
        if fact["sub"] == "twin:twin-alpha" and fact["pred"] == "hive:hasTrustLevel"
    ]
    assert trust_facts == [
        {
            "sub": "twin:twin-alpha",
            "pred": "hive:hasTrustLevel",
            "obj": "hive:trusted",
        }
    ]
    member_facts = [
        fact
        for fact in fact_graph.facts
        if fact["sub"] == "twin:twin-alpha" and fact["pred"] == "hive:memberOf"
    ]
    assert len(member_facts) == 1
    assert member_facts[0]["metadata"]["trust_level"] == TrustLevel.TRUSTED.value

    assert network.remove_member(node.twin_id) is True
    assert network.get_member(node.twin_id) is None
    assert {"sub": "twin:twin-alpha", "pred": "custom:note", "obj": "note:member"} in fact_graph.facts
    assert all(fact["pred"] != "hive:memberOf" for fact in fact_graph.facts)
    assert all(fact["pred"] != "hive:hasTrustLevel" for fact in fact_graph.facts)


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


# === DelegationChain permission tests ===

from organs.D_Governance.organs.family_hive import DelegationChainManager


def test_delegate_without_permission_check_allows_delegation() -> None:
    """Without _permission_check, delegate() proceeds (backward-compatible)."""
    mgr = DelegationChainManager()
    chain = mgr.delegate("twin-alpha", "twin-beta", "memory.write", ["write"])
    assert chain.delegator == "twin-alpha"
    assert chain.delegate == "twin-beta"


def test_delegate_raises_permission_error_when_from_twin_lacks_permission() -> None:
    """A twin without the permission cannot delegate it (S5: user sovereignty)."""
    mgr = DelegationChainManager()
    # Simulate: twin-alpha has no permissions at all
    no_perms = lambda twin, perm: False  # noqa: E731

    with pytest.raises(PermissionError, match="does not hold permission 'write'"):
        mgr.delegate("twin-alpha", "twin-beta", "memory.write", ["write"], _permission_check=no_perms)


def test_delegate_succeeds_when_from_twin_has_all_permissions() -> None:
    """Delegation succeeds when _permission_check confirms from_twin holds all perms."""
    mgr = DelegationChainManager()
    has_write = lambda _twin, perm: perm == "write"  # noqa: E731

    chain = mgr.delegate("twin-alpha", "twin-beta", "memory.write", ["write"], _permission_check=has_write)
    assert chain.delegator == "twin-alpha"


def test_delegate_raises_on_first_missing_permission() -> None:
    """If from_twin holds only one of two permissions, delegation fails."""
    mgr = DelegationChainManager()
    # twin-alpha only has "read", not "write"
    has_read_only = lambda twin, perm: perm == "read"  # noqa: E731

    with pytest.raises(PermissionError, match="does not hold permission 'write'"):
        mgr.delegate(
            "twin-alpha",
            "twin-beta",
            "memory.write",
            ["read", "write"],
            _permission_check=has_read_only,
        )
