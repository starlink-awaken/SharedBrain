"""
Agentic Workflow System
基于 RFC-20260216-AGENTIC-WORKFLOW 实现的智能体工作流系统

模块:
- react_loop: ReAct 循环控制器
- memory: 三层记忆系统
- mcp_client: MCP 工具注册中心
- coordinator: 多智能体协作调度器
"""

from .react_loop import (
    ReActLoop,
    ReActContext,
    ReasoningResult,
    ActionResult,
    ObservationResult,
    ReflectionResult,
    ExecutionStatus,
    Phase,
    create_react_loop,
)

from .memory import (
    MemoryManager,
    MemoryType,
    MemoryEntry,
    KnowledgeEntry,
    create_memory_manager,
)

from .mcp_client import (
    MCPToolRegistry,
    ToolDefinition,
    ToolParameter,
    ToolCall,
    ToolStats,
    ToolStatus,
    ParameterType,
    create_mcp_registry,
    create_builtin_tools,
)

from .coordinator import (
    AgentCoordinator,
    Agent,
    Task,
    TaskResult,
    CollaborationResult,
    CollaborationMode,
    AgentStatus,
    create_coordinator,
    create_sample_agents,
)

__version__ = "1.0.0"

__all__ = [
    # ReAct Loop
    "ReActLoop",
    "ReActContext",
    "ReasoningResult",
    "ActionResult",
    "ObservationResult",
    "ReflectionResult",
    "ExecutionStatus",
    "Phase",
    "create_react_loop",

    # Memory
    "MemoryManager",
    "MemoryType",
    "MemoryEntry",
    "KnowledgeEntry",
    "create_memory_manager",

    # MCP
    "MCPToolRegistry",
    "ToolDefinition",
    "ToolParameter",
    "ToolCall",
    "ToolStats",
    "ToolStatus",
    "ParameterType",
    "create_mcp_registry",
    "create_builtin_tools",

    # Coordinator
    "AgentCoordinator",
    "Agent",
    "Task",
    "TaskResult",
    "CollaborationResult",
    "CollaborationMode",
    "AgentStatus",
    "create_coordinator",
    "create_sample_agents",
]
