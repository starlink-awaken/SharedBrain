---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: 权限与安全 phase 设计文档 for the role-worker decoupling project.
Tags:
- implementation
- roles
- workers
- security
- design
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerPhase4SecurityDesign) :
    Define(Goal)    : 描述 权限与安全 阶段的实现方案
    Define(Scope)   : 权限与安全 phase 的设计边界与依赖
□ (Phase_Artifact_Clear ↔ Readers_can_follow_the_design_boundary_and_phase_dependencies)
Constraint: "[!!] Phase design docs must stay solution-oriented and preserve phase boundaries"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务进入 权限与安全 阶段的 设计方案 时，参考本页。
>
> **使用时机**:
> 1. 查看 权限与安全 phase 的当前 设计方案时
> 2. 评审 phase 设计边界时
>
> **禁止行为**:
> - 不要把 design 文档写成泛化愿景说明

# Phase 4: 权限与安全 - 设计文档

## 1. 架构设计

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                   应用层 (Application)                   │
│              SecurityManager API                         │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  权限检查层 (Permission)                 │
│         PermissionChecker + Decorators                   │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  审计日志层 (Audit)                      │
│              AuditLogger + Analytics                     │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  配额管理层 (Quota)                      │
│         QuotaManager + RateLimiter                       │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  身份验证层 (Auth)                       │
│      Authenticator + TokenManager + SecurityContext     │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  存储层 (Storage)                        │
│              SQLite: security.db                         │
└─────────────────────────────────────────────────────────┘
```

### 1.2 权限模型

```
角色 (Role)
├── 访问级别 (Access Level: 1-10)
├── 允许的操作 (Operations)
│   ├── read
│   ├── write
│   ├── execute
│   ├── admin
│   └── custom
├── 资源配额 (Resource Quota)
│   ├── EU 配额
│   ├── API 调用配额
│   ├── 存储配额
│   └── 并发会话配额
└── 域访问权限 (Domain Access)
    ├── D-Memory
    ├── D-Economy
    ├── D-Execution
    └── ...
```

## 2. 核心组件设计

### 2.1 权限模型

```python
from dataclasses import dataclass
from typing import List, Set, Dict, Optional
from enum import Enum

class Operation(Enum):
    """操作类型"""
    READ = "read"
    WRITE = "write"
    EXECUTE = "execute"
    DELETE = "delete"
    ADMIN = "admin"
    CUSTOM = "custom"

class ResourceType(Enum):
    """资源类型"""
    MEMORY = "memory"
    WORKER = "worker"
    ROLE = "role"
    ECONOMY = "economy"
    EXECUTION = "execution"
    SYSTEM = "system"

@dataclass
class Permission:
    """权限定义"""
    permission_id: str
    name: str
    description: str
    resource_type: ResourceType
    operations: Set[Operation]
    conditions: Optional[Dict] = None  # 条件表达式

    def allows(self, operation: Operation) -> bool:
        """判断是否允许操作"""
        return operation in self.operations

    def check_conditions(self, context: Dict) -> bool:
        """检查条件"""
        if not self.conditions:
            return True

        # 实现条件检查逻辑
        # 例如：时间限制、IP 限制等
        return True

@dataclass
class RolePermissions:
    """角色权限配置"""
    role_id: str
    access_level: int  # 1-10
    permissions: List[Permission]
    resource_quota: Dict[str, int]
    domain_access: List[str]

    def has_permission(self,
                      resource_type: ResourceType,
                      operation: Operation,
                      context: Optional[Dict] = None) -> bool:
        """检查是否有权限"""
        for perm in self.permissions:
            if perm.resource_type == resource_type:
                if perm.allows(operation):
                    if context:
                        return perm.check_conditions(context)
                    return True
        return False

    def can_access_domain(self, domain: str) -> bool:
        """检查是否可以访问域"""
        return "all" in self.domain_access or domain in self.domain_access

class PermissionRegistry:
    """权限注册表"""

    def __init__(self):
        self._permissions: Dict[str, Permission] = {}
        self._role_permissions: Dict[str, RolePermissions] = {}
        self._init_default_permissions()

    def _init_default_permissions(self):
        """初始化默认权限"""
        # 读取权限
        self.register_permission(Permission(
            permission_id="perm_read_memory",
            name="读取记忆",
            description="允许读取记忆数据",
            resource_type=ResourceType.MEMORY,
            operations={Operation.READ}
        ))

        # 写入权限
        self.register_permission(Permission(
            permission_id="perm_write_memory",
            name="写入记忆",
            description="允许写入记忆数据",
            resource_type=ResourceType.MEMORY,
            operations={Operation.WRITE}
        ))

        # 执行权限
        self.register_permission(Permission(
            permission_id="perm_execute_task",
            name="执行任务",
            description="允许执行任务",
            resource_type=ResourceType.EXECUTION,
            operations={Operation.EXECUTE}
        ))

        # 管理权限
        self.register_permission(Permission(
            permission_id="perm_admin_system",
            name="系统管理",
            description="允许管理系统",
            resource_type=ResourceType.SYSTEM,
            operations={Operation.ADMIN, Operation.READ, Operation.WRITE, Operation.DELETE}
        ))

    def register_permission(self, permission: Permission):
        """注册权限"""
        self._permissions[permission.permission_id] = permission

    def get_permission(self, permission_id: str) -> Optional[Permission]:
        """获取权限"""
        return self._permissions.get(permission_id)

    def assign_permissions_to_role(self, role_id: str, role_permissions: RolePermissions):
        """分配权限给角色"""
        self._role_permissions[role_id] = role_permissions

    def get_role_permissions(self, role_id: str) -> Optional[RolePermissions]:
        """获取角色权限"""
        return self._role_permissions.get(role_id)
```

### 2.2 权限检查器

```python
from functools import wraps
from typing import Callable

class PermissionChecker:
    """权限检查器"""

    def __init__(self, permission_registry: PermissionRegistry):
        self.registry = permission_registry

    def check_permission(self,
                        role_id: str,
                        resource_type: ResourceType,
                        operation: Operation,
                        context: Optional[Dict] = None) -> bool:
        """检查权限"""
        # 1. 获取角色权限
        role_perms = self.registry.get_role_permissions(role_id)
        if not role_perms:
            return False

        # 2. 检查权限
        return role_perms.has_permission(resource_type, operation, context)

    def check_access_level(self, role_id: str, required_level: int) -> bool:
        """检查访问级别"""
        role_perms = self.registry.get_role_permissions(role_id)
        if not role_perms:
            return False

        return role_perms.access_level >= required_level

    def check_domain_access(self, role_id: str, domain: str) -> bool:
        """检查域访问权限"""
        role_perms = self.registry.get_role_permissions(role_id)
        if not role_perms:
            return False

        return role_perms.can_access_domain(domain)

    def deny_access(self, role_id: str, reason: str):
        """拒绝访问"""
        raise PermissionDeniedError(f"Access denied for role {role_id}: {reason}")

# 权限装饰器
def require_permission(resource_type: ResourceType, operation: Operation):
    """要求权限装饰器"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 从上下文获取 role_id
            role_id = SecurityContext.get_current_role_id()
            if not role_id:
                raise AuthenticationError("No authenticated role")

            # 检查权限
            checker = PermissionChecker(PermissionRegistry())
            if not checker.check_permission(role_id, resource_type, operation):
                checker.deny_access(role_id, f"Missing {operation.value} permission on {resource_type.value}")

            return func(*args, **kwargs)
        return wrapper
    return decorator

def require_role(allowed_role_types: List[str]):
    """要求角色类型装饰器"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            role_id = SecurityContext.get_current_role_id()
            if not role_id:
                raise AuthenticationError("No authenticated role")

            # 获取角色类型
            role_type = SecurityContext.get_current_role_type()
            if role_type not in allowed_role_types:
                raise PermissionDeniedError(f"Role type {role_type} not allowed")

            return func(*args, **kwargs)
        return wrapper
    return decorator

def require_level(min_level: int):
    """要求访问级别装饰器"""
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            role_id = SecurityContext.get_current_role_id()
            if not role_id:
                raise AuthenticationError("No authenticated role")

            checker = PermissionChecker(PermissionRegistry())
            if not checker.check_access_level(role_id, min_level):
                raise PermissionDeniedError(f"Access level {min_level} required")

            return func(*args, **kwargs)
        return wrapper
    return decorator
```

### 2.3 审计日志系统

```python
from datetime import datetime
from typing import Any

class AuditLogger:
    """审计日志记录器"""

    def __init__(self, db_path: str):
        self.db_path = db_path

    def log_operation(self,
                     role_id: str,
                     operation: str,
                     resource_type: str,
                     resource_id: Optional[str] = None,
                     result: str = "success",
                     details: Optional[Dict] = None):
        """记录操作"""
        log_entry = {
            'timestamp': datetime.now().timestamp(),
            'role_id': role_id,
            'operation': operation,
            'resource_type': resource_type,
            'resource_id': resource_id,
            'result': result,
            'details': details
        }

        self._write_log(log_entry)

    def log_permission_check(self,
                            role_id: str,
                            resource_type: str,
                            operation: str,
                            granted: bool):
        """记录权限检查"""
        self.log_operation(
            role_id=role_id,
            operation="permission_check",
            resource_type=resource_type,
            result="granted" if granted else "denied",
            details={'checked_operation': operation}
        )

    def log_security_event(self,
                          event_type: str,
                          severity: str,
                          role_id: Optional[str] = None,
                          details: Optional[Dict] = None):
        """记录安全事件"""
        log_entry = {
            'timestamp': datetime.now().timestamp(),
            'event_type': event_type,
            'severity': severity,
            'role_id': role_id,
            'details': details
        }

        self._write_security_log(log_entry)

    def query_logs(self,
                  role_id: Optional[str] = None,
                  operation: Optional[str] = None,
                  start_time: Optional[datetime] = None,
                  end_time: Optional[datetime] = None,
                  limit: int = 100) -> List[Dict]:
        """查询日志"""
        # 实现日志查询
        pass

    def analyze_anomalies(self, role_id: str) -> List[Dict]:
        """分析异常行为"""
        # 实现异常检测
        # 例如：频繁的权限拒绝、异常时间访问等
        pass

    def _write_log(self, log_entry: Dict):
        """写入日志"""
        # 实现数据库写入
        pass

    def _write_security_log(self, log_entry: Dict):
        """写入安全日志"""
        # 实现数据库写入
        pass
```

### 2.4 资源配额管理

```python
from threading import Lock

class ResourceQuota:
    """资源配额"""

    def __init__(self,
                 role_id: str,
                 eu_daily: int = 1000,
                 api_calls_per_minute: int = 60,
                 storage_mb: int = 100,
                 concurrent_sessions: int = 5):
        self.role_id = role_id
        self.eu_daily = eu_daily
        self.api_calls_per_minute = api_calls_per_minute
        self.storage_mb = storage_mb
        self.concurrent_sessions = concurrent_sessions

        # 当前使用量
        self.eu_used_today = 0
        self.api_calls_this_minute = 0
        self.storage_used_mb = 0
        self.active_sessions = 0

        self._lock = Lock()

    def check_eu_quota(self, required_eu: int) -> bool:
        """检查 EU 配额"""
        with self._lock:
            return (self.eu_used_today + required_eu) <= self.eu_daily

    def consume_eu(self, amount: int) -> bool:
        """消耗 EU"""
        with self._lock:
            if self.check_eu_quota(amount):
                self.eu_used_today += amount
                return True
            return False

    def check_api_quota(self) -> bool:
        """检查 API 配额"""
        with self._lock:
            return self.api_calls_this_minute < self.api_calls_per_minute

    def increment_api_call(self) -> bool:
        """增加 API 调用计数"""
        with self._lock:
            if self.check_api_quota():
                self.api_calls_this_minute += 1
                return True
            return False

    def reset_daily_quota(self):
        """重置每日配额"""
        with self._lock:
            self.eu_used_today = 0

    def reset_minute_quota(self):
        """重置每分钟配额"""
        with self._lock:
            self.api_calls_this_minute = 0

class QuotaManager:
    """配额管理器"""

    def __init__(self):
        self._quotas: Dict[str, ResourceQuota] = {}
        self._lock = Lock()

    def get_quota(self, role_id: str) -> Optional[ResourceQuota]:
        """获取配额"""
        return self._quotas.get(role_id)

    def set_quota(self, role_id: str, quota: ResourceQuota):
        """设置配额"""
        with self._lock:
            self._quotas[role_id] = quota

    def check_and_consume_eu(self, role_id: str, amount: int) -> bool:
        """检查并消耗 EU"""
        quota = self.get_quota(role_id)
        if not quota:
            return False

        return quota.consume_eu(amount)

    def check_and_increment_api(self, role_id: str) -> bool:
        """检查并增加 API 调用"""
        quota = self.get_quota(role_id)
        if not quota:
            return False

        return quota.increment_api_call()

    def get_quota_status(self, role_id: str) -> Dict:
        """获取配额状态"""
        quota = self.get_quota(role_id)
        if not quota:
            return {}

        return {
            'eu_daily': quota.eu_daily,
            'eu_used': quota.eu_used_today,
            'eu_remaining': quota.eu_daily - quota.eu_used_today,
            'api_limit': quota.api_calls_per_minute,
            'api_used': quota.api_calls_this_minute,
            'storage_limit_mb': quota.storage_mb,
            'storage_used_mb': quota.storage_used_mb
        }

class RateLimiter:
    """限流器"""

    def __init__(self, quota_manager: QuotaManager):
        self.quota_manager = quota_manager

    def check_rate_limit(self, role_id: str) -> bool:
        """检查限流"""
        return self.quota_manager.check_and_increment_api(role_id)

    def throttle(self, role_id: str):
        """限流（如果超限则抛出异常）"""
        if not self.check_rate_limit(role_id):
            raise RateLimitExceededError(f"Rate limit exceeded for role {role_id}")
```

### 2.5 身份验证与会话管理

```python
import secrets
import hashlib
from datetime import datetime, timedelta

class RoleAuthenticator:
    """角色身份验证器"""

    def __init__(self, role_manager):
        self.role_manager = role_manager

    def authenticate(self,
                    role_id: str,
                    credential: str,
                    credential_type: str = "token") -> bool:
        """验证身份"""
        # 1. 获取角色
        role_profile = self.role_manager.get_role(role_id)
        if not role_profile:
            return False

        # 2. 验证凭证
        if credential_type == "token":
            return self._verify_token(role_id, credential)
        elif credential_type == "password":
            return self._verify_password(role_id, credential)

        return False

    def _verify_token(self, role_id: str, token: str) -> bool:
        """验证令牌"""
        # 实现令牌验证逻辑
        pass

    def _verify_password(self, role_id: str, password: str) -> bool:
        """验证密码"""
        # 实现密码验证逻辑（哈希比对）
        pass

class TokenManager:
    """令牌管理器"""

    def __init__(self):
        self._tokens: Dict[str, Dict] = {}
        self.token_ttl = 3600  # 1小时

    def generate_token(self, role_id: str) -> str:
        """生成令牌"""
        token = secrets.token_urlsafe(32)

        self._tokens[token] = {
            'role_id': role_id,
            'created_at': datetime.now(),
            'expires_at': datetime.now() + timedelta(seconds=self.token_ttl),
            'last_used': datetime.now()
        }

        return token

    def validate_token(self, token: str) -> Optional[str]:
        """验证令牌"""
        if token not in self._tokens:
            return None

        token_data = self._tokens[token]

        # 检查过期
        if datetime.now() > token_data['expires_at']:
            del self._tokens[token]
            return None

        # 更新最后使用时间
        token_data['last_used'] = datetime.now()

        return token_data['role_id']

    def refresh_token(self, token: str) -> Optional[str]:
        """刷新令牌"""
        role_id = self.validate_token(token)
        if not role_id:
            return None

        # 撤销旧令牌
        self.revoke_token(token)

        # 生成新令牌
        return self.generate_token(role_id)

    def revoke_token(self, token: str):
        """撤销令牌"""
        if token in self._tokens:
            del self._tokens[token]

    def cleanup_expired_tokens(self):
        """清理过期令牌"""
        now = datetime.now()
        expired = [t for t, data in self._tokens.items() if now > data['expires_at']]
        for token in expired:
            del self._tokens[token]

class SecurityContext:
    """安全上下文"""

    _current_role_id: Optional[str] = None
    _current_token: Optional[str] = None
    _current_role_type: Optional[str] = None

    @classmethod
    def set_current_role(cls, role_id: str, token: str, role_type: str):
        """设置当前角色"""
        cls._current_role_id = role_id
        cls._current_token = token
        cls._current_role_type = role_type

    @classmethod
    def get_current_role_id(cls) -> Optional[str]:
        """获取当前角色 ID"""
        return cls._current_role_id

    @classmethod
    def get_current_token(cls) -> Optional[str]:
        """获取当前令牌"""
        return cls._current_token

    @classmethod
    def get_current_role_type(cls) -> Optional[str]:
        """获取当前角色类型"""
        return cls._current_role_type

    @classmethod
    def clear(cls):
        """清理上下文"""
        cls._current_role_id = None
        cls._current_token = None
        cls._current_role_type = None
```

## 3. 数据库 Schema

```sql
-- 权限定义表
CREATE TABLE permissions (
    permission_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    resource_type TEXT NOT NULL,
    operations TEXT NOT NULL,  -- JSON array
    conditions TEXT,           -- JSON
    created_at REAL NOT NULL
);

-- 角色权限表
CREATE TABLE role_permissions (
    role_id TEXT NOT NULL,
    permission_id TEXT NOT NULL,
    granted_at REAL NOT NULL,
    granted_by TEXT,

    PRIMARY KEY (role_id, permission_id),
    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id),
    FOREIGN KEY (permission_id) REFERENCES permissions(permission_id)
);

-- 审计日志表
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp REAL NOT NULL,
    role_id TEXT,
    operation TEXT NOT NULL,
    resource_type TEXT NOT NULL,
    resource_id TEXT,
    result TEXT NOT NULL,
    details TEXT,  -- JSON

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_audit_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_audit_role ON audit_logs(role_id);
CREATE INDEX idx_audit_operation ON audit_logs(operation);

-- 安全事件日志表
CREATE TABLE security_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp REAL NOT NULL,
    event_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    role_id TEXT,
    details TEXT,  -- JSON

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_security_timestamp ON security_events(timestamp);
CREATE INDEX idx_security_severity ON security_events(severity);

-- 资源配额表
CREATE TABLE resource_quotas (
    role_id TEXT PRIMARY KEY,
    eu_daily INTEGER NOT NULL,
    api_calls_per_minute INTEGER NOT NULL,
    storage_mb INTEGER NOT NULL,
    concurrent_sessions INTEGER NOT NULL,
    updated_at REAL NOT NULL,

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

-- 配额使用记录表
CREATE TABLE quota_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_id TEXT NOT NULL,
    resource_type TEXT NOT NULL,
    amount INTEGER NOT NULL,
    timestamp REAL NOT NULL,

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_quota_role ON quota_usage(role_id);
CREATE INDEX idx_quota_timestamp ON quota_usage(timestamp);

-- 会话令牌表
CREATE TABLE session_tokens (
    token TEXT PRIMARY KEY,
    role_id TEXT NOT NULL,
    created_at REAL NOT NULL,
    expires_at REAL NOT NULL,
    last_used REAL NOT NULL,
    revoked BOOLEAN DEFAULT 0,

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_token_role ON session_tokens(role_id);
CREATE INDEX idx_token_expires ON session_tokens(expires_at);
```

## 4. 错误处理

```python
class SecurityError(Exception):
    """安全系统基础异常"""
    pass

class AuthenticationError(SecurityError):
    """身份验证失败"""
    pass

class PermissionDeniedError(SecurityError):
    """权限拒绝"""
    pass

class QuotaExceededError(SecurityError):
    """配额超限"""
    pass

class RateLimitExceededError(SecurityError):
    """限流超限"""
    pass

class TokenExpiredError(SecurityError):
    """令牌过期"""
    pass
```

## 5. 性能指标

| 指标 | 目标值 | 测量方法 |
|------|--------|----------|
| 权限检查时间 | < 5ms | 性能测试 |
| 令牌验证时间 | < 10ms | 性能测试 |
| 审计日志写入 | < 20ms | 性能测试 |
| 配额检查时间 | < 5ms | 性能测试 |
| 权限缓存命中率 | > 90% | 统计数据 |

---

**文档版本**：v1.0
**创建日期**：2026-03-02
**作者**：克里斯 (Chris)
