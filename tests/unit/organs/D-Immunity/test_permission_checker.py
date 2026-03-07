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
# Test Permission Checker ≡ Test
# 内涵 ≝ {Test, Permission, Checker}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestPermissionChecker)}
# 功能 ⊢ {Test_Permission, Permission_Checker, Checker_Init}
# =============================================================================

"""
PermissionChecker 单元测试
测试 RBAC 权限检查机制
"""
import os
import sys
import tempfile

import pytest

# 添加器官目录到 Python 路径（permission_checker 使用相对导入）
_organ_dir = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../../../../organs/D-Immunity/organs")
)
if _organ_dir not in sys.path:
    sys.path.insert(0, _organ_dir)

from permission_checker import RolePermissionManager
from role_permissions import Effect, Permission, RolePolicy


@pytest.fixture
def temp_db():
    """创建临时数据库用于测试"""
    fd, db_file = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield db_file
    if os.path.exists(db_file):
        os.remove(db_file)


@pytest.fixture
def permission_manager(temp_db):
    """创建 PermissionManager 实例"""
    return RolePermissionManager(db_path=temp_db)


def test_init_creates_tables(permission_manager, temp_db):
    """测试数据库表初始化"""
    import sqlite3

    conn = sqlite3.connect(temp_db)
    cursor = conn.cursor()

    # 检查 role_policies 表是否存在
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='role_policies'")
    result = cursor.fetchone()
    assert result is not None, "role_policies 表应该被创建"

    conn.close()


def test_save_and_get_policy(permission_manager):
    """测试保存和获取策略"""
    policy = RolePolicy(role_id="@test_role")
    policy.add_permission("read", "data/*", Effect.ALLOW)
    policy.add_permission("write", "data/*", Effect.ALLOW)

    # 保存策略
    permission_manager.save_policy(policy)

    # 获取策略
    retrieved = permission_manager.get_policy("@test_role")

    assert retrieved is not None
    assert retrieved.role_id == "@test_role"
    assert len(retrieved.permissions) == 2


def test_check_permission_allow(permission_manager):
    """测试允许权限检查"""
    policy = RolePolicy(role_id="@test_role")
    # Resource format: "action:resource_pattern" based on the code
    policy.add_permission("read", "data/*", Effect.ALLOW)
    policy.add_permission("write", "data/*", Effect.ALLOW)
    permission_manager.save_policy(policy)

    # 检查允许的权限 - resource 必须匹配模式
    assert permission_manager.check_permission("@test_role", "read", "data/file.txt")
    assert permission_manager.check_permission("@test_role", "write", "data/file.txt")


def test_check_permission_deny(permission_manager):
    """测试拒绝权限检查"""
    policy = RolePolicy(role_id="@test_role")
    policy.add_permission("read", "data/*", Effect.ALLOW)
    permission_manager.save_policy(policy)

    # 检查未允许的权限
    assert not permission_manager.check_permission("@test_role", "delete", "data/file.txt")
    assert not permission_manager.check_permission("@test_role", "read", "secret/file.txt")


def test_check_permission_explicit_deny(permission_manager):
    """测试显式拒绝权限"""
    policy = RolePolicy(role_id="@test_role")
    policy.add_permission("read", "data/*", Effect.ALLOW)
    policy.add_permission("write", "data/*", Effect.ALLOW)
    policy.add_permission("write", "data/sensitive/*", Effect.DENY)
    permission_manager.save_policy(policy)

    # 显式拒绝的权限
    assert not permission_manager.check_permission("@test_role", "write", "data/sensitive/file.txt")

    # 其他权限仍然允许
    assert permission_manager.check_permission("@test_role", "write", "data/file.txt")
    assert permission_manager.check_permission("@test_role", "read", "data/file.txt")


def test_permission_inheritance(permission_manager):
    """测试权限继承"""
    # 创建父角色
    parent_policy = RolePolicy(role_id="@parent_role")
    parent_policy.add_permission("read", "data/*", Effect.ALLOW)
    parent_policy.add_permission("write", "data/*", Effect.ALLOW)
    permission_manager.save_policy(parent_policy)

    # 创建子角色，继承父角色
    child_policy = RolePolicy(role_id="@child_role", parent_role_id="@parent_role")
    child_policy.add_permission("execute", "scripts/*", Effect.ALLOW)
    permission_manager.save_policy(child_policy)

    # 子角色继承父角色的权限
    assert permission_manager.check_permission("@child_role", "read", "data/file.txt")
    assert permission_manager.check_permission("@child_role", "write", "data/file.txt")

    # 子角色自己的权限
    assert permission_manager.check_permission("@child_role", "execute", "scripts/run.py")

    # 未授权的权限
    assert not permission_manager.check_permission("@child_role", "delete", "data/file.txt")


def test_get_policy_not_found(permission_manager):
    """测试获取不存在的策略"""
    policy = permission_manager.get_policy("@nonexistent_role")
    assert policy is None


def test_check_permission_role_not_found(permission_manager):
    """测试不存在的角色权限检查"""
    assert not permission_manager.check_permission("@nonexistent_role", "read", "data/file.txt")


def test_wildcard_resource_matching(permission_manager):
    """测试通配符资源匹配"""
    policy = RolePolicy(role_id="@test_role")
    policy.add_permission("read", "data/*", Effect.ALLOW)
    policy.add_permission("read", "config/*.json", Effect.ALLOW)
    permission_manager.save_policy(policy)

    # 通配符匹配
    assert permission_manager.check_permission("@test_role", "read", "data/file.txt")
    assert permission_manager.check_permission("@test_role", "read", "data/subdir/file.txt")
    assert permission_manager.check_permission("@test_role", "read", "config/settings.json")

    # 不匹配
    assert not permission_manager.check_permission("@test_role", "read", "config/settings.yaml")
    assert not permission_manager.check_permission("@test_role", "read", "other/file.txt")


def test_caching(permission_manager):
    """测试策略缓存"""
    policy = RolePolicy(role_id="@test_role")
    policy.add_permission("read", "data/*", Effect.ALLOW)
    permission_manager.save_policy(policy)

    # 第一次获取（从数据库）
    result1 = permission_manager.get_policy("@test_role")
    assert result1 is not None

    # 第二次获取（从缓存）
    result2 = permission_manager.get_policy("@test_role")
    assert result2 is not None
    # 验证缓存命中（同一对象）
    assert result1 is result2


def test_save_policy_overwrites(permission_manager):
    """测试保存策略会覆盖已有策略"""
    # 初始策略
    policy1 = RolePolicy(role_id="@test_role")
    policy1.add_permission("read", "data/*", Effect.ALLOW)
    permission_manager.save_policy(policy1)

    # 更新策略
    policy2 = RolePolicy(role_id="@test_role")
    policy2.add_permission("read", "data/*", Effect.ALLOW)
    policy2.add_permission("write", "data/*", Effect.ALLOW)
    policy2.add_permission("delete", "logs/*", Effect.ALLOW)
    permission_manager.save_policy(policy2)

    # 验证更新
    retrieved = permission_manager.get_policy("@test_role")
    assert retrieved.role_id == "@test_role"
    # 注意：由于实现方式，新策略会完全替换旧策略
    assert len(retrieved.permissions) == 3


def test_multi_level_inheritance(permission_manager):
    """测试多层继承"""
    # 创建三层角色 hierarchy
    grandparent = RolePolicy(role_id="@grandparent")
    grandparent.add_permission("read", "data/*", Effect.ALLOW)
    permission_manager.save_policy(grandparent)

    parent = RolePolicy(role_id="@parent", parent_role_id="@grandparent")
    parent.add_permission("write", "config/*", Effect.ALLOW)
    permission_manager.save_policy(parent)

    child = RolePolicy(role_id="@child", parent_role_id="@parent")
    child.add_permission("execute", "scripts/*", Effect.ALLOW)
    permission_manager.save_policy(child)

    # 验证三层继承
    assert permission_manager.check_permission("@child", "execute", "scripts/run.py")
    assert permission_manager.check_permission("@child", "write", "config/settings.json")
    assert permission_manager.check_permission("@child", "read", "data/file.txt")


def test_permission_class_matches():
    """测试 Permission 类的 matches 方法"""
    # 精确匹配
    perm = Permission(action="read", resource="data/file.txt")
    assert perm.matches("read", "data/file.txt")
    assert not perm.matches("write", "data/file.txt")
    assert not perm.matches("read", "other/file.txt")

    # 通配符匹配
    perm_wild = Permission(action="*", resource="data/*")
    assert perm_wild.matches("read", "data/file.txt")
    assert perm_wild.matches("write", "data/file.txt")
    assert perm_wild.matches("delete", "data/subdir/file.txt")
    assert not perm_wild.matches("read", "other/file.txt")


def test_role_policy_to_dict_and_back(permission_manager):
    """测试 RolePolicy 的序列化与反序列化"""
    original = RolePolicy(role_id="@test_role", parent_role_id="@parent")
    original.add_permission("read", "data/*", Effect.ALLOW)
    original.add_permission("write", "data/*", Effect.DENY)

    # 序列化
    data = original.to_dict()

    assert data["role_id"] == "@test_role"
    assert data["parent_role_id"] == "@parent"
    assert len(data["permissions"]) == 2

    # 反序列化
    restored = RolePolicy.from_dict(data)

    assert restored.role_id == original.role_id
    assert restored.parent_role_id == original.parent_role_id
    assert len(restored.permissions) == len(original.permissions)
