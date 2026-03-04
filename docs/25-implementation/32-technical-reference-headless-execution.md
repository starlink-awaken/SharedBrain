# Technical Reference: Headless Execution of AI Coding Tools

## Introduction

This document provides technical details about implementing headless execution for AI coding tools within the SharedBrain system. It serves as a reference for developers looking to integrate new AI coding tools or understand the existing architecture.

## System Architecture Overview

### Core Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   External      │    │  CLI Avatar     │    │  Message Bus    │
│   AI Tool       │◄──►│  Worker         │◄──►│  (SQLite)       │
│  (e.g. Claude)  │    │                 │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │ Context Injector  │
                    │                   │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │ Workspace Manager │
                    │                   │
                    └───────────────────┘
```

### Key Files and Functions

1. `organs/D-Execution/organs/engine/cli_avatar_worker.py`
   - Main entry point for wrapping external CLI tools
   - Handles subprocess spawning and communication

2. `organs/D-Execution/organs/engine/context_injector.py`
   - Generates high-fidelity prompts
   - Prepares environment variables for context injection

3. `organs/D-Gateway/mcp_server/server.py`
   - MCP server implementation
   - Message routing and processing

4. `organs/D-Execution/organs/workspace_manager.py`
   - Manages isolated workspaces
   - Enforces resource quotas

## Detailed Implementation Patterns

### 1. Basic CLI Avatar Worker Pattern

```python
from engine.cli_avatar_worker import CliAvatarWorker

# Create a worker for a generic AI coding tool
worker = CliAvatarWorker(
    worker_id="my_tool_instance_01",
    cli_command=["my-tool", "--batch-mode"],  # The actual CLI command
    persona="My Tool Specialist",             # The role/persona
    capabilities=["mytool.feature1", "mytool.feature2"]  # Available capabilities
)

# Start the worker in the background
worker.start()

# Stop the worker when done
worker.stop()
```

### 2. Context Injection Mechanism

The Context Injector provides two main functions:

```python
from engine.context_injector import ContextInjector

# Generate a high-fidelity prompt
prompt = ContextInjector.generate_hifi_prompt(
    persona="Claude Code Assistant",
    task_msg={
        "summary": "Implement feature X",
        "content": "Detailed requirements...",
        "phase": 2  # Scaffolding phase
    },
    workspace_path="/path/to/sandbox"
)

# Prepare environment variables for context injection
env = ContextInjector.prepare_environment(
    persona="Claude Code Assistant",
    workspace_path="/path/to/sandbox"
)
# Result includes:
# - BOS_ROLE_NAME: Claude Code Assistant
# - BOS_WORKSPACE: /path/to/sandbox
# - MCP_SERVER_URL: bos-mcp-server
# - CLAUDE_CONFIG_DIR: /path/to/sandbox/.claude
```

### 3. Tool-Specific Implementations

#### Claude Code Example
```python
class ClaudeCodeWorker(CliAvatarWorker):
    def __init__(self, worker_id, persona="Claude Code Assistant"):
        super().__init__(
            worker_id=worker_id,
            cli_command=["claude", "code", "--headless", "--batch"],
            persona=persona,
            capabilities=[
                "claude.code.implementation",
                "claude.code.review",
                "claude.code.debug"
            ]
        )

    async def _execute_cli_task(self, msg: dict):
        """Override to add Claude-specific processing"""
        # Add Claude-specific environment variables
        env = self._prepare_claude_environment(msg)

        # Generate Claude-specific prompt
        task_prompt = self._generate_claude_prompt(msg)

        # Execute with Claude-specific command
        cmd = self.cli_command + ["--message", task_prompt]

        return await super()._execute_with_env(cmd, env, msg)
```

#### OpenCode Example
```python
class OpenCodeWorker(CliAvatarWorker):
    def __init__(self, worker_id, persona="OpenCode Implementation Agent"):
        super().__init__(
            worker_id=worker_id,
            cli_command=["opencode", "--mode", "batch", "--silent"],
            persona=persona,
            capabilities=[
                "opencode.implementation",
                "opencode.architecture",
                "opencode.system_design"
            ]
        )
```

### 4. MCP Integration

External tools can communicate with the system via MCP:

#### Available MCP Functions
- `agent_send(source, target, phase, summary, content, constraints)`
- `agent_receive(target, mark_read)`
- `agent_ack(message_id, consumed_eu, final_content, failed)`
- `workflow_status()`
- `read_memory(uri, token, content)`
- `write_memory(uri, token, content)`
- `search_memory(uri, token, query, limit)`

#### Example MCP Usage in External Tool
```python
import os
import json
import subprocess

def send_result_to_orchestrator(result):
    """Function to be used in an external tool to communicate back"""
    # Get MCP server connection details
    mcp_server_url = os.environ.get("MCP_SERVER_URL")

    # Send result back to orchestrator
    cmd = [
        "python", "-c",
        f"""
import sys
sys.path.append('{os.environ.get('BOS_ROOT', '.')}')
from Z_Microkernel.organs.bos_agent_router_bridge import agent_send
result = agent_send(
    source='{os.environ.get('BOS_ROLE_NAME', 'external_tool')}',
    target='Orchestrator',
    phase=3,  # Implementation phase
    summary='Task completed',
    content='{result}'
)
print(result)
        """
    ]
    subprocess.run(cmd)
```

### 5. Workspace Management Details

The Workspace Manager provides secure sandboxing:

```python
from workspace_manager import WorkspaceManager

wm = WorkspaceManager(
    workspace_root=".runtime/workspaces",
    default_quota_mb=1024  # 1GB default quota
)

# Allocate a workspace for a specific task
sandbox_path = wm.allocate_agent_workspace(
    agent_id="claude_code_01",
    task_id="task_456"
)

# Register a new workspace
success = wm.register_workspace(
    workspace_id="ws_123",
    agent_id="claude_code_01",
    source_path="/original/project",
    workspace_path=sandbox_path
)

# Cleanup when done
wm.cleanup_workspace("claude_code_01", "task_456")
```

### 6. Configuration-Driven Setup

Using the Universal Worker system, you can define workers in configuration:

```yaml
# Z-Microkernel/config/workers.yaml
registry_db: ~/.bos-registry.db
mcp_db: ~/.bos-mcp/messages.db

workers:
  - id: claude_code_primary
    persona: "Claude Code Master"
    handler:
      type: mcp_bridge
      endpoint: claude-code-cli
    capabilities:
      claude.code.implementation: 90
      claude.code.review: 85
      claude.code.debug: 80
    max_concurrency: 2
    trust_score: 95

  - id: opencode_specialist
    persona: "OpenCode Specialist"
    handler:
      type: mcp_bridge
      endpoint: opencode-cli
    capabilities:
      opencode.architecture: 95
      opencode.system_design: 90
    max_concurrency: 1
    trust_score: 88
```

## Best Practices

### 1. Security Considerations
- Always use workspace sandboxing
- Implement resource quotas
- Validate all inputs from external tools
- Use environment variable injection rather than direct file manipulation

### 2. Performance Optimization
- Limit concurrent tasks per worker
- Use efficient context injection (pointers rather than full data)
- Implement proper cleanup of temporary files

### 3. Error Handling
- Implement graceful failure recovery
- Log all errors with sufficient context
- Provide meaningful error messages back to orchestrator

### 4. MCP Integration Guidelines
- Always acknowledge received messages
- Use appropriate phase identifiers
- Structure content in expected formats
- Respect return protocols

## Testing and Validation

### Unit Testing Example
```python
import unittest
from unittest.mock import patch, MagicMock
from engine.cli_avatar_worker import CliAvatarWorker

class TestClaudeCodeWorker(unittest.TestCase):
    def setUp(self):
        self.worker = CliAvatarWorker(
            worker_id="test_claude",
            cli_command=["echo", "test"],
            persona="Test Claude",
            capabilities=["test.capability"]
        )

    @patch('engine.context_injector.ContextInjector.prepare_environment')
    def test_context_injection(self, mock_prepare_env):
        mock_prepare_env.return_value = {"TEST_VAR": "value"}

        # Test context preparation
        env = mock_prepare_env("Test Claude", "/test/path")
        self.assertEqual(env["TEST_VAR"], "value")
```

## Conclusion

This architecture provides a robust foundation for headless execution of AI coding tools, offering security, scalability, and maintainability. The modular design allows easy integration of new tools while maintaining consistent interfaces and behaviors across the system.
