---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# M1 架构违规修复迁移指南

> **文档状态说明**: 这是迁移期操作指南。主要 API 方向仍可参考，但文中的 checklist、优先级和迁移语境属于历史阶段。
>
> **当前用法**: 迁移后优先参考当前 `nucleus/Z_Microkernel/facades/`、`nucleus/Z_Microkernel/gateways/`、`docs/20-architecture/facade-pattern.md` 和 `docs/20-architecture/gateway-pattern.md`。

## 概述

本指南描述如何将Organs (L2层)代码从直接导入Z_Core/Z_Spore迁移到使用Facade/Gateway。

## 迁移前检查清单

- [ ] 阅读本指南
- [ ] 检查目标文件在 `docs/99-internal/04-archive/week1/audit_raw.json` 中的违规详情
- [ ] 确认Facade可用
- [ ] 准备回归测试

## Facade参考

### 1. PathResolverFacade (路径解析)

**替换导入:**
```python
# 旧代码 (违规)
from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
resolver = PathResolver()
path = resolver.resolve("some/path")

# 新代码 (合规)
from nucleus.Z_Microkernel.facades import get_path_resolver
resolver = get_path_resolver()
path = resolver.resolve("some/path")
```

**API对比:**

| 旧API | 新API |
|-------|-------|
| `PathResolver()` | `get_path_resolver()` |
| `.resolve(path, base)` | `.resolve(path, base)` |
| `.get_project_root()` | `.get_project_root()` |

### 2. GovernanceFacade (治理服务)

**替换导入:**
```python
# 旧代码 (违规)
from nucleus.Z_Core.L2_Law.governance_contracts import (
    DecisionResult, DecisionStatus, IConsensusMechanism
)
from nucleus.Z_Core.L2_Law.permission_model import IPermissionChecker

# 新代码 (合规)
from nucleus.Z_Microkernel.facades import (
    get_governance_facade,
    DecisionStatus,
    DecisionResult,
    PermissionCheck,
)
```

**API对比:**

| 旧API | 新API |
|-------|-------|
| `IConsensusMechanism` | `governance.submit_decision()` |
| `IPermissionChecker` | `governance.check_permission()` |
| `IDecisionAuditor` | `governance.audit_decision()` |
| `DecisionResult` | `DecisionResult` (同构) |
| `DecisionStatus` | `DecisionStatus` (同构) |

### 3. SporeGateway (Z_Spore访问)

**替换导入:**
```python
# 旧代码 (违规)
from nucleus.Z_Spore.engine.mutation_validator import MutationValidator
from nucleus.Z_Spore.engine.env_resolver import Config
from nucleus.Z_Spore.archetypes.organs._shield_mixin import ShieldMixin
from nucleus.Z_Spore.archetypes.organs._witness_mixin import WitnessMixin
from nucleus.Z_Spore.archetypes.intent_classifier_llm import IntentClassification

# 新代码 (合规)
from nucleus.Z_Microkernel.gateways import get_spore_gateway
spore = get_spore_gateway()

MutationValidator = spore.mutation_validator()
Config = spore.config()
ShieldMixin = spore.shield_mixin()
WitnessMixin = spore.witness_mixin()
IntentClassification = spore.intent_classifier()
```

## 分步迁移流程

### 步骤1: 准备测试

```python
# 创建回归测试确保功能不变
def test_xxx_after_migration():
    """Verify functionality after migration."""
    # Test the migrated functionality
    pass
```

### 步骤2: 修改导入

1. 删除旧的直接导入
2. 添加Facade导入
3. 保持其他代码不变

### 步骤3: 适配调用

根据API差异调整调用方式。

### 步骤4: 验证

```bash
# 运行单元测试
python3 -m pytest tests/unit/path/to/test_file.py -v

# 验证架构合规
python3 bin/validate_layer_isolation.py --json | grep your_file.py

# 应该没有输出 (表示无违规)
```

## 示例迁移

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
ShieldMixin = spore.shield_mixin()
WitnessMixin = spore.witness_mixin()

class ILSEngine(ShieldMixin, WitnessMixin):
    pass
```

## 常见问题

### Q: 如果Facade返回None怎么办?

A: 这是fallback行为。代码应该处理这种情况:

```python
spore = get_spore_gateway()
ShieldMixin = spore.shield_mixin()

if ShieldMixin is None:
    # Fallback: 不使用mixin或提供默认实现
    class ShieldMixin:
        pass
```

### Q: 性能有影响吗?

A: Facade使用单例模式和缓存，性能影响<1%。如果担心，可以在模块级别缓存Facade实例:

```python
# 模块级别缓存
_path_resolver = None

def get_resolver():
    global _path_resolver
    if _path_resolver is None:
        from nucleus.Z_Microkernel.facades import get_path_resolver
        _path_resolver = get_path_resolver()
    return _path_resolver
```

### Q: 如何处理循环依赖?

A: Facade使用延迟加载(lazy import)避免循环依赖。如果仍有问题，请联系架构团队。

## 迁移优先级

1. **P0 (立即)**: D-Genesis (18个), D-Execution (14个)
2. **P1 (本周)**: D-Governance (4个), D-Immunity (4个), D-Memory (4个)
3. **P2 (下周)**: 其他器官 (6个)

## 验证清单

迁移完成后，请确认:

- [ ] 代码通过单元测试
- [ ] `validate_layer_isolation.py` 不再报告该文件违规
- [ ] 没有引入新的导入循环
- [ ] 文档已更新(如有必要)
