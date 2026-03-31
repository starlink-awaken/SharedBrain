---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: 基础设施 phase 设计文档 for the role-worker decoupling project.
Tags:
- implementation
- roles
- workers
- foundation
- design
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerPhase1FoundationDesign) :
    Define(Goal)    : 描述 基础设施 阶段的实现方案
    Define(Scope)   : 基础设施 phase 的设计边界与依赖
□ (Phase_Artifact_Clear ↔ Readers_can_follow_the_design_boundary_and_phase_dependencies)
Constraint: "[!!] Phase design docs must stay solution-oriented and preserve phase boundaries"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务进入 基础设施 阶段的 设计方案 时，参考本页。
>
> **使用时机**:
> 1. 查看 基础设施 phase 的当前 设计方案时
> 2. 评审 phase 设计边界时
>
> **禁止行为**:
> - 不要把 design 文档写成泛化愿景说明

# Phase 1: 基础设施 - 设计文档

## 1. 架构设计

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                    应用层 (Application)                  │
│                    RoleManager API                       │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                    缓存层 (Cache)                        │
│                    RoleCache (LRU)                       │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                   存储层 (Storage)                       │
│                   RoleStorage Engine                     │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  持久化层 (Persistence)                  │
│              SQLite: roles.db (D-Memory)                 │
└─────────────────────────────────────────────────────────┘
```

### 1.2 数据流

```
创建角色流程：
1. RoleManager.create_role(profile_data)
2. 验证数据完整性
3. RoleStorage.create(profile)
4. 写入数据库（事务）
5. 更新缓存
6. 返回 role_id

查询角色流程：
1. RoleManager.get_role(role_id)
2. 检查缓存
3. 缓存命中 → 返回
4. 缓存未命中 → RoleStorage.get(role_id)
5. 从数据库读取
6. 更新缓存
7. 返回角色对象
```

## 2. 数据模型详细设计

### 2.1 RoleProfile 类

```python
from dataclasses import dataclass
from typing import Dict, List, Optional
from datetime import datetime
from enum import Enum

class RoleType(Enum):
    """角色类型枚举"""
    ARCHITECT = "architect"      # 架构师
    DEVELOPER = "developer"      # 开发者
    ANALYST = "analyst"          # 分析师
    TESTER = "tester"            # 测试工程师
    OPERATOR = "operator"        # 运维工程师
    MANAGER = "manager"          # 项目经理
    CUSTOM = "custom"            # 自定义角色

@dataclass
class Personality:
    """人格特征"""
    traits: List[str]            # 特质列表
    communication_style: str     # 沟通风格
    decision_making: str         # 决策风格
    expertise_areas: List[str]   # 专长领域
    work_style: str              # 工作风格

@dataclass
class Permissions:
    """权限配置"""
    access_level: int            # 访问级别 (1-10)
    allowed_operations: List[str] # 允许的操作
    resource_quota: Dict[str, int] # 资源配额
    domain_access: List[str]     # 可访问的域

@dataclass
class RoleState:
    """角色状态"""
    current_task: Optional[str]  # 当前任务
    active_worker: Optional[str] # 当前 Worker
    last_active: datetime        # 最后活跃时间
    session_count: int           # 会话计数
    status: str                  # 状态: active/idle/hibernated

@dataclass
class RoleProfile:
    """角色档案完整定义"""
    # 基本信息
    role_id: str                 # 唯一标识
    name: str                    # 显示名称
    type: RoleType               # 角色类型
    version: str                 # 版本号
    created_at: datetime         # 创建时间
    updated_at: datetime         # 更新时间

    # 人格与能力
    personality: Personality     # 人格特征
    permissions: Permissions     # 权限配置

    # 状态信息
    state: RoleState             # 当前状态

    # 元数据
    metadata: Dict[str, any]     # 扩展元数据

    def to_dict(self) -> Dict:
        """转换为字典"""
        pass

    @classmethod
    def from_dict(cls, data: Dict) -> 'RoleProfile':
        """从字典创建"""
        pass

    def validate(self) -> bool:
        """验证数据完整性"""
        pass
```



### 2.2 数据库 Schema

```sql
-- 角色档案主表
CREATE TABLE role_profiles (
    role_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    version TEXT NOT NULL DEFAULT '1.0.0',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,

    -- 人格特征 (JSON)
    personality TEXT NOT NULL,

    -- 权限配置 (JSON)
    permissions TEXT NOT NULL,

    -- 状态信息 (JSON)
    state TEXT NOT NULL,

    -- 元数据 (JSON)
    metadata TEXT,

    -- 索引字段
    status TEXT NOT NULL DEFAULT 'active',
    last_active REAL NOT NULL
);

-- 索引
CREATE INDEX idx_role_type ON role_profiles(type);
CREATE INDEX idx_role_status ON role_profiles(status);
CREATE INDEX idx_role_last_active ON role_profiles(last_active);
CREATE INDEX idx_role_name ON role_profiles(name);

-- 角色关系表（预留，Phase 5 使用）
CREATE TABLE role_relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_role TEXT NOT NULL,
    to_role TEXT NOT NULL,
    relationship_type TEXT NOT NULL,
    trust_level REAL DEFAULT 0.5,
    interaction_count INTEGER DEFAULT 0,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,

    FOREIGN KEY (from_role) REFERENCES role_profiles(role_id),
    FOREIGN KEY (to_role) REFERENCES role_profiles(role_id),
    UNIQUE(from_role, to_role, relationship_type)
);

CREATE INDEX idx_relationship_from ON role_relationships(from_role);
CREATE INDEX idx_relationship_to ON role_relationships(to_role);

-- 角色操作日志表
CREATE TABLE role_audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_id TEXT NOT NULL,
    operation TEXT NOT NULL,
    details TEXT,
    timestamp REAL NOT NULL,
    worker_id TEXT,

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_audit_role ON role_audit_log(role_id);
CREATE INDEX idx_audit_timestamp ON role_audit_log(timestamp);
```

## 3. 核心组件设计

### 3.1 RoleStorage 存储引擎

```python
class RoleStorage:
    """角色存储引擎"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """初始化数据库"""
        # 创建表、索引
        pass

    def create(self, profile: RoleProfile) -> str:
        """创建角色

        Returns:
            role_id: 创建的角色 ID

        Raises:
            DuplicateRoleError: 角色已存在
            ValidationError: 数据验证失败
        """
        with self._transaction():
            # 1. 验证数据
            if not profile.validate():
                raise ValidationError("Invalid profile data")

            # 2. 检查重复
            if self.exists(profile.role_id):
                raise DuplicateRoleError(f"Role {profile.role_id} exists")

            # 3. 插入数据库
            self._insert(profile)

            # 4. 记录审计日志
            self._log_operation(profile.role_id, "CREATE")

            return profile.role_id

    def get(self, role_id: str) -> Optional[RoleProfile]:
        """获取角色"""
        row = self._query_one(
            "SELECT * FROM role_profiles WHERE role_id = ?",
            (role_id,)
        )
        if not row:
            return None
        return self._row_to_profile(row)

    def update(self, profile: RoleProfile) -> bool:
        """更新角色"""
        with self._transaction():
            # 更新 updated_at
            profile.updated_at = datetime.now()

            # 更新数据库
            self._update(profile)

            # 记录审计日志
            self._log_operation(profile.role_id, "UPDATE")

            return True

    def delete(self, role_id: str) -> bool:
        """删除角色（软删除）"""
        with self._transaction():
            # 标记为已删除
            self._execute(
                "UPDATE role_profiles SET status = 'deleted' WHERE role_id = ?",
                (role_id,)
            )

            # 记录审计日志
            self._log_operation(role_id, "DELETE")

            return True

    def list(self,
             role_type: Optional[RoleType] = None,
             status: Optional[str] = None,
             limit: int = 100,
             offset: int = 0) -> List[RoleProfile]:
        """列出角色"""
        query = "SELECT * FROM role_profiles WHERE 1=1"
        params = []

        if role_type:
            query += " AND type = ?"
            params.append(role_type.value)

        if status:
            query += " AND status = ?"
            params.append(status)

        query += " ORDER BY last_active DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        rows = self._query_all(query, params)
        return [self._row_to_profile(row) for row in rows]
```



### 3.2 RoleCache 缓存层

```python
from collections import OrderedDict
from threading import Lock

class RoleCache:
    """角色缓存（LRU 策略）"""

    def __init__(self, max_size: int = 100):
        self.max_size = max_size
        self._cache: OrderedDict[str, RoleProfile] = OrderedDict()
        self._lock = Lock()
        self._hits = 0
        self._misses = 0

    def get(self, role_id: str) -> Optional[RoleProfile]:
        """获取缓存的角色"""
        with self._lock:
            if role_id in self._cache:
                # 移到最后（最近使用）
                self._cache.move_to_end(role_id)
                self._hits += 1
                return self._cache[role_id]
            else:
                self._misses += 1
                return None

    def put(self, role_id: str, profile: RoleProfile):
        """放入缓存"""
        with self._lock:
            if role_id in self._cache:
                # 更新并移到最后
                self._cache.move_to_end(role_id)
            else:
                # 检查容量
                if len(self._cache) >= self.max_size:
                    # 移除最旧的
                    self._cache.popitem(last=False)

            self._cache[role_id] = profile

    def invalidate(self, role_id: str):
        """使缓存失效"""
        with self._lock:
            self._cache.pop(role_id, None)

    def clear(self):
        """清空缓存"""
        with self._lock:
            self._cache.clear()
            self._hits = 0
            self._misses = 0

    def get_stats(self) -> Dict:
        """获取缓存统计"""
        total = self._hits + self._misses
        hit_rate = self._hits / total if total > 0 else 0

        return {
            'size': len(self._cache),
            'max_size': self.max_size,
            'hits': self._hits,
            'misses': self._misses,
            'hit_rate': hit_rate
        }
```

### 3.3 RoleManager API 层

```python
class RoleManager:
    """角色管理器 - 统一 API 入口"""

    def __init__(self, storage: RoleStorage, cache: RoleCache):
        self.storage = storage
        self.cache = cache

    def create_role(self,
                    name: str,
                    role_type: RoleType,
                    personality: Dict,
                    permissions: Dict) -> str:
        """创建角色

        Args:
            name: 角色名称
            role_type: 角色类型
            personality: 人格特征配置
            permissions: 权限配置

        Returns:
            role_id: 创建的角色 ID

        Example:
            >>> manager = RoleManager(storage, cache)
            >>> role_id = manager.create_role(
            ...     name="克里斯",
            ...     role_type=RoleType.ARCHITECT,
            ...     personality={
            ...         "traits": ["理性", "战略思维"],
            ...         "communication_style": "专业简洁",
            ...         "decision_making": "数据驱动",
            ...         "expertise_areas": ["架构设计", "系统优化"]
            ...     },
            ...     permissions={
            ...         "access_level": 9,
            ...         "allowed_operations": ["read", "write", "execute"],
            ...         "resource_quota": {"eu_daily": 10000},
            ...         "domain_access": ["all"]
            ...     }
            ... )
        """
        # 1. 生成 role_id
        role_id = self._generate_role_id(name, role_type)

        # 2. 构建 RoleProfile
        profile = RoleProfile(
            role_id=role_id,
            name=name,
            type=role_type,
            version="1.0.0",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            personality=Personality(**personality),
            permissions=Permissions(**permissions),
            state=RoleState(
                current_task=None,
                active_worker=None,
                last_active=datetime.now(),
                session_count=0,
                status="idle"
            ),
            metadata={}
        )

        # 3. 验证
        if not profile.validate():
            raise ValidationError("Invalid profile configuration")

        # 4. 存储
        self.storage.create(profile)

        # 5. 缓存
        self.cache.put(role_id, profile)

        return role_id

    def get_role(self, role_id: str) -> Optional[RoleProfile]:
        """获取角色"""
        # 1. 尝试从缓存获取
        profile = self.cache.get(role_id)
        if profile:
            return profile

        # 2. 从存储获取
        profile = self.storage.get(role_id)
        if profile:
            # 3. 更新缓存
            self.cache.put(role_id, profile)

        return profile

    def update_role(self, role_id: str, updates: Dict) -> bool:
        """更新角色"""
        # 1. 获取当前角色
        profile = self.get_role(role_id)
        if not profile:
            raise RoleNotFoundError(f"Role {role_id} not found")

        # 2. 应用更新
        for key, value in updates.items():
            if hasattr(profile, key):
                setattr(profile, key, value)

        # 3. 验证
        if not profile.validate():
            raise ValidationError("Invalid updates")

        # 4. 存储
        self.storage.update(profile)

        # 5. 使缓存失效
        self.cache.invalidate(role_id)

        return True

    def delete_role(self, role_id: str) -> bool:
        """删除角色"""
        # 1. 存储层删除
        self.storage.delete(role_id)

        # 2. 使缓存失效
        self.cache.invalidate(role_id)

        return True

    def list_roles(self, **filters) -> List[RoleProfile]:
        """列出角色"""
        return self.storage.list(**filters)

    def search_roles(self, query: str) -> List[RoleProfile]:
        """搜索角色"""
        # 简单的名称模糊搜索
        all_roles = self.storage.list(limit=1000)
        return [r for r in all_roles if query.lower() in r.name.lower()]

    def _generate_role_id(self, name: str, role_type: RoleType) -> str:
        """生成角色 ID"""
        import hashlib
        import time

        # 使用名称、类型和时间戳生成唯一 ID
        data = f"{name}-{role_type.value}-{time.time()}"
        hash_val = hashlib.sha256(data.encode()).hexdigest()[:12]
        return f"{role_type.value}-{hash_val}"
```

## 4. 错误处理

```python
class RoleError(Exception):
    """角色系统基础异常"""
    pass

class RoleNotFoundError(RoleError):
    """角色不存在"""
    pass

class DuplicateRoleError(RoleError):
    """角色重复"""
    pass

class ValidationError(RoleError):
    """数据验证失败"""
    pass

class StorageError(RoleError):
    """存储层错误"""
    pass
```

## 5. 性能指标

| 指标 | 目标值 | 测量方法 |
|------|--------|----------|
| 角色创建 | < 50ms | 性能测试 |
| 角色查询（缓存命中） | < 1ms | 性能测试 |
| 角色查询（缓存未命中） | < 100ms | 性能测试 |
| 缓存命中率 | > 80% | 统计数据 |
| 并发创建 | 100 req/s | 压力测试 |
| 数据库大小 | < 100MB (1000 角色) | 实际测量 |

---

**文档版本**：v1.0
**创建日期**：2026-03-02
**作者**：克里斯 (Chris)
