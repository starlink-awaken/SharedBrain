# Tool Registry & Tool Calling API Reference

<!-- domain: D-Execution | layer: L4 | status: active | updated: 2026-03-09 -->

> **Source**: `organs/D-Execution/organs/tool_registry.py`

The `ToolRegistry` subsystem provides a unified, model-agnostic interface for
registering, invoking, and converting callable tools across Anthropic, OpenAI,
and any other LLM provider that supports structured function/tool calling.

---

## Table of Contents

1. [Data Models](#1-data-models)
   - [ParameterSchema](#parameterschema)
   - [ToolSchema](#toolschema)
   - [ToolCall](#toolcall)
   - [ToolResult](#toolresult)
2. [ToolRegistry CRUD API](#2-toolregistry-crud-api)
3. [Format Conversion](#3-format-conversion)
   - [Anthropic Format](#anthropic-format-tool_use)
   - [OpenAI Format](#openai-format-function-calling)
4. [Invocation API](#4-invocation-api)
   - [Synchronous `invoke()`](#synchronous-invoke)
   - [Async `invoke_async()` with Timeout Protection](#async-invoke_async-with-timeout-protection)
5. [Complete Code Examples](#5-complete-code-examples)
   - [Example 1 — Anthropic Claude (sync)](#example-1--anthropic-claude-sync)
   - [Example 2 — OpenAI GPT (sync)](#example-2--openai-gpt-sync)
   - [Example 3 — Async Tool with Timeout](#example-3--async-tool-with-timeout)
   - [Example 4 — Batch `ToolCall.execute()`](#example-4--batch-toolcallexecute)
6. [Error Handling](#6-error-handling)
7. [Module-Level Singleton](#7-module-level-singleton)

---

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

---

### `ToolSchema`

Full schema definition for a single callable tool.

```python
@dataclass
class ToolSchema:
    name: str                          # Unique tool identifier
    description: str                   # What the tool does (LLM prompt context)
    parameters: list[ParameterSchema]  # Ordered parameter list (default: [])
```

**Key methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `to_anthropic_format()` | `dict` | Serialise to Anthropic `tool_use` format |
| `to_openai_format()` | `dict` | Serialise to OpenAI function calling format |

**Example:**

```python
from organs.D_Execution.organs.tool_registry import ToolSchema, ParameterSchema

schema = ToolSchema(
    name="search_knowledge_base",
    description="Search the internal knowledge base for relevant documents.",
    parameters=[
        ParameterSchema("query", "string", "The search query", required=True),
        ParameterSchema("limit", "integer", "Max results to return", required=False, default=5),
    ],
)
```

---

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

---

### `ToolResult`

Structured result of executing a `ToolCall`.

```python
@dataclass
class ToolResult:
    call_id: str          # Echoes ToolCall.call_id
    tool_name: str        # Echoes ToolCall.tool_name
    content: Any          # Return value from the handler (None on error)
    is_error: bool = False
    error_message: str = ""
```

**Method:**

```python
def to_dict(self) -> dict[str, Any]:
    """Serialise to plain dict (suitable for JSON encoding)."""
```

---

## 2. ToolRegistry CRUD API

```python
from organs.D_Execution.organs.tool_registry import ToolRegistry, ToolSchema, ParameterSchema

registry = ToolRegistry()
```

### Register a tool

```python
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

---

## 3. Format Conversion

The registry can export all registered tool schemas in provider-specific formats
for inclusion in LLM API requests.

### Anthropic Format (`tool_use`)

```python
tools_payload: list[dict] = registry.to_anthropic_tools()
```

**Produced structure per tool:**

```json
{
  "name": "search_knowledge_base",
  "description": "Search the internal knowledge base for relevant documents.",
  "input_schema": {
    "type": "object",
    "properties": {
      "query": {"type": "string", "description": "The search query"},
      "limit": {"type": "integer", "description": "Max results to return"}
    },
    "required": ["query"]
  }
}
```

### OpenAI Format (function calling)

```python
tools_payload: list[dict] = registry.to_openai_tools()
```

**Produced structure per tool:**

```json
{
  "type": "function",
  "function": {
    "name": "search_knowledge_base",
    "description": "Search the internal knowledge base for relevant documents.",
    "parameters": {
      "type": "object",
      "properties": {
        "query": {"type": "string", "description": "The search query"},
        "limit": {"type": "integer", "description": "Max results to return"}
      },
      "required": ["query"]
    }
  }
}
```

---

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

---

## 5. Complete Code Examples

### Example 1 — Anthropic Claude (sync)

```python
import anthropic
from organs.D_Execution.organs.tool_registry import (
    ToolRegistry, ToolSchema, ParameterSchema, ToolCall,
)

# --- Build registry ---
registry = ToolRegistry()
registry.register_function(
    name="get_weather",
    description="Get current weather for a city.",
    handler=lambda city: {"city": city, "temp_c": 18, "condition": "cloudy"},
    parameters=[ParameterSchema("city", "string", "City name", required=True)],
)

client = anthropic.Anthropic()

# --- First LLM call with tools ---
response = client.messages.create(
    model="claude-opus-4-5",
    max_tokens=1024,
    tools=registry.to_anthropic_tools(),
    messages=[{"role": "user", "content": "What's the weather in Tokyo?"}],
)

# --- Handle tool_use response ---
for block in response.content:
    if block.type == "tool_use":
        call = ToolCall(
            tool_name=block.name,
            arguments=block.input,
            call_id=block.id,
        )
        result = call.execute(registry)
        print(f"Tool result: {result.content}")  # {"city": "Tokyo", ...}
```

---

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

---

### Example 3 — Async Tool with Timeout

```python
import asyncio
from organs.D_Execution.organs.tool_registry import (
    ToolRegistry, ParameterSchema, ToolCall,
)

registry = ToolRegistry()

async def slow_db_query(table: str) -> list[dict]:
    await asyncio.sleep(2)  # simulate latency
    return [{"row": 1}]

registry.register_function(
    name="query_db",
    description="Run a read-only database query.",
    handler=slow_db_query,
    parameters=[ParameterSchema("table", "string", "Table name", required=True)],
)

async def main() -> None:
    # Normal call — completes within timeout
    result = await registry.invoke_async("query_db", {"table": "users"}, timeout=5.0)
    assert not result.is_error
    print(result.content)  # [{"row": 1}]

    # Tight timeout — triggers TimeoutError path
    result = await registry.invoke_async("query_db", {"table": "users"}, timeout=0.1)
    assert result.is_error
    assert "timed out" in result.error_message

asyncio.run(main())
```

---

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

---

## 6. Error Handling

All errors are returned as `ToolResult` objects — the registry **never raises**.

| Scenario | `is_error` | `error_message` |
|----------|-----------|-----------------|
| Tool not registered | `True` | `"Tool '{name}' not found in registry"` |
| Wrong argument types | `True` | `TypeError` message string |
| Handler exception | `True` | Exception message string |
| Async timeout | `True` | `"Tool '{name}' execution timed out after {N}s"` |
| Success | `False` | `""` |

**Pattern for safe consumption:**

```python
result = registry.invoke("my_tool", args)
if result.is_error:
    logger.error("Tool %s failed: %s", result.tool_name, result.error_message)
    # Handle gracefully
else:
    process(result.content)
```

---

## 7. Module-Level Singleton

`tool_registry.py` exports a module-level singleton for convenience:

```python
from organs.D_Execution.organs.tool_registry import Registry  # ToolRegistry instance
```

Use the singleton for application-wide shared tool registration.  For test
isolation, always instantiate `ToolRegistry()` locally.

---

*Last updated: 2026-03-09 | Authority: organs/D-Execution/AGENTS.md*
