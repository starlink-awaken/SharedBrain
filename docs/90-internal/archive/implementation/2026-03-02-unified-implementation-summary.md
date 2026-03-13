---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 34-unified-implementation-summary.md'
Tags:
- auto-metadata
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



# 共享大脑系统：统一AI编码工具链与突触架构实施方案

## 1. 方案概述

本方案实现了对现有Workers和Synapses配置的统一，创建了一个可扩展的架构来支持多种AI编码工具（如Claude Code、OpenCode、Gemini等）的无头模式执行。该方案兼容现有配置并提供现代化的统一接口。

## 2. 架构设计

### 2.1 统一配置模型

#### Worker配置模型
```yaml
id: "unique-identifier"
type: "ai_coding_tool_worker"  # 或 "converted_worker"
display_name: "显示名称"
description: "详细描述"
platform: "CLI"  # 平台类型
version: "2.0.0"  # 配置版本

# CLI命令配置
cli_config:
  command: ["executable", "arg1", "arg2"]  # 基础命令
  headless_flags: ["--headless", "--batch"]  # 无头模式标志
  config_flags: ["--config", "path/to/config"]  # 配置标志

# 环境变量配置
environment:
  ENV_VAR_NAME: "value"
  MCP_SERVER_URL: "bos-mcp-server"

# 能力声明（统一分类）
capabilities:
  coding:
    implementation: 95      # 实现能力 0-100分
    review: 90              # 代码审查能力
    debugging: 85           # 调试能力
    optimization: 80        # 优化能力
    documentation: 88       # 文档生成能力
    testing: 82             # 测试生成能力
  architecture:
    design: 90              # 架构设计能力
    analysis: 85            # 架构分析能力
  security:
    analysis: 80            # 安全分析能力
  performance:
    analysis: 85            # 性能分析能力

# 运行时配置
runtime_config:
  max_concurrency: 3        # 最大并发数
  timeout_seconds: 600      # 超时时间
  retry_attempts: 3         # 重试次数
  resource_limits:          # 资源限制
    memory_mb: 2048         # 内存限制(MB)
    cpu_percent: 50         # CPU使用率百分比
  priority_affinity: [1, 2, 3]  # 优先级亲和性
  heartbeat_interval: 10.0  # 心跳间隔
  poll_interval: 2.0        # 轮询间隔

# MCP配置
mcp_config:
  enabled: true             # 是否启用MCP
  endpoint: "claude-code-cli"  # MCP端点
  supported_actions:        # 支持的动作
    - "execute_task"
    - "analyze_code"
    - "generate_code"

# 工具特定配置
tool_specific:
  supported_languages: ["python", "javascript", "go"]  # 支持的语言
  file_extensions: [".py", ".js", ".go"]              # 支持的文件扩展名
  initialization_commands: ["setup command"]           # 初始化命令
  health_check:                                       # 健康检查
    path: "--version"
    interval: 60
    timeout: 10

# 其他兼容配置
handler: {...}              # 保持与现有架构兼容
metadata: {...}             # 元数据
discovery_config: {...}     # 发现配置
```

#### Synapse配置模型
```yaml
synapse_id: "unique-identifier"
type: "ai_coding_tool_synapse"  # 或 "converted_synapse"
display_name: "显示名称"
description: "详细描述"
tool_id: "tool-identifier"
binary_path: "executable-path"
timeout: 600  # 超时时间

# 详细配置
detailed_config:
  command_template: "template with {{variables}}"
  default_flags: ["--flag1", "--flag2"]
  config_file_path: "path/to/config"
  cache_dir: "{{CACHE_DIR}}"
  workspace_isolation: true

# 统一能力声明（同Worker）
capabilities: {...}

# 扩展动作定义
actions:
  action_name:
    command: "command with {{variables}}"
    desc: "描述"
    input_schema: {...}     # 输入数据模式
    output_schema: {...}    # 输出数据模式
    advanced_features: [...] # 高级特性

# 环境和资源配置
environment: {...}
resource_config: {...}

# 监控和错误处理
monitoring: {...}
error_handling: {...}

# 保持向后兼容
legacy_config: {...}  # 原始配置备份
```

## 3. 配置转换实现

### 3.1 转换规则

1. **Worker转换**：
   - 保留原始`id`, `persona`, `platform`等字段
   - 将旧的`capabilities`数组转换为统一能力分类
   - 将`handler`和`metadata`保持原样
   - 添加新的配置字段（`cli_config`, `tool_specific`等）

2. **Synapse转换**：
   - 保留原始`tool_id`, `actions`等字段
   - 从`command`中推断`binary_path`
   - 转换旧的动作定义为统一格式
   - 添加详细配置和扩展功能

### 3.2 转换示例

**旧版Worker配置**：
```yaml
id: claude-code
persona: Heavy Constructor & QA Engineer
platform: CLI
capabilities:
  - implementation.*
  - testing.*
  - heavy-lifting.*
max_concurrency: 3
handler:
  type: mcp_bridge
  endpoint: claude-code
```

**转换后统一配置**：
```yaml
id: claude-code
type: converted_worker
display_name: Heavy Constructor & QA Engineer
description: "Converted from legacy worker: claude-code"
platform: CLI
version: 1.0.0

capabilities:
  coding:
    implementation: 70
    testing: 70

runtime_config:
  max_concurrency: 3
  timeout_seconds: 300
  retry_attempts: 3

handler:
  type: mcp_bridge
  endpoint: claude-code

mcp_config:
  enabled: true
  endpoint: claude-code
  supported_actions: ['execute_task']

legacy_config: {...}  # 保留原始配置
```

## 4. 突触与Worker集成架构

### 4.1 统一抽象层实现

```python
class UnifiedComponent(ABC):
    """统一组件抽象层"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.component_id = config.get('id', config.get('synapse_id'))
        self.type = config.get('type', 'generic')
        self.capabilities = self._parse_capabilities(config.get('capabilities', {}))
        self.is_running = False
        self.status = 'initialized'

    @abstractmethod
    async def initialize(self):
        """初始化组件"""
        pass

    @abstractmethod
    async def execute(self, input_data: Any, context: Dict[str, Any] = None) -> Any:
        """执行核心功能"""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """健康检查"""
        pass

    @abstractmethod
    async def shutdown(self):
        """关闭组件"""
        pass

class AIWorkerAdapter(UnifiedComponent):
    """AI编码工具Worker适配器"""
    # 实现Worker接口

class AISynapseAdapter(UnifiedComponent):
    """AI编码工具Synapse适配器"""
    # 实现Synapse接口
```

### 4.2 组件工厂

```python
class ComponentFactory:
    """组件工厂 - 根据配置类型创建相应组件"""

    @staticmethod
    def create_component(config: Dict[str, Any]) -> UnifiedComponent:
        """根据配置创建组件实例"""
        comp_type = config.get('type', 'generic')

        if 'cli_config' in config or config.get('platform') == 'CLI':
            return AIWorkerAdapter(config)
        elif 'detailed_config' in config or 'binary_path' in config:
            return AISynapseAdapter(config)
        else:
            raise ValueError(f"Unable to determine component type from config")
```

## 5. 实际部署和使用

### 5.1 配置文件组织

*   `bin/devtools/convert_configs.py`: A script to convert legacy worker configs to the unified format.
*   `nucleus/Z-Spore/archetypes/synapses/unified/converted_workers.yaml`: The output of the conversion script.

### 5.2 启动流程

```python
from organs.D_Execution.organs.unified_abstraction_layer import ComponentFactory
from organs.D_Execution.organs.config_transformer import UnifiedConfigManager

# 1. 初始化配置管理器
config_manager = UnifiedConfigManager()

# 2. 加载统一配置
claude_config = config_manager.load_config(
    "configs/unified/ai_coding_tools.yaml",
    config_type="unified"
)

# 3. 创建组件实例
claude_worker = ComponentFactory.create_component(claude_config)

# 4. 初始化和启动
await claude_worker.initialize()

# 5. 执行任务
result = await claude_worker.execute("Implement a quicksort algorithm", {
    "workspace_path": "/path/to/project",
    "language": "python"
})
```

## 6. 高级功能实现

### 6.1 智能调度

```python
class IntelligentScheduler:
    """智能调度系统"""

    def schedule_task(self, task: Dict[str, Any], requirements: Dict[str, Any]):
        # 根据任务需求选择最适合的组件
        suitable_components = self.find_suitable_components(requirements)
        best_component = self.select_optimal_component(suitable_components)
        return await best_component.execute(task, requirements)
```

### 6.2 自愈机制

```python
class SelfHealingMechanism:
    """自愈机制"""

    async def monitor_and_heal(self, component: UnifiedComponent):
        while True:
            if not await component.health_check():
                await self.recover_component(component)
            await asyncio.sleep(30)  # 每30秒检查一次
```

## 7. 总结

本方案成功实现了：

1. **向后兼容** - 完全兼容现有的Workers和Synapses配置
2. **统一抽象** - 为不同类型的组件提供统一接口
3. **灵活扩展** - 支持新的AI编码工具的无缝集成
4. **高级功能** - 支持资源管理、负载均衡、自愈等功能
5. **标准化** - 统一的能力声明和配置格式

该架构使共享大脑系统能够高效地管理和运行多种AI编码工具，同时保持与现有系统的兼容性。
