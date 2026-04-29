---
Type: UserGuide
Layer: L2
Domain: All
Status: ACTIVE
Version: 2.0.0
Updated: 2026-03-31
---

# 架构迁移指南

## 概述

本指南帮助开发者将Organs代码从直接导入Z_Core/Z_Spore迁移到使用Facade/Gateway模式，以遵守SharedBrain B-OS的架构依赖规则。

## 架构依赖规则

```
organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
```

**禁止**: Organs直接导入Z_Core或Z_Spore
**允许**: Organs通过Z_Microkernel的Facade/Gateway访问底层功能

## 迁移前检查清单

- [ ] 阅读[Facade模式](../20-architecture/facade-pattern.md)和[Gateway模式](../20-architecture/gateway-pattern.md)
- [ ] 检查目标文件在 `docs/99-internal/04-archive/week1/audit_raw.json` 中的违规详情
- [ ] 确认所需的Facade/Gateway可用
- [ ] 准备回归测试

## 常见迁移模式

### 模式1: PathResolver迁移

**场景**: 需要解析路径或获取项目根目录

**迁移前**:
```python
# 违规代码
from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

class MyOrgan:
    def __init__(self):
        self.resolver = PathResolver()
    
    def load_config(self, path: str):
        full_path = self.resolver.resolve(path)
        # ...
```

**迁移后**:
```python
# 合规代码
from nucleus.Z_Microkernel.facades import get_path_resolver

class MyOrgan:
    def __init__(self):
        self.resolver = get_path_resolver()
    
    def load_config(self, path: str):
        full_path = self.resolver.resolve(path)
        # ... (其余代码不变)
```

**API对比**:

| 旧API | 新API |
|-------|-------|
| `PathResolver()` | `get_path_resolver()` |
| `.resolve(path, base)` | `.resolve(path, base)` |
| `.get_project_root()` | `.get_project_root()` |
| `.resolve_db(domain, db_name)` | `.resolve_db(domain, db_name)` |

### 模式2: 治理服务迁移

**场景**: 需要权限检查或决策提交

**迁移前**:
```python
# 违规代码
from nucleus.Z_Core.L2_Law.governance_contracts import (
    DecisionResult, DecisionStatus, IConsensusMechanism
)
from nucleus.Z_Core.L2_Law.permission_model import IPermissionChecker

class MyGovernance:
    def __init__(self):
        self.engine = ConsensusEngine()
        self.checker = PermissionChecker()
    
    async def decide(self, proposal) -> DecisionResult:
        return await self.engine.propose(proposal)
```

**迁移后**:
```python
# 合规代码
from nucleus.Z_Microkernel.facades import (
    get_governance_facade,
    DecisionStatus,
    DecisionResult,
    PermissionCheck,
)

class MyGovernance:
    def __init__(self):
        self.governance = get_governance_facade()
    
    async def check_access(self, actor, action, resource):
        result = await self.governance.check_permission(actor, action, resource)
        return result.allowed
    
    async def decide(self, proposal) -> DecisionResult:
        return await self.governance.submit_decision("consensus", proposal)
```

**API对比**:

| 旧API | 新API |
|-------|-------|
| `ConsensusEngine()` | `governance.submit_decision()` |
| `PermissionChecker()` | `governance.check_permission()` |
| `DecisionAuditor()` | `governance.audit_decision()` |
| `DecisionResult` | `DecisionResult` (同构) |
| `DecisionStatus` | `DecisionStatus` (同构) |

### 模式3: Z_Spore组件迁移

**场景**: 需要使用ShieldMixin、WitnessMixin等组件

**迁移前**:
```python
# 违规代码
from nucleus.Z_Spore.archetypes.organs._shield_mixin import ShieldMixin
from nucleus.Z_Spore.archetypes.organs._witness_mixin import WitnessMixin
from nucleus.Z_Spore.engine.mutation_validator import MutationValidator
from nucleus.Z_Spore.engine.env_resolver import Config

class MyEngine(ShieldMixin, WitnessMixin):
    def __init__(self):
        super().__init__()
        self.config = Config()
        self.validator = MutationValidator()
```

**迁移后**:
```python
# 合规代码
from nucleus.Z_Microkernel.gateways import get_spore_gateway

spore = get_spore_gateway()
ShieldMixin = spore.shield_mixin() or object
WitnessMixin = spore.witness_mixin() or object
MutationValidator = spore.mutation_validator()
Config = spore.config()

class MyEngine(ShieldMixin, WitnessMixin):
    def __init__(self):
        super().__init__()
        if Config is not None:
            self.config = Config()
        else:
            self.config = {}
        if MutationValidator is not None:
            self.validator = MutationValidator()
```

**API对比**:

| 旧API | 新API |
|-------|-------|
| `from Z_Spore.X import Y` | `Y = spore.component_name()` |
| 直接类访问 | 动态组件获取 |
| 静态导入 | 运行时解析 |

## 分步迁移流程

### 步骤1: 准备测试

```python
# test_migration.py
def test_functionality_after_migration():
    """Verify functionality after migration."""
    from my_module import MyClass
    
    obj = MyClass()
    result = obj.do_something()
    
    assert result is not None
    assert result.status == "success"
```

### 步骤2: 修改导入

1. 删除旧的直接导入
2. 添加Facade/Gateway导入
3. 保持其他代码不变

### 步骤3: 适配调用

根据API差异调整调用方式。参考上面的迁移模式。

### 步骤4: 验证

```bash
# 运行单元测试
python3 -m pytest tests/unit/path/to/test_file.py -v

# 验证架构合规
python3 bin/validate_layer_isolation.py --json | grep your_file.py

# 应该没有输出 (表示无违规)
```

## 故障排除

### 问题1: Facade返回None

**症状**: Gateway返回None，导致AttributeError

**原因**: 底层组件不可用（可能未安装或导入失败）

**解决**:
```python
from nucleus.Z_Microkernel.gateways import get_spore_gateway

spore = get_spore_gateway()
ShieldMixin = spore.shield_mixin()

# 处理None情况
if ShieldMixin is None:
    # Fallback实现
    class ShieldMixin:
        def _shield_check(self):
            pass

class MyClass(ShieldMixin):
    pass
```

### 问题2: 性能下降

**症状**: 迁移后性能略有下降

**原因**: Facade使用动态导入和单例管理

**解决**: 在模块级别缓存Facade实例
```python
# 模块级别缓存
_governance_facade = None

def get_governance():
    global _governance_facade
    if _governance_facade is None:
        from nucleus.Z_Microkernel.facades import get_governance_facade
        _governance_facade = get_governance_facade()
    return _governance_facade
```

### 问题3: 循环导入

**症状**: ImportError或递归导入

**原因**: 模块级导入导致循环依赖

**解决**: 使用延迟导入
```python
# ❌ 避免模块级导入
from nucleus.Z_Microkernel.facades import get_path_resolver

class MyClass:
    def method(self):
        resolver = get_path_resolver()

# ✅ 使用方法内导入
class MyClass:
    def method(self):
        from nucleus.Z_Microkernel.facades import get_path_resolver
        resolver = get_path_resolver()
```

### 问题4: 类型检查失败

**症状**: mypy/pyright报告类型错误

**原因**: Gateway返回的是Type[Any]，类型推断不明确

**解决**: 使用TYPE_CHECKING或类型注释
```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nucleus.Z_Spore.archetypes.organs._shield_mixin import ShieldMixin

ShieldMixin = spore.shield_mixin()

class MyClass(ShieldMixin):  # type: ignore
    pass
```

### 问题5: 单元测试失败

**症状**: 测试使用mock时行为改变

**原因**: 导入路径改变，mock目标需要更新

**解决**: 更新mock路径
```python
# 旧mock
@patch('nucleus.Z_Core.L0_Genome.path_resolver.PathResolver')
def test_old(mock_resolver):
    pass

# 新mock
@patch('nucleus.Z_Microkernel.facades.get_path_resolver')
def test_new(mock_get_resolver):
    mock_resolver = Mock()
    mock_get_resolver.return_value = mock_resolver
    pass
```

## 完整迁移示例

### 示例1: D-Genesis/meta_learning_engine.py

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

### 示例2: D-Governance/consensus_mechanism.py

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

### 示例3: D-Execution/ils_engine.py

```python
# 迁移前
from nucleus.Z_Spore.archetypes.organs._shield_mixin import ShieldMixin
from nucleus.Z_Spore.archetypes.organs._witness_mixin import WitnessMixin

class ILSEngine(ShieldMixin, WitnessMixin):
    pass

# 迁移后
from nucleus.Z_Microkernel.gateways import get_spore_gateway

spore = get_spore_gateway()
ShieldMixin = spore.shield_mixin() or object
WitnessMixin = spore.witness_mixin() or object

class ILSEngine(ShieldMixin, WitnessMixin):
    pass
```

## 迁移优先级

| 优先级 | 域 | 违规数量 | 说明 |
|--------|-----|----------|------|
| P0 | D-Genesis | 18 | 核心演化引擎 |
| P0 | D-Execution | 14 | 任务执行核心 |
| P1 | D-Governance | 4 | 治理合约 |
| P1 | D-Immunity | 4 | 安全免疫 |
| P1 | D-Memory | 4 | 记忆存储 |
| P2 | 其他 | 6 | 剩余器官 |

## 验证清单

迁移完成后，请确认:

- [ ] 代码通过单元测试
- [ ] `validate_layer_isolation.py` 不再报告该文件违规
- [ ] 没有引入新的导入循环
- [ ] 文档已更新(如有必要)
- [ ] 代码审查通过

## 快速参考卡片

```python
# PathResolver
from nucleus.Z_Microkernel.facades import get_path_resolver
resolver = get_path_resolver()
path = resolver.resolve("config/settings.yaml")

# Governance
from nucleus.Z_Microkernel.facades import get_governance_facade
governance = get_governance_facade()
result = await governance.submit_decision("type", payload)

# SporeGateway
from nucleus.Z_Microkernel.gateways import get_spore_gateway
spore = get_spore_gateway()
ShieldMixin = spore.shield_mixin()
MutationValidator = spore.mutation_validator()
```

## 相关文档

- [Facade模式](../20-architecture/facade-pattern.md) - Facade详细文档
- [Gateway模式](../20-architecture/gateway-pattern.md) - Gateway详细文档
- [ADR-0003](../../99-internal/03-adrs/0003-td-023-facade-migration.md) - 架构决策记录

## 获取帮助

- 架构问题: 查看[ARCHITECTURE.md](../../ARCHITECTURE.md)
- 实现问题: 参考现有Facade/Gateway实现
- 紧急问题: 联系架构团队
