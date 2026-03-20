# D-Harvest CognitiveLoop 自动补丁机制

## 概述

D-Harvest 自动补丁机制允许在系统启动时自动检测并安装 CognitiveLoop 增强补丁，将知识检索能力注入到 CognitiveLoop 的 THINK 阶段。

## 功能特性

- **自动检测**：系统启动时自动检测 CognitiveLoop 是否存在
- **手动触发**：支持手动触发补丁安装
- **版本管理**：避免重复安装，支持强制重新安装
- **状态查询**：查询补丁安装状态、版本、安装时间
- **补丁卸载**：支持完全卸载补丁，恢复原始行为
- **优雅降级**：CognitiveLoop 不存在时不会报错
- **weakref 支持**：避免循环引用问题

## 安装

自动补丁无需额外安装，已包含在 D-Harvest 模块中。

## 使用方法

### 1. 手动触发补丁安装

```python
from organs.D_Harvest import auto_patch_cognitive_loop

# 安装补丁
result = auto_patch_cognitive_loop()
print(f"Patch installed: {result}")  # True or False
```

### 2. 检查补丁状态

```python
from organs.D_Harvest.integration.auto_patch import (
    is_cognitive_loop_patched,
    get_patch_status,
)

# 检查是否已安装
is_patched = is_cognitive_loop_patched()
print(f"Is patched: {is_patched}")  # True or False

# 获取详细状态
status = get_patch_status()
print(f"Version: {status.version}")
print(f"Installed at: {status.installed_at}")
print(f"Installed by: {status.installed_by}")  # 'auto' or 'manual'
```

### 3. 卸载补丁

```python
from organs.D_Harvest.integration.auto_patch import unpatch_cognitive_loop

# 卸载补丁
result = unpatch_cognitive_loop()
print(f"Patch uninstalled: {result}")  # True or False
```

### 4. 强制重新安装

```python
from organs.D_Harvest.integration.auto_patch import AutoPatcher

patcher = AutoPatcher()

# 强制重新安装（即使已安装）
result = patcher.patch(force=True)
print(f"Force patched: {result}")
```

### 5. 使用增强的 CognitiveLoop

补丁安装后，CognitiveLoop 实例会获得额外功能：

```python
from organs.D_Governance.organs.cognitive_loop import CognitiveLoop

loop = CognitiveLoop()

# 运行迭代（自动注入知识上下文）
iteration = loop.run_iteration({
    "description": "分析系统性能问题",
    "topic": "performance optimization",
    "problem_type": "architecture",
})

# 查看知识上下文
think_outputs = iteration.outputs.get("think", {})
knowledge_context = think_outputs.get("knowledge_context", {})
print(f"Query: {knowledge_context.get('query')}")
print(f"Summary: {knowledge_context.get('summary')}")
print(f"Items: {len(knowledge_context.get('items', []))}")

# 直接查询知识（异步）
import asyncio

async def query():
    results = await loop.query_knowledge(
        query="Python best practices",
        max_results=5,
        min_quality=0.7,
    )
    for item in results:
        print(f"- {item['title']} (quality: {item['quality_score']})")

asyncio.run(query())
```

## 自动补丁触发

### 环境变量控制

设置环境变量 `BOS_AUTO_PATCH_COGNITIVE=1` 可以在模块导入时自动安装补丁：

```bash
export BOS_AUTO_PATCH_COGNITIVE=1
python your_script.py
```

或在 Python 中：

```python
import os
os.environ["BOS_AUTO_PATCH_COGNITIVE"] = "1"

# 导入时会自动尝试安装补丁
from organs.D_Harvest.integration import auto_patch
```

## API 参考

### 公共函数

| 函数 | 描述 | 返回值 |
|------|------|--------|
| `auto_patch_cognitive_loop()` | 手动触发补丁安装 | `bool` |
| `unpatch_cognitive_loop()` | 卸载补丁 | `bool` |
| `is_cognitive_loop_patched()` | 检查补丁状态 | `bool` |
| `get_patch_status()` | 获取详细状态 | `PatchStatus` |

### AutoPatcher 类

单例模式管理补丁状态。

```python
from organs.D_Harvest.integration.auto_patch import AutoPatcher

patcher = AutoPatcher()

# 安装补丁
patcher.patch(force=False)

# 检查状态
is_patched = patcher.is_patched()
status = patcher.status

# 卸载补丁
patcher.unpatch()
```

### PatchStatus 数据类

```python
@dataclass
class PatchStatus:
    version: str              # 补丁版本
    installed_at: str         # 安装时间（ISO 格式）
    installed_by: str         # 'auto' 或 'manual'
    cognitive_loop_class: Any # CognitiveLoop 类引用
    provider: Any             # 知识提供者实例
    error_message: str        # 错误信息（如果有）
```

### 常量

| 常量 | 描述 |
|------|------|
| `PATCH_VERSION` | 当前补丁版本（如 "1.0.0"） |
| `AUTO_PATCH_ENV_VAR` | 自动补丁环境变量名（"BOS_AUTO_PATCH_COGNITIVE"） |

## 实现细节

### 补丁机制

1. **方法包装**：使用猴子补丁方式替换 `CognitiveLoop._run_think` 方法
2. **知识注入**：在原始思考逻辑之前，查询 KnowledgeStore 并注入上下文
3. **方法添加**：为 CognitiveLoop 添加 `query_knowledge` 方法
4. **标记记录**：添加 `_harvest_patch_version` 和 `_harvest_patch_installed_at` 标记

### 循环引用处理

使用 `weakref.ref` 引用 CognitiveLoop 类，避免创建强引用循环：

```python
self._cognitive_loop_ref = weakref.ref(cognitive_loop_class)
```

当类被垃圾回收时，引用会自动失效。

### 版本管理

补丁版本存储在类属性中，支持：
- 检测已安装版本
- 避免重复安装
- 支持版本升级（强制重新安装）

## 测试

运行自动补丁测试：

```bash
# 运行所有测试
python3 -m pytest organs/D_Harvest/tests/integration/test_auto_patch.py -v

# 运行特定测试类
python3 -m pytest organs/D_Harvest/tests/integration/test_auto_patch.py::TestPatchInstallation -v

# 运行单个测试
python3 -m pytest organs/D_Harvest/tests/integration/test_auto_patch.py::TestPatchInstallation::test_patch_installation_success -v
```

## 故障排查

### 补丁安装失败

1. **CognitiveLoop 未找到**：
   - 确认 `organs.D_Governance.organs.cognitive_loop` 模块存在
   - 检查 Python 路径配置

2. **知识提供者初始化失败**：
   - 检查 KnowledgeStore 数据库是否可访问
   - 查看日志中的详细错误信息

### 状态查询异常

```python
status = get_patch_status()
if status.error_message:
    print(f"Error: {status.error_message}")
```

## 最佳实践

1. **生产环境**：建议在应用启动脚本中手动调用 `auto_patch_cognitive_loop()`
2. **开发环境**：可以使用环境变量自动安装，方便调试
3. **测试环境**：每个测试后调用 `unpatch_cognitive_loop()` 清理状态
4. **版本升级**：使用 `force=True` 重新安装以获取最新功能

## 与其他补丁的兼容性

如果其他模块也需要修补 CognitiveLoop，建议：
1. 协调补丁顺序
2. 避免重复替换同一方法
3. 考虑使用装饰器模式链式调用
