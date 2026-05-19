from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Tool Registry ≡ Test
# 内涵 ≝ {Test, Tool, Registry}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestToolRegistry)}
# 功能 ⊢ {Test_Tool, Tool_Registry, Registry_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# version: 1.0.0
# owner: bos-core
# summary: "18+ unit tests for ToolCall/ToolSchema/ToolRegistry abstraction (AGENT-02)"
# authority: organs/D-Execution/AGENTS.md
# created: "2026-01-01"
# ---
"""
Tests for organs.D_Execution.organs.tool_registry (AGENT-02 ToolRegistry abstraction).

Coverage:
  - ToolRegistry empty init, register, list_tools, get_schema
  - invoke success, missing tool, handler exception, wrong args
  - ToolCall.execute delegation
  - ToolResult.to_dict structure
  - ToolSchema.to_anthropic_format / to_openai_format
  - registry.to_anthropic_tools / to_openai_tools aggregation
  - unregister, __contains__, __len__
  - ParameterSchema required/enum fields
  - register_function convenience method
"""


from organs.D_Execution.organs.tool_registry import (
    ParameterSchema,
    ToolCall,
    ToolRegistry,
    ToolResult,
    ToolSchema,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_schema(name: str = "my_tool") -> ToolSchema:
    return ToolSchema(
        name=name,
        description="A test tool",
        parameters=[
            ParameterSchema(name="x", type="integer", description="An integer input"),
        ],
    )


def _add_handler(x: int) -> int:
    return x + 1


# ---------------------------------------------------------------------------
# 1. Empty initialization
# ---------------------------------------------------------------------------


def test_empty_registry_len_zero() -> None:
    reg = ToolRegistry()
    assert len(reg) == 0


def test_empty_registry_list_tools_empty() -> None:
    reg = ToolRegistry()
    assert reg.list_tools() == []


# ---------------------------------------------------------------------------
# 2. Register & basic retrieval
# ---------------------------------------------------------------------------


def test_register_increases_len() -> None:
    reg = ToolRegistry()
    reg.register(_make_schema(), _add_handler)
    assert len(reg) == 1


def test_list_tools_returns_names() -> None:
    reg = ToolRegistry()
    reg.register(_make_schema("tool_a"), _add_handler)
    reg.register(_make_schema("tool_b"), _add_handler)
    assert sorted(reg.list_tools()) == ["tool_a", "tool_b"]


def test_get_schema_returns_schema() -> None:
    reg = ToolRegistry()
    schema = _make_schema()
    reg.register(schema, _add_handler)
    result = reg.get_schema("my_tool")
    assert result is schema


def test_get_schema_missing_returns_none() -> None:
    reg = ToolRegistry()
    assert reg.get_schema("no_such_tool") is None


def test_contains_registered_tool() -> None:
    reg = ToolRegistry()
    reg.register(_make_schema("ping"), lambda: "pong")
    assert "ping" in reg


def test_not_contains_unregistered() -> None:
    reg = ToolRegistry()
    assert "ghost" not in reg


# ---------------------------------------------------------------------------
# 3. Invoke — success
# ---------------------------------------------------------------------------


def test_invoke_success_returns_result() -> None:
    reg = ToolRegistry()
    reg.register(_make_schema(), _add_handler)
    res = reg.invoke("my_tool", {"x": 5})
    assert res.is_error is False
    assert res.content == 6
    assert res.tool_name == "my_tool"


def test_invoke_passes_call_id() -> None:
    reg = ToolRegistry()
    reg.register(_make_schema(), _add_handler)
    res = reg.invoke("my_tool", {"x": 1}, call_id="abc-123")
    assert res.call_id == "abc-123"


# ---------------------------------------------------------------------------
# 4. Invoke — error cases
# ---------------------------------------------------------------------------


def test_invoke_missing_tool_is_error() -> None:
    reg = ToolRegistry()
    res = reg.invoke("no_such_tool", {})
    assert res.is_error is True
    assert "not found" in res.error_message
    assert res.content is None


def test_invoke_handler_exception_is_error() -> None:
    def boom(**kwargs: object) -> None:
        raise RuntimeError("exploded")

    reg = ToolRegistry()
    reg.register(ToolSchema("boom_tool", "explodes"), boom)
    res = reg.invoke("boom_tool", {})
    assert res.is_error is True
    assert "exploded" in res.error_message


def test_invoke_wrong_args_is_error() -> None:
    def strict(required_arg: str) -> str:
        return required_arg

    reg = ToolRegistry()
    reg.register(ToolSchema("strict_tool", "needs an arg"), strict)
    # Call with wrong kwarg name → TypeError
    res = reg.invoke("strict_tool", {"wrong_key": "value"})
    assert res.is_error is True
    assert res.error_message != ""


# ---------------------------------------------------------------------------
# 5. ToolCall.execute delegation
# ---------------------------------------------------------------------------


def test_toolcall_execute_delegates_to_registry() -> None:
    reg = ToolRegistry()
    reg.register(_make_schema(), _add_handler)
    call = ToolCall(tool_name="my_tool", arguments={"x": 10}, call_id="cid-1")
    res = call.execute(reg)
    assert res.content == 11
    assert res.call_id == "cid-1"


# ---------------------------------------------------------------------------
# 6. ToolResult.to_dict
# ---------------------------------------------------------------------------


def test_toolresult_to_dict_structure() -> None:
    res = ToolResult(call_id="id1", tool_name="t", content=42)
    d = res.to_dict()
    assert d == {
        "call_id": "id1",
        "tool_name": "t",
        "content": 42,
        "is_error": False,
        "error_message": "",
    }


def test_toolresult_to_dict_error_fields() -> None:
    res = ToolResult(
        call_id="id2", tool_name="t2", content=None, is_error=True, error_message="oops"
    )
    d = res.to_dict()
    assert d["is_error"] is True
    assert d["error_message"] == "oops"


# ---------------------------------------------------------------------------
# 7. ToolSchema format converters
# ---------------------------------------------------------------------------


def test_to_anthropic_format_structure() -> None:
    schema = ToolSchema(
        name="search",
        description="Search docs",
        parameters=[
            ParameterSchema(name="query", type="string", description="search query"),
            ParameterSchema(
                name="limit", type="integer", description="max results", required=False
            ),
        ],
    )
    fmt = schema.to_anthropic_format()
    assert fmt["name"] == "search"
    assert fmt["description"] == "Search docs"
    assert "input_schema" in fmt
    assert fmt["input_schema"]["type"] == "object"
    assert "query" in fmt["input_schema"]["properties"]
    assert "query" in fmt["input_schema"]["required"]
    assert "limit" not in fmt["input_schema"]["required"]


def test_to_anthropic_format_enum() -> None:
    schema = ToolSchema(
        name="sort",
        description="Sort order",
        parameters=[
            ParameterSchema(name="order", type="string", description="order", enum=["asc", "desc"]),
        ],
    )
    fmt = schema.to_anthropic_format()
    assert fmt["input_schema"]["properties"]["order"]["enum"] == ["asc", "desc"]


def test_to_openai_format_structure() -> None:
    schema = ToolSchema(
        name="calc",
        description="Calculate",
        parameters=[
            ParameterSchema(name="expr", type="string", description="expression"),
        ],
    )
    fmt = schema.to_openai_format()
    assert fmt["type"] == "function"
    assert fmt["function"]["name"] == "calc"
    assert "parameters" in fmt["function"]
    assert fmt["function"]["parameters"]["type"] == "object"
    assert "expr" in fmt["function"]["parameters"]["properties"]
    assert "expr" in fmt["function"]["parameters"]["required"]


# ---------------------------------------------------------------------------
# 8. Registry aggregation helpers
# ---------------------------------------------------------------------------


def test_to_anthropic_tools_aggregation() -> None:
    reg = ToolRegistry()
    reg.register(_make_schema("t1"), _add_handler)
    reg.register(_make_schema("t2"), _add_handler)
    tools = reg.to_anthropic_tools()
    assert len(tools) == 2
    names = {t["name"] for t in tools}
    assert names == {"t1", "t2"}


def test_to_openai_tools_aggregation() -> None:
    reg = ToolRegistry()
    reg.register(_make_schema("t1"), _add_handler)
    reg.register(_make_schema("t2"), _add_handler)
    tools = reg.to_openai_tools()
    assert len(tools) == 2
    assert all(t["type"] == "function" for t in tools)


# ---------------------------------------------------------------------------
# 9. Unregister
# ---------------------------------------------------------------------------


def test_unregister_returns_true_and_removes() -> None:
    reg = ToolRegistry()
    reg.register(_make_schema(), _add_handler)
    assert reg.unregister("my_tool") is True
    assert "my_tool" not in reg
    assert len(reg) == 0


def test_unregister_missing_returns_false() -> None:
    reg = ToolRegistry()
    assert reg.unregister("ghost") is False


# ---------------------------------------------------------------------------
# 10. ParameterSchema fields
# ---------------------------------------------------------------------------


def test_parameter_schema_defaults() -> None:
    p = ParameterSchema(name="n", type="string", description="desc")
    assert p.required is True
    assert p.enum is None
    assert p.default is None


def test_parameter_schema_enum_and_default() -> None:
    p = ParameterSchema(
        name="mode",
        type="string",
        description="mode",
        required=False,
        enum=["fast", "slow"],
        default="fast",
    )
    assert p.required is False
    assert p.enum == ["fast", "slow"]
    assert p.default == "fast"


# ---------------------------------------------------------------------------
# 11. register_function convenience
# ---------------------------------------------------------------------------


def test_register_function_convenience() -> None:
    reg = ToolRegistry()
    reg.register_function(
        name="greet",
        description="Greet someone",
        handler=lambda name: f"Hello {name}",
        parameters=[ParameterSchema(name="name", type="string", description="person")],
    )
    assert "greet" in reg
    schema = reg.get_schema("greet")
    assert schema is not None
    assert schema.name == "greet"
    assert len(schema.parameters) == 1
    res = reg.invoke("greet", {"name": "World"})
    assert res.content == "Hello World"


def test_register_function_no_params() -> None:
    reg = ToolRegistry()
    reg.register_function(name="ping", description="ping", handler=lambda: "pong")
    res = reg.invoke("ping", {})
    assert res.content == "pong"
    assert res.is_error is False


# ---------------------------------------------------------------------------
# 12. get_all_schemas
# ---------------------------------------------------------------------------


def test_get_all_schemas_returns_list() -> None:
    reg = ToolRegistry()
    reg.register(_make_schema("s1"), _add_handler)
    reg.register(_make_schema("s2"), _add_handler)
    schemas = reg.get_all_schemas()
    assert len(schemas) == 2
    assert all(isinstance(s, ToolSchema) for s in schemas)
