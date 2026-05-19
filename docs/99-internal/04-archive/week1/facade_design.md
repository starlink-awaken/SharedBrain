---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Facade 设计文档

## 概述

为修复50个架构层违规，设计3个Facade/Gateway。

## 1. PathFacade

### 职责
统一路径解析和文件定位服务，替代直接访问 `Z_Core.L0_Genome.path_resolver` 和 `Z_Core.L0_Genome.skill_loader`。

### 接口设计

```python
# nucleus/Z-Microkernel/facades/path_facade.py
"""
---
Type: Facade
Layer: L1 (Microkernel)
Domain: path-resolution
Status: DESIGN
---
"""
from typing import Protocol, Optional, List
from dataclasses import dataclass
from nucleus.Z_Microkernel.interfaces import IFacade


@dataclass
class PathContext:
    """路径解析上下文"""
    organ: str
    operation: str
    version: str = "1.0"


class IPathResolver(Protocol):
    """路径解析协议"""
    
    async def resolve(
        self, 
        path: str, 
        context: Optional[PathContext] = None
    ) -> str:
        """解析相对路径为绝对路径"""
        ...
    
    async def resolve_skill(
        self, 
        skill_name: str,
        organ: Optional[str] = None
    ) -> str:
        """解析技能模块路径"""
        ...
    
    async def list_paths(
        self,
        pattern: str,
        base_path: Optional[str] = None
    ) -> List[str]:
        """列出匹配路径"""
        ...


class PathFacade(IFacade):
    """
    路径解析Facade
    
    统一封装所有路径相关操作， organs通过此Facade
    访问底层路径解析能力，不直接依赖Z_Core。
    """
    
    def __init__(self):
        self._resolver: Optional[IPathResolver] = None
        self._cache: dict = {}
    
    async def initialize(self) -> None:
        """初始化内部解析器"""
        # 延迟导入，避免启动时循环依赖
        from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
        self._resolver = PathResolver()
    
    async def resolve(self, path: str, **kwargs) -> str:
        """解析路径"""
        if not self._resolver:
            await self.initialize()
        return await self._resolver.resolve(path, **kwargs)
    
    async def resolve_skill(self, skill_name: str, **kwargs) -> str:
        """解析技能路径"""
        if not self._resolver:
            await self.initialize()
        return await self._resolver.resolve_skill(skill_name, **kwargs)
```

### 覆盖范围
- 33个 PathResolver 直接导入
- 1个 SkillLoader 直接导入

---

## 2. GovernanceFacade

### 职责
统一治理合约访问，替代直接导入 `Z_Core.L2_Law.governance_contracts` 和 `permission_model`。

### 接口设计

```python
# nucleus/Z-Microkernel/facades/governance_facade.py
"""
---
Type: Facade
Layer: L1 (Microkernel)
Domain: governance
Status: DESIGN
---
"""
from typing import Protocol, Optional, List
from dataclasses import dataclass
from enum import Enum, auto
from nucleus.Z_Microkernel.interfaces import IFacade


class DecisionStatus(Enum):
    PENDING = auto()
    APPROVED = auto()
    REJECTED = auto()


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


class IGovernanceEngine(Protocol):
    """治理引擎协议"""
    
    async def check_permission(
        self,
        actor: str,
        action: str,
        resource: str
    ) -> PermissionCheck:
        ...
    
    async def submit_decision(
        self,
        decision_type: str,
        payload: dict,
        timeout_ms: int = 5000
    ) -> DecisionResult:
        ...
    
    async def audit_decision(
        self,
        decision_id: str
    ) -> Optional[dict]:
        ...


class GovernanceFacade(IFacade):
    """
    治理Facade
    
    封装治理合约和权限模型，为organs提供统一的
    权限检查和决策提交通道。
    """
    
    def __init__(self):
        self._engine: Optional[IGovernanceEngine] = None
    
    async def initialize(self) -> None:
        from nucleus.Z_Core.L2_Law.governance_contracts import GovernanceEngine
        self._engine = GovernanceEngine()
    
    async def check_permission(
        self,
        actor: str,
        action: str,
        resource: str
    ) -> PermissionCheck:
        """检查权限"""
        if not self._engine:
            await self.initialize()
        return await self._engine.check_permission(actor, action, resource)
    
    async def submit_decision(
        self,
        decision_type: str,
        payload: dict,
        **kwargs
    ) -> DecisionResult:
        """提交决策"""
        if not self._engine:
            await self.initialize()
        return await self._engine.submit_decision(decision_type, payload, **kwargs)
```

### 覆盖范围
- 4个 governance_contracts 直接导入
- 1个 permission_model 直接导入

---

## 3. SporeGateway

### 职责
为Z_Spore访问提供统一入口，使用代理模式动态路由。

### 接口设计

```python
# nucleus/Z-Microkernel/gateways/spore_gateway.py
"""
---
Type: Gateway
Layer: L1 (Microkernel)
Domain: spore-access
Status: DESIGN
---
"""
from typing import Any, Optional, Type
from nucleus.Z_Microkernel.interfaces import IGateway


class SporeGateway(IGateway):
    """
    Z_Spore访问网关
    
    通过代理模式为organs提供Z_Spore组件访问，
    支持延迟加载和版本适配。
    """
    
    def __init__(self):
        self._cache: dict[str, Any] = {}
        self._adapters: dict[str, Type] = {}
    
    async def initialize(self) -> None:
        """注册适配器"""
        from nucleus.Z_Spore.engine.mutation_validator import MutationValidator
        from nucleus.Z_Spore.engine.env_resolver import Config
        from nucleus.Z_Spore.archetypes.organs._shield_mixin import ShieldMixin
        from nucleus.Z_Spore.archetypes.organs._witness_mixin import WitnessMixin
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import IntentClassification
        
        self._adapters = {
            'mutation_validator': MutationValidator,
            'config': Config,
            'shield_mixin': ShieldMixin,
            'witness_mixin': WitnessMixin,
            'intent_classifier': IntentClassification,
        }
    
    def get_component(
        self,
        name: str,
        version: Optional[str] = None
    ) -> Any:
        """
        获取Z_Spore组件
        
        Args:
            name: 组件名称
            version: 可选版本要求
            
        Returns:
            组件实例或类
        """
        cache_key = f"{name}:{version or 'default'}"
        
        if cache_key not in self._cache:
            if name not in self._adapters:
                raise ValueError(f"Unknown Spore component: {name}")
            
            component_class = self._adapters[name]
            self._cache[cache_key] = component_class
        
        return self._cache[cache_key]
    
    # 便捷方法
    def mutation_validator(self) -> Type:
        return self.get_component('mutation_validator')
    
    def config(self) -> Type:
        return self.get_component('config')
    
    def shield_mixin(self) -> Type:
        return self.get_component('shield_mixin')
    
    def witness_mixin(self) -> Type:
        return self.get_component('witness_mixin')
    
    def intent_classifier(self) -> Type:
        return self.get_component('intent_classifier')
```

### 覆盖范围
- 10个 Z_Spore 直接导入

---

## 实施顺序

1. **Day 3**: PathFacade (影响最大，34个违规)
2. **Day 4**: SporeGateway (影响D-Genesis和D-Execution)
3. **Day 5**: GovernanceFacade (影响最小，但治理逻辑重要)

## 验收标准

1. 所有Facade实现`IFacade`或`IGateway`接口
2. 单元测试覆盖率>90%
3. 通过架构合规检查
4. 不引入新的循环依赖
