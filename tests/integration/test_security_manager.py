"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import sys
from pathlib import Path

import pytest

# ── 标准导入 ─────────────────────────────────────────────────

try:
    from archetype_loader import ArchetypeLoader
    from memory_manager import MemoryManager
    from rbac import is_allowed
    from security_manager import SecurityManager
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent  # 修复：3层而不是4层

    # organs/D-Immunity (for rbac.py, security_manager.py)
    immunity_root = root_path / "organs/D-Immunity"
    if str(immunity_root) not in sys.path:
        sys.path.insert(0, str(immunity_root))

    # organs/D-Memory/organs (for archetype_loader, memory_manager)
    memory_path = root_path / "organs/D-Memory/organs"
    if str(memory_path) not in sys.path:
        sys.path.insert(0, str(memory_path))

    from archetype_loader import ArchetypeLoader
    from memory_manager import MemoryManager
    from rbac import is_allowed
    from security_manager import SecurityManager


class TestRBAC:
    def test_admin_allows_delete(self):
        decision = is_allowed("admin", "file", "delete")
        assert decision.allowed

    def test_reviewer_denies_write(self):
        decision = is_allowed("reviewer", "file", "write")
        assert not decision.allowed


class TestSecurityManager:
    def test_check_permission_allows(self):
        sm = SecurityManager(role_overrides={"agent": "developer"})
        assert sm.check_permission("agent", "memory", "write") is True

    def test_check_permission_denies_raises(self):
        sm = SecurityManager(role_overrides={"agent": "reviewer"})
        with pytest.raises(PermissionError):
            sm.check_permission("agent", "memory", "write")

    def test_check_permission_denies_no_raise(self):
        sm = SecurityManager(role_overrides={"agent": "reviewer"})
        assert sm.check_permission("agent", "memory", "write", raise_on_deny=False) is False

    def test_role_from_env(self, monkeypatch):
        monkeypatch.setenv("BOS_AGENT_ROLE", "admin")
        sm = SecurityManager()
        assert sm.check_permission("any", "file", "delete") is True

    def test_filter_sensitive_info_dict(self):
        sm = SecurityManager(role_overrides={"agent": "admin"})
        payload = {"password": "p", "nested": {"token": "t"}, "ok": "v"}
        filtered = sm.filter_sensitive_info(payload)
        assert filtered["password"] == "[REDACTED]"
        assert filtered["nested"]["token"] == "[REDACTED]"
        assert filtered["ok"] == "v"

    def test_filter_sensitive_info_inline_string(self):
        sm = SecurityManager(role_overrides={"agent": "admin"})
        text = "password=abc api_key:XYZ token:123"
        filtered = sm.filter_sensitive_info(text)
        assert "abc" not in filtered
        assert "XYZ" not in filtered
        assert "123" not in filtered
        assert "[REDACTED]" in filtered


class TestSecurityIntegrationMemoryManager:
    @pytest.fixture
    def tmp_archetypes(self, tmp_path):
        workers = tmp_path / "workers"
        workers.mkdir()
        (workers / "agent.yaml").write_text(
            "id: agent-001\nmetadata:\n  rbac_role: developer\n", encoding="utf-8"
        )

        synapses = tmp_path / "synapses"
        synapses.mkdir()
        (synapses / "tool.yaml").write_text("tool_id: t\n", encoding="utf-8")

        cells = tmp_path / "cells"
        cells.mkdir()
        (cells / "law.md").write_text("---\nType: Cell\nStatus: ACTIVE\n---\n", encoding="utf-8")

        skills = tmp_path / "skills"
        skills.mkdir()
        (skills / "skill.md").write_text(
            "---\nType: Skill\nStatus: ACTIVE\n---\n", encoding="utf-8"
        )
        return tmp_path

    def test_memory_write_filters_sensitive_fields(self, tmp_archetypes, tmp_path):
        loader = ArchetypeLoader(archetypes_root=tmp_archetypes)
        sm = SecurityManager(archetype_loader=loader)
        mem_dir = tmp_path / "memory"
        mem_dir.mkdir()

        mgr = MemoryManager(
            agent_id="agent-001",
            task_id="task-001",
            archetype_loader=loader,
            base_dir=mem_dir,
            security_manager=sm,
        )
        mgr.write_private("k", {"password": "secret"})
        assert mgr.read_private("k")["password"] == "[REDACTED]"
        mgr.close()
