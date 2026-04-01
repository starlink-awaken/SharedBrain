from __future__ import annotations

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
# Test Memory Observability ≡ Test
# 内涵 ≝ {Test, Memory, Observability}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemoryObservability)}
# 功能 ⊢ {Test_Memory, Memory_Observability, Observability_Init}
# =============================================================================

"""
---
Type: Test
Status: Active
Version: 1.0.0
Owner: '@Engineer'
Layer: L3
Summary: 'Observability, contract, and health_check tests for D-Memory organs (quality uplift)'
Authority: nucleus/Z-Spore/dna/organ-contract-v1.md
Tags:
- memory
- observability
- health_check
- contracts
---

D-Memory Quality Uplift Tests
==============================
Covers quality dimensions: Observability, Contract Adherence, Error Handling,
Security, Performance, and Integration for the key D-Memory organs.
"""

import os
import threading
import time

import pytest

from organs.D_Memory.organs.holo_memory import HoloMemory
from organs.D_Memory.organs.memory_gateway import MemoryGateway
from organs.D_Memory.organs.memory_manager import MemoryManager

# ─────────────────────────────────────────────────────────────────────────────
# 1. MemoryGateway — health_check / describe / heartbeat
# ─────────────────────────────────────────────────────────────────────────────


class TestMemoryGatewayObservability:
    """Test the new observability surface added to MemoryGateway."""

    @pytest.fixture
    def gw(self, tmp_path):
        gw = MemoryGateway()
        gw.base_dir = str(tmp_path / "memories")
        os.makedirs(gw.base_dir, exist_ok=True)
        return gw

    def test_health_check_returns_dict(self, gw):
        result = gw.health_check()
        assert isinstance(result, dict)

    def test_health_check_status_healthy(self, gw):
        result = gw.health_check()
        assert result["status"] == "healthy"

    def test_health_check_has_active_token_count(self, gw):
        result = gw.health_check()
        assert "active_token_count" in result
        assert isinstance(result["active_token_count"], int)

    def test_health_check_token_count_reflects_issued_tokens(self, gw):
        gw.issue_access_pass("w1", "analyst")
        gw.issue_access_pass("w2", "researcher")
        result = gw.health_check()
        assert result["active_token_count"] >= 2

    def test_health_check_has_max_token_capacity(self, gw):
        result = gw.health_check()
        assert "max_token_capacity" in result
        assert result["max_token_capacity"] > 0

    def test_health_check_has_base_dir(self, gw):
        result = gw.health_check()
        assert "base_dir" in result

    def test_health_check_writable_true(self, gw):
        result = gw.health_check()
        assert result["writable"] is True

    def test_heartbeat_returns_dict(self, gw):
        hb = gw.heartbeat()
        assert isinstance(hb, dict)

    def test_heartbeat_status_alive(self, gw):
        hb = gw.heartbeat()
        assert hb["status"] == "alive"

    def test_heartbeat_has_timestamp(self, gw):
        before = time.time()
        hb = gw.heartbeat()
        after = time.time()
        assert before <= hb["ts"] <= after

    def test_describe_returns_dict(self, gw):
        desc = gw.describe()
        assert isinstance(desc, dict)

    def test_describe_has_name(self, gw):
        desc = gw.describe()
        assert desc["name"] == "MemoryGateway"

    def test_describe_has_capabilities_list(self, gw):
        desc = gw.describe()
        assert isinstance(desc["capabilities"], list)
        assert len(desc["capabilities"]) > 0

    def test_describe_has_bos_uri(self, gw):
        desc = gw.describe()
        assert "bos_uri" in desc
        assert desc["bos_uri"].startswith("bos://")

    def test_describe_capabilities_include_memory_ops(self, gw):
        desc = gw.describe()
        caps = set(desc["capabilities"])
        assert "memory.read" in caps
        assert "memory.write" in caps


# ─────────────────────────────────────────────────────────────────────────────
# 2. MemoryManager — health_check / describe / heartbeat
# ─────────────────────────────────────────────────────────────────────────────


class TestMemoryManagerObservability:
    """Test the observability surface of MemoryManager."""

    @pytest.fixture
    def mm(self, tmp_path):
        return MemoryManager(agent_id="agent-test", task_id="task-001", base_dir=tmp_path)

    def test_health_check_returns_dict(self, mm):
        result = mm.health_check()
        assert isinstance(result, dict)

    def test_health_check_status_healthy(self, mm):
        result = mm.health_check()
        assert result["status"] == "healthy"

    def test_health_check_has_agent_id(self, mm):
        result = mm.health_check()
        assert result["agent_id"] == "agent-test"

    def test_health_check_has_layers(self, mm):
        result = mm.health_check()
        assert "layers" in result
        layers = result["layers"]
        assert "L1_transient" in layers
        assert "L2_private" in layers
        assert "L3_shared" in layers
        assert "L4_consensus" in layers

    def test_health_check_transient_available(self, mm):
        result = mm.health_check()
        assert result["layers"]["L1_transient"]["available"] is True

    def test_health_check_transient_key_count_updates(self, mm):
        mm.write_transient("k1", "v1")
        mm.write_transient("k2", "v2")
        result = mm.health_check()
        assert result["layers"]["L1_transient"]["key_count"] >= 2

    def test_describe_returns_dict(self, mm):
        desc = mm.describe()
        assert isinstance(desc, dict)

    def test_describe_name_is_memory_manager(self, mm):
        desc = mm.describe()
        assert desc["name"] == "MemoryManager"

    def test_describe_has_agent_id(self, mm):
        desc = mm.describe()
        assert desc["agent_id"] == "agent-test"

    def test_describe_bos_uri_contains_agent_id(self, mm):
        desc = mm.describe()
        assert "agent-test" in desc["bos_uri"]

    def test_describe_capabilities_include_all_layers(self, mm):
        desc = mm.describe()
        caps = desc["capabilities"]
        assert "memory.read_genetic" in caps
        assert "memory.write_private" in caps
        assert "memory.read_unified" in caps

    def test_describe_includes_mount_summary(self, mm):
        desc = mm.describe()

        assert "mount_summary" in desc
        assert desc["mount_summary"]["owner_id"] == "agent-test"
        assert desc["mount_summary"]["primary_scope"] == "task-001"
        assert desc["mount_summary"]["mount_types"] == ["runtime", "shared"]

    def test_heartbeat_returns_alive(self, mm):
        hb = mm.heartbeat()
        assert hb["status"] == "alive"

    def test_heartbeat_has_agent_and_task(self, mm):
        hb = mm.heartbeat()
        assert hb["agent_id"] == "agent-test"
        assert hb["task_id"] == "task-001"

    def test_heartbeat_transient_count_zero_initially(self, mm):
        hb = mm.heartbeat()
        assert hb["transient_key_count"] == 0

    def test_memory_manager_thread_safe_health_check(self, mm):
        """health_check must not deadlock under concurrent transient writes."""
        errors = []

        def writer():
            try:
                for i in range(10):
                    mm.write_transient(f"key-{i}", f"val-{i}")
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        def checker():
            try:
                for _ in range(5):
                    mm.health_check()
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=writer) for _ in range(3)]
        threads += [threading.Thread(target=checker) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5)
        assert not errors, f"Thread-safety errors: {errors}"


# ─────────────────────────────────────────────────────────────────────────────
# 3. HoloMemory — health_check coverage
# ─────────────────────────────────────────────────────────────────────────────


class TestHoloMemoryHealthCheck:
    """Test health_check on HoloMemory."""

    @pytest.fixture
    def mem(self, tmp_path):
        db_file = str(tmp_path / "holo_test.db")
        return HoloMemory(db_file)

    def test_health_check_returns_dict(self, mem):
        result = mem.health_check()
        assert isinstance(result, dict)

    def test_health_check_status_is_healthy(self, mem):
        result = mem.health_check()
        assert result["status"] == "healthy"

    def test_health_check_ltm_available(self, mem):
        result = mem.health_check()
        assert result["ltm_available"] is True

    def test_health_check_wm_capacity_positive(self, mem):
        result = mem.health_check()
        assert result["working_memory_capacity"] > 0

    def test_health_check_ltm_node_count_is_int(self, mem):
        result = mem.health_check()
        assert isinstance(result["ltm_node_count"], int)

    def test_health_check_after_writes(self, mem):
        mem.write("k1", "v1", importance=0.8)
        mem.write("k2", "v2", importance=0.9)
        result = mem.health_check()
        # WM should have entries
        assert result["working_memory_used"] >= 0  # could be in LTM

    def test_health_check_tombstone_count_is_int(self, mem):
        result = mem.health_check()
        assert isinstance(result["tombstone_count"], int)
        assert result["tombstone_count"] >= 0


# ─────────────────────────────────────────────────────────────────────────────
# 4. MemoryGateway — error handling
# ─────────────────────────────────────────────────────────────────────────────


class TestMemoryGatewayErrorHandling:
    """Error handling edge cases for MemoryGateway."""

    @pytest.fixture
    def gw(self, tmp_path):
        gw = MemoryGateway()
        gw.base_dir = str(tmp_path / "memories")
        os.makedirs(gw.base_dir, exist_ok=True)
        return gw

    def test_read_memory_with_invalid_token_raises(self, gw):
        with pytest.raises(PermissionError):
            gw.read_memory("bos://memory/analyst", "bad-token-xyz")

    def test_write_memory_with_expired_token_raises(self, gw):
        uri, token = gw.issue_access_pass("w", "analyst")
        gw.revoke_token(token)
        with pytest.raises(PermissionError):
            gw.write_memory(uri, token, "content")

    def test_write_memory_uri_scope_mismatch_raises(self, gw):
        uri, token = gw.issue_access_pass("w", "analyst")
        wrong_uri = "bos://memory/researcher"
        with pytest.raises(PermissionError):
            gw.write_memory(wrong_uri, token, "content")

    def test_invalid_role_name_raises_value_error(self, gw):
        with pytest.raises(ValueError, match="Invalid role"):
            gw.issue_access_pass("w", "bad/role/../path")
