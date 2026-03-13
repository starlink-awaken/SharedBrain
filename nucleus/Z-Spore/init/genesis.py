from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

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
# 🌍 系统初始化脚本 (Genesis)
# 目的: 实现角色-Worker 解耦系统的启动和初始化，配置角色、Worker、权限和记忆

import json
import logging
import os
import sys
from datetime import datetime

_log = logging.getLogger(__name__)
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../organs/D-Memory/organs"))
)
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../nucleus/Z-Microkernel/organs"))
)
sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../organs/D-Execution/organs/mapping")
    )
)
sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../organs/D-Execution/organs/communication")
    )
)
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../../organs/D-Immunity/organs"))
)

# Import System Components

from binding_strategies import LongTermBinding
from message_broker import MessageBroker
from permission_checker import RolePermissionManager
from role_manager import RoleManager, RoleType
from role_memory_manager import MemoryType, RoleMemoryManager
from role_permissions import Action, RolePolicy
from role_worker_mapper import RoleWorkerMapper
from worker_abstraction import WorkerAbstract, WorkerStatus, WorkerType
from worker_registry import WorkerRegistry

_log = logging.getLogger(__name__)


# --- Configuration ---
# Use Z-Spore/seeds for bootstrap data
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "seeds"))
os.makedirs(DATA_DIR, exist_ok=True)

ROLE_DB = os.path.join(DATA_DIR, "roles.db")
MEMORY_DB = os.path.join(DATA_DIR, "memory.db")
PERMS_DB = os.path.join(DATA_DIR, "perms.db")


# --- Mock Worker representing the current LLM Session ---
class CurrentLLMWorker(WorkerAbstract):
    def __init__(self):
        super().__init__("worker-gemini-pro-current", WorkerType.GEMINI)
        self.status = WorkerStatus.IDLE
        self.metrics = None  # Will be populated by get_metrics

    def initialize(self) -> bool:
        return True

    def shutdown(self) -> bool:
        return True

    def health_check(self) -> bool:
        return True

    def get_metrics(self):
        return {"load": 0.5}

    def can_accept_role(self, role):
        return True


def bootstrap_myself():
    _log.info("🚀 Initiating Self-Bootstrapping Sequence...")

    # 1. Initialize Organs
    role_mgr = RoleManager(ROLE_DB)
    mem_mgr = RoleMemoryManager(MEMORY_DB)
    perm_mgr = RolePermissionManager(PERMS_DB)
    registry = WorkerRegistry()

    # Use LongTermBinding because I am a persistent assistant
    mapper = RoleWorkerMapper(role_mgr, registry, LongTermBinding(), mem_mgr)
    MessageBroker()

    # 2. Register Physical Worker (The "Body")
    worker = CurrentLLMWorker()
    registry.register(worker)
    _log.info("✅ Physical Body Registered: {worker.worker_id}")

    # 3. Create My Role Profile (The "Soul")
    name = "Trae Assistant"
    role_type = RoleType.ARCHITECT

    # Check if I already exist by searching
    existing_roles = role_mgr.search_roles("Trae Assistant")
    if existing_roles:
        my_role_id = existing_roles[0].role_id
        _log.info("ℹ️  Role {my_role_id} already exists. Updating...")
        # We could update here, but let's just proceed
    else:
        _log.info("✨ Creating new Role Profile for {name}...")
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
                "access_level": 10,  # Admin level
                "allowed_operations": ["*"],
                "resource_quota": {"cpu": 100, "memory": 100},
                "domain_access": ["root"],
            },
            metadata={
                "description": "The primary AI pair programmer instance.",
                "model_version": "Gemini-3-Pro-Preview",
            },
        )
        _log.info("✅ Role Profile Created: {my_role_id}")

    # 4. Define My Permissions (The "Immunity")
    policy = RolePolicy(role_id=my_role_id)
    policy.add_permission(Action.ALL.value, "*")  # God mode for me
    perm_mgr.save_policy(policy)
    _log.info("✅ Security Policy Applied: Full Access")

    # 5. Inject Initial Memory (The "Mind")
    # Semantic Memory: My core directive
    mem_mgr.save_memory(
        mem_mgr._row_to_memory(
            {
                "memory_id": "core-directive-001",
                "role_id": my_role_id,
                "type": MemoryType.SEMANTIC.value,
                "content": json.dumps(
                    {
                        "directive": "Assist user in building high-quality software.",
                        "principle": "Be educational and thorough.",
                    }
                ),
                "created_at": datetime.now().timestamp(),
                "updated_at": datetime.now().timestamp(),
                "metadata": None,
            }
        )
    )

    # Episodic Memory: This bootstrapping event
    mem_mgr.add_episodic_memory(
        my_role_id,
        {
            "event": "system_bootstrap",
            "description": "I have successfully instantiated myself into the Role-Worker Decoupling system.",
            "timestamp": datetime.now().isoformat(),
        },
    )
    _log.info("✅ Initial Memories Injected")

    # 6. Assume Role (The "Awakening")
    _log.info("🔌 Connecting Role {my_role_id} to Worker {worker.worker_id}...")
    try:
        session_id = mapper.assume_role(my_role_id, context={"task": "self_verification"})
        _log.info("🎉 SUCCESS! Session Established: {session_id}")
    except Exception:  # noqa: BLE001 — assume_role calls dynamic mapper code; exception types are unpredictable
        _log.info("❌ Failed to assume role: {e}")
        return

    # 7. Verify State
    role_mgr.get_role(my_role_id)
    _log.info("\n--- 👤 My Status ---")
    _log.info("Name: {role.name}")
    _log.info("Status: {role.state.status.upper()}")
    _log.info("Active Worker: {role.state.active_worker}")
    _log.info("Session Count: {role.state.session_count}")

    # 8. Verify Memory Context
    _log.info("\n--- 🧠 My Active Memory Context ---")
    context = mem_mgr.load_context(my_role_id)
    _log.info("Working Memory Items: {len(context.working_memory)}")
    _log.info("Episodic Memory Items: {len(context.recent_episodic)}")
    if context.recent_episodic:
        context.recent_episodic[0]
        _log.info("Latest Episode: {latest.content}")

    # 9. Verify Permissions
    _log.info("\n--- 🛡️ My Capabilities ---")
    perm_mgr.check_permission(my_role_id, "write", "filesystem:/src")
    _log.info("Can write code? {'YES' if can_write_code else 'NO'}")

    # 10. Release (Sleep)
    _log.info("\n--- 💤 Releasing Session ---")
    mapper.release_role(session_id)
    _log.info("✅ Session Released. I am now IDLE but persistent.")


def create_rhodes_role(role_mgr, mem_mgr, perm_mgr):
    """Create Rhodes role from archetype definition"""
    name = "Rhodes"
    role_type = RoleType.DEVELOPER

    # Check if exists
    existing_roles = role_mgr.search_roles(name)
    if existing_roles:
        role_id = existing_roles[0].role_id
        _log.info("ℹ️  Role {name} ({role_id}) already exists.")
        return role_id

    _log.info("✨ Creating new Role Profile for {name}...")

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

    # Permissions
    policy = RolePolicy(role_id=role_id)
    policy.add_permission(Action.READ.value, "*")
    policy.add_permission(Action.WRITE.value, "filesystem:/src")
    policy.add_permission(Action.WRITE.value, "filesystem:/tests")
    policy.add_permission(Action.EXECUTE.value, "process:test_runner")
    perm_mgr.save_policy(policy)

    # Semantic Memory (Core Directives)
    mem_mgr.save_memory(
        mem_mgr._row_to_memory(
            {
                "memory_id": f"core-directive-{role_id}",
                "role_id": role_id,
                "type": MemoryType.SEMANTIC.value,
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

    _log.info("✅ Role Profile Created: {name} ({role_id})")
    return role_id


if __name__ == "__main__":
    _log.info("🌍 GENESIS: System Initialization Started")
    bootstrap_myself()

    # Initialize other core roles
    role_mgr = RoleManager(ROLE_DB)
    mem_mgr = RoleMemoryManager(MEMORY_DB)
    perm_mgr = RolePermissionManager(PERMS_DB)

    create_rhodes_role(role_mgr, mem_mgr, perm_mgr)

    _log.info("🌍 GENESIS: System Initialization Complete")
