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
# ---
# domain: D-Extension
# layer: organ
# status: active
# version: 1.0.0
# owner: bos-core
# summary: "ToolCall/ToolSchema/ToolRegistry abstraction — Anthropic + OpenAI format converters, safe invoke, structured ToolResult"
# authority: organs/D-Extension/AGENTS.md
# created: "2026-01-01"
# ---

import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# ToolRegistry ≡ Abstraction_Layer
# 内涵 ≝ {Register, Invoke, Convert, Enumerate}
# 外延 ≝ {r | r ∈ D-Extension ∧ provides(r, Tool_Capability)}
# 功能 ⊢ {UnifyTools, EnableLLMToolCalling, IsolateErrors}
# =============================================================================

_log = logging.getLogger(__name__)


@dataclass
class ParameterSchema:
    """JSON Schema definition for a single tool parameter."""

    name: str
    type: str  # "string", "integer", "boolean", "array", "object"
    description: str
    required: bool = True
    enum: list[str] | None = None
    default: Any = None


@dataclass
class ToolSchema:
    """Full schema definition for a callable tool."""

    name: str
    description: str
    parameters: list[ParameterSchema] = field(default_factory=list)

    def to_anthropic_format(self) -> dict[str, Any]:
        """Convert to Anthropic tool_use format."""
        props: dict[str, Any] = {}
        required: list[str] = []
        for p in self.parameters:
            prop: dict[str, Any] = {"type": p.type, "description": p.description}
            if p.enum:
                prop["enum"] = p.enum
            props[p.name] = prop
            if p.required:
                required.append(p.name)
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": {
                "type": "object",
                "properties": props,
                "required": required,
            },
        }

    def to_openai_format(self) -> dict[str, Any]:
        """Convert to OpenAI function calling format."""
        props: dict[str, Any] = {}
        required: list[str] = []
        for p in self.parameters:
            prop: dict[str, Any] = {"type": p.type, "description": p.description}
            if p.enum:
                prop["enum"] = p.enum
            props[p.name] = prop
            if p.required:
                required.append(p.name)
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": props,
                    "required": required,
                },
            },
        }


@dataclass
class ToolCall:
    """A tool invocation request from an LLM."""

    tool_name: str
    arguments: dict[str, Any]
    call_id: str = ""  # Provider-specific call ID

    def execute(self, registry: ToolRegistry) -> ToolResult:
        """Execute this tool call via the registry."""
        return registry.invoke(self.tool_name, self.arguments, call_id=self.call_id)


@dataclass
class ToolResult:
    """Result of executing a tool call."""

    call_id: str
    tool_name: str
    content: Any
    is_error: bool = False
    error_message: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "call_id": self.call_id,
            "tool_name": self.tool_name,
            "content": self.content,
            "is_error": self.is_error,
            "error_message": self.error_message,
        }


class ToolRegistry(BaseMembrane):
    """Central registry for all executable tools."""

    def __init__(self) -> None:
        super().__init__()
        self._tools: dict[str, tuple[ToolSchema, Callable[..., Any]]] = {}

    def register(self, schema: ToolSchema, handler: Callable[..., Any]) -> None:
        """Register a tool with its schema and handler function."""
        if schema.name in self._tools:
            _log.warning("ToolRegistry: overwriting existing tool '%s'", schema.name)
        self._tools[schema.name] = (schema, handler)
        _log.debug("Registered tool: %s", schema.name)

    def register_function(
        self,
        name: str,
        description: str,
        handler: Callable[..., Any],
        parameters: list[ParameterSchema] | None = None,
    ) -> None:
        """Convenience registration without building ToolSchema manually."""
        schema = ToolSchema(name=name, description=description, parameters=parameters or [])
        self.register(schema, handler)

    def unregister(self, name: str) -> bool:
        if name in self._tools:
            del self._tools[name]
            return True
        return False

    def invoke(self, name: str, arguments: dict[str, Any], call_id: str = "") -> ToolResult:
        """Execute a registered tool by name."""
        if name not in self._tools:
            return ToolResult(
                call_id=call_id,
                tool_name=name,
                content=None,
                is_error=True,
                error_message=f"Tool '{name}' not found in registry",
            )
        _, handler = self._tools[name]
        try:
            result = handler(**arguments)
            return ToolResult(call_id=call_id, tool_name=name, content=result)
        except TypeError as e:
            _log.error("Tool '%s' called with wrong arguments: %s", name, e)
            return ToolResult(
                call_id=call_id,
                tool_name=name,
                content=None,
                is_error=True,
                error_message=str(e),
            )
        except Exception as e:  # noqa: BLE001
            _log.exception("Tool '%s' execution error: %s", name, e)
            return ToolResult(
                call_id=call_id,
                tool_name=name,
                content=None,
                is_error=True,
                error_message=str(e),
            )

    def list_tools(self) -> list[str]:
        return list(self._tools.keys())

    def get_schema(self, name: str) -> ToolSchema | None:
        entry = self._tools.get(name)
        return entry[0] if entry else None

    def get_all_schemas(self) -> list[ToolSchema]:
        return [schema for schema, _ in self._tools.values()]

    def to_anthropic_tools(self) -> list[dict[str, Any]]:
        return [schema.to_anthropic_format() for schema, _ in self._tools.values()]

    def to_openai_tools(self) -> list[dict[str, Any]]:
        return [schema.to_openai_format() for schema, _ in self._tools.values()]

    def __len__(self) -> int:
        return len(self._tools)

    def __contains__(self, name: str) -> bool:
        return name in self._tools

    async def invoke_async(
        self,
        name: str,
        arguments: dict[str, Any],
        timeout: float = 30.0,
        call_id: str = "",
    ) -> ToolResult:
        """Async invoke with timeout protection.

        Supports both regular callables and ``async def`` handlers.
        A :class:`TimeoutError` is surfaced as ``ToolResult(is_error=True)``.
        """
        import asyncio
        import inspect

        _, handler = self._tools.get(name, (None, None))
        if handler is None:
            return ToolResult(
                call_id=call_id,
                tool_name=name,
                content=None,
                is_error=True,
                error_message=f"Tool '{name}' not found",
            )
        try:
            if inspect.iscoroutinefunction(handler):
                result = await asyncio.wait_for(handler(**arguments), timeout=timeout)
            else:
                result = handler(**arguments)
            return ToolResult(call_id=call_id, tool_name=name, content=result)
        except TimeoutError:
            return ToolResult(
                call_id=call_id,
                tool_name=name,
                content=None,
                is_error=True,
                error_message=f"Tool '{name}' execution timed out after {timeout}s",
            )
        except Exception as e:  # noqa: BLE001
            _log.exception("Tool '%s' async invoke error: %s", name, e)
            return ToolResult(
                call_id=call_id,
                tool_name=name,
                content=None,
                is_error=True,
                error_message=str(e),
            )


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------

_default_registry: ToolRegistry | None = None


def get_default_registry() -> ToolRegistry:
    """Return (lazily creating) the process-wide default :class:`ToolRegistry`.

    The singleton is module-level and is therefore shared across all callers
    within the same Python interpreter process.  Tests that need isolation
    should create their own ``ToolRegistry()`` instances directly.
    """
    global _default_registry  # noqa: PLW0603
    if _default_registry is None:
        _default_registry = ToolRegistry()
    return _default_registry
