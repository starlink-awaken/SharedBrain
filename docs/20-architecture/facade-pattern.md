---
Type: ArchitecturePattern
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Updated: 2026-03-31
---

# Facade模式

## 概述

Facade模式是SharedBrain B-OS架构中的关键设计模式，用于解决层间隔离问题。它提供了一个简化的统一接口，使Organs (L2层)能够访问Z_Core (L0层)和Z_Spore (L0层)的功能，而无需直接导入这些底层模块，从而遵守架构的依赖规则：

```
organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
```

## 问题背景

在分层架构中，直接跨层导入会导致以下问题：

1. **层隔离破坏**：L2层直接导入L0层违反了架构依赖规则
2. **类身份冲突**：重复实现导致`isinstance()`检查失败
3. **维护困难**：多处直接依赖使得底层变更影响范围广
4. **测试复杂**：难以模拟底层依赖进行单元测试

## Facade模式解决方案

### 核心思想

```mermaid
graph TB
    subgraph "L2 - Organs"
        O1[D-Execution]
        O2[D-Governance]
        O3[D-Memory]
    end
    
    subgraph "L1 - Microkernel"
        F[Facade Layer]
        PRF[PathResolverFacade]
        GF[GovernanceFacade]
    end
    
    subgraph "L0 - Core/Spore"
        ZC[Z-Core]
        ZS[Z-Spore]
    end
    
    O1 --> F
    O2 --> F
    O3 --> F
    F --> PRF
    F --> GF
    PRF -.->|延迟加载| ZC
    GF -.->|延迟加载| ZC
```

### 设计原则

1. **延迟加载**：使用惰性导入避免启动时循环依赖
2. **单例模式**：确保Facade实例唯一，减少资源开销
3. **Fallback机制**：底层不可用时提供默认实现
4. **接口兼容**：保持与原始API的兼容性

## 现有Facade列表

### 1. PathResolverFacade

**位置**: `nucleus/Z-Microkernel/facades/path_resolver_facade.py`

**职责**: 提供路径解析服务，替代直接访问`Z_Core.L0_Genome.path_resolver`

**使用示例**:

```python
# 旧代码 (违规 - 直接导入)
from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
resolver = PathResolver()
path = resolver.resolve("config/settings.yaml")

# 新代码 (合规 - 使用Facade)
from nucleus.Z_Microkernel.facades import get_path_resolver
resolver = get_path_resolver()
path = resolver.resolve("config/settings.yaml")
```

**API参考**:

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `resolve(path, base=None)` | path: str/Path, base: str/Path/None | Path | 解析相对路径为绝对路径 |
| `get_project_root()` | 无 | Path | 获取项目根目录 |
| `resolve_db(domain, db_name)` | domain: str, db_name: str | str | 解析数据库文件路径 |

### 2. GovernanceFacade

**位置**: `nucleus/Z-Microkernel/facades/governance_facade.py`

**职责**: 提供治理服务访问，替代直接导入`Z_Core.L2_Law.governance_contracts`

**使用示例**:

```python
# 旧代码 (违规)
from nucleus.Z_Core.L2_Law.governance_contracts import (
    DecisionResult, DecisionStatus, ConsensusEngine
)
from nucleus.Z_Core.L2_Law.permission_model import PermissionChecker

engine = ConsensusEngine()
result = await engine.propose(proposal)

# 新代码 (合规)
from nucleus.Z_Microkernel.facades import (
    get_governance_facade,
    DecisionStatus,
    DecisionResult,
)

governance = get_governance_facade()
result = await governance.submit_decision("consensus", proposal)
```

**API参考**:

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `check_permission(actor, action, resource)` | actor: str, action: str, resource: str | PermissionCheck | 检查权限 |
| `submit_decision(decision_type, payload, timeout_ms=5000)` | decision_type: str, payload: dict, timeout_ms: int | DecisionResult | 提交决策 |
| `audit_decision(decision_id)` | decision_id: str | list[dict] | 获取审计追踪 |
| `get_policy_engine()` | 无 | Any/None | 获取策略引擎 |

**数据类型**:

```python
class DecisionStatus(Enum):
    PENDING = auto()
    APPROVED = auto()
    REJECTED = auto()
    EXPIRED = auto()

@dataclass
class DecisionResult:
    decision_id: str
    status: DecisionStatus
    metadata: dict

@dataclass
class PermissionCheck:
    actor: str
    action: str
    resource: str
    allowed: bool
```

## 使用示例

### 完整迁移示例

#### 示例1: 路径解析迁移

```python
# 迁移前
from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

class MetaLearningEngine:
    def __init__(self):
        self.resolver = PathResolver()
    
    def load_model(self, path: str):
        full_path = self.resolver.resolve(path)
        # ...

# 迁移后
from nucleus.Z_Microkernel.facades import get_path_resolver

class MetaLearningEngine:
    def __init__(self):
        self.resolver = get_path_resolver()
    
    def load_model(self, path: str):
        full_path = self.resolver.resolve(path)
        # ... (其余代码不变)
```

#### 示例2: 治理功能迁移

```python
# 迁移前
from nucleus.Z_Core.L2_Law.governance_contracts import (
    DecisionResult, DecisionStatus, IConsensusMechanism
)

class ConsensusMechanism(IConsensusMechanism):
    def decide(self, proposal) -> DecisionResult:
        # ...

# 迁移后
from nucleus.Z_Microkernel.facades import (
    get_governance_facade,
    DecisionResult,
    DecisionStatus,
)

class ConsensusMechanism:
    def __init__(self):
        self.governance = get_governance_facade()
    
    async def decide(self, proposal) -> DecisionResult:
        result = await self.governance.submit_decision(
            "consensus",
            proposal
        )
        return result
```

## 最佳实践

### 1. 导入规范

```python
# ✅ 推荐：从facades模块导入
from nucleus.Z_Microkernel.facades import get_path_resolver, get_governance_facade

# ❌ 避免：直接导入底层实现
from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
```

### 2. 错误处理

```python
from nucleus.Z_Microkernel.facades import get_path_resolver

resolver = get_path_resolver()
try:
    path = resolver.resolve("config/settings.yaml")
except Exception as e:
    # Facade提供了fallback，通常不会抛出异常
    # 但建议保留错误处理以记录日志
    logger.warning("Path resolution failed: %s", e)
```

### 3. 性能优化

```python
# 模块级别缓存Facade实例
_governance_facade = None

def get_governance():
    global _governance_facade
    if _governance_facade is None:
        from nucleus.Z_Microkernel.facades import get_governance_facade
        _governance_facade = get_governance_facade()
    return _governance_facade
```

### 4. 测试策略

```python
# 使用mock进行单元测试
from unittest.mock import Mock, patch

def test_with_facade():
    mock_facade = Mock()
    mock_facade.resolve.return_value = Path("/mock/path")
    
    with patch('nucleus.Z_Microkernel.facades.get_path_resolver', 
               return_value=mock_facade):
        # 执行测试
        pass
```

## 何时创建新Facade

### 创建条件

当满足以下条件时，应考虑创建新的Facade：

1. **新的跨层访问需求**：Organs需要访问新的Z_Core/Z_Spore功能
2. **重复的直接导入**：多个Organs直接导入同一个底层模块
3. **版本适配需求**：需要适配不同版本的底层API

### 创建步骤

1. **定义Facade接口**

```python
# nucleus/Z-Microkernel/facades/new_facade.py
"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: New facade for X service
---
"""

from __future__ import annotations

class NewFacade:
    """Facade for X service."""
    
    _instance: NewFacade | None = None
    
    def __new__(cls) -> NewFacade:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        self._service = None
        self._initialized = True
    
    def _get_service(self):
        """Lazy load the underlying service."""
        if self._service is None:
            try:
                from nucleus.Z_Core.X.module import Service
                self._service = Service()
            except ImportError:
                logger.warning("Service not available, using fallback")
                self._service = None
        return self._service
    
    def do_something(self, param: str) -> Result:
        """Facade method."""
        service = self._get_service()
        if service is not None:
            return service.do_something(param)
        # Fallback implementation
        return Result.default()


def get_new_facade() -> NewFacade:
    """Get the NewFacade singleton instance."""
    return NewFacade()
```

2. **更新`__init__.py`**

```python
# nucleus/Z-Microkernel/facades/__init__.py
from .new_facade import NewFacade, get_new_facade

__all__ = [
    # ... existing exports
    "NewFacade",
    "get_new_facade",
]
```

3. **编写单元测试**

```python
# tests/unit/facades/test_new_facade.py
import pytest
from nucleus.Z_Microkernel.facades import get_new_facade

class TestNewFacade:
    def test_singleton(self):
        f1 = get_new_facade()
        f2 = get_new_facade()
        assert f1 is f2
    
    def test_fallback(self):
        facade = get_new_facade()
        result = facade.do_something("test")
        assert result is not None
```

4. **更新文档**

在本文档的"现有Facade列表"部分添加新Facade的说明。

## 相关文档

- [Gateway模式](./gateway-pattern.md) - 了解Gateway与Facade的区别
- [迁移指南](../30-user-guides/migration-guide.md) - 详细的迁移步骤
- [ADR-0003](../../99-internal/03-adrs/0003-td-023-facade-migration.md) - Facade迁移架构决策记录

## 验证命令

```bash
# 验证架构合规性
python3 bin/validate_layer_isolation.py --json

# 运行Facade单元测试
python3 -m pytest tests/unit/facades/ -v

# 验证文档
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/facade-pattern.md
```
