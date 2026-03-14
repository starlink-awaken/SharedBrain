---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L4
Summary: API reference for tool registration, schema definition, and model-agnostic tool calling.
Tags:
- api
- tool-calling
- registry
- execution
---

## 0. 形式化摘要 ≝

```logic
Document(ToolRegistryAPI) :
    Define(Goal)    : 解释 ToolRegistry 的数据模型、注册流程与调用契约
    Define(Scope)   : schema、tool call payload、provider conversion 与注册示例
□ (Tool_API_Clear ↔ Developers_can_register_and_invoke_tools_consistently)
Constraint: "[!!] Tool-calling examples must stay model-agnostic and contract-focused"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及工具注册、schema 设计或 LLM tool calling 适配时优先使用本页。
>
> **使用时机**:
> 1. 为 agent 增加新工具时
> 2. 解释 ToolRegistry / ToolSchema 契约时
>
> **禁止行为**:
> - 不要把 provider-specific 细节写成通用契约

# Tool Registry & Tool Calling API Reference

<!-- domain: D-Execution | layer: L4 | status: active | updated: 2026-03-09 -->

> **Source**: `organs/D-Execution/organs/tool_registry.py`

The `ToolRegistry` subsystem provides a unified, model-agnostic interface for
registering, invoking, and converting callable tools across Anthropic, OpenAI,
and any other LLM provider that supports structured function/tool calling.
## 1. Data Models

### `ParameterSchema`

Defines a single parameter accepted by a tool.

```python
@dataclass
class ParameterSchema:
    name: str            # Parameter name (used as kwarg key)
    type: str            # JSON Schema type: "string" | "integer" | "boolean" | "array" | "object"
    description: str     # Human-readable description (sent to LLM)
    required: bool = True
    enum: list[str] | None = None   # Restrict to allowed values
    default: Any = None             # Default value (not enforced by registry)
```

**Example:**

```python
from organs.D_Execution.organs.tool_registry import ParameterSchema

param = ParameterSchema(
    name="query",
    type="string",
    description="The search query to execute",
    required=True,
)

env_param = ParameterSchema(
    name="environment",
    type="string",
    description="Target deployment environment",
    required=False,
    enum=["development", "staging", "production"],
    default="development",
)
```
### `ToolCall`

Represents a tool invocation request received from an LLM.

```python
@dataclass
class ToolCall:
    tool_name: str              # Name of the tool to invoke
    arguments: dict[str, Any]   # Keyword arguments to pass to the handler
    call_id: str = ""           # Provider-specific call ID (e.g., Anthropic tool_use id)
```

**Method:**

```python
def execute(self, registry: ToolRegistry) -> ToolResult:
    """Execute this tool call via the registry."""
```
## 2. ToolRegistry CRUD API

```python
from organs.D_Execution.organs.tool_registry import ToolRegistry, ToolSchema, ParameterSchema

registry = ToolRegistry()
```

### Register a tool

```python
# Full registration with pre-built schema
registry.register(schema: ToolSchema, handler: Callable[..., Any]) -> None

# Convenience registration (builds ToolSchema internally)
registry.register_function(
    name: str,
    description: str,
    handler: Callable[..., Any],
    parameters: list[ParameterSchema] | None = None,
) -> None
```

### Unregister a tool

```python
removed: bool = registry.unregister(name: str)
# Returns True if found and removed, False if not present
```

### Introspect the registry

```python
names: list[str]          = registry.list_tools()
schema: ToolSchema | None = registry.get_schema(name: str)
schemas: list[ToolSchema] = registry.get_all_schemas()

len(registry)      # int — number of registered tools
"my_tool" in registry  # bool — membership test
```
## 4. Invocation API

### Synchronous `invoke()`

```python
result: ToolResult = registry.invoke(
    name: str,
    arguments: dict[str, Any],
    call_id: str = "",
) -> ToolResult
```

- Returns `ToolResult(is_error=True)` if:
  - Tool name not found in registry
  - Handler raises `TypeError` (wrong arguments)
  - Handler raises any other exception

### Async `invoke_async()` with Timeout Protection

```python
result: ToolResult = await registry.invoke_async(
    name: str,
    arguments: dict[str, Any],
    timeout: float = 30.0,   # seconds — default 30 s
    call_id: str = "",
) -> ToolResult
```

**Behaviour:**
- Supports both regular (`def`) and async (`async def`) handlers
- Wraps async handlers with `asyncio.wait_for(..., timeout=timeout)`
- A `TimeoutError` is caught and returned as `ToolResult(is_error=True, error_message="... timed out after Xs")`
- Any other exception is also caught and returned as `is_error=True`
- Non-async handlers are called synchronously (no `asyncio.run_in_executor` overhead)

**Setting a custom timeout:**

```python
# Tight SLA — 5 second limit
result = await registry.invoke_async("slow_tool", {"arg": "val"}, timeout=5.0)
if result.is_error:
    print(result.error_message)  # "Tool 'slow_tool' execution timed out after 5.0s"
```
### Example 2 — OpenAI GPT (sync)

```python
from openai import OpenAI
from organs.D_Execution.organs.tool_registry import (
    ToolRegistry, ParameterSchema, ToolCall,
)

registry = ToolRegistry()
registry.register_function(
    name="lookup_order",
    description="Look up an order by ID.",
    handler=lambda order_id: {"order_id": order_id, "status": "shipped"},
    parameters=[ParameterSchema("order_id", "string", "Order identifier", required=True)],
)

client = OpenAI()

response = client.chat.completions.create(
    model="gpt-4o",
    tools=registry.to_openai_tools(),
    messages=[{"role": "user", "content": "Check order ORD-9912"}],
)

msg = response.choices[0].message
if msg.tool_calls:
    for tc in msg.tool_calls:
        import json
        call = ToolCall(
            tool_name=tc.function.name,
            arguments=json.loads(tc.function.arguments),
            call_id=tc.id,
        )
        result = call.execute(registry)
        print(result.content)  # {"order_id": "ORD-9912", "status": "shipped"}
```
### Example 4 — Batch `ToolCall.execute()`

```python
from organs.D_Execution.organs.tool_registry import ToolRegistry, ToolCall

registry = ToolRegistry()
registry.register_function(
    name="add",
    description="Add two numbers.",
    handler=lambda a, b: a + b,
)

# Simulate LLM returning multiple tool calls
tool_calls = [
    ToolCall("add", {"a": 1, "b": 2}, call_id="c1"),
    ToolCall("add", {"a": 10, "b": 20}, call_id="c2"),
    ToolCall("unknown_tool", {}, call_id="c3"),   # not registered
]

results = [tc.execute(registry) for tc in tool_calls]

for r in results:
    if r.is_error:
        print(f"[ERROR] {r.call_id}: {r.error_message}")
    else:
        print(f"[OK]    {r.call_id}: {r.content}")

# Output:
# [OK]    c1: 3
# [OK]    c2: 30
# [ERROR] c3: Tool 'unknown_tool' not found in registry
```
## 7. Module-Level Singleton

`tool_registry.py` exports a module-level singleton for convenience:

```python
from organs.D_Execution.organs.tool_registry import Registry  # ToolRegistry instance
```

Use the singleton for application-wide shared tool registration.  For test
isolation, always instantiate `ToolRegistry()` locally.

---

*Last updated: 2026-03-09 | Authority: organs/D-Execution/AGENTS.md*
