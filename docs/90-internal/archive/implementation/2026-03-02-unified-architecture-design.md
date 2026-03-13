---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 33-unified-architecture-design.md'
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



# 共享大脑系统：统一工具链与突触架构设计方案

## 1. 现有架构分析

### 1.1 Workers 配置模式
现有架构中的 Workers 配置遵循以下结构：

```yaml
id: worker-id
persona: "Personality Description"
platform: CLI  # 平台类型
capabilities:  # 能力声明
  - capability1.*
  - capability2.*
priority_affinity:  # 优先级亲和性
  - 1
  - 2
max_concurrency: 3  # 最大并发数
heartbeat_interval: 10.0  # 心跳间隔
poll_interval: 2.0  # 轮询间隔
handler:  # 处理器配置
  type: mcp_bridge
  endpoint: worker-endpoint
metadata:  # 元数据
  role: "Phase 3: Implementation"
  trust_circle: Circle 4
  symphony_phase: 3
```

### 1.2 Synapses 配置模式
现有架构中的 Synapses 配置遵循以下结构：

```yaml
tool_id: "tool-name"
binary_path: "executable"
timeout: 300  # 超时时间
capabilities: ["capability1", "capability2"]  # 能力声明
actions:  # 动作定义
  action_name:
    command: "actual command with {{variables}}"
    desc: "Action description"
```

## 2. 统一配置架构设计

### 2.1 统一能力声明系统

```yaml
# 统一能力分类体系
capabilities:
  # 编码相关能力
  coding:
    implementation: 90     # 实现能力评分 0-100
    review: 85            # 代码审查能力
    debugging: 80         # 调试能力
    optimization: 75      # 优化能力
    documentation: 88     # 文档生成能力
    testing: 82           # 测试生成能力

  # 架构相关能力
  architecture:
    design: 95            # 架构设计能力
    analysis: 90          # 架构分析能力
    modeling: 85          # 建模能力

  # 安全相关能力
  security:
    analysis: 80          # 安全分析能力
    scanning: 75          # 漏洞扫描能力

  # 性能相关能力
  performance:
    analysis: 85          # 性能分析能力
    optimization: 80      # 性能优化能力

  # 通用系统能力
  system:
    shell: 90             # Shell命令执行
    fs: 85                # 文件系统操作
    network: 80           # 网络操作
```

### 2.2 扩展的 Worker 配置模式

```yaml
# 用于AI编码工具的新配置模式
id: "claude-code-enhanced"
type: "ai_coding_tool"  # 类型标识
display_name: "Claude Code Enhanced Instance"
description: "增强版Claude Code实例，支持多种语言和高级特性"
platform: "CLI"
version: "2.0.0"

# 详细的CLI命令配置
cli_config:
  command: ["claude", "code", "--headless"]
  headless_flags: ["--batch", "--no-interactive"]
  config_flags: ["--config", "{{CONFIG_PATH}}"]
  output_format: "json"  # 输出格式

# 环境变量配置
environment:
  CLAUDE_HEADLESS_MODE: "true"
  MCP_SERVER_URL: "bos-mcp-server"
  CLAUDE_WORKSPACE_PATH: "{{WORKSPACE_PATH}}"
  BOS_TASK_ID: "{{TASK_ID}}"
  MCP_SERVER_URL: "{{MCP_SERVER_URL}}"  # 从全局配置继承

# 标准能力声明
capabilities:
  coding:
    implementation: 95
    review: 90
    debugging: 85
    optimization: 80
    documentation: 88
    testing: 82
  architecture:
    analysis: 70
  system:
    shell: 60

# 运行时配置
runtime_config:
  max_concurrency: 3
  timeout_seconds: 600
  retry_attempts: 3
  resource_limits:
    memory_mb: 2048
    cpu_percent: 50
  priority_affinity: [1, 2, 3]
  heartbeat_interval: 10.0
  poll_interval: 2.0

# MCP配置
mcp_config:
  enabled: true
  endpoint: "claude-code-cli"
  supported_actions:
    - "execute_task"
    - "analyze_code"
    - "generate_code"
    - "review_code"

# 工具特定配置
tool_specific:
  supported_languages: ["python", "javascript", "typescript", "go", "rust", "java"]
  file_extensions: [".py", ".js", ".ts", ".go", ".rs", ".java", ".cpp", ".c"]
  initialization_commands:
    - "claude config set default-model claude-3-opus-20240229"
  health_check:
    path: "/health"
    interval: 60  # 秒
    timeout: 10   # 秒

# 处理器配置（与现有架构兼容）
handler:
  type: "mcp_bridge"
  endpoint: "claude-code-cli"

# 元数据（与现有架构兼容）
metadata:
  role: "Phase 3: Implementation"
  trust_circle: "Circle 4"
  symphony_phase: 3
  enhanced_features: ["multi_language", "context_aware", "batch_processing"]

# 服务发现配置
discovery_config:
  auto_discovery: true
  discovery_tags: ["ai_coding", "claude", "headless"]
  service_port: 8080  # 如果适用
```

### 2.3 扩展的 Synapse 配置模式

```yaml
# 扩展的Synapse配置模式
synapse_id: "claude-code-synapse"
type: "ai_coding_tool_synapse"  # 突触类型
display_name: "Claude Code Synapse"
description: "Claude Code工具的突触接口"

# 原有的基础配置（与现有架构兼容）
tool_id: "claude-code-cli"
binary_path: "claude"
timeout: 600

# 新增的详细配置
detailed_config:
  command_template: "claude code --headless {{FLAGS}} --message '{{MESSAGE}}'"
  default_flags: ["--batch", "--no-interactive"]
  config_file_path: "~/.claude/config.json"
  cache_dir: "{{BOS_CACHE_DIR}}/claude"
  workspace_isolation: true

# 能力声明（使用统一能力系统）
capabilities:
  coding:
    implementation: 95
    review: 90
    debugging: 85
    optimization: 80
    documentation: 88
    testing: 82

# 扩展动作定义
actions:
  # 原有模式兼容
  execute_task:
    command: "claude code --headless --message '{{TASK_MESSAGE}}'"
    desc: "执行编码任务"
    input_schema:
      type: "object"
      properties:
        task_message:
          type: "string"
          description: "任务描述"
        workspace_path:
          type: "string"
          description: "工作区路径"
    output_schema:
      type: "object"
      properties:
        success:
          type: "boolean"
        result:
          type: "string"
        files_changed:
          type: "array"
          items:
            type: "string"

  # 新增高级动作
  analyze_code:
    command: "claude code --analyze --file '{{FILE_PATH}}'"
    desc: "分析代码质量"
    advanced_features: ["static_analysis", "security_check"]

  generate_documentation:
    command: "claude code --document --file '{{SOURCE_FILE}}'"
    desc: "生成代码文档"
    advanced_features: ["doc_generation", "api_docs"]

  optimize_code:
    command: "claude code --optimize --strategy '{{STRATEGY}}' --file '{{SOURCE_FILE}}'"
    desc: "优化代码性能"
    advanced_features: ["performance_optimization", "refactoring"]

# 环境和资源配置
environment:
  CLAUDE_HEADLESS_MODE: "true"
  MCP_SERVER_URL: "{{MCP_SERVER_URL}}"
  BOS_WORKSPACE: "{{CURRENT_WORKSPACE}}"
  REQUEST_TIMEOUT: "{{REQUEST_TIMEOUT}}"

resource_config:
  memory_limit: "2GB"
  disk_limit: "1GB"
  network_access: "isolated"  # 或 "restricted", "full"
  cpu_limit: "50%"

# 与现有架构的兼容配置
legacy_config:
  capabilities: ["claude.code.implementation", "claude.code.review"]  # 保持向后兼容
  actions:  # 保持与原有action格式的兼容
    legacy_execute: "claude code --headless '{{message}}'"

# 监控和健康检查
monitoring:
  health_check:
    enabled: true
    path: "claude --version"  # 简单的健康检查命令
    timeout: 10
    interval: 30
  metrics:
    - "requests_per_minute"
    - "average_response_time"
    - "error_rate"
    - "resource_usage"

# 错误处理和恢复
error_handling:
  retry_on_failures: true
  max_retry_attempts: 3
  fallback_action: "log_error"  # 或指向另一个替代行动
  circuit_breaker:
    enabled: true
    threshold: 5  # 失败次数阈值
    timeout: 60   # 熔断持续时间（秒）
```

## 3. 配置映射和转换层

为了实现新旧配置之间的平滑过渡，我们需要创建一个映射和转换层：

### 3.1 配置转换器

```python
# organs/D-Execution/organs/config_transformer.py

from typing import Dict, Any, Union
import yaml

class ConfigTransformer:
    """配置转换器 - 在新旧配置格式之间转换"""

    @staticmethod
    def legacy_worker_to_unified(legacy_config: Dict[str, Any]) -> Dict[str, Any]:
        """将旧版Worker配置转换为统一配置"""
        unified = {
            'id': legacy_config['id'],
            'type': 'legacy_worker',  # 标记来源
            'display_name': legacy_config.get('id', 'Unnamed Worker'),
            'description': f"Legacy worker converted from {legacy_config['id']}",
            'platform': legacy_config.get('platform', 'CLI'),
            'capabilities': ConfigTransformer._convert_legacy_capabilities(legacy_config.get('capabilities', [])),
            'runtime_config': {
                'max_concurrency': legacy_config.get('max_concurrency', 1),
                'timeout_seconds': 300,  # 默认值
                'retry_attempts': 3,     # 默认值
                'priority_affinity': legacy_config.get('priority_affinity', [1]),
                'heartbeat_interval': legacy_config.get('heartbeat_interval', 10.0),
                'poll_interval': legacy_config.get('poll_interval', 2.0)
            },
            'handler': legacy_config.get('handler', {}),
            'metadata': legacy_config.get('metadata', {}),
            'mcp_config': {
                'enabled': True,
                'endpoint': legacy_config.get('handler', {}).get('endpoint', ''),
                'supported_actions': ['execute_task']
            }
        }
        return unified

    @staticmethod
    def legacy_synapse_to_unified(legacy_config: Dict[str, Any]) -> Dict[str, Any]:
        """将旧版Synapse配置转换为统一配置"""
        unified = {
            'synapse_id': legacy_config['tool_id'],
            'type': 'legacy_synapse',  # 标记来源
            'display_name': legacy_config['tool_id'].title(),
            'description': f"Legacy synapse converted from {legacy_config['tool_id']}",
            'tool_id': legacy_config['tool_id'],
            'binary_path': legacy_config['binary_path'],
            'timeout': legacy_config.get('timeout', 300),
            'capabilities': ConfigTransformer._convert_legacy_capabilities(legacy_config.get('capabilities', [])),
            'actions': ConfigTransformer._convert_legacy_actions(legacy_config.get('actions', {})),
            'detailed_config': {
                'command_template': '',  # 需要从actions推断或用户补充
            },
            'legacy_config': legacy_config  # 保存原始配置用于向后兼容
        }
        return unified

    @staticmethod
    def _convert_legacy_capabilities(legacy_caps: list) -> Dict[str, Any]:
        """将旧版能力声明转换为统一格式"""
        unified_caps = {}

        # 解析旧版能力声明，将其映射到统一分类
        for cap in legacy_caps:
            if cap.startswith('implementation'):
                if 'coding' not in unified_caps:
                    unified_caps['coding'] = {}
                unified_caps['coding']['implementation'] = 80  # 默认值
            elif cap.startswith('review'):
                if 'coding' not in unified_caps:
                    unified_caps['coding'] = {}
                unified_caps['coding']['review'] = 80
            elif cap.startswith('architecture'):
                if 'architecture' not in unified_caps:
                    unified_caps['architecture'] = {}
                unified_caps['architecture']['design'] = 80
            elif cap.startswith('infra.') or cap.startswith('sys.'):
                if 'system' not in unified_caps:
                    unified_caps['system'] = {}
                if 'shell' in cap:
                    unified_caps['system']['shell'] = 70
                elif 'fs' in cap:
                    unified_caps['system']['fs'] = 70

        return unified_caps

    @staticmethod
    def _convert_legacy_actions(legacy_actions: Dict[str, Any]) -> Dict[str, Any]:
        """将旧版动作转换为统一格式"""
        unified_actions = {}

        for action_name, action_def in legacy_actions.items():
            unified_actions[action_name] = {
                'command': action_def['command'],
                'desc': action_def['desc'],
                'input_schema': {},  # 需要用户定义
                'output_schema': {}  # 需要用户定义
            }

        return unified_actions

class UnifiedConfigManager:
    """统一配置管理器"""

    def __init__(self):
        self.configs = {}
        self.transformer = ConfigTransformer()

    def load_config(self, config_path: str, config_type: str = 'unified') -> Dict[str, Any]:
        """加载配置，支持新旧格式"""
        with open(config_path, 'r', encoding='utf-8') as f:
            raw_config = yaml.safe_load(f)

        if config_type == 'legacy':
            if 'tool_id' in raw_config:  # 判断是否为synapse
                unified_config = self.transformer.legacy_synapse_to_unified(raw_config)
            else:  # 判断是否为worker
                unified_config = self.transformer.legacy_worker_to_unified(raw_config)
        else:
            unified_config = raw_config

        self.configs[unified_config.get('id', unified_config.get('synapse_id'))] = unified_config
        return unified_config

    def save_config(self, config_id: str, config_data: Dict[str, Any], output_path: str):
        """保存配置为统一格式"""
        with open(output_path, 'w', encoding='utf-8') as f:
            yaml.dump(config_data, f, default_flow_style=False, allow_unicode=True)
```

## 4. 突触与Worker集成架构

### 4.1 统一抽象层

```python
# organs/D-Execution/organs/unified_abstraction_layer.py

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import asyncio

@dataclass
class CapabilityScores:
    """能力评分"""
    implementation: int = 0
    review: int = 0
    debugging: int = 0
    optimization: int = 0
    documentation: int = 0
    architecture: int = 0
    security: int = 0
    performance: int = 0
    system: int = 0

class UnifiedComponent(ABC):
    """统一组件抽象 - 既可用于Worker也可用于Synapse"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.component_id = config.get('id', config.get('synapse_id'))
        self.type = config.get('type', 'generic')
        self.capabilities = self._parse_capabilities(config.get('capabilities', {}))
        self.is_running = False
        self.status = 'initialized'

    def _parse_capabilities(self, caps_config: Dict[str, Any]) -> CapabilityScores:
        """解析能力配置"""
        scores = CapabilityScores()
        for category, values in caps_config.items():
            if hasattr(scores, category):
                for subcap, score in values.items():
                    if hasattr(scores, subcap):
                        setattr(getattr(scores, category), subcap, score)
        return scores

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

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.cli_config = config.get('cli_config', {})
        self.runtime_config = config.get('runtime_config', {})

    async def initialize(self):
        """初始化AI编码工具Worker"""
        # 执行初始化命令
        init_commands = self.config.get('tool_specific', {}).get('initialization_commands', [])
        for cmd in init_commands:
            try:
                process = await asyncio.create_subprocess_shell(
                    cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                await process.communicate()
            except Exception as e:
                print(f"Initialization command failed: {e}")

        self.is_running = True
        self.status = 'ready'

    async def execute(self, input_data: Any, context: Dict[str, Any] = None) -> Any:
        """执行编码任务"""
        if not self.is_running:
            raise RuntimeError("Component not running")

        # 构建命令
        command_parts = self.cli_config['command'][:]
        command_parts.extend(self.cli_config.get('headless_flags', []))
        command_parts.append(str(input_data))

        cmd = ' '.join(command_parts)

        # 设置环境变量
        import os
        env = os.environ.copy()
        env.update(self.config.get('environment', {}))
        if context and 'workspace_path' in context:
            env['BOS_WORKSPACE'] = context['workspace_path']

        try:
            process = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env
            )

            stdout, stderr = await process.communicate()

            return {
                'success': process.returncode == 0,
                'output': stdout.decode('utf-8'),
                'error': stderr.decode('utf-8'),
                'return_code': process.returncode
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'output': '',
                'return_code': -1
            }

    async def health_check(self) -> bool:
        """健康检查"""
        health_cmd = self.config.get('tool_specific', {}).get('health_check', {}).get('path', '--version')
        try:
            cmd = f"{self.cli_config['command'][0]} {health_cmd}"
            process = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            return process.returncode == 0
        except:
            return False

    async def shutdown(self):
        """关闭Worker"""
        self.is_running = False
        self.status = 'stopped'

class AISynapseAdapter(UnifiedComponent):
    """AI编码工具Synapse适配器"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.detailed_config = config.get('detailed_config', {})

    async def initialize(self):
        """初始化AI编码工具Synapse"""
        # 检查二进制文件是否存在
        import os
        if not os.path.exists(self.config['binary_path']):
            raise FileNotFoundError(f"Binary not found: {self.config['binary_path']}")

        self.is_running = True
        self.status = 'ready'

    async def execute(self, input_data: Any, context: Dict[str, Any] = None) -> Any:
        """执行指定的动作"""
        if not self.is_running:
            raise RuntimeError("Component not running")

        # 解析输入数据，确定要执行的动作
        if isinstance(input_data, dict) and 'action' in input_data:
            action_name = input_data['action']
            action_params = input_data.get('params', {})
        else:
            # 默认执行主要动作
            action_name = 'execute_task'
            action_params = {'message': str(input_data)}

        # 获取动作定义
        actions = self.config.get('actions', {})
        if action_name not in actions:
            raise ValueError(f"Action not defined: {action_name}")

        action_def = actions[action_name]
        command_template = action_def['command']

        # 替换模板参数
        command = self._fill_template(command_template, action_params)

        # 设置环境变量
        import os
        env = os.environ.copy()
        env.update(self.config.get('environment', {}))
        if context:
            for key, value in context.items():
                env[f'BOS_CTX_{key.upper()}'] = str(value)

        try:
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env
            )

            stdout, stderr = await process.communicate()

            return {
                'success': process.returncode == 0,
                'output': stdout.decode('utf-8'),
                'error': stderr.decode('utf-8'),
                'return_code': process.returncode,
                'action': action_name
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'output': '',
                'return_code': -1,
                'action': action_name
            }

    def _fill_template(self, template: str, params: Dict[str, Any]) -> str:
        """填充命令模板"""
        result = template
        for key, value in params.items():
            placeholder = f'{{{key}}}'
            result = result.replace(placeholder, str(value))
        return result

    async def health_check(self) -> bool:
        """健康检查"""
        health_config = self.config.get('monitoring', {}).get('health_check', {})
        health_cmd = health_config.get('path', '--version')

        try:
            binary_path = self.config['binary_path']
            cmd = f"{binary_path} {health_cmd}"
            process = await asyncio.create_subprocess_shell(
                cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await process.communicate()
            return process.returncode == 0
        except:
            return False

    async def shutdown(self):
        """关闭Synapse"""
        self.is_running = False
        self.status = 'stopped'

class ComponentFactory:
    """组件工厂 - 根据配置类型创建相应组件"""

    @staticmethod
    def create_component(config: Dict[str, Any]) -> UnifiedComponent:
        """根据配置创建组件实例"""
        comp_type = config.get('type', 'generic')

        if 'cli_config' in config:  # 检测是否为worker配置
            return AIWorkerAdapter(config)
        elif 'detailed_config' in config:  # 检测是否为synapse配置
            return AISynapseAdapter(config)
        else:
            # 尝试根据其他特征判断
            if config.get('platform') == 'CLI':
                return AIWorkerAdapter(config)
            elif 'binary_path' in config:
                return AISynapseAdapter(config)
            else:
                raise ValueError(f"Unable to determine component type from config: {config}")
```

## 5. 配置文件示例

### 5.1 统一配置文件示例

```yaml
# configs/unified/ai_coding_tools.yaml
---
# Claude Code 配置
id: "claude-code-primary"
type: "ai_coding_tool_worker"
display_name: "Claude Code Primary Instance"
description: "主要的Claude Code实例，处理复杂编码任务"

platform: "CLI"
version: "2.0.0"

cli_config:
  command: ["claude", "code", "--headless"]
  headless_flags: ["--batch", "--no-interactive"]
  config_flags: ["--config", "~/.claude/config.json"]

environment:
  CLAUDE_HEADLESS_MODE: "true"
  MCP_SERVER_URL: "bos-mcp-server"
  CLAUDE_WORKSPACE_PATH: "{{BOS_WORKSPACE}}"

capabilities:
  coding:
    implementation: 95
    review: 90
    debugging: 85
    optimization: 80
    documentation: 88
    testing: 82
  architecture:
    analysis: 70

runtime_config:
  max_concurrency: 3
  timeout_seconds: 600
  retry_attempts: 3
  resource_limits:
    memory_mb: 2048
    cpu_percent: 50
  priority_affinity: [1, 2, 3]
  heartbeat_interval: 10.0
  poll_interval: 2.0

mcp_config:
  enabled: true
  endpoint: "claude-code-cli"
  supported_actions:
    - "execute_task"
    - "analyze_code"
    - "generate_code"
    - "review_code"

tool_specific:
  supported_languages:
    - "python"
    - "javascript"
    - "typescript"
    - "go"
    - "rust"
    - "java"
    - "cpp"
    - "c"
  file_extensions:
    - ".py"
    - ".js"
    - ".ts"
    - ".go"
    - ".rs"
    - ".java"
    - ".cpp"
    - ".c"
  initialization_commands:
    - "claude config set default-model claude-3-opus-20240229"
  health_check:
    path: "--version"
    interval: 60
    timeout: 10

handler:
  type: "mcp_bridge"
  endpoint: "claude-code-cli"

metadata:
  role: "Phase 3: Implementation"
  trust_circle: "Circle 4"
  symphony_phase: 3
  enhanced_features:
    - "multi_language"
    - "context_aware"
    - "batch_processing"

discovery_config:
  auto_discovery: true
  discovery_tags:
    - "ai_coding"
    - "claude"
    - "headless"

---
# Claude Code Synapse 配置
synapse_id: "claude-code-synapse"
type: "ai_coding_tool_synapse"
display_name: "Claude Code Synapse Interface"
description: "Claude Code工具的突触接口"

tool_id: "claude-code-cli"
binary_path: "claude"
timeout: 600

detailed_config:
  command_template: "claude code --headless {{FLAGS}} --message '{{MESSAGE}}'"
  default_flags: ["--batch", "--no-interactive"]
  config_file_path: "~/.claude/config.json"
  cache_dir: "{{BOS_CACHE_DIR}}/claude"
  workspace_isolation: true

capabilities:
  coding:
    implementation: 95
    review: 90
    debugging: 85
    optimization: 80
    documentation: 88
    testing: 82

actions:
  execute_task:
    command: "claude code --headless --message '{{TASK_MESSAGE}}'"
    desc: "执行编码任务"
    input_schema:
      type: "object"
      properties:
        task_message:
          type: "string"
          description: "任务描述"
        workspace_path:
          type: "string"
          description: "工作区路径"
    output_schema:
      type: "object"
      properties:
        success:
          type: "boolean"
        result:
          type: "string"
        files_changed:
          type: "array"
          items:
            type: "string"

  analyze_code:
    command: "claude code --analyze --file '{{FILE_PATH}}'"
    desc: "分析代码质量"
    advanced_features: ["static_analysis", "security_check"]

  generate_documentation:
    command: "claude code --document --file '{{SOURCE_FILE}}'"
    desc: "生成代码文档"
    advanced_features: ["doc_generation", "api_docs"]

environment:
  CLAUDE_HEADLESS_MODE: "true"
  MCP_SERVER_URL: "{{MCP_SERVER_URL}}"
  BOS_WORKSPACE: "{{CURRENT_WORKSPACE}}"

resource_config:
  memory_limit: "2GB"
  disk_limit: "1GB"
  network_access: "isolated"
  cpu_limit: "50%"

monitoring:
  health_check:
    enabled: true
    path: "--version"
    timeout: 10
    interval: 30

error_handling:
  retry_on_failures: true
  max_retry_attempts: 3
  circuit_breaker:
    enabled: true
    threshold: 5
    timeout: 60

legacy_config:
  capabilities: ["claude.code.implementation", "claude.code.review"]
```

这个统一架构设计实现了：

1. **向后兼容性** - 支持现有的Workers和Synapses配置
2. **统一抽象层** - 为不同类型的组件提供统一接口
3. **灵活配置** - 支持丰富的配置选项和高级功能
4. **能力系统** - 统一的能力声明和评分系统
5. **转换层** - 在新旧配置格式之间平滑过渡

这种设计允许现有的AI编码工具配置能够充分利用新架构的强大功能，同时保持与现有系统的兼容性。

## 6. Implementation Steps

1.  **Phase 1: Configuration Consolidation**
    *   Migrate all worker configs to `nucleus/Z-Spore/archetypes/synapses/unified/`.
    *   Create a conversion script (`bin/devtools/convert_configs.py`) to automate the process.
