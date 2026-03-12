"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Session Manager ≡ Test
# 内涵 ≝ {Test, Session, Manager}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSessionManager)}
# 功能 ⊢ {Test_Session, Session_Manager, Manager_Init}
# =============================================================================
from nucleus.Z_Microkernel.infrastructure.session.session_manager import SessionManager


def test_session_possession():
    manager = SessionManager()
    soul_data = {
        "identity": {"name": "Architect", "role_id": "role_arch_001"},
        "characteristics": {"personality": "Strict", "dynamic_traits": {}},
        "capabilities": ["design"],
    }

    session_id = manager.create_session(soul_data)
    assert session_id is not None

    current_role = manager.get_current_role(session_id)
    assert current_role.role_id == "role_arch_001"

    # Test dynamic persistence
    manager.update_session_trait(session_id, "focus", 0.8)
    updated_role = manager.get_current_role(session_id)
    assert updated_role.soul.characteristics["dynamic_traits"]["focus"] == 0.8


def test_session_serialization(tmp_path):
    storage_file = tmp_path / "sessions.db"
    manager = SessionManager(storage_path=str(storage_file))

    soul_data = {"identity": {"role_id": "tester"}}
    session_id = manager.create_session(soul_data)

    # Simulate restart
    new_manager = SessionManager(storage_path=str(storage_file))
    role = new_manager.get_current_role(session_id)
    assert role.role_id == "tester"
