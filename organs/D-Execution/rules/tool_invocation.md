---
Type: Rule
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L3
Domain: D-Execution
Constraint: '[!!] TOOL_INVOCATION_ENFORCEMENT'
Summary: '工具调用协议 - 定义安全工具调用的接口和约束'
---

# 🔧 工具调用规范
## 0. 形式化摘要 ≝

```logic
Execution ≡ Task_Orchestration + Agent_Lifecycle + Tool_Invocation
Symphony ≡ Anchoring + Scaffolding + Implementation + Polishing
Safety ≡ Membrane + Audit + Rollback
Authority ≡ nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
```



## 概述

本文档定义 D-Execution 域中工具调用的标准流程，包括工具发现、参数验证、调用执行、结果处理和错误恢复。

---

## 🎯 工具调用流程

### 1. 工具发现 (Tool Discovery)

**原型加载**:
```python
# 从 Z-Spore/archetypes/synapses/ 加载工具原型
tool_dispatcher = ToolDispatcher(archetype_dir="Z-Spore/archetypes/synapses/")
tool_dispatcher.load_archetypes()

# 查看可用工具
available_tools = tool_dispatcher.list_tools()
# ['docker', 'ollama', 'gh', 'cc-switch', 'antigravity', 'codexbar', 'kimi-cli']
```

**工具元数据**:
```yaml
id: docker
binary_path: /usr/local/bin/docker
description: "Docker 容器管理工具"
capabilities:
  - container.create
  - container.start
  - container.stop
  - container.remove
  - image.pull
  - image.build
actions:
  run_sandbox:
    command: "docker run --rm -v {{workspace}}:/workspace {{image}} {{cmd}}"
    params:
      workspace: {type: string, required: true}
      image: {type: string, required: true, default: "python:3.11"}
      cmd: {type: string, required: true}
    returns: {type: string, description: "命令输出"}
```

---

### 2. 参数验证 (Parameter Validation)

**验证规则**:
```python
def validate_params(action_spec: Dict, params: Dict) -> Tuple[bool, str]:
    """
    验证参数是否符合规范
    
    Returns:
        (is_valid, error_message)
    """
    # 1. 检查必需参数
    for param_name, param_spec in action_spec['params'].items():
        if param_spec.get('required', False) and param_name not in params:
            return False, f"Missing required parameter: {param_name}"
    
    # 2. 检查参数类型
    for param_name, param_value in params.items():
        if param_name not in action_spec['params']:
            return False, f"Unknown parameter: {param_name}"
        
        expected_type = action_spec['params'][param_name]['type']
        if not isinstance(param_value, eval(expected_type)):
            return False, f"Invalid type for {param_name}: expected {expected_type}"
    
    # 3. 应用默认值
    for param_name, param_spec in action_spec['params'].items():
        if param_name not in params and 'default' in param_spec:
            params[param_name] = param_spec['default']
    
    return True, ""
```

**示例**:
```python
# 正确的调用
params = {
    "workspace": "/tmp/sandbox",
    "image": "python:3.11",
    "cmd": "python test.py"
}
is_valid, error = validate_params(action_spec, params)
# (True, "")

# 错误的调用 - 缺少必需参数
params = {
    "image": "python:3.11"
}
is_valid, error = validate_params(action_spec, params)
# (False, "Missing required parameter: workspace")
```

---

### 3. 命令构建 (Command Construction)

**模板替换**:
```python
def build_command(template: str, params: Dict) -> str:
    """
    使用参数替换命令模板
    
    Template syntax:
        {{param_name}} - 必需参数
        {{param_name:default_value}} - 可选参数（带默认值）
    """
    import re
    
    def replace_param(match):
        param_name = match.group(1)
        if ':' in param_name:
            param_name, default_value = param_name.split(':', 1)
            return params.get(param_name, default_value)
        else:
            if param_name not in params:
                raise ValueError(f"Missing required parameter: {param_name}")
            return params[param_name]
    
    return re.sub(r'\{\{([^}]+)\}\}', replace_param, template)
```

**示例**:
```python
template = "docker run --rm -v {{workspace}}:/workspace {{image}} {{cmd}}"
params = {
    "workspace": "/tmp/sandbox",
    "image": "python:3.11",
    "cmd": "python test.py"
}
command = build_command(template, params)
# "docker run --rm -v /tmp/sandbox:/workspace python:3.11 python test.py"
```

---

### 4. 调用执行 (Invocation Execution)

**同步调用**:
```python
def call_tool_sync(tool_id: str, action: str, params: Dict) -> Dict[str, Any]:
    """
    同步调用工具（阻塞直到完成）
    
    Returns:
        {
            "success": bool,
            "output": str,
            "error": str,
            "exit_code": int,
            "duration": float  # 秒
        }
    """
    import subprocess
    import time
    
    # 1. 获取工具配置
    tool_spec = tool_dispatcher.get_tool(tool_id)
    action_spec = tool_spec['actions'][action]
    
    # 2. 验证参数
    is_valid, error = validate_params(action_spec, params)
    if not is_valid:
        return {"success": False, "error": error}
    
    # 3. 构建命令
    command = build_command(action_spec['command'], params)
    
    # 4. 执行命令
    start_time = time.time()
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=action_spec.get('timeout', 300)
        )
        duration = time.time() - start_time
        
        return {
            "success": result.returncode == 0,
            "output": result.stdout,
            "error": result.stderr,
            "exit_code": result.returncode,
            "duration": duration
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": "Command timeout",
            "exit_code": -1,
            "duration": time.time() - start_time
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "exit_code": -1,
            "duration": time.time() - start_time
        }
```

**异步调用**:
```python
async def call_tool_async(tool_id: str, action: str, params: Dict) -> Dict[str, Any]:
    """
    异步调用工具（非阻塞）
    
    Returns:
        {
            "task_id": str,
            "status": "PENDING" | "RUNNING" | "COMPLETED" | "FAILED"
        }
    """
    import asyncio
    
    # 1. 创建任务
    task_id = generate_task_id()
    
    # 2. 异步执行
    asyncio.create_task(execute_tool_task(task_id, tool_id, action, params))
    
    return {
        "task_id": task_id,
        "status": "PENDING"
    }

async def execute_tool_task(task_id: str, tool_id: str, action: str, params: Dict):
    """异步执行工具任务"""
    # 更新状态为 RUNNING
    update_task_status(task_id, "RUNNING")
    
    # 执行工具
    result = call_tool_sync(tool_id, action, params)
    
    # 更新状态为 COMPLETED 或 FAILED
    if result['success']:
        update_task_status(task_id, "COMPLETED", result=result)
    else:
        update_task_status(task_id, "FAILED", error=result['error'])
```

---

### 5. 结果处理 (Result Processing)

**结果解析**:
```python
def parse_result(output: str, parser_type: str) -> Any:
    """
    解析工具输出
    
    Supported parsers:
        - json: JSON 格式
        - yaml: YAML 格式
        - text: 纯文本
        - regex: 正则表达式提取
    """
    if parser_type == "json":
        import json
        return json.loads(output)
    
    elif parser_type == "yaml":
        import yaml
        return yaml.safe_load(output)
    
    elif parser_type == "text":
        return output.strip()
    
    elif parser_type == "regex":
        import re
        # 使用配置中的正则表达式
        pattern = action_spec.get('result_pattern')
        match = re.search(pattern, output)
        return match.group(1) if match else None
    
    else:
        raise ValueError(f"Unknown parser type: {parser_type}")
```

**结果缓存**:
```python
def cache_result(tool_id: str, action: str, params: Dict, result: Dict):
    """
    缓存工具调用结果（用于幂等操作）
    
    Cache key: hash(tool_id + action + params)
    Cache TTL: 配置中的 cache_ttl（默认 300 秒）
    """
    import hashlib
    import json
    
    # 生成缓存键
    cache_key = hashlib.sha256(
        json.dumps({
            "tool_id": tool_id,
            "action": action,
            "params": params
        }, sort_keys=True).encode()
    ).hexdigest()
    
    # 存储到缓存
    cache.set(cache_key, result, ttl=action_spec.get('cache_ttl', 300))

def get_cached_result(tool_id: str, action: str, params: Dict) -> Optional[Dict]:
    """获取缓存的结果"""
    import hashlib
    import json
    
    cache_key = hashlib.sha256(
        json.dumps({
            "tool_id": tool_id,
            "action": action,
            "params": params
        }, sort_keys=True).encode()
    ).hexdigest()
    
    return cache.get(cache_key)
```

---

### 6. 错误处理 (Error Handling)

**错误类型**:

| 错误类型 | 描述 | 恢复策略 |
|---------|------|---------|
| **参数错误** | 参数缺失或类型错误 | 返回错误信息，不重试 |
| **工具不存在** | 工具 ID 不存在 | 返回错误信息，不重试 |
| **命令超时** | 执行超时 | 重试 (最多 3 次) |
| **命令失败** | 非零退出码 | 根据 exit_code 决定是否重试 |
| **网络错误** | 网络连接失败 | 重试 (指数退避) |
| **权限错误** | 权限不足 | 返回错误信息，不重试 |

**重试策略**:
```python
def call_tool_with_retry(
    tool_id: str,
    action: str,
    params: Dict,
    max_retries: int = 3,
    backoff: str = "exponential"
) -> Dict[str, Any]:
    """
    带重试的工具调用
    
    Args:
        max_retries: 最大重试次数
        backoff: 退避策略 (linear, exponential)
    """
    import time
    
    for attempt in range(max_retries + 1):
        result = call_tool_sync(tool_id, action, params)
        
        # 成功或不可重试的错误
        if result['success'] or not is_retryable_error(result):
            return result
        
        # 最后一次尝试
        if attempt == max_retries:
            return result
        
        # 计算等待时间
        if backoff == "linear":
            wait_time = (attempt + 1) * 2
        elif backoff == "exponential":
            wait_time = 2 ** attempt
        else:
            wait_time = 1
        
        print(f"Retry {attempt + 1}/{max_retries} after {wait_time}s...")
        time.sleep(wait_time)
    
    return result

def is_retryable_error(result: Dict) -> bool:
    """判断错误是否可重试"""
    # 超时错误 - 可重试
    if "timeout" in result.get('error', '').lower():
        return True
    
    # 网络错误 - 可重试
    if "connection" in result.get('error', '').lower():
        return True
    
    # 临时错误 (exit_code 在 [124, 125, 126, 127]) - 可重试
    if result.get('exit_code') in [124, 125, 126, 127]:
        return True
    
    # 其他错误 - 不可重试
    return False
```

---

## 🔐 安全规范

### 参数注入防护

**危险字符过滤**:
```python
def sanitize_param(param: str) -> str:
    """
    清理参数，防止命令注入
    
    Dangerous characters: ; | & $ ` \ " ' < > ( ) { } [ ]
    """
    import re
    
    # 移除危险字符
    dangerous_chars = r'[;|&$`\\"\'<>(){}[\]]'
    sanitized = re.sub(dangerous_chars, '', param)
    
    return sanitized
```

**白名单验证**:
```python
def validate_param_whitelist(param_name: str, param_value: str, whitelist: List[str]) -> bool:
    """
    验证参数是否在白名单中
    
    Example:
        whitelist = ["python:3.11", "python:3.10", "node:18"]
        validate_param_whitelist("image", "python:3.11", whitelist)  # True
        validate_param_whitelist("image", "malicious:latest", whitelist)  # False
    """
    return param_value in whitelist
```

### 权限控制

**工具权限矩阵**:
```yaml
# Z-Spore/archetypes/synapses/docker.yaml
id: docker
permissions:
  required_roles: ["admin", "developer"]
  allowed_actions:
    admin: ["*"]  # 所有操作
    developer: ["run_sandbox", "image.pull"]  # 受限操作
  forbidden_params:
    - "--privileged"
    - "--cap-add"
    - "/var/run/docker.sock"
```

**权限检查**:
```python
def check_permission(user_role: str, tool_id: str, action: str, params: Dict) -> Tuple[bool, str]:
    """
    检查用户是否有权限调用工具
    
    Returns:
        (has_permission, error_message)
    """
    tool_spec = tool_dispatcher.get_tool(tool_id)
    permissions = tool_spec.get('permissions', {})
    
    # 1. 检查角色
    required_roles = permissions.get('required_roles', [])
    if user_role not in required_roles:
        return False, f"Role {user_role} not allowed for tool {tool_id}"
    
    # 2. 检查操作
    allowed_actions = permissions.get('allowed_actions', {}).get(user_role, [])
    if "*" not in allowed_actions and action not in allowed_actions:
        return False, f"Action {action} not allowed for role {user_role}"
    
    # 3. 检查禁止参数
    forbidden_params = permissions.get('forbidden_params', [])
    for param_value in params.values():
        if any(forbidden in str(param_value) for forbidden in forbidden_params):
            return False, f"Forbidden parameter detected"
    
    return True, ""
```

---

## 📊 监控和日志

### 调用日志

**日志格式**:
```json
{
    "timestamp": "2026-03-01T23:45:00Z",
    "tool_id": "docker",
    "action": "run_sandbox",
    "params": {
        "workspace": "/tmp/sandbox",
        "image": "python:3.11",
        "cmd": "python test.py"
    },
    "result": {
        "success": true,
        "exit_code": 0,
        "duration": 2.34
    },
    "caller": {
        "agent_id": "claude-code",
        "user_role": "developer"
    }
}
```

### 性能指标

| 指标 | 描述 | 目标值 |
|------|------|--------|
| **调用延迟** | 从调用到返回的时间 | <= 5s |
| **成功率** | 成功调用 / 总调用 | >= 95% |
| **重试率** | 重试调用 / 总调用 | <= 10% |
| **缓存命中率** | 缓存命中 / 总调用 | >= 30% |

---

## 🎯 使用示例

### 示例 1: 同步调用 Docker

```python
# 1. 调用工具
result = tool_dispatcher.call(
    tool_id="docker",
    action="run_sandbox",
    params={
        "workspace": "/tmp/sandbox",
        "image": "python:3.11",
        "cmd": "python test.py"
    }
)

# 2. 处理结果
if result['success']:
    print(f"Output: {result['output']}")
else:
    print(f"Error: {result['error']}")
```

### 示例 2: 异步调用 Ollama

```python
# 1. 异步调用
task = await tool_dispatcher.call_async(
    tool_id="ollama",
    action="generate",
    params={
        "model": "llama2",
        "prompt": "Explain quantum computing"
    }
)

# 2. 轮询状态
while True:
    status = tool_dispatcher.get_task_status(task['task_id'])
    if status['status'] in ['COMPLETED', 'FAILED']:
        break
    await asyncio.sleep(1)

# 3. 获取结果
if status['status'] == 'COMPLETED':
    print(f"Result: {status['result']}")
```

### 示例 3: 通过 BOS-URI 调用

```python
# 1. 通过 ExecutionCoordinator 调用
result = execution_coordinator.call(
    uri="bos://l3/execution/tool:docker:run_sandbox",
    params={
        "workspace": "/tmp/sandbox",
        "image": "python:3.11",
        "cmd": "python test.py"
    }
)

# 2. 处理结果
if result['success']:
    print(f"Output: {result['output']}")
```

---

## 📚 相关文档

- `D-Execution/rules/symphony_protocol.md` - Symphony 协议
- `D-Execution/rules/agent_lifecycle.md` - Agent 生命周期管理
- `Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md` - 全息拓扑路由公理

---

**[Kiro 签名]**  
Role: Protocol Designer  
Timestamp: 2026-03-01 23:55  
Version: 1.0.0  
Status: ACTIVE
