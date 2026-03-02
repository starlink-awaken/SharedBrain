# SharedBrain 开发者指南

> **版本**: 2.0.0 | **更新日期**: 2026-03-02 | **面向**: 开发者

## 概述

本指南帮助开发者理解如何参与 SharedBrain 的开发、扩展和维护。

## 开发环境搭建

### 前置要求

```bash
# 系统要求
- Python 3.9+
- Git
- 4GB+ RAM
- 2GB+ 磁盘空间

# 推荐工具
- VS Code / PyCharm
- Docker
- Ollama (本地 LLM)
```

### 克隆和安装

```bash
# 克隆仓库
git clone <repository-url> SharedBrain
cd SharedBrain

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt  # 开发依赖

# 运行自举
python3 nucleus/Z-Spore/bootstrap.py

# 验证安装
python3 -m pytest tests/
```

## 项目结构

### 目录组织

```
SharedBrain/
├── nucleus/                # 核心层
│   ├── Z-Spore/           # 生命种子
│   │   ├── dna/           # DNA 公理
│   │   ├── archetypes/    # 原型库
│   │   └── engine/        # 核心引擎
│   ├── Z-Core/            # 绝对集权
│   │   ├── L0-Genome/     # 天道层
│   │   ├── L1-Intent/     # 愿景层
│   │   └── L2-Law/        # 治理层
│   └── Z-Microkernel/     # 微内核
│       ├── syscall_gateway.py
│       ├── cognitive_bus.py
│       └── task_orchestrator.py
├── organs/                # 功能域
│   ├── D-Execution/       # 执行域
│   ├── D-Economy/         # 经济域
│   ├── D-Memory/          # 记忆域
│   ├── D-Immunity/        # 免疫域
│   ├── D-Genesis/         # 萌发域
│   └── D-Excretion/       # 排泄域
├── lib/                   # 公共库
├── tests/                 # 测试
├── docs/                  # 文档
└── trash/                 # 回收站
```

### 模块依赖

```
Z-Spore (DNA + 原型库)
    ↓
Z-Core (公理 + 意图 + 法律)
    ↓
Z-Microkernel (调度 + 路由 + 协同)
    ↓
D-Domains (功能域实现)
```

## 编码规范

### Python 风格

遵循 PEP 8，但有以下特殊约定：

```python
# 1. 类名使用 PascalCase
class WorkerAgent:
    pass

# 2. 函数和变量使用 snake_case
def execute_task(task_id: str) -> dict:
    worker_id = get_worker_id()
    return {}

# 3. 常量使用 UPPER_CASE
MAX_WORKERS = 20
DEFAULT_EU_COST = 10

# 4. 私有成员使用下划线前缀
class Agent:
    def __init__(self):
        self._internal_state = {}
    
    def _private_method(self):
        pass

# 5. 类型注解
def process_data(
    input_data: dict,
    options: Optional[dict] = None
) -> Tuple[bool, str]:
    pass
```

### 文档字符串

```python
def execute_task(
    worker_id: str,
    task_name: str,
    params: dict
) -> dict:
    """
    执行指定的任务。
    
    Args:
        worker_id: Worker 的唯一标识符，格式为 @Worker-XXX
        task_name: 任务名称
        params: 任务参数字典
    
    Returns:
        包含执行结果的字典：
        {
            'status': 'success' | 'failed',
            'output': 任务输出,
            'eu_consumed': 消耗的 EU,
            'duration': 执行时长（秒）
        }
    
    Raises:
        WorkerNotFoundError: Worker 不存在
        InsufficientEUError: EU 余额不足
        TaskExecutionError: 任务执行失败
    
    Example:
        >>> result = execute_task(
        ...     worker_id="@Worker-CLI",
        ...     task_name="analyze_code",
        ...     params={"file": "main.py"}
        ... )
        >>> print(result['status'])
        'success'
    """
    pass
```

### 错误处理

```python
# 1. 使用自定义异常
class SharedBrainError(Exception):
    """基础异常类"""
    pass

class WorkerNotFoundError(SharedBrainError):
    """Worker 不存在"""
    pass

class InsufficientEUError(SharedBrainError):
    """EU 余额不足"""
    pass

# 2. 显式处理错误
def execute_task(worker_id: str, task_name: str, params: dict) -> dict:
    try:
        worker = get_worker(worker_id)
        if worker is None:
            raise WorkerNotFoundError(f"Worker {worker_id} not found")
        
        eu_cost = calculate_eu_cost(task_name)
        if not has_sufficient_eu(worker_id, eu_cost):
            raise InsufficientEUError(
                f"Insufficient EU. Required: {eu_cost}, "
                f"Available: {get_balance(worker_id)}"
            )
        
        result = worker.execute(task_name, params)
        return result
    
    except WorkerNotFoundError as e:
        logger.error(f"Worker error: {e}")
        raise
    except InsufficientEUError as e:
        logger.warning(f"EU error: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        raise TaskExecutionError(f"Task execution failed: {e}")

# 3. 记录上下文
import logging

logger = logging.getLogger(__name__)

def process_data(data: dict):
    logger.info(f"Processing data: {data.get('id')}")
    try:
        result = do_processing(data)
        logger.info(f"Processing completed: {result['status']}")
        return result
    except Exception as e:
        logger.error(
            f"Processing failed for data {data.get('id')}: {e}",
            exc_info=True,
            extra={'data_id': data.get('id')}
        )
        raise
```

## 核心概念

### Membrane Protocol (细胞膜协议)

每个组件都应该定义 Membrane：

```python
"""
---
Type: Worker
Status: ACTIVE
Layer: L3
Class: Agent
Owner: '@Prime'
Membrane:
  Protocol: Worker_Contract_v1
  Interfaces:
  - name: execute
    desc: 执行任务的主接口
  - name: status
    desc: 查询 Worker 状态
  Constraints:
  - trigger: ON_EXECUTE
    action: check_eu_balance
    desc: 执行前检查 EU 余额
  - trigger: ON_ERROR
    action: log_and_notify
    desc: 错误时记录并通知
Summary: CLI 智能体，负责命令行工具的调用和管理
Tags:
- worker
- cli
- agent
---
"""

class WorkerCLI:
    def execute(self, task_name: str, params: dict) -> dict:
        """执行任务的主接口"""
        pass
    
    def status(self) -> dict:
        """查询 Worker 状态"""
        pass
```

### BOS-URI 实现

```python
from typing import Any, Optional
import re

class BOSRouter:
    """BOS-URI 路由器"""
    
    URI_PATTERN = re.compile(
        r'^bos://(?P<domain>\w+)/(?P<resource>[\w-]+)(?:/(?P<action>\w+))?$'
    )
    
    def __init__(self):
        self._handlers = {}
    
    def register(
        self,
        domain: str,
        resource: str,
        action: str,
        handler: callable
    ):
        """注册 URI 处理器"""
        key = f"{domain}/{resource}/{action}"
        self._handlers[key] = handler
    
    def call(self, uri: str, params: Optional[dict] = None) -> Any:
        """调用 BOS-URI"""
        match = self.URI_PATTERN.match(uri)
        if not match:
            raise ValueError(f"Invalid BOS-URI: {uri}")
        
        domain = match.group('domain')
        resource = match.group('resource')
        action = match.group('action') or 'default'
        
        key = f"{domain}/{resource}/{action}"
        handler = self._handlers.get(key)
        
        if handler is None:
            raise ValueError(f"No handler for URI: {uri}")
        
        return handler(params or {})

# 使用示例
router = BOSRouter()

# 注册处理器
def handle_execution_status(params: dict) -> dict:
    return {"status": "running", "workers": 5}

router.register("execution", "status", "default", handle_execution_status)

# 调用
result = router.call("bos://execution/status")
```

### Symphony Protocol 实现

```python
from enum import Enum
from typing import List, Dict, Any

class SymphonyPhase(Enum):
    ANCHORING = "anchoring"
    SCAFFOLDING = "scaffolding"
    IMPLEMENTATION = "implementation"
    POLISHING = "polishing"

class SymphonyOrchestrator:
    """Symphony 协同编排器"""
    
    def __init__(self):
        self.current_phase = None
        self.workers = []
        self.context = {}
    
    def orchestrate(self, task: dict) -> dict:
        """编排任务执行"""
        try:
            # Phase 1: Anchoring
            self.current_phase = SymphonyPhase.ANCHORING
            self._anchor_task(task)
            
            # Phase 2: Scaffolding
            self.current_phase = SymphonyPhase.SCAFFOLDING
            subtasks = self._scaffold_task(task)
            
            # Phase 3: Implementation
            self.current_phase = SymphonyPhase.IMPLEMENTATION
            results = self._implement_tasks(subtasks)
            
            # Phase 4: Polishing
            self.current_phase = SymphonyPhase.POLISHING
            final_result = self._polish_results(results)
            
            return final_result
        
        except Exception as e:
            logger.error(f"Symphony orchestration failed: {e}")
            raise
    
    def _anchor_task(self, task: dict):
        """锚定阶段：理解任务"""
        logger.info(f"[Symphony] Phase 1: Anchoring task {task['id']}")
        # 分析任务需求
        # 识别所需资源
        # 建立共识
        pass
    
    def _scaffold_task(self, task: dict) -> List[dict]:
        """脚手架阶段：分解任务"""
        logger.info(f"[Symphony] Phase 2: Scaffolding task {task['id']}")
        # 任务分解
        # 资源分配
        # 建立依赖关系
        return []
    
    def _implement_tasks(self, subtasks: List[dict]) -> List[dict]:
        """实现阶段：执行任务"""
        logger.info(f"[Symphony] Phase 3: Implementation")
        # 并行执行
        # 实时协调
        # 处理异常
        return []
    
    def _polish_results(self, results: List[dict]) -> dict:
        """打磨阶段：优化结果"""
        logger.info(f"[Symphony] Phase 4: Polishing")
        # 质量检查
        # 结果整合
        # 经验沉淀
        return {}
```

## 开发新功能

### 创建新 Worker

1. **定义原型**

在 `nucleus/Z-Spore/archetypes/workers/` 创建配置：

```yaml
# my_workers.yaml
workers:
  - id: "@Worker-MyAgent"
    type: "custom_agent"
    description: "我的自定义 Agent"
    capabilities:
      - "custom_task_1"
      - "custom_task_2"
    eu_cost_per_task: 15
    config:
      max_retries: 3
      timeout: 300
```

2. **实现 Worker**

在 `organs/D-Execution/organs/workers/` 创建实现：

```python
# my_agent.py
from organs.D_Execution.base import BaseWorker

class MyAgent(BaseWorker):
    """我的自定义 Agent"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.worker_id = "@Worker-MyAgent"
    
    def execute(self, task_name: str, params: dict) -> dict:
        """执行任务"""
        if task_name == "custom_task_1":
            return self._handle_task_1(params)
        elif task_name == "custom_task_2":
            return self._handle_task_2(params)
        else:
            raise ValueError(f"Unknown task: {task_name}")
    
    def _handle_task_1(self, params: dict) -> dict:
        """处理任务 1"""
        # 实现逻辑
        return {
            "status": "success",
            "output": "Task 1 completed"
        }
    
    def _handle_task_2(self, params: dict) -> dict:
        """处理任务 2"""
        # 实现逻辑
        return {
            "status": "success",
            "output": "Task 2 completed"
        }
    
    def status(self) -> dict:
        """查询状态"""
        return {
            "worker_id": self.worker_id,
            "status": "active",
            "capabilities": ["custom_task_1", "custom_task_2"]
        }
```

3. **注册 Worker**

在 `organs/D-Execution/organs/agent_manager.py` 注册：

```python
from organs.D_Execution.organs.workers.my_agent import MyAgent

class AgentManager:
    def __init__(self):
        self._workers = {}
        self._register_workers()
    
    def _register_workers(self):
        # 注册自定义 Worker
        config = load_worker_config("@Worker-MyAgent")
        self._workers["@Worker-MyAgent"] = MyAgent(config)
```

4. **编写测试**

在 `tests/organs/D_Execution/` 创建测试：

```python
# test_my_agent.py
import pytest
from organs.D_Execution.organs.workers.my_agent import MyAgent

def test_my_agent_task_1():
    """测试任务 1"""
    agent = MyAgent({})
    result = agent.execute("custom_task_1", {})
    assert result["status"] == "success"

def test_my_agent_task_2():
    """测试任务 2"""
    agent = MyAgent({})
    result = agent.execute("custom_task_2", {})
    assert result["status"] == "success"

def test_my_agent_unknown_task():
    """测试未知任务"""
    agent = MyAgent({})
    with pytest.raises(ValueError):
        agent.execute("unknown_task", {})
```

### 创建新 Tool

类似 Worker，但更简单：

```yaml
# nucleus/Z-Spore/archetypes/synapses/my_tools.yaml
tools:
  - id: "mytool"
    command: "mytool"
    description: "我的自定义工具"
    capabilities:
      - "data_processing"
    eu_cost_per_call: 5
```

### 扩展功能域

在现有功能域中添加新功能：

```python
# organs/D-Memory/organs/semantic_search.py
class SemanticSearch:
    """语义搜索功能"""
    
    def search(self, query: str, limit: int = 10) -> List[dict]:
        """语义搜索"""
        # 实现语义搜索逻辑
        pass
```

## 测试

### 单元测试

```python
# tests/test_worker.py
import pytest
from organs.D_Execution import execute_task

def test_execute_task_success():
    """测试任务执行成功"""
    result = execute_task(
        worker_id="@Worker-CLI",
        task_name="test_task",
        params={}
    )
    assert result["status"] == "success"

def test_execute_task_worker_not_found():
    """测试 Worker 不存在"""
    with pytest.raises(WorkerNotFoundError):
        execute_task(
            worker_id="@Worker-NonExistent",
            task_name="test_task",
            params={}
        )
```

### 集成测试

```python
# tests/integration/test_symphony.py
def test_symphony_orchestration():
    """测试 Symphony 协同"""
    task = {
        "id": "task_001",
        "type": "complex_analysis",
        "params": {"target": "project"}
    }
    
    orchestrator = SymphonyOrchestrator()
    result = orchestrator.orchestrate(task)
    
    assert result["status"] == "success"
    assert "output" in result
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_worker.py

# 运行并查看覆盖率
pytest --cov=organs --cov-report=html

# 运行集成测试
pytest tests/integration/
```

## 提交代码

### Git 工作流

```bash
# 1. 创建功能分支
git checkout -b feature/my-new-feature

# 2. 开发和提交
git add .
git commit -m "feat: add new worker for custom tasks"

# 3. 推送分支
git push origin feature/my-new-feature

# 4. 创建 Pull Request
```

### Commit 规范

```
<type>(<scope>): <subject>

<body>

<footer>
```

类型：
- `feat`: 新功能
- `fix`: 修复 bug
- `docs`: 文档更新
- `style`: 代码格式
- `refactor`: 重构
- `test`: 测试
- `chore`: 构建/工具

示例：
```
feat(execution): add new worker for code analysis

- Implement CodeAnalyzer worker
- Add support for multiple languages
- Include unit tests

Closes #123
```

## RFC 提案流程

详见 [RFC 提案流程](./42-RFC提案流程.md)

## 获取帮助

- **文档**: [文档导航](./00-文档导航.md)
- **API**: [API 参考](./24-API参考.md)
- **社区**: 加入开发者社区
- **支持**: 联系 @Prime

---

**下一步**:
- 学习 [扩展开发](./41-扩展开发.md)
- 了解 [RFC 提案流程](./42-RFC提案流程.md)
- 查看 [代码规范](./43-代码规范.md)
