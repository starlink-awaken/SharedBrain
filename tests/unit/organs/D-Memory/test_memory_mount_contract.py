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
