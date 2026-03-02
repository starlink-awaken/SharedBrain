
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import importlib.util
import sys
from pathlib import Path

import pytest


def _load_module(name: str, rel_path: str):
    abs_path = Path(__file__).parent.parent.parent / rel_path
    spec = importlib.util.spec_from_file_location(name, str(abs_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"failed_to_load_module: {name} from {rel_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_rbac_mod = _load_module("rbac", "organs/D-Immunity/rbac.py")
is_allowed = _rbac_mod.is_allowed

_sm_mod = _load_module("security_manager", "organs/D-Immunity/security_manager.py")
SecurityManager = _sm_mod.SecurityManager

_al_mod = _load_module("archetype_loader", "organs/D-Memory/organs/archetype_loader.py")
ArchetypeLoader = _al_mod.ArchetypeLoader

_mm_mod = _load_module("memory_manager", "organs/D-Memory/organs/memory_manager.py")
MemoryManager = _mm_mod.MemoryManager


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
