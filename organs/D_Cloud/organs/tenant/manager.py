"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@CloudArchitect"
Layer: L3
Domain: D-Cloud
Summary: "TenantManager — CRUD operations and lifecycle management for tenants."
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# TenantManager ≡ Organ
# 内涵 ≝ {Tenant_CRUD, Lifecycle_Management, Persistence}
# 外延 ≝ {e | e ∈ D-Cloud ∧ manages(e, Tenant)}
# 功能 ⊢ {Create_Tenant, Get_Tenant, Update_Tenant, Delete_Tenant, List_Tenants}
# =============================================================================

import json
import logging
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs) -> None:
            pass

from organs.D_Cloud.organs.tenant.models import ResourceQuota, Tenant, TenantTier

_log = logging.getLogger(__name__)

__all__ = ["TenantManager"]


class TenantManager(BaseMembrane):
    """租户管理器
    
    负责租户的创建、查询、更新、删除和持久化。
    继承BaseMembrane以获得B-OS标准功能（安全沙盒、能量计量等）。
    
    Attributes:
        _tenants: 内存中的租户缓存
        _db_path: SQLite数据库路径
    """
    
    DEFAULT_DB_PATH = "data/db/organs/cloud/tenants.db"
    
    def __init__(self, db_path: Optional[str] = None):
        """初始化租户管理器
        
        Args:
            db_path: 数据库文件路径，默认为DEFAULT_DB_PATH
        """
        super().__init__(metadata_path="organs/D_Cloud/organs/tenant/manager.py")
        self._tenants: Dict[str, Tenant] = {}
        self._db_path = Path(db_path or self.DEFAULT_DB_PATH)
        self._initialized = False
    
    async def initialize(self) -> None:
        """初始化数据库和缓存"""
        if self._initialized:
            return
        
        # 确保目录存在
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 创建表结构
        with sqlite3.connect(str(self._db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tenants (
                    tenant_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    tier TEXT NOT NULL,
                    quota TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    is_active INTEGER DEFAULT 1,
                    metadata TEXT DEFAULT '{}'
                )
            """)
            conn.commit()
        
        # 加载现有租户到缓存
        await self._load_all_tenants()
        
        self._initialized = True
        _log.info("✅ [TenantManager] Initialized with DB: %s", self._db_path)
    
    async def _load_all_tenants(self) -> None:
        """从数据库加载所有租户到缓存"""
        if not self._db_path.exists():
            return
        
        try:
            with sqlite3.connect(str(self._db_path)) as conn:
                cursor = conn.execute("SELECT * FROM tenants")
                rows = cursor.fetchall()
                
                for row in rows:
                    tenant = self._row_to_tenant(row)
                    self._tenants[tenant.tenant_id] = tenant
            
            _log.debug("[TenantManager] Loaded %d tenants from DB", len(self._tenants))
        except sqlite3.Error as e:
            _log.error("[TenantManager] Failed to load tenants: %s", e)
    
    def _row_to_tenant(self, row: tuple) -> Tenant:
        """将数据库行转换为Tenant对象"""
        return Tenant.from_dict({
            "tenant_id": row[0],
            "name": row[1],
            "tier": row[2],
            "quota": json.loads(row[3]),
            "created_at": row[4],
            "updated_at": row[5],
            "is_active": bool(row[6]),
            "metadata": json.loads(row[7]) if row[7] else {},
        })
    
    def _tenant_to_row(self, tenant: Tenant) -> tuple:
        """将Tenant对象转换为数据库行"""
        return (
            tenant.tenant_id,
            tenant.name,
            tenant.tier.value,
            json.dumps(tenant.quota.to_dict()),
            tenant.created_at.isoformat(),
            tenant.updated_at.isoformat(),
            1 if tenant.is_active else 0,
            json.dumps(tenant.metadata),
        )
    
    async def create_tenant(
        self,
        name: str,
        tier: TenantTier = TenantTier.FREE,
        quota: Optional[ResourceQuota] = None,
        metadata: Optional[Dict] = None,
    ) -> Tenant:
        """创建新租户
        
        Args:
            name: 租户名称
            tier: 租户层级，默认为FREE
            quota: 自定义配额，如不提供则使用层级默认配额
            metadata: 扩展元数据
            
        Returns:
            新创建的Tenant实例
            
        Raises:
            ValueError: 如果租户名称已存在
        """
        await self.initialize()
        
        # 检查名称是否已存在
        for existing in self._tenants.values():
            if existing.name == name:
                raise ValueError(f"Tenant with name '{name}' already exists")
        
        # 创建新租户
        tenant = Tenant.create(
            name=name,
            tier=tier,
            quota=quota,
            metadata=metadata,
        )
        
        # 保存到数据库
        with sqlite3.connect(str(self._db_path)) as conn:
            conn.execute(
                """
                INSERT INTO tenants 
                (tenant_id, name, tier, quota, created_at, updated_at, is_active, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                self._tenant_to_row(tenant),
            )
            conn.commit()
        
        # 添加到缓存
        self._tenants[tenant.tenant_id] = tenant
        
        _log.info("✅ [TenantManager] Created tenant: %s (%s)", tenant.name, tenant.tenant_id)
        return tenant
    
    async def get_tenant(self, tenant_id: str) -> Optional[Tenant]:
        """获取租户信息
        
        Args:
            tenant_id: 租户ID
            
        Returns:
            Tenant实例，如果不存在则返回None
        """
        await self.initialize()
        return self._tenants.get(tenant_id)
    
    async def get_tenant_by_name(self, name: str) -> Optional[Tenant]:
        """通过名称获取租户
        
        Args:
            name: 租户名称
            
        Returns:
            Tenant实例，如果不存在则返回None
        """
        await self.initialize()
        for tenant in self._tenants.values():
            if tenant.name == name:
                return tenant
        return None
    
    async def update_tenant(self, tenant_id: str, **kwargs) -> Optional[Tenant]:
        """更新租户信息
        
        Args:
            tenant_id: 租户ID
            **kwargs: 要更新的字段(name, tier, is_active, metadata)
            
        Returns:
            更新后的Tenant实例，如果不存在则返回None
        """
        await self.initialize()
        
        tenant = self._tenants.get(tenant_id)
        if not tenant:
            return None
        
        # 更新字段
        if "name" in kwargs:
            tenant.name = kwargs["name"]
        if "tier" in kwargs:
            new_tier = kwargs["tier"]
            if isinstance(new_tier, str):
                new_tier = TenantTier(new_tier)
            tenant.update_tier(new_tier)
        if "is_active" in kwargs:
            if kwargs["is_active"]:
                tenant.activate()
            else:
                tenant.deactivate()
        if "metadata" in kwargs:
            tenant.metadata.update(kwargs["metadata"])
        
        tenant.updated_at = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)
        
        # 保存到数据库
        with sqlite3.connect(str(self._db_path)) as conn:
            conn.execute(
                """
                UPDATE tenants 
                SET name = ?, tier = ?, quota = ?, updated_at = ?, 
                    is_active = ?, metadata = ?
                WHERE tenant_id = ?
                """,
                (
                    tenant.name,
                    tenant.tier.value,
                    json.dumps(tenant.quota.to_dict()),
                    tenant.updated_at.isoformat(),
                    1 if tenant.is_active else 0,
                    json.dumps(tenant.metadata),
                    tenant_id,
                ),
            )
            conn.commit()
        
        _log.info("✅ [TenantManager] Updated tenant: %s", tenant_id)
        return tenant
    
    async def update_quota(self, tenant_id: str, quota: ResourceQuota) -> bool:
        """更新租户配额
        
        Args:
            tenant_id: 租户ID
            quota: 新配额
            
        Returns:
            是否更新成功
        """
        await self.initialize()
        
        tenant = self._tenants.get(tenant_id)
        if not tenant:
            return False
        
        tenant.update_quota(quota)
        
        # 保存到数据库
        with sqlite3.connect(str(self._db_path)) as conn:
            conn.execute(
                "UPDATE tenants SET quota = ?, updated_at = ? WHERE tenant_id = ?",
                (json.dumps(quota.to_dict()), tenant.updated_at.isoformat(), tenant_id),
            )
            conn.commit()
        
        _log.info("✅ [TenantManager] Updated quota for tenant: %s", tenant_id)
        return True
    
    async def delete_tenant(self, tenant_id: str) -> bool:
        """删除租户
        
        Args:
            tenant_id: 租户ID
            
        Returns:
            是否删除成功
        """
        await self.initialize()
        
        if tenant_id not in self._tenants:
            return False
        
        # 从数据库删除
        with sqlite3.connect(str(self._db_path)) as conn:
            conn.execute("DELETE FROM tenants WHERE tenant_id = ?", (tenant_id,))
            conn.commit()
        
        # 从缓存移除
        del self._tenants[tenant_id]
        
        _log.info("✅ [TenantManager] Deleted tenant: %s", tenant_id)
        return True
    
    async def list_tenants(
        self,
        active_only: bool = False,
        tier: Optional[TenantTier] = None,
    ) -> List[Tenant]:
        """列出所有租户
        
        Args:
            active_only: 是否只返回激活的租户
            tier: 按层级过滤
            
        Returns:
            Tenant实例列表
        """
        await self.initialize()
        
        tenants = list(self._tenants.values())
        
        if active_only:
            tenants = [t for t in tenants if t.is_active]
        
        if tier:
            tenants = [t for t in tenants if t.tier == tier]
        
        return tenants
    
    async def exists(self, tenant_id: str) -> bool:
        """检查租户是否存在
        
        Args:
            tenant_id: 租户ID
            
        Returns:
            是否存在
        """
        await self.initialize()
        return tenant_id in self._tenants
    
    async def count(self, active_only: bool = False) -> int:
        """获取租户数量
        
        Args:
            active_only: 是否只统计激活的租户
            
        Returns:
            租户数量
        """
        await self.initialize()
        
        if active_only:
            return sum(1 for t in self._tenants.values() if t.is_active)
        return len(self._tenants)
