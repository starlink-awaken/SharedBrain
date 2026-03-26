from __future__ import annotations

from organs.D_KnowledgeIntegration.services.context_injector import HarvestContextInjector
from organs.D_Memory.organs.memory_manager import MemoryManager
from organs.D_Memory.organs.role_memory_manager import RoleMemoryManager


def test_memory_manager_describe_mounts_covers_contract_surface(tmp_path):
    """MemoryManager should describe the five contract-level mount types."""

    manager = MemoryManager(agent_id="agent-mount", task_id="task-mount", base_dir=tmp_path)

    mounts = manager.describe_mounts(
        domain_id="work-hive",
        include_root=True,
        include_federated=True,
    )

    mount_types = {mount.mount_type for mount in mounts}
    assert mount_types == {"root", "shared", "domain", "federated", "runtime"}

    runtime_mount = next(mount for mount in mounts if mount.mount_type == "runtime")
    root_mount = next(mount for mount in mounts if mount.mount_type == "root")
    domain_mount = next(mount for mount in mounts if mount.mount_type == "domain")

    assert runtime_mount.owner_id == "agent-mount"
    assert runtime_mount.governance_scope == "task-mount"
    assert root_mount.governance_scope == "root"
    assert domain_mount.governance_scope == "work-hive"


def test_memory_manager_mounts_default_to_view_strategy(tmp_path):
    """Mount descriptions should model views, not raw full-copy inheritance."""

    manager = MemoryManager(agent_id="agent-mount", task_id="task-mount", base_dir=tmp_path)

    mounts = manager.describe_mounts(domain_id="work-hive", include_root=True)

    assert all(mount.strategy == "view" for mount in mounts)


def test_memory_manager_summarize_mounts_projects_sovereign_view(tmp_path):
    """MemoryManager should expose a sovereign summary, not just raw mount rows."""

    manager = MemoryManager(agent_id="agent-mount", task_id="task-mount", base_dir=tmp_path)

    summary = manager.summarize_mounts(
        domain_id="work-hive",
        include_root=True,
        include_federated=True,
    )

    assert summary["owner_id"] == "agent-mount"
    assert summary["primary_scope"] == "task-mount"
    assert summary["mount_types"] == ["domain", "federated", "root", "runtime", "shared"]
    assert summary["governance_scopes"] == ["root", "task-mount", "work-hive"]
    assert summary["writable_mount_ids"] == [
        "runtime:agent-mount:task-mount",
        "shared:task-mount",
    ]


def test_role_memory_manager_describe_role_mounts_is_role_scoped(tmp_path):
    """Role memory should expose role-scoped mount metadata for orchestration."""

    db_path = str(tmp_path / "role-memory.db")
    manager = RoleMemoryManager(db_path)

    mounts = manager.describe_role_mounts("role-architect")

    assert len(mounts) >= 1
    assert all(mount.role_id == "role-architect" for mount in mounts)
    assert all(mount.strategy == "view" for mount in mounts)
    assert all(mount.owner_id == "role-architect" for mount in mounts)
    assert all(mount.governance_scope == "role-architect" for mount in mounts)


def test_role_memory_manager_summarize_role_mounts_projects_role_view(tmp_path):
    """Role memory summary should expose role-scoped sovereign mount metadata."""

    db_path = str(tmp_path / "role-memory.db")
    manager = RoleMemoryManager(db_path)

    summary = manager.summarize_role_mounts("role-architect")

    assert summary["owner_id"] == "role-architect"
    assert summary["primary_scope"] == "role-architect"
    assert summary["mount_types"] == ["domain", "runtime"]
    assert summary["governance_scopes"] == ["role-architect"]
    assert summary["writable_mount_ids"] == ["role-runtime:role-architect"]


def test_role_memory_manager_describe_role_runtime_projects_sovereign_read_model(tmp_path):
    """Role memory describe view should expose summary plus lightweight memory counts."""

    db_path = str(tmp_path / "role-memory.db")
    manager = RoleMemoryManager(db_path)
    manager.add_working_memory("role-architect", {"step": 1})
    manager.add_episodic_memory("role-architect", {"event": "demo"})

    desc = manager.describe_role_runtime("role-architect")

    assert desc["role_id"] == "role-architect"
    assert desc["mount_summary"]["owner_id"] == "role-architect"
    assert desc["mount_summary"]["primary_scope"] == "role-architect"
    assert desc["memory_counts"] == {
        "working": 1,
        "episodic": 1,
        "semantic": 0,
        "procedural": 0,
    }


def test_context_injector_prompt_exposes_memory_mount_policy():
    """Injected prompt should explain the memory mount policy it is using."""

    injector = HarvestContextInjector(None)

    prompt = injector._build_prompt(  # noqa: SLF001
        "Developer",
        {"content": "Implement a scheduler"},
        "/workspace/project",
        triples=[],
    )

    assert "## Memory Mounts" in prompt
    assert "view" in prompt
