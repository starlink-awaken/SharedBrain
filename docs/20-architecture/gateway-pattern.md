---
Type: ArchitecturePattern
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Updated: 2026-03-31
---

# Gateway模式

## 概述

Gateway模式是SharedBrain B-OS架构中用于组件访问和跨层通信的重要设计模式。与Facade模式类似，Gateway提供了一个抽象层来隔离底层依赖，但它更侧重于**动态组件发现和代理访问**，而不是简单的接口封装。

Gateway模式的核心价值：

1. **动态组件访问**：运行时动态加载和缓存组件
2. **版本适配**：支持多版本组件的兼容访问
3. **代理路由**：统一的组件获取入口
4. **层间隔离**：阻止直接跨层导入

## 架构位置

```mermaid
graph TB
    subgraph "L2 - Organs"
        O1[D-Genesis]
        O2[D-Execution]
        O3[Other Organs]
    end
    
    subgraph "L1 - Microkernel"
        G[Gateway Layer]
        SG[SporeGateway]
        MG[MembraneGateway]
        CG[CognitiveGateway]
    end
    
    subgraph "L0 - Spore"
        MV[MutationValidator]
        SM[ShieldMixin]
        WM[WitnessMixin]
        IC[IntentClassification]
        CF[Config]
    end
    
    O1 --> G
    O2 --> G
    O3 --> G
    G --> SG
    G --> MG
    G --> CG
    SG -.-> MV
    SG -.-> SM
    SG -.-> WM
    SG -.-> IC
    SG -.-> CF
```

## SporeGateway详解

### 位置

`nucleus/Z-Microkernel/gateways/spore_gateway.py`

### 职责

SporeGateway是Z_Spore组件的统一访问入口，为Organs提供以下组件的动态访问：

- `MutationValidator` - 变异验证器
- `Config` - 配置解析器
- `ShieldMixin` - 防护Mixin
- `WitnessMixin` - 见证Mixin
- `IntentClassification` - 意图分类器

### 核心设计

```python
class SporeGateway:
    """Gateway for Z_Spore component access.
    
    This gateway provides access to Z_Spore components for Organs (L2)
    without requiring direct imports from nucleus.Z_Spore.
    
    Uses lazy loading and caching for efficiency.
    """
    
    _instance: SporeGateway | None = None
    
    def __new__(cls) -> SporeGateway:
        # 单例模式
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        
        self._cache: dict[str, Any] = {}
        self._adapters: dict[str, Type] = {}
        self._initialized = True
```

### 使用指南

#### 基本使用

```python
from nucleus.Z_Microkernel.gateways import get_spore_gateway

# 获取Gateway实例
spore = get_spore_gateway()

# 获取组件类
MutationValidator = spore.mutation_validator()
Config = spore.config()
ShieldMixin = spore.shield_mixin()
WitnessMixin = spore.witness_mixin()
IntentClassification = spore.intent_classifier()

# 使用组件
validator = MutationValidator()
config = Config()
```

#### 动态组件获取

```python
from nucleus.Z_Microkernel.gateways import get_spore_gateway

spore = get_spore_gateway()

# 通过名称获取组件
component = spore.get_component("mutation_validator")

# 列出可用组件
available = spore.list_available()
print(available)  # ['mutation_validator', 'config', 'shield_mixin', ...]
```

### API参考

| 方法 | 参数 | 返回值 | 说明 |
|------|------|--------|------|
| `get_component(name, version=None)` | name: str, version: str/None | Any | 获取指定组件 |
| `mutation_validator()` | 无 | Type/None | 获取MutationValidator类 |
| `config()` | 无 | Type/None | 获取Config类 |
| `shield_mixin()` | 无 | Type/None | 获取ShieldMixin类 |
| `witness_mixin()` | 无 | Type/None | 获取WitnessMixin类 |
| `intent_classifier()` | 无 | Type/None | 获取IntentClassification类 |
| `list_available()` | 无 | list[str] | 列出可用组件名称 |

## 组件访问示例

### 示例1: 使用Mixin构建Organ

```python
# 旧代码 (违规 - 直接导入)
from nucleus.Z_Spore.archetypes.organs._shield_mixin import ShieldMixin
from nucleus.Z_Spore.archetypes.organs._witness_mixin import WitnessMixin

class MyOrgan(ShieldMixin, WitnessMixin):
    def __init__(self):
        super().__init__()
        self.protected_value = 0
    
    def sensitive_operation(self):
        self._shield_check()
        # ...

# 新代码 (合规 - 使用Gateway)
from nucleus.Z_Microkernel.gateways import get_spore_gateway

spore = get_spore_gateway()
ShieldMixin = spore.shield_mixin()
WitnessMixin = spore.witness_mixin()

# 处理fallback情况
if ShieldMixin is None:
    class ShieldMixin:
        def _shield_check(self):
            pass

if WitnessMixin is None:
    class WitnessMixin:
        pass

class MyOrgan(ShieldMixin, WitnessMixin):
    def __init__(self):
        super().__init__()
        self.protected_value = 0
    
    def sensitive_operation(self):
        self._shield_check()
        # ...
```

### 示例2: 配置访问

```python
from nucleus.Z_Microkernel.gateways import get_spore_gateway

spore = get_spore_gateway()
Config = spore.config()

if Config is not None:
    config = Config()
    value = config.get("key.subkey", default="fallback")
else:
    # Fallback配置
    value = "fallback"
```

### 示例3: 意图分类

```python
from nucleus.Z_Microkernel.gateways import get_spore_gateway

spore = get_spore_gateway()
IntentClassification = spore.intent_classifier()

if IntentClassification is not None:
    classifier = IntentClassification()
    result = classifier.classify("user input")
    intent = result.primary_intent
else:
    # Fallback: 简单关键词匹配
    intent = "default"
```

### 示例4: 变异验证

```python
from nucleus.Z_Microkernel.gateways import get_spore_gateway

spore = get_spore_gateway()
MutationValidator = spore.mutation_validator()

if MutationValidator is not None:
    validator = MutationValidator()
    is_valid = validator.validate_mutation(data, schema)
    if not is_valid:
        raise ValueError("Invalid mutation")
```

## 与Facade的区别

| 特性 | Facade | Gateway |
|------|--------|---------|
| **主要用途** | 封装服务接口 | 代理组件访问 |
| **访问模式** | 直接方法调用 | 动态组件获取 |
| **缓存策略** | 服务实例缓存 | 组件类缓存 |
| **典型场景** | 路径解析、治理服务 | Mixin继承、组件创建 |
| **返回值** | 服务结果 | 组件类/实例 |
| **延迟加载** | 服务延迟初始化 | 组件延迟导入 |

### 选择指南

```mermaid
flowchart TD
    A[需要访问底层功能?] --> B{访问类型?}
    B -->|服务/操作| C[使用 Facade]
    B -->|组件/类| D[使用 Gateway]
    
    C --> E[PathResolverFacade]
    C --> F[GovernanceFacade]
    
    D --> G[SporeGateway]
    D --> H[其他 Gateway]
```

**使用Facade当**:
- 需要执行某个操作（如解析路径、检查权限）
- 需要与某个服务交互
- 返回的是操作结果

**使用Gateway当**:
- 需要获取一个类用于继承
- 需要动态创建组件实例
- 需要在运行时选择组件版本

## 最佳实践

### 1. 处理Fallback情况

```python
from nucleus.Z_Microkernel.gateways import get_spore_gateway

spore = get_spore_gateway()
ShieldMixin = spore.shield_mixin()

# 始终处理None情况
if ShieldMixin is None:
    class ShieldMixin:
        """Fallback implementation."""
        def _shield_check(self):
            pass
```

### 2. 模块级组件缓存

```python
# 在模块顶部定义，避免重复获取
from nucleus.Z_Microkernel.gateways import get_spore_gateway

_spore = get_spore_gateway()
_ShieldMixin = None
_WitnessMixin = None

def _get_shield_mixin():
    global _ShieldMixin
    if _ShieldMixin is None:
        _ShieldMixin = _spore.shield_mixin() or _create_fallback_shield()
    return _ShieldMixin

def _create_fallback_shield():
    class FallbackShield:
        pass
    return FallbackShield
```

### 3. 避免循环导入

```python
# ✅ 正确：在方法内部导入
class MyClass:
    def method(self):
        from nucleus.Z_Microkernel.gateways import get_spore_gateway
        spore = get_spore_gateway()
        # ...

# ❌ 避免：模块级导入可能导致循环
from nucleus.Z_Microkernel.gateways import get_spore_gateway  # 可能导致循环
```

### 4. 测试策略

```python
from unittest.mock import Mock, patch

def test_with_gateway():
    """Test using mocked Gateway."""
    mock_spore = Mock()
    mock_spore.shield_mixin.return_value = Mock
    
    with patch('nucleus.Z_Microkernel.gateways.get_spore_gateway',
               return_value=mock_spore):
        # 执行测试
        pass
```

## 其他Gateway

### MembraneGateway

**位置**: `nucleus/Z-Microkernel/gateways/membrane_gateway.py`

**职责**: 提供细胞膜(membrane)验证和约束检查服务。

### CognitiveGateway

**位置**: `nucleus/Z-Microkernel/gateways/cognitive_gateway.py`

**职责**: 提供认知处理和能力编排服务。

### URIRouter

**位置**: `nucleus/Z-Microkernel/gateways/uri_router.py`

**职责**: 提供BOS-URI路由服务，用于跨域通信。

## 创建新Gateway

当需要为新的底层组件提供访问时，可以创建新的Gateway：

```python
# nucleus/Z-Microkernel/gateways/new_gateway.py
"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: Gateway for X components
---
"""

from __future__ import annotations

from typing import Any, Type, Optional
import logging

logger = logging.getLogger(__name__)


class NewGateway:
    """Gateway for X component access."""
    
    _instance: NewGateway | None = None
    
    def __new__(cls) -> NewGateway:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        
        self._cache: dict[str, Any] = {}
        self._adapters: dict[str, Type] = {}
        self._initialized = True
    
    def _load_adapters(self) -> None:
        """Lazy load adapters."""
        if self._adapters:
            return
        
        try:
            from nucleus.Z_Spore.module import Component
            self._adapters["component"] = Component
        except ImportError:
            logger.debug("Component not available")
    
    def get_component(self, name: str, version: Optional[str] = None) -> Any:
        """Get a component by name."""
        self._load_adapters()
        
        cache_key = f"{name}:{version or 'default'}"
        
        if cache_key not in self._cache:
            if name not in self._adapters:
                raise ValueError(f"Unknown component: {name}")
            
            component_class = self._adapters[name]
            self._cache[cache_key] = component_class
        
        return self._cache[cache_key]
    
    def component(self) -> Type | None:
        """Get Component class."""
        try:
            return self.get_component("component")
        except ValueError:
            return None
    
    def list_available(self) -> list[str]:
        """List available component names."""
        self._load_adapters()
        return list(self._adapters.keys())


def get_new_gateway() -> NewGateway:
    """Get the NewGateway singleton instance."""
    return NewGateway()
```

## 相关文档

- [Facade模式](./facade-pattern.md) - 了解Facade与Gateway的区别
- [迁移指南](../30-user-guides/migration-guide.md) - 详细的迁移步骤
- [BaseMembrane](../99-internal/03-adrs/base-membrane.md) - 细胞膜基础架构

## 验证命令

```bash
# 验证架构合规性
python3 bin/validate_layer_isolation.py --json

# 运行Gateway单元测试
python3 -m pytest tests/unit/gateways/test_spore_gateway.py -v

# 验证文档
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/gateway-pattern.md
```
