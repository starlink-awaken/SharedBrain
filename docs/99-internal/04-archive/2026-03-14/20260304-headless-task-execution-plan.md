---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Layer: L4
Authority: docs/AGENTS.md
Summary: Active implementation plan for headless task execution workflows.
Tags:
- implementation
- headless
- task-execution
- workflows
---

## 0. 形式化摘要 ≝

```logic
Document(HeadlessTaskExecutionPlan) :
    Define(Goal)    : 规划 headless task execution 的实现路径与运行边界
    Define(Scope)   : 无头任务执行、调度工作流与相关系统约束
□ (Headless_Plan_Clear ↔ Contributors_can_understand_the_target_execution_flow_without_ui_dependencies)
Constraint: "[!!] Headless execution plans must make runtime assumptions and operator boundaries explicit"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及无头任务执行、后台调度或非交互式工作流时，参考本页。
>
> **使用时机**:
> 1. 设计 headless task flows 时
> 2. 审视非交互运行边界和依赖时
>
> **禁止行为**:
> - 不要将 headless 计划与交互式 CLI 假设混在一起

# Plan: Implement Headless Task Execution for Multiple AI Coding Tools

## Context

The user wants to understand how to implement headless task execution for multiple AI coding tools (Claude Code, OpenCode, Gemini, Codex, Crush, Droid, iFlow, KiloCode, Kiro-cli, Qwen-code, qoder-cli, copilot-cli, trae, trae-cn, cursor, Webstorm, OpenClaw) through command-line interfaces. This involves enabling these tools to run automated tasks without UI interaction, inject context information, and load appropriate MCP (Multi-Component Protocol) configurations.

## Approach

Based on my exploration of the existing SharedBrain system, I've discovered that the infrastructure already has the foundational components for implementing headless execution of external tools. The system includes:

1. A CLI Avatar Worker (cli_avatar_worker.py) that can wrap external CLI tools (like claude-code) as passive workers in the swarm
2. An MCP server that exposes tools for agent communication
3. Context injection mechanisms via environment variables
4. Workspace sandboxing for security isolation
5. A messaging system for task orchestration

## Implementation Strategy

1. Leverage the existing CLI Avatar Worker pattern to create specific adapters for each AI coding tool mentioned
2. Implement a configuration-driven system using the Universal Worker framework to manage different tool instances
3. Create specialized context injection mechanisms for each tool type
4. Design a registry system to track and manage different AI coding tool instances
5. Implement command-line interfaces to control and trigger headless executions

### Specific Implementation Steps:

1. Create a base adapter class for AI coding tools that extends the existing CLI Avatar Worker pattern
2. Implement specific adapters for each tool:
   - Claude Code: Uses `claude` CLI with specific flags for headless mode
   - OpenCode: Specific configuration for OpenCode CLI
   - Gemini: Integration with Google's CLI tools
   - Codex: Integration with OpenAI's CLI or similar
   - And so forth for each tool mentioned
3. Develop tool-specific context injection mechanisms that map to each tool's input format
4. Create a configuration system that allows specifying different instances of each tool
5. Implement the necessary MCP integration for each tool type
6. Provide CLI commands to register, start, stop, and interact with tool instances

## Critical Files to Modify

- organs/D-Execution/organs/engine/cli_avatar_worker.py - Extend for specific tool support
- organs/D-Gateway/mcp_server/server.py - Potentially extend with tool-specific MCP functions
- organs/D-Execution/organs/engine/context_injector.py - Add tool-specific context injection
- organs/D-Execution/organs/workspace_manager.py - Manage tool-specific workspaces
- bin/devtools/mcp_avatar_swarm_tools.py - Add tool management commands
- possibly create new files for tool-specific adapters

## Verification

Testing will involve:
- Creating headless execution scenarios for at least one tool (e.g., Claude Code)
- Verifying context injection works correctly for that tool
- Confirming MCP loading functions in headless mode for that tool
- Ensuring command-line interfaces properly trigger the headless execution
- Testing workspace isolation and cleanup
- Verifying proper resource management and metabolic controls
