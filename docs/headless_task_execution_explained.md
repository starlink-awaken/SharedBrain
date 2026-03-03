# Headless Task Execution for Multiple AI Coding Tools in SharedBrain

## Overview

The SharedBrain system is a sophisticated agent orchestration platform that enables headless execution of external AI coding tools through its built-in infrastructure. This document explains the mechanisms and architecture that allow tools like Claude Code, OpenCode, Gemini, Codex, and others to be integrated into the system for automated execution without UI interaction.

## Core Architecture Components

### 1. CLI Avatar Worker System

The foundation of headless execution lies in the CLI Avatar Worker system (located in `organs/D-Execution/organs/engine/cli_avatar_worker.py`). This component:

- Acts as a wrapper for external CLI tools
- Listens to the internal message bus for tasks
- Prepares and injects contextual information via environment variables
- Spawns external tools as subprocesses
- Handles result communication back to the orchestrator

### 2. Message Passing Architecture

The system uses a sophisticated message passing system with:
- An SQLite-backed message queue for task distribution
- The MCP (Multi-Component Protocol) server providing standardized interfaces
- A Symphony Protocol with four phases: Anchoring, Scaffolding, Implementation, and Polishing

### 3. Context Injection System

The Context Injection Engine (in `organs/D-Execution/organs/engine/context_injector.py`) generates "High-Fidelity (.hifi)" prompts that:
- Provide identity and role information
- Establish workspace boundaries
- Point tools to relevant memory and rules
- Define return protocols

### 4. Workspace Management

The Workspace Manager (in `organs/D-Execution/organs/workspace_manager.py`) provides:
- Physical sandboxing with directory isolation
- Resource quotas and usage tracking
- Lifecycle management of isolated workspaces
- Cleanup and garbage collection

## Implementation for Different AI Coding Tools

### Claude Code Integration

For Claude Code, the system can leverage the existing CLI Avatar Worker pattern:

```python
# Example Claude Code Avatar Worker
claude_worker = CliAvatarWorker(
    worker_id="claude_code_headless",
    cli_command=["claude", "code", "--headless"],
    persona="Claude Code Assistant",
    capabilities=["claude.code", "programming.tasks"]
)
```

The context injection would prepare environment variables:
- `BOS_ROLE_NAME`: Claude Code Assistant
- `BOS_WORKSPACE`: Sandboxed project directory
- `MCP_SERVER_URL`: BOS MCP server endpoint

### OpenCode Integration

OpenCode can be wrapped similarly:

```python
opencode_worker = CliAvatarWorker(
    worker_id="opencode_headless",
    cli_command=["opencode", "--mode", "batch"],
    persona="OpenCode Implementation Agent",
    capabilities=["opencode.core", "implementation.tasks"]
)
```

### Other Tools (Gemini, Codex, etc.)

Each tool would have specific command-line flags for headless operation:
- Gemini: `gcloud ai ... --non-interactive`
- Codex (via OpenAI): `openai api completions.create --stream=false`
- Each would follow the same pattern of context injection and workspace management

## MCP (Multi-Component Protocol) Integration

The system implements an MCP server that exposes several tools for integration:

### Agent Communication Tools
- `agent_send`: Send tasks to other agents
- `agent_receive`: Read pending messages
- `agent_ack`: Mark messages as processed
- `workflow_status`: Monitor system state

### Memory Management Tools
- `read_memory`: Access role-specific memories
- `write_memory`: Store information to memory
- `search_memory`: Perform semantic vector search

These MCP tools can be accessed by external tools via environment variables and standardized interfaces.

## Context Injection Process

The context injection follows this pattern:

1. **Identity Injection**: Sets the agent's role and persona
2. **Workspace Isolation**: Defines physical boundaries for the tool
3. **Rules & Consensus**: Points to genesis rules and architectural decisions
4. **Project Memory**: Provides access to project history and decisions
5. **Return Protocol**: Specifies how to return results

Example generated prompt:
```
IDENTITY: You are Claude Code Assistant running in B-OS Swarm Mode.
TASK: Implement feature X
DETAILS: [Detailed requirements]

[GENESIS RULES]
- Strictly follow Rule-R (Resource) and Rule-A (Aesthetics).
- Consult `nucleus/Z-Core/L2-Law/` if unsure about system rules.

[WORKSPACE]
- Your physical sandbox is bounded to: /path/to/sandbox
- Do NOT modify files outside this directory unless via explicit tools.

[PROJECT MEMORY & HISTORY]
- Read `.agent/project_consensus.md` for project-level architectural decisions.
- Use the `agent_receive` MCP tool if you need to read recent Swarm discussions.

[EXIT PROTOCOL]
- When finished, use the `agent_send` MCP tool to reply to Orchestrator.
- Exit your process cleanly (exit 0).
```

## Security and Resource Management

The system implements several layers of security and resource management:

### Workspace Sandboxing
- Each tool runs in an isolated directory
- Resource quotas prevent runaway processes
- Physical enforcement via working directory restrictions

### Metabolic Monitoring
- Tracks resource consumption of external tools
- Enforces budget limits on CPU and memory
- Prevents resource exhaustion

### Capability-Based Access Control
- Tools register their capabilities with the system
- Task routing based on capability matching
- Access control via cryptographic tokens

## Command-Line Interface

The system provides a command-line interface through `bin/devtools/mcp_avatar_swarm_tools.py` with commands:
- `discover`: List online swarm nodes
- `vision`: Submit complex tasks to orchestrator
- `inbox`: Check for completed task results

## Implementation Strategy

### Phase 1: Adapter Development
1. Create base adapter class extending `CliAvatarWorker`
2. Implement tool-specific subclasses for each AI coding tool
3. Define tool-specific context injection patterns

### Phase 2: Configuration Management
1. Develop configuration files for different tool instances
2. Implement registry system for managing tool instances
3. Create CLI commands for tool management

### Phase 3: MCP Extension
1. Extend MCP server with tool-specific functions
2. Implement health monitoring for external tools
3. Add error handling and recovery mechanisms

## Example Workflow

1. User submits a task through the CLI
2. Orchestrator decomposes the task into subtasks
3. System matches tasks to available tool instances based on capabilities
4. CLI Avatar Worker prepares context and spawns external tool
5. Tool runs in isolated workspace with injected context
6. Tool communicates results back via MCP interface
7. Results are aggregated and returned to user

## Benefits of This Architecture

1. **Modularity**: Each tool runs in isolation without affecting others
2. **Scalability**: Multiple instances of the same tool can run simultaneously
3. **Security**: Workspace sandboxing and resource quotas prevent abuse
4. **Flexibility**: Easy to add new AI coding tools with minimal changes
5. **Resource Efficiency**: Centralized resource management and monitoring

This architecture enables robust, scalable, and secure headless execution of multiple AI coding tools while maintaining tight integration with the SharedBrain system's orchestration capabilities.
