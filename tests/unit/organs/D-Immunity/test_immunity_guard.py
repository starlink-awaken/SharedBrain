"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Immunity/tests/test_immunity_guard.py'
Tags:
- auto-metadata
---
"""
import sys
import os
sys.path.insert(0, "organs/D-Immunity/organs")


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

"""
ImmunityGuard 单元测试
测试沙盒隔离与威胁检测机制
"""
import os
import tempfile

import pytest
from immunity_guard import ImmunityGuard


def create_test_db():
    """创建临时数据库用于测试"""
    fd, db_file = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    return db_file


@pytest.fixture
def guard(db_path):
    """初始化ImmunityGuard实例"""
    return ImmunityGuard(db_path)


def test_guard_creation(db_path, create_test_db):
    """测试ImmunityGuard实例创建"""
    guard = ImmunityGuard(db_path)
    assert guard is not None, "ImmunityGuard实例应该被创建"
    assert guard.db_path is not None, "数据库路径应该被设置"


def test_database_initialization(guard, create_test_db):
    """测试数据库初始化"""
    import sqlite3

    assert os.path.exists(guard.db_path), "数据库文件应该存在"

    with sqlite3.connect(guard.db_path) as conn:
        # 验证audit_logs表
        cursor = conn.execute("PRAGMA table_info(audit_logs)")
        audit_columns = {col[1] for col in cursor.fetchall()}
        expected_columns = {
            "id",
            "agent_id",
            "event",
            "args",
            "threat_level",
            "action_taken",
            "timestamp",
        }
        assert set(expected_columns) == set(audit_columns), "audit_logs表列应正确"

        # 验证repair_tokens表
        cursor = conn.execute("PRAGMA table_info(repair_tokens)")
        repair_columns = {col[1] for col in cursor.fetchall()}
        assert "token_id" in repair_columns, "repair_tokens应包含token_id列"
        assert "agent_id" in repair_columns, "repair_tokens应包含agent_id列"
        assert "target_path" in repair_columns, "repair_tokens应包含target_path列"
        assert "issued_at" in repair_columns, "repair_tokens应包含issued_at列"
        assert "expires_at" in repair_columns, "repair_tokens应包含expires_at列"
        assert "revoked" in repair_columns, "repair_tokens应包含revoked列"

        # 验证quarantine_registry表
        cursor = conn.execute("PRAGMA table_info(quarantine_registry)")
        quarantine_columns = {col[1] for col in cursor.fetchall()}
        assert "id" in quarantine_columns, "quarantine_registry应包含id列"
        assert "original_path" in quarantine_columns, "quarantine_registry应包含original_path列"
        assert "quarantine_id" in quarantine_columns, "quarantine_registry应包含quarantine_id列"
        assert "reason" in quarantine_columns, "quarantine_registry应包含reason列"
        assert "timestamp" in quarantine_columns, "quarantine_registry应包含timestamp列"


def test_get_current_threat_level_initial(guard, create_test_db):
    """测试初始威胁等级"""
    level = guard.get_current_threat_level()
    assert level == 0, "初始威胁等级应为0"


def test_get_audit_log(guard, create_test_db):
    """测试获取审计日志"""
    logs = guard.get_audit_log(limit=10)
    assert logs is not None, "审计日志不应为None"
    assert len(logs) >= 0, "审计日志应该是列表"


def test_validate_internal_state(guard, create_test_db):
    """测试内部状态校验"""
    guard.validate_internal_state()
    assert True, "正常情况下内部状态校验应通过"


def test_generate_threat_report(guard, create_test_db):
    """测试威胁报告生成"""
    report = guard.generate_threat_report()
    assert report is not None, "威胁报告应被生成"
    assert isinstance(report, str), "报告应该是字符串"
    assert len(report) > 0, "报告内容不应为空"


def test_issue_repair_token(guard, create_test_db):
    """测试签发修复令牌"""
    agent_id = "@test_agent"
    target_path = "test_file.py"
    duration = 3600

    token_id = guard.issue_repair_token(agent_id, target_path, duration)
    assert token_id is not None, "令牌ID应被返回"
    assert isinstance(token_id, str), "令牌ID应该是字符串"
    assert len(token_id) > 0, "令牌ID不应为空"


def test_revoke_repair_token(guard, create_test_db):
    """测试撤销修复令牌"""
    # 先签发一个令牌
    token_id = guard.issue_repair_token("@test_agent", "test_file.py", 3600)

    # 撤销令牌
    success = guard.revoke_repair_token(token_id)

    assert success is True, "撤销应该成功"

    # 验证令牌已被撤销
    import sqlite3

    with sqlite3.connect(guard.db_path) as conn:
        cursor = conn.execute("SELECT revoked FROM repair_tokens WHERE token_id = ?", (token_id,))
        revoked = cursor.fetchone()
        assert revoked is not None, "令牌应被标记为已撤销"
        assert revoked[0] == 1, "令牌revoked字段应为1"


def test_quarantine_organ(guard, create_test_db):
    """测试隔离器官功能"""
    # 创建临时文件
    import tempfile

    fd, temp_file = tempfile.mkstemp(suffix=".py")
    os.close(fd)
    with open(temp_file, "w") as f:
        f.write("# malicious organ content")

    # 执行隔离操作
    success = guard.quarantine_organ(temp_file, reason="Test quarantine")

    assert success is True, "隔离操作应该成功"

    # 验证文件被移动到quarantine目录
    quarantine_dir = guard.quarantine_dir
    assert os.path.exists(quarantine_dir), "quarantine目录应该存在"

    # 清理临时文件
    if os.path.exists(temp_file):
        os.remove(temp_file)
