#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo Tenant System ≡ Module
# 内涵 ≝ {Demo, Tenant, System}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, DemoTenantSystem)}
# 功能 ⊢ {Demo_Tenant, Tenant_System, System_Init}
# =============================================================================

"""
D-Cloud 多租户系统演示

展示租户创建、配额管理和中间件功能。
"""

import asyncio

from organs.D_Cloud.organs.tenant.manager import TenantManager
from organs.D_Cloud.organs.tenant.middleware import TenantMiddleware
from organs.D_Cloud.organs.tenant.models import TenantTier
from organs.D_Cloud.organs.tenant.quota_enforcer import QuotaEnforcer, QuotaExceededError


async def demo():
    """演示多租户功能"""
    print("=" * 60)
    print("🌩️  B-OS Cloud 多租户系统演示")
    print("=" * 60)

    # 1. 初始化组件
    print("\n1️⃣  初始化租户管理器...")
    manager = TenantManager(db_path="data/db/demo/tenants.db")
    await manager.initialize()

    # 2. 创建不同层级的租户
    print("\n2️⃣  创建不同层级的租户...")

    free_tenant = await manager.create_tenant(
        name="Free User",
        tier=TenantTier.FREE,
    )
    print(f"   ✅ 免费租户: {free_tenant.name} (ID: {free_tenant.tenant_id[:8]}...)")
    print(f"      - Workers: {free_tenant.quota.max_workers}")
    print(f"      - Storage: {free_tenant.quota.max_storage_gb} GB")

    pro_tenant = await manager.create_tenant(
        name="Pro User",
        tier=TenantTier.PRO,
    )
    print(f"   ✅ 专业租户: {pro_tenant.name} (ID: {pro_tenant.tenant_id[:8]}...)")
    print(f"      - Workers: {pro_tenant.quota.max_workers}")
    print(f"      - Storage: {pro_tenant.quota.max_storage_gb} GB")

    enterprise_tenant = await manager.create_tenant(
        name="Enterprise Corp",
        tier=TenantTier.ENTERPRISE,
    )
    print(f"   ✅ 企业租户: {enterprise_tenant.name} (ID: {enterprise_tenant.tenant_id[:8]}...)")
    print(f"      - Workers: {enterprise_tenant.quota.max_workers}")
    print(f"      - Storage: {enterprise_tenant.quota.max_storage_gb} GB")

    # 3. 配额强制执行演示
    print("\n3️⃣  配额强制执行演示...")
    enforcer = QuotaEnforcer(tenant_manager=manager)
    await enforcer.initialize()

    # 记录使用量
    await enforcer.record_usage(free_tenant.tenant_id, "workers", 4)
    print("   📊 免费租户已使用 4/5 workers")

    # 检查配额
    try:
        await enforcer.check_compute_quota(
            free_tenant.tenant_id, requested=2, resource_type="workers"
        )
        print("   ❌ 应该超出配额但未触发")
    except QuotaExceededError as e:
        print(f"   ✅ 配额检查成功: {e.resource_type} 超出限制")

    # 企业租户有足够配额
    await enforcer.record_usage(enterprise_tenant.tenant_id, "workers", 50)
    await enforcer.check_compute_quota(
        enterprise_tenant.tenant_id, requested=10, resource_type="workers"
    )
    print("   ✅ 企业租户配额检查通过: 50+10 <= 100 workers")

    # 4. 速率限制演示
    print("\n4️⃣  速率限制演示...")

    # 免费租户：100 requests/min
    for _ in range(5):
        await enforcer.check_rate_limit(free_tenant.tenant_id, increment=True)
    print("   ✅ 免费租户: 5/100 请求已记录")

    # 5. 中间件演示
    print("\n5️⃣  租户中间件演示...")

    middleware = TenantMiddleware(
        tenant_manager=manager,
        quota_enforcer=enforcer,
    )
    await middleware.initialize()

    # 模拟请求
    class MockRequest:
        def __init__(self, headers=None):
            self.headers = headers or {}

    request = MockRequest(headers={"X-Tenant-ID": pro_tenant.tenant_id})
    context = await middleware.process_request(request)

    print(f"   ✅ 从请求提取租户: {context.tenant.name}")
    print(f"   ✅ 租户层级: {context.tenant.tier.value}")
    print(f"   ✅ 请求ID: {context.request_id[:8]}...")

    # 6. 配额状态查询
    print("\n6️⃣  配额状态查询...")
    status = await enforcer.get_quota_status(pro_tenant.tenant_id)
    print("   📊 专业租户配额状态:")
    print(f"      - Workers: {status['workers']['available']}/{status['workers']['allowed']} 可用")
    print(f"      - Storage: {status['storage']['remaining']:.1f}/{status['storage']['allowed']:.1f} GB 剩余")

    # 7. 列出所有租户
    print("\n7️⃣  租户列表...")
    all_tenants = await manager.list_tenants()
    print(f"   📋 总计 {len(all_tenants)} 个租户:")
    for t in all_tenants:
        print(f"      - {t.name} ({t.tier.value})")

    # 清理
    print("\n8️⃣  清理演示数据...")
    for t in all_tenants:
        await manager.delete_tenant(t.tenant_id)
    print("   ✅ 所有演示租户已删除")

    print("\n" + "=" * 60)
    print("🎉 演示完成！")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(demo())
