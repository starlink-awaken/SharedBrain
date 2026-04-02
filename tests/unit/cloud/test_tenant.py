"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@CloudArchitect"
Domain: D-Cloud
Summary: "Unit tests for D-Cloud tenant management."
---
"""

from __future__ import annotations

import asyncio
import os
import pytest
import tempfile
import shutil
from datetime import datetime, timezone
from pathlib import Path

# 确保可以导入D-Cloud组件
from organs.D_Cloud.organs.tenant.models import Tenant, TenantTier, ResourceQuota
from organs.D_Cloud.organs.tenant.manager import TenantManager
from organs.D_Cloud.organs.tenant.quota_enforcer import (
    QuotaEnforcer,
    QuotaExceededError,
    RateLimitExceededError,
)
from organs.D_Cloud.organs.tenant.middleware import (
    TenantMiddleware,
    TenantContext,
    TenantNotFoundError,
    TenantInactiveError,
)


# =============================================================================
# Fixtures
# =============================================================================

@pytest.fixture
def temp_db_dir():
    """创建临时数据库目录"""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
async def tenant_manager(temp_db_dir):
    """创建租户管理器实例"""
    db_path = os.path.join(temp_db_dir, "tenants.db")
    manager = TenantManager(db_path=db_path)
    await manager.initialize()
    yield manager


@pytest.fixture
async def quota_enforcer(tenant_manager):
    """创建配额强制执行器实例"""
    enforcer = QuotaEnforcer(tenant_manager=tenant_manager)
    await enforcer.initialize()
    yield enforcer


@pytest.fixture
async def tenant_middleware(tenant_manager, quota_enforcer):
    """创建租户中间件实例"""
    middleware = TenantMiddleware(
        tenant_manager=tenant_manager,
        quota_enforcer=quota_enforcer,
    )
    await middleware.initialize()
    yield middleware


# =============================================================================
# Test ResourceQuota
# =============================================================================

class TestResourceQuota:
    """测试资源配额模型"""
    
    def test_default_quota(self):
        """测试默认配额"""
        quota = ResourceQuota()
        assert quota.max_workers == 5
        assert quota.max_requests_per_min == 100
        assert quota.max_storage_gb == 1.0
        assert quota.max_compute_hours == 100
        assert quota.max_concurrent_tasks == 3
        assert quota.max_api_keys == 2
    
    def test_quota_for_tier_free(self):
        """测试免费层配额"""
        quota = ResourceQuota.for_tier(TenantTier.FREE)
        assert quota.max_workers == 5
        assert quota.max_requests_per_min == 100
        assert quota.max_storage_gb == 1.0
    
    def test_quota_for_tier_pro(self):
        """测试专业层配额"""
        quota = ResourceQuota.for_tier(TenantTier.PRO)
        assert quota.max_workers == 20
        assert quota.max_requests_per_min == 1000
        assert quota.max_storage_gb == 10.0
    
    def test_quota_for_tier_enterprise(self):
        """测试企业层配额"""
        quota = ResourceQuota.for_tier(TenantTier.ENTERPRISE)
        assert quota.max_workers == 100
        assert quota.max_requests_per_min == 10000
        assert quota.max_storage_gb == 100.0
    
    def test_quota_to_dict(self):
        """测试配额序列化"""
        quota = ResourceQuota(max_workers=10, max_storage_gb=5.0)
        data = quota.to_dict()
        assert data["max_workers"] == 10
        assert data["max_storage_gb"] == 5.0
    
    def test_quota_from_dict(self):
        """测试配额反序列化"""
        data = {
            "max_workers": 15,
            "max_requests_per_min": 500,
            "max_storage_gb": 8.5,
            "max_compute_hours": 500,
            "max_concurrent_tasks": 8,
            "max_api_keys": 5,
        }
        quota = ResourceQuota.from_dict(data)
        assert quota.max_workers == 15
        assert quota.max_requests_per_min == 500
        assert quota.max_storage_gb == 8.5


# =============================================================================
# Test Tenant
# =============================================================================

class TestTenant:
    """测试租户模型"""
    
    def test_create_tenant(self):
        """测试创建租户"""
        tenant = Tenant.create(name="Test Tenant", tier=TenantTier.PRO)
        assert tenant.name == "Test Tenant"
        assert tenant.tier == TenantTier.PRO
        assert tenant.tenant_id is not None
        assert tenant.is_active is True
    
    def test_create_tenant_default_quota(self):
        """测试创建租户使用默认配额"""
        tenant = Tenant.create(name="Free Tenant", tier=TenantTier.FREE)
        assert tenant.quota.max_workers == 5
        
        tenant_pro = Tenant.create(name="Pro Tenant", tier=TenantTier.PRO)
        assert tenant_pro.quota.max_workers == 20
    
    def test_tenant_to_dict(self):
        """测试租户序列化"""
        tenant = Tenant.create(name="Test", tier=TenantTier.FREE)
        data = tenant.to_dict()
        assert data["name"] == "Test"
        assert data["tier"] == "free"
        assert "tenant_id" in data
        assert "quota" in data
    
    def test_tenant_from_dict(self):
        """测试租户反序列化"""
        data = {
            "tenant_id": "test-123",
            "name": "Test Tenant",
            "tier": "pro",
            "quota": {"max_workers": 20},
            "created_at": "2024-01-01T00:00:00+00:00",
            "updated_at": "2024-01-01T00:00:00+00:00",
            "is_active": True,
            "metadata": {"key": "value"},
        }
        tenant = Tenant.from_dict(data)
        assert tenant.tenant_id == "test-123"
        assert tenant.name == "Test Tenant"
        assert tenant.tier == TenantTier.PRO
        assert tenant.metadata == {"key": "value"}
    
    def test_update_tier(self):
        """测试更新租户层级"""
        tenant = Tenant.create(name="Test", tier=TenantTier.FREE)
        assert tenant.quota.max_workers == 5
        
        tenant.update_tier(TenantTier.PRO)
        assert tenant.tier == TenantTier.PRO
        assert tenant.quota.max_workers == 20
    
    def test_deactivate_activate(self):
        """测试停用和激活租户"""
        tenant = Tenant.create(name="Test", tier=TenantTier.FREE)
        assert tenant.is_active is True
        
        tenant.deactivate()
        assert tenant.is_active is False
        
        tenant.activate()
        assert tenant.is_active is True


# =============================================================================
# Test TenantManager
# =============================================================================

@pytest.mark.asyncio
class TestTenantManager:
    """测试租户管理器"""
    
    async def test_create_tenant(self, tenant_manager):
        """测试创建租户"""
        tenant = await tenant_manager.create_tenant(
            name="Test Tenant",
            tier=TenantTier.PRO,
        )
        assert tenant.name == "Test Tenant"
        assert tenant.tier == TenantTier.PRO
        assert tenant.tenant_id is not None
    
    async def test_create_tenant_duplicate_name(self, tenant_manager):
        """测试创建重复名称的租户"""
        await tenant_manager.create_tenant(name="Duplicate")
        
        with pytest.raises(ValueError, match="already exists"):
            await tenant_manager.create_tenant(name="Duplicate")
    
    async def test_get_tenant(self, tenant_manager):
        """测试获取租户"""
        created = await tenant_manager.create_tenant(name="Get Test")
        
        fetched = await tenant_manager.get_tenant(created.tenant_id)
        assert fetched is not None
        assert fetched.tenant_id == created.tenant_id
        assert fetched.name == "Get Test"
    
    async def test_get_tenant_not_found(self, tenant_manager):
        """测试获取不存在的租户"""
        fetched = await tenant_manager.get_tenant("non-existent")
        assert fetched is None
    
    async def test_get_tenant_by_name(self, tenant_manager):
        """测试通过名称获取租户"""
        await tenant_manager.create_tenant(name="Named Tenant")
        
        fetched = await tenant_manager.get_tenant_by_name("Named Tenant")
        assert fetched is not None
        assert fetched.name == "Named Tenant"
    
    async def test_update_tenant(self, tenant_manager):
        """测试更新租户"""
        created = await tenant_manager.create_tenant(name="Update Test")
        
        updated = await tenant_manager.update_tenant(
            created.tenant_id,
            name="Updated Name",
            tier=TenantTier.ENTERPRISE,
        )
        assert updated is not None
        assert updated.name == "Updated Name"
        assert updated.tier == TenantTier.ENTERPRISE
    
    async def test_update_tenant_not_found(self, tenant_manager):
        """测试更新不存在的租户"""
        updated = await tenant_manager.update_tenant("non-existent", name="New Name")
        assert updated is None
    
    async def test_update_quota(self, tenant_manager):
        """测试更新配额"""
        created = await tenant_manager.create_tenant(name="Quota Test")
        
        new_quota = ResourceQuota(max_workers=50)
        success = await tenant_manager.update_quota(created.tenant_id, new_quota)
        
        assert success is True
        
        fetched = await tenant_manager.get_tenant(created.tenant_id)
        assert fetched.quota.max_workers == 50
    
    async def test_delete_tenant(self, tenant_manager):
        """测试删除租户"""
        created = await tenant_manager.create_tenant(name="Delete Test")
        
        success = await tenant_manager.delete_tenant(created.tenant_id)
        assert success is True
        
        fetched = await tenant_manager.get_tenant(created.tenant_id)
        assert fetched is None
    
    async def test_delete_tenant_not_found(self, tenant_manager):
        """测试删除不存在的租户"""
        success = await tenant_manager.delete_tenant("non-existent")
        assert success is False
    
    async def test_list_tenants(self, tenant_manager):
        """测试列出租户"""
        await tenant_manager.create_tenant(name="Tenant 1", tier=TenantTier.FREE)
        await tenant_manager.create_tenant(name="Tenant 2", tier=TenantTier.PRO)
        
        tenants = await tenant_manager.list_tenants()
        assert len(tenants) == 2
    
    async def test_list_tenants_by_tier(self, tenant_manager):
        """测试按层级过滤租户"""
        await tenant_manager.create_tenant(name="Free", tier=TenantTier.FREE)
        await tenant_manager.create_tenant(name="Pro", tier=TenantTier.PRO)
        
        free_tenants = await tenant_manager.list_tenants(tier=TenantTier.FREE)
        assert len(free_tenants) == 1
        assert free_tenants[0].name == "Free"
    
    async def test_list_active_tenants(self, tenant_manager):
        """测试列出活跃租户"""
        active = await tenant_manager.create_tenant(name="Active")
        inactive = await tenant_manager.create_tenant(name="Inactive")
        await tenant_manager.update_tenant(inactive.tenant_id, is_active=False)
        
        active_tenants = await tenant_manager.list_tenants(active_only=True)
        assert len(active_tenants) == 1
        assert active_tenants[0].name == "Active"
    
    async def test_exists(self, tenant_manager):
        """测试租户存在性检查"""
        created = await tenant_manager.create_tenant(name="Exists Test")
        
        assert await tenant_manager.exists(created.tenant_id) is True
        assert await tenant_manager.exists("non-existent") is False
    
    async def test_count(self, tenant_manager):
        """测试租户计数"""
        await tenant_manager.create_tenant(name="Count 1")
        await tenant_manager.create_tenant(name="Count 2")
        
        assert await tenant_manager.count() == 2


# =============================================================================
# Test QuotaEnforcer
# =============================================================================

@pytest.mark.asyncio
class TestQuotaEnforcer:
    """测试配额强制执行器"""
    
    async def test_check_compute_quota_workers(self, quota_enforcer, tenant_manager):
        """测试检查计算配额（workers）"""
        tenant = await tenant_manager.create_tenant(
            name="Compute Test",
            quota=ResourceQuota(max_workers=5),
        )
        
        # 应该允许5个workers
        result = await quota_enforcer.check_compute_quota(
            tenant.tenant_id, requested=5, resource_type="workers"
        )
        assert result is True
    
    async def test_check_compute_quota_exceeded(self, quota_enforcer, tenant_manager):
        """测试检查计算配额超出"""
        tenant = await tenant_manager.create_tenant(
            name="Compute Exceeded",
            quota=ResourceQuota(max_workers=5),
        )
        
        # 记录已有使用
        await quota_enforcer.record_usage(tenant.tenant_id, "workers", 3)
        
        # 请求3个更多会超出
        with pytest.raises(QuotaExceededError) as exc_info:
            await quota_enforcer.check_compute_quota(
                tenant.tenant_id, requested=3, resource_type="workers"
            )
        
        assert "workers" in str(exc_info.value)
        assert exc_info.value.tenant_id == tenant.tenant_id
    
    async def test_check_storage_quota(self, quota_enforcer, tenant_manager):
        """测试检查存储配额"""
        tenant = await tenant_manager.create_tenant(
            name="Storage Test",
            quota=ResourceQuota(max_storage_gb=10.0),
        )
        
        result = await quota_enforcer.check_storage_quota(
            tenant.tenant_id, requested_gb=5.0
        )
        assert result is True
    
    async def test_check_storage_quota_exceeded(self, quota_enforcer, tenant_manager):
        """测试检查存储配额超出"""
        tenant = await tenant_manager.create_tenant(
            name="Storage Exceeded",
            quota=ResourceQuota(max_storage_gb=1.0),
        )
        
        await quota_enforcer.record_usage(tenant.tenant_id, "storage_gb", 0.5)
        
        with pytest.raises(QuotaExceededError) as exc_info:
            await quota_enforcer.check_storage_quota(tenant.tenant_id, requested_gb=0.6)
        
        assert "storage_gb" in str(exc_info.value)
    
    async def test_check_rate_limit(self, quota_enforcer, tenant_manager):
        """测试检查速率限制"""
        tenant = await tenant_manager.create_tenant(
            name="Rate Test",
            quota=ResourceQuota(max_requests_per_min=10),
        )
        
        # 前10个请求应该被允许
        for _ in range(10):
            result = await quota_enforcer.check_rate_limit(tenant.tenant_id)
            assert result is True
    
    async def test_check_rate_limit_exceeded(self, quota_enforcer, tenant_manager):
        """测试检查速率限制超出"""
        tenant = await tenant_manager.create_tenant(
            name="Rate Exceeded",
            quota=ResourceQuota(max_requests_per_min=2),
        )
        
        # 2个请求应该被允许
        await quota_enforcer.check_rate_limit(tenant.tenant_id)
        await quota_enforcer.check_rate_limit(tenant.tenant_id)
        
        # 第3个应该被阻止
        with pytest.raises(RateLimitExceededError) as exc_info:
            await quota_enforcer.check_rate_limit(tenant.tenant_id)
        
        assert exc_info.value.tenant_id == tenant.tenant_id
    
    async def test_record_usage(self, quota_enforcer, tenant_manager):
        """测试记录使用量"""
        tenant = await tenant_manager.create_tenant(name="Usage Test")
        
        await quota_enforcer.record_usage(tenant.tenant_id, "workers", 3)
        await quota_enforcer.record_usage(tenant.tenant_id, "workers", 2)
        
        metrics = await quota_enforcer.get_usage_metrics(tenant.tenant_id)
        assert metrics.active_workers == 5
    
    async def test_get_quota_status(self, quota_enforcer, tenant_manager):
        """测试获取配额状态"""
        tenant = await tenant_manager.create_tenant(
            name="Status Test",
            quota=ResourceQuota(max_workers=10, max_storage_gb=5.0),
        )
        
        await quota_enforcer.record_usage(tenant.tenant_id, "workers", 3)
        await quota_enforcer.record_usage(tenant.tenant_id, "storage_gb", 2.0)
        
        status = await quota_enforcer.get_quota_status(tenant.tenant_id)
        
        assert status["tenant_id"] == tenant.tenant_id
        assert status["workers"]["active"] == 3
        assert status["workers"]["allowed"] == 10
        assert status["storage"]["used"] == 2.0
    
    async def test_reset_usage(self, quota_enforcer, tenant_manager):
        """测试重置使用量"""
        tenant = await tenant_manager.create_tenant(name="Reset Test")
        
        await quota_enforcer.record_usage(tenant.tenant_id, "workers", 5)
        await quota_enforcer.reset_usage(tenant.tenant_id)
        
        metrics = await quota_enforcer.get_usage_metrics(tenant.tenant_id)
        # 重置后应该重新创建metrics
        assert metrics.active_workers == 0


# =============================================================================
# Test TenantMiddleware
# =============================================================================

class MockRequest:
    """模拟请求对象"""
    
    def __init__(
        self,
        headers: dict = None,
        query_params: dict = None,
        path_params: dict = None,
    ):
        self.headers = headers or {}
        self.query_params = query_params or {}
        self.path_params = path_params or {}


@pytest.mark.asyncio
class TestTenantMiddleware:
    """测试租户中间件"""
    
    async def test_extract_tenant_id_from_header(self, tenant_middleware):
        """测试从Header提取租户ID"""
        request = MockRequest(headers={"X-Tenant-ID": "tenant-123"})
        
        tenant_id = await tenant_middleware.extract_tenant_id(request)
        assert tenant_id == "tenant-123"
    
    async def test_extract_tenant_id_from_query(self, tenant_middleware):
        """测试从Query参数提取租户ID"""
        request = MockRequest(query_params={"tenant_id": "tenant-456"})
        
        tenant_id = await tenant_middleware.extract_tenant_id(request)
        assert tenant_id == "tenant-456"
    
    async def test_extract_tenant_id_from_path(self, tenant_middleware):
        """测试从Path参数提取租户ID"""
        request = MockRequest(path_params={"tenant_id": "tenant-789"})
        
        tenant_id = await tenant_middleware.extract_tenant_id(request)
        assert tenant_id == "tenant-789"
    
    async def test_extract_tenant_id_not_found(self, tenant_middleware):
        """测试提取不到租户ID"""
        request = MockRequest()
        
        tenant_id = await tenant_middleware.extract_tenant_id(request)
        assert tenant_id is None
    
    async def test_validate_tenant(self, tenant_middleware, tenant_manager):
        """测试验证租户"""
        tenant = await tenant_manager.create_tenant(name="Valid Tenant")
        
        validated = await tenant_middleware.validate_tenant(tenant.tenant_id)
        assert validated.tenant_id == tenant.tenant_id
    
    async def test_validate_tenant_not_found(self, tenant_middleware):
        """测试验证不存在的租户"""
        with pytest.raises(TenantNotFoundError):
            await tenant_middleware.validate_tenant("non-existent")
    
    async def test_validate_tenant_inactive(self, tenant_middleware, tenant_manager):
        """测试验证未激活的租户"""
        tenant = await tenant_manager.create_tenant(name="Inactive Tenant")
        await tenant_manager.update_tenant(tenant.tenant_id, is_active=False)
        
        with pytest.raises(TenantInactiveError):
            await tenant_middleware.validate_tenant(tenant.tenant_id)
    
    async def test_process_request(self, tenant_middleware, tenant_manager):
        """测试处理请求"""
        tenant = await tenant_manager.create_tenant(name="Process Test")
        request = MockRequest(headers={"X-Tenant-ID": tenant.tenant_id})
        
        context = await tenant_middleware.process_request(request)
        
        assert isinstance(context, TenantContext)
        assert context.tenant_id == tenant.tenant_id
        assert context.tenant.name == "Process Test"
    
    async def test_process_request_no_tenant_optional(self, tenant_manager, quota_enforcer):
        """测试可选租户的处理"""
        middleware = TenantMiddleware(
            tenant_manager=tenant_manager,
            quota_enforcer=quota_enforcer,
            require_tenant=False,
        )
        await middleware.initialize()
        
        request = MockRequest()
        
        context = await middleware.process_request(request)
        
        assert context.tenant_id == "anonymous"
    
    async def test_process_request_no_tenant_required(self, tenant_middleware):
        """测试必需租户但找不到"""
        request = MockRequest()
        
        with pytest.raises(ValueError, match="required"):
            await tenant_middleware.process_request(request)
    
    async def test_register_api_key(self, tenant_middleware, tenant_manager):
        """测试注册API Key"""
        tenant = await tenant_manager.create_tenant(name="API Key Test")
        
        tenant_middleware.register_api_key("api-key-123", tenant.tenant_id)
        
        request = MockRequest(headers={"X-API-Key": "api-key-123"})
        tenant_id = await tenant_middleware.extract_tenant_id(request)
        
        assert tenant_id == tenant.tenant_id


# =============================================================================
# Integration Tests
# =============================================================================

@pytest.mark.asyncio
class TestIntegration:
    """集成测试"""
    
    async def test_full_tenant_lifecycle(self, temp_db_dir):
        """测试完整的租户生命周期"""
        db_path = os.path.join(temp_db_dir, "lifecycle.db")
        
        # 创建管理器
        manager = TenantManager(db_path=db_path)
        await manager.initialize()
        
        # 创建租户
        tenant = await manager.create_tenant(
            name="Lifecycle Test",
            tier=TenantTier.PRO,
        )
        assert tenant.tier == TenantTier.PRO
        
        # 更新配额
        new_quota = ResourceQuota(max_workers=50)
        await manager.update_quota(tenant.tenant_id, new_quota)
        
        # 验证更新
        updated = await manager.get_tenant(tenant.tenant_id)
        assert updated.quota.max_workers == 50
        
        # 停用租户
        await manager.update_tenant(tenant.tenant_id, is_active=False)
        
        # 验证租户已停用
        deactivated = await manager.get_tenant(tenant.tenant_id)
        assert deactivated.is_active is False
        
        # 删除租户
        await manager.delete_tenant(tenant.tenant_id)
        
        # 验证删除
        assert await manager.exists(tenant.tenant_id) is False
    
    async def test_quota_enforcement_flow(self, temp_db_dir):
        """测试配额强制执行流程"""
        db_path = os.path.join(temp_db_dir, "enforcement.db")
        
        manager = TenantManager(db_path=db_path)
        await manager.initialize()
        
        tenant = await manager.create_tenant(
            name="Enforcement Test",
            quota=ResourceQuota(max_workers=3, max_storage_gb=1.0),
        )
        
        enforcer = QuotaEnforcer(tenant_manager=manager)
        await enforcer.initialize()
        
        # 使用部分资源
        await enforcer.record_usage(tenant.tenant_id, "workers", 2)
        await enforcer.record_usage(tenant.tenant_id, "storage_gb", 0.5)
        
        # 检查剩余配额
        status = await enforcer.get_quota_status(tenant.tenant_id)
        assert status["workers"]["available"] == 1  # 3 - 2
        assert status["storage"]["remaining"] == 0.5  # 1.0 - 0.5
        
        # 应该允许再使用1个worker
        assert await enforcer.check_compute_quota(
            tenant.tenant_id, requested=1, resource_type="workers"
        )
        
        # 不应该允许使用2个worker
        with pytest.raises(QuotaExceededError):
            await enforcer.check_compute_quota(
                tenant.tenant_id, requested=2, resource_type="workers"
            )
