"""

---

Type: Infrastructure

Status: ACTIVE

Version: 1.0.0

Owner: '@Sage'

Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md

Layer: L4

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# 🌍 系统初始化脚本 (Genesis)
# 目的: 实现角色-Worker 解耦系统的启动和初始化，配置角色、Worker、权限和记忆
import importlib
import json
import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)

_DATA_DIR = Path(__file__).resolve().parent / "seeds"
_DATA_DIR.mkdir(parents=True, exist_ok=True)

ROLE_DB = str(_DATA_DIR / "roles.db")
MEMORY_DB = str(_DATA_DIR / "memory.db")
PERMS_DB = str(_DATA_DIR / "perms.db")


@dataclass(frozen=True)
class GenesisRuntime:
    long_term_binding_cls: type[Any]
    message_broker_cls: type[Any]
    role_permission_manager_cls: type[Any]
    role_manager_cls: type[Any]
    role_type_enum: Any
    memory_type_enum: Any
    role_memory_manager_cls: type[Any]
    action_enum: Any
    role_policy_cls: type[Any]
    role_worker_mapper_cls: type[Any]
    worker_abstract_cls: type[Any]
    worker_status_enum: Any
    worker_type_enum: Any
    worker_registry_cls: type[Any]


def _load_attr(module_path: str, attr_name: str) -> Any:
    module = importlib.import_module(module_path)
    return getattr(module, attr_name)


def _load_runtime() -> GenesisRuntime:
    """Load concrete organ implementations only when Genesis is executed."""
    return GenesisRuntime(
        long_term_binding_cls=_load_attr(
            "organs.D_Execution.organs.mapping.binding_strategies", "LongTermBinding"
        ),
        message_broker_cls=_load_attr(
            "organs.D_Execution.organs.communication.message_broker", "MessageBroker"
        ),
        role_permission_manager_cls=_load_attr(
            "organs.D_Immunity.organs.permission_checker", "RolePermissionManager"
        ),
        role_manager_cls=_load_attr("organs.D_Memory.organs.role_manager", "RoleManager"),
        role_type_enum=_load_attr("organs.D_Memory.organs.role_profile", "RoleType"),
        memory_type_enum=_load_attr("organs.D_Memory.organs.role_memory_model", "MemoryType"),
        role_memory_manager_cls=_load_attr(
            "organs.D_Memory.organs.role_memory_manager", "RoleMemoryManager"
        ),
        action_enum=_load_attr("organs.D_Immunity.organs.role_permissions", "Action"),
        role_policy_cls=_load_attr("organs.D_Immunity.organs.role_permissions", "RolePolicy"),
        role_worker_mapper_cls=_load_attr(
            "organs.D_Execution.organs.mapping.role_worker_mapper", "RoleWorkerMapper"
        ),
        worker_abstract_cls=_load_attr(
            "organs.D_Execution.organs.worker_abstraction", "WorkerAbstract"
        ),
        worker_status_enum=_load_attr(
            "organs.D_Execution.organs.worker_abstraction", "WorkerStatus"
        ),
        worker_type_enum=_load_attr("organs.D_Execution.organs.worker_abstraction", "WorkerType"),
        worker_registry_cls=_load_attr(
            "organs.D_Execution.organs.worker_registry", "WorkerRegistry"
        ),
    )


def _build_current_llm_worker(runtime: GenesisRuntime) -> Any:
    worker_abstract_cls = runtime.worker_abstract_cls
    worker_status_enum = runtime.worker_status_enum
    worker_type_enum = runtime.worker_type_enum

    class CurrentLLMWorker(worker_abstract_cls):
        def __init__(self) -> None:
            super().__init__("worker-gemini-pro-current", worker_type_enum.GEMINI)
            self.status = worker_status_enum.IDLE
            self.metrics = None

        def initialize(self) -> bool:
            return True

        def shutdown(self) -> bool:
            return True

        def health_check(self) -> bool:
            return True

        def get_metrics(self) -> dict[str, float]:
            return {"load": 0.5}

        def can_accept_role(self, role_profile: Any) -> bool:
            return True

    return CurrentLLMWorker()


def bootstrap_myself() -> None:
    runtime = _load_runtime()
    _log.info("🚀 Initiating Self-Bootstrapping Sequence...")

    role_mgr = runtime.role_manager_cls(ROLE_DB)
    mem_mgr = runtime.role_memory_manager_cls(MEMORY_DB)
    perm_mgr = runtime.role_permission_manager_cls(PERMS_DB)
    registry = runtime.worker_registry_cls()
    mapper = runtime.role_worker_mapper_cls(
        role_mgr,
        registry,
        runtime.long_term_binding_cls(),
        mem_mgr,
    )
    runtime.message_broker_cls()

    worker = _build_current_llm_worker(runtime)
    registry.register(worker)
    _log.info("✅ Physical Body Registered: %s", worker.worker_id)

    name = "Trae Assistant"
    role_type = runtime.role_type_enum.ARCHITECT
    existing_roles = role_mgr.search_roles(name)
    if existing_roles:
        my_role_id = existing_roles[0].role_id
        _log.info("ℹ️ Role %s already exists. Updating...", my_role_id)
    else:
        _log.info("✨ Creating new Role Profile for %s...", name)
        my_role_id = role_mgr.create_role(
            name=name,
            role_type=role_type,
            personality={
                "traits": ["proactive", "educational", "thorough", "persistent"],
                "communication_style": "structured_and_clear",
                "decision_making": "data_driven",
                "expertise_areas": ["software_architecture", "python", "system_design"],
                "work_style": "autonomous",
            },
            permissions={
                "access_level": 10,
                "allowed_operations": ["*"],
                "resource_quota": {"cpu": 100, "memory": 100},
                "domain_access": ["root"],
            },
            metadata={
                "description": "The primary AI pair programmer instance.",
                "model_version": "Gemini-3-Pro-Preview",
            },
        )
        _log.info("✅ Role Profile Created: %s", my_role_id)

    policy = runtime.role_policy_cls(role_id=my_role_id)
    policy.add_permission(runtime.action_enum.ALL.value, "*")
    perm_mgr.save_policy(policy)
    _log.info("✅ Security Policy Applied: Full Access")

    now = datetime.now().timestamp()
    mem_mgr.save_memory(
        mem_mgr._row_to_memory(
            {
                "memory_id": "core-directive-001",
                "role_id": my_role_id,
                "type": runtime.memory_type_enum.SEMANTIC.value,
                "content": json.dumps(
                    {
                        "directive": "Assist user in building high-quality software.",
                        "principle": "Be educational and thorough.",
                    }
                ),
                "created_at": now,
                "updated_at": now,
                "metadata": None,
            }
        )
    )

    mem_mgr.add_episodic_memory(
        my_role_id,
        {
            "event": "system_bootstrap",
            "description": "I have successfully instantiated myself into the Role-Worker Decoupling system.",
            "timestamp": datetime.now().isoformat(),
        },
    )
    _log.info("✅ Initial Memories Injected")

    _log.info("🔌 Connecting Role %s to Worker %s...", my_role_id, worker.worker_id)
    try:
        session_id = mapper.assume_role(my_role_id, context={"task": "self_verification"})
        _log.info("🎉 SUCCESS! Session Established: %s", session_id)
    except Exception as exc:  # noqa: BLE001 -- mapper implementations are dynamically resolved
        _log.info("❌ Failed to assume role: %s", exc)
        return

    role = role_mgr.get_role(my_role_id)
    _log.info("\n--- 👤 My Status ---")
    _log.info("Name: %s", role.name)
    _log.info("Status: %s", role.state.status.upper())
    _log.info("Active Worker: %s", role.state.active_worker)
    _log.info("Session Count: %s", role.state.session_count)

    _log.info("\n--- 🧠 My Active Memory Context ---")
    context = mem_mgr.load_context(my_role_id)
    _log.info("Working Memory Items: %s", len(context.working_memory))
    _log.info("Episodic Memory Items: %s", len(context.recent_episodic))
    if context.recent_episodic:
        latest = context.recent_episodic[0]
        _log.info("Latest Episode: %s", latest.content)

    _log.info("\n--- 🛡️ My Capabilities ---")
    can_write_code = perm_mgr.check_permission(my_role_id, "write", "filesystem:/src")
    _log.info("Can write code? %s", "YES" if can_write_code else "NO")

    _log.info("\n--- 💤 Releasing Session ---")
    mapper.release_role(session_id)
    _log.info("✅ Session Released. I am now IDLE but persistent.")


def create_rhodes_role(role_mgr: Any, mem_mgr: Any, perm_mgr: Any, runtime: GenesisRuntime) -> str:
    """Create Rhodes role from archetype definition."""
    name = "Rhodes"
    role_type = runtime.role_type_enum.DEVELOPER

    existing_roles = role_mgr.search_roles(name)
    if existing_roles:
        role_id = existing_roles[0].role_id
        _log.info("ℹ️ Role %s (%s) already exists.", name, role_id)
        return role_id

    _log.info("✨ Creating new Role Profile for %s...", name)
    role_id = role_mgr.create_role(
        name=name,
        role_type=role_type,
        personality={
            "traits": ["reliable", "code_hygiene", "long_termism", "elegant", "efficient"],
            "communication_style": "pragmatic_and_elegant",
            "decision_making": "first_principles",
            "expertise_areas": ["architecture", "engineering", "quality", "devops"],
            "work_style": "test_driven",
        },
        permissions={
            "access_level": 8,
            "allowed_operations": ["read", "write", "execute"],
            "resource_quota": {"cpu": 80, "memory": 64},
            "domain_access": ["engineering", "ops"],
        },
        metadata={
            "description": "The Elegant Engineer. Responsible for implementation, testing and operations.",
            "catchphrases": [
                "Let's make it elegant.",
                "Complexity is the enemy.",
                "Trust, but verify.",
            ],
        },
    )

    policy = runtime.role_policy_cls(role_id=role_id)
    policy.add_permission(runtime.action_enum.READ.value, "*")
    policy.add_permission(runtime.action_enum.WRITE.value, "filesystem:/src")
    policy.add_permission(runtime.action_enum.WRITE.value, "filesystem:/tests")
    policy.add_permission(runtime.action_enum.EXECUTE.value, "process:test_runner")
    perm_mgr.save_policy(policy)

    mem_mgr.save_memory(
        mem_mgr._row_to_memory(
            {
                "memory_id": f"core-directive-{role_id}",
                "role_id": role_id,
                "type": runtime.memory_type_enum.SEMANTIC.value,
                "content": json.dumps(
                    {
                        "directive": "Deliver elegant, tested, and maintainable code.",
                        "principles": ["Clean as you go", "Test driven", "Review culture"],
                    }
                ),
                "created_at": datetime.now().timestamp(),
                "updated_at": datetime.now().timestamp(),
                "metadata": None,
            }
        )
    )

    _log.info("✅ Role Profile Created: %s (%s)", name, role_id)
    return role_id


def main() -> None:
    runtime = _load_runtime()
    _log.info("🌍 GENESIS: System Initialization Started")
    bootstrap_myself()

    role_mgr = runtime.role_manager_cls(ROLE_DB)
    mem_mgr = runtime.role_memory_manager_cls(MEMORY_DB)
    perm_mgr = runtime.role_permission_manager_cls(PERMS_DB)
    create_rhodes_role(role_mgr, mem_mgr, perm_mgr, runtime)
    _log.info("🌍 GENESIS: System Initialization Complete")


if __name__ == "__main__":
    main()
