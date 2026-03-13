---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# 测试修复清单

## 需要修复的问题

### 1. OutputReshaper 测试

**问题**: `test_llm_compression_success` 期望 LLM_COMPRESSION 但得到 SMART_TRUNCATE

**原因**: Mock的LLM provider没有正确返回压缩结果

**修复**:
```python
# 更新mock的generate方法返回更真实的响应
mock_provider.generate = MagicMock(return_value=LLMResponse(
    content="Fixed error: import numpy as np",
    tokens_used=50,
    model="codellama:7b"
))
```

### 2. SnapshotManager 参数名

**问题**: `__init__()` 不接受 `base_path` 参数

**修复**:
```python
# 在OptimizedSnapshotManager.__init__中接受base_path参数
class OptimizedSnapshotManager:
    def __init__(self, base_path: str = None, base_dir: str = None, ...):
        self.base_dir = base_path or base_dir
```

### 3. LLMProviderFactory 配置格式

**问题**: 期望Config对象但收到dict

**修复**:
```python
# 在create方法中处理两种格式
def create(self, provider_type: str, config, **kwargs):
    if isinstance(config, dict):
        from dataclasses import dataclass
        ConfigClass = type('Config', (), config)
        config = ConfigClass()
    return provider_class(config=config, **kwargs)
```

### 4. Config get方法

**问题**: `get()` 方法不存在

**修复**:
```python
# 添加get方法支持点号分隔访问
def get(self, key: str, default=None):
    keys = key.split('.')
    value = self._config
    for k in keys:
        if isinstance(value, dict):
            value = value.get(k, default)
        else:
            return default
    return value
```

---

## 快速修复命令

```bash
cd /Volumes/Model/Workspace/SharedBrain

# 运行测试查看具体问题
python -m pytest tests/harness/test_harness_v2.py -v --tb=short

# 修复后重新运行
python -m pytest tests/harness/test_harness_v2.py -v
```

---

## 修复优先级

1. **P0** - SnapshotManager参数名 (影响多个测试)
2. **P1** - Config get方法 (影响配置测试)
3. **P1** - LLMProviderFactory配置格式
4. **P2** - OutputReshaper测试期望值

预计修复时间: 30分钟
