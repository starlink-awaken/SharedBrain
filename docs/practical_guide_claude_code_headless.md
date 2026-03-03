# Practical Guide: Setting Up Claude Code for Headless Execution

## Overview

This guide demonstrates how to set up Claude Code for headless execution within the SharedBrain system. The same patterns can be adapted for other AI coding tools.

## Prerequisites

Before starting, ensure you have:
1. Claude Code CLI installed and accessible from your PATH
2. The SharedBrain system running
3. Basic understanding of the MCP server and message passing system

## Step 1: Verify Claude Code Installation

First, verify that Claude Code is properly installed:

```bash
claude --version
```

If Claude Code is not installed, you can install it via:

```bash
# Installation method depends on your setup
# Check Claude Code documentation for installation instructions
```

## Step 2: Create a Claude Code Worker Configuration

Create a configuration file for the Claude Code worker. You can add this to your workers configuration:

```yaml
# Example: Z-Microkernel/config/workers.yaml
workers:
  - id: claude_code_headless_01
    persona: "Claude Code Assistant - Headless Mode"
    handler:
      type: mcp_bridge
      endpoint: claude-code-cli
    capabilities:
      claude.code.implementation: 90
      claude.code.review: 85
      claude.code.debug: 80
      claude.code.documentation: 85
    max_concurrency: 1
    trust_score: 92
    heartbeat_interval: 10.0
    poll_interval: 2.0
```

## Step 3: Create a Custom Claude Code Worker Class

Create a specialized worker class that extends the base CLI Avatar Worker:

```python
# File: organs/D-Execution/organs/claude_code_worker.py
"""
Claude Code Worker Implementation

This module provides a specialized worker class for Claude Code headless execution.
"""

import asyncio
import json
import logging
import os
import subprocess
import sys
import time
from typing import Dict, Any

# Add project root to path
project_root = os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain")
sys.path.insert(0, project_root)

from organs.D_Execution.organs.engine.cli_avatar_worker import CliAvatarWorker
from organs.D_Execution.organs.engine.context_injector import ContextInjector

logger = logging.getLogger("bos_daemon.claude_code_worker")


class ClaudeCodeWorker(CliAvatarWorker):
    """
    Specialized worker for Claude Code headless execution.
    Extends the base CliAvatarWorker with Claude-specific functionality.
    """

    def __init__(self, worker_id: str, claude_config_path: str = None):
        # Initialize with Claude Code CLI command
        super().__init__(
            worker_id=worker_id,
            cli_command=["claude", "code", "--headless"],
            persona="Claude Code Assistant - Headless Mode",
            capabilities=[
                "claude.code.implementation",
                "claude.code.review",
                "claude.code.debug",
                "claude.code.documentation"
            ]
        )

        # Optional custom Claude configuration path
        self.claude_config_path = claude_config_path or os.path.expanduser("~/.claude")

    async def _execute_cli_task(self, msg: Dict[str, Any]):
        """Execute a task specifically for Claude Code."""
        logger.info(f"[{self.worker_id}] Preparing Claude Code context for Phase {msg['phase']}...")

        try:
            from organs.D_Execution.organs.workspace_manager import WorkspaceManager

            # 1. Allocate Physical Sandbox (Workdir)
            wm = WorkspaceManager()
            task_id = msg["id"]
            sandbox_path = wm.allocate_agent_workspace(self.worker_id, task_id)

            # 2. Inject Claude-Specific Holo-Context via ENV
            env = self._prepare_claude_environment(msg, sandbox_path)

            # 3. Generate Claude-Specific Hi-Fi Density Prompt
            task_prompt = self._generate_claude_specific_prompt(msg, sandbox_path)

            # 4. Construct Claude Code command
            cmd = ["claude", "code", "--headless", "--message", task_prompt]

            # Add configuration if specified
            if self.claude_config_path and os.path.exists(self.claude_config_path):
                cmd.extend(["--config", self.claude_config_path])

            # 5. Execute Claude Code command
            logger.info(f"[{self.worker_id}] Running Claude Code in {sandbox_path}")
            start_time = time.time()

            process = await asyncio.create_subprocess_exec(
                *cmd,
                env=env,
                cwd=sandbox_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            stdout_bytes, stderr_bytes = await process.communicate()
            stdout = stdout_bytes.decode("utf-8") if stdout_bytes else ""
            stderr = stderr_bytes.decode("utf-8") if stderr_bytes else ""
            duration = time.time() - start_time

            if process.returncode == 0:
                logger.info(f"[{self.worker_id}] Claude Code execution successful ({duration:.2f}s).")

                # Clean up sandbox
                wm.cleanup_workspace(self.worker_id, task_id)

                # Send success result
                result_content = f"CLAUDE CODE EXECUTION SUCCESSFUL\nDuration: {duration:.2f}s\nOutput:\n{stdout[-2000:]}"

            else:
                logger.warning(f"[{self.worker_id}] Claude Code execution failed (Code: {process.returncode}).")

                # Still send result but indicate failure
                result_content = f"CLAUDE CODE EXECUTION FAILED\nReturn Code: {process.returncode}\nStdout:\n{stdout}\nStderr:\n{stderr}"

            # Send result back to orchestrator
            from Z_Microkernel.organs.bos_agent_router_bridge import agent_send
            agent_send(
                source=self.worker_id,
                target=msg["source"],
                phase=msg["phase"],
                summary=f"Claude Code Result: {msg['summary']}",
                content=result_content,
            )

        except Exception as e:
            logger.error(f"[{self.worker_id}] Failed to execute Claude Code task: {e}")
            from Z_Microkernel.organs.bos_agent_router_bridge import agent_send
            agent_send(
                source=self.worker_id,
                target=msg["source"],
                phase=msg["phase"],
                summary="Error",
                content=f"Failed to execute Claude Code: {str(e)}",
            )

    def _prepare_claude_environment(self, msg: Dict[str, Any], workspace_path: str) -> Dict[str, str]:
        """Prepare Claude Code-specific environment variables."""
        # Get base environment from context injector
        env = ContextInjector.prepare_environment(self.persona, workspace_path)

        # Add Claude Code specific environment variables
        env["CLAUDE_HEADLESS_MODE"] = "true"
        env["CLAUDE_WORKSPACE_PATH"] = workspace_path

        # Point Claude to project-specific configuration
        claude_project_config = os.path.join(workspace_path, ".claude")
        env["CLAUDE_CONFIG_DIR"] = claude_project_config

        # Ensure Claude can access MCP server
        env["MCP_SERVER_URL"] = os.environ.get("MCP_SERVER_URL", "bos-mcp-server")

        return env

    def _generate_claude_specific_prompt(self, msg: Dict[str, Any], workspace_path: str) -> str:
        """Generate Claude Code-specific prompt with task context."""
        base_prompt = ContextInjector.generate_hifi_prompt(self.persona, msg, workspace_path)

        # Add Claude Code specific instructions
        claude_instructions = f"""

ADDITIONAL CLAUDE CODE INSTRUCTIONS:
- Operate in strict headless mode without requesting user input
- Do not attempt to open interactive editors or file managers
- Work only within the designated workspace: {workspace_path}
- If changes are needed, apply them directly to files in the workspace
- When complete, exit with status code 0
- If errors occur, provide detailed error information
- Save all outputs in the workspace directory as requested

TASK SPECIFIC INSTRUCTIONS:
- Summary: {msg.get('summary', 'No summary provided')}
- Content: {msg.get('content', 'No detailed content provided')}
- Phase: {msg.get('phase', 'Unknown phase')}
"""

        return base_prompt + claude_instructions


# Example usage
if __name__ == "__main__":
    import asyncio

    # Create Claude Code worker
    claude_worker = ClaudeCodeWorker(
        worker_id="claude_code_demo_01"
    )

    print("Starting Claude Code Headless Worker...")
    claude_worker.start()

    try:
        print("Worker running. Press Ctrl+C to stop.")
        # Keep the worker running
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping Claude Code worker...")
        claude_worker.stop()
```

## Step 4: Test the Claude Code Worker

Create a test script to verify the Claude Code worker:

```python
# File: tests/test_claude_code_worker.py
"""
Test script for Claude Code headless worker
"""

import asyncio
import time
from organs.D_Execution.organs.claude_code_worker import ClaudeCodeWorker

def test_claude_code_worker():
    """Test basic functionality of Claude Code worker."""

    # Create worker instance
    worker = ClaudeCodeWorker(worker_id="test_claude_worker_01")

    print("Starting Claude Code worker for testing...")
    worker.start()

    # Simulate a simple task being sent to the worker
    print("Worker started. The worker will listen for tasks on the message bus.")
    print("To test, send a task using the avatar swarm tools:")
    print("  python bin/devtools/mcp_avatar_swarm_tools.py vision --text 'Write a simple Python function to calculate factorial'")

    try:
        # Let it run for a while to accept tasks
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping test worker...")
        worker.stop()

if __name__ == "__main__":
    test_claude_code_worker()
```

## Step 5: Command Line Interface

The Claude Code worker can be controlled via the existing avatar swarm tools:

```bash
# Discover available workers
python bin/devtools/mcp_avatar_swarm_tools.py discover

# Submit a task to the Claude Code worker
python bin/devtools/mcp_avatar_swarm_tools.py vision --text "Implement a Python function to sort an array using quicksort algorithm"

# Check the inbox for results
python bin/devtools/mcp_avatar_swarm_tools.py inbox
```

## Step 6: Advanced Configuration

For more advanced use cases, you can customize the worker:

```python
# Advanced Claude Code worker with custom configuration
advanced_claude_worker = ClaudeCodeWorker(
    worker_id="advanced_claude_01",
    claude_config_path="/path/to/custom/claude/config"
)

# Configure environment variables for specific use cases
async def setup_custom_environment():
    # Set up API keys, custom models, etc.
    os.environ["CLAUDE_MODEL_OVERRIDE"] = "claude-3-opus-20240229"
    os.environ["CLAUDE_TEMPERATURE"] = "0.3"
    os.environ["CLAUDE_MAX_TOKENS"] = "4096"
```

## Troubleshooting

### Common Issues:

1. **Claude Code not found**: Ensure Claude Code CLI is in your PATH
2. **Permission errors**: Check workspace permissions and directory access
3. **Configuration issues**: Verify Claude Code config files are properly formatted

### Debugging Commands:

```bash
# Check Claude Code version
claude --version

# Test Claude Code directly in headless mode
echo "Write a hello world function in Python" | claude code --headless

# Check if MCP server is running
python organs/D-Gateway/mcp_server/server.py
```

## Scaling and Production Considerations

For production use, consider:

1. **Multiple instances**: Deploy multiple Claude Code workers for higher throughput
2. **Load balancing**: Use the capability registry to distribute tasks across instances
3. **Monitoring**: Implement health checks and monitoring for worker status
4. **Resource management**: Configure appropriate resource quotas per worker

## Conclusion

This guide demonstrates how to set up Claude Code for headless execution within the SharedBrain system. The same patterns can be applied to other AI coding tools by creating specialized worker classes that inherit from the base `CliAvatarWorker` and implementing tool-specific context injection and command construction.

The architecture provides secure, isolated execution of external tools while maintaining integration with the SharedBrain orchestration system.
