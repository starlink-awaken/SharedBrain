"""
---
Type: Engine Component
Status: EXPERIMENTAL
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-13_omni_bus_axiom.md
Layer: L3
Constraint: "[!!] MUST USE SUBPROCESS.POPEN SECURELY. MUST INJECT ROLE ENVIRONMENT."
Summary: 'CLI Avatar Worker - Wraps external Agent CLIs (e.g. claude-code) as passive workers in the Swarm.'
Tags:
- worker
- swarm
- cli
- avatar
---
"""

import logging
import os
import subprocess

# Set up relative imports for B-OS components
import sys
import threading
import time

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

try:
    from nucleus.Z_Microkernel.organs.bos_agent_router_bridge import (
        agent_ack,
        agent_receive,
        agent_send,
    )
    from nucleus.Z_Microkernel.organs.capability_registry import AgentCard, CapabilityRegistry
except ImportError:
    import importlib
    bridge = importlib.import_module("nucleus.Z-Microkernel.organs.bos_agent_router_bridge")
    registry_mod = importlib.import_module("nucleus.Z-Microkernel.organs.capability_registry")
    agent_send = bridge.agent_send
    agent_receive = bridge.agent_receive
    agent_ack = bridge.agent_ack
    CapabilityRegistry = registry_mod.CapabilityRegistry
    AgentCard = registry_mod.AgentCard

logger = logging.getLogger("bos_daemon.cli_avatar_worker")

class CliAvatarWorker:
    """
    A worker that acts as a physical body for an external CLI (like claude-code).
    It listens to the bos_agent_router message bus. When a task arrives, it:
    1. Prepares the role context (Persona, Constraints).
    2. Injects this context via Environment Variables (e.g., BOS_ROLE_CONTEXT).
    3. Spawns the CLI tool as a subprocess.
    4. Waits for the tool to finish and sends the result back to the sender.
    """
    def __init__(self, worker_id: str, cli_command: list[str], persona: str, capabilities: list[str]):
        self.worker_id = worker_id
        self.cli_command = cli_command # e.g., ["claude", "-p"]
        self.persona = persona
        self.capabilities = capabilities
        self.registry = CapabilityRegistry()
        self._running = False
        self._thread = None

    def start(self):
        """Register the worker and start the polling loop in a background thread."""
        logger.info(f"[{self.worker_id}] Starting CLI Avatar Worker for '{self.persona}' using cmd: {' '.join(self.cli_command)}")

        # 1. Register with CapabilityRegistry
        card = AgentCard(
            agent_id=self.worker_id,
            agent_instance_id=self.worker_id,
            persona=self.persona,
            capabilities=self.capabilities,
            max_concurrency=1, # CLI tools usually block
            endpoint="cli_subprocess_wrapper"
        )
        self.registry.register(card)

        self._running = True
        self._thread = threading.Thread(target=self._polling_loop, daemon=True, name=f"CliAvatar-{self.worker_id}")
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    def _polling_loop(self):
        while self._running:
            try:
                # 2. Heartbeat to keep the worker active in the Swarm registry
                self.registry.heartbeat(self.worker_id, {"current_load": 0})

                # 3. Check Inbox for Symphony tasks
                messages = agent_receive(target=self.worker_id)
                for msg in messages:
                    logger.info(f"[{self.worker_id}] Task received from {msg['source']}: {msg['summary']}")

                    # Acknowledge receipt immediately so the sender knows it's being worked on
                    agent_ack(msg['id'])

                    # 4. Execute the task by spawning the external CLI process
                    self._execute_cli_task(msg)

                time.sleep(3)
            except Exception as e:
                logger.error(f"[{self.worker_id}] Error in polling loop: {e}")
                time.sleep(3)

    def _execute_cli_task(self, msg: dict):
        """Spawn the CLI tool and inject the role context."""
        logger.info(f"[{self.worker_id}] Spawning CLI Process for Phase {msg['phase']}...")

        # Prepare the execution environment (The Possession)
        env = os.environ.copy()

        # Inject the Persona/Role context
        # In a real dynamic scenario, this could be a large JSON string or markdown block
        env["BOS_ROLE_NAME"] = self.persona
        env["BOS_TASK_SUMMARY"] = str(msg.get("summary", ""))
        env["BOS_TASK_PHASE"] = str(msg.get("phase", ""))

        # Build the final command. We append the actual task content to the CLI command.
        # This assumes the CLI accepts a prompt as its final arguments, or we pass it via stdin.
        # For this implementation, we'll assume the last element of self.cli_command is the prompt flag.

        # Construct the prompt
        task_prompt = f"You are acting as {self.persona} in B-OS Phase {msg['phase']}. Task: {msg['content']}"
        if msg.get("constraints"):
            task_prompt += f" Constraints: {msg['constraints']}"

        cmd = self.cli_command + [task_prompt]

        try:
            # Execute the external process
            logger.info(f"[{self.worker_id}] Running: {' '.join(cmd)}")
            start_time = time.time()

            # Use subprocess to run the CLI tool and capture output
            process = subprocess.Popen(
                cmd,
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            stdout, stderr = process.communicate()
            duration = time.time() - start_time

            if process.returncode == 0:
                logger.info(f"[{self.worker_id}] CLI execution successful ({duration:.2f}s).")
                result_content = stdout.strip()
                if not result_content:
                    result_content = "Process exited successfully with no output."
            else:
                logger.warning(f"[{self.worker_id}] CLI execution failed (Code: {process.returncode}).")
                result_content = f"EXECUTION FAILED.\nSTDOUT: {stdout}\nSTDERR: {stderr}"

            # Reply to the sender (Master/Orchestrator) with the results
            agent_send(
                source=self.worker_id,
                target=msg['source'],
                phase=msg['phase'],
                summary=f"Result: {msg['summary']}",
                content=result_content
            )
            logger.info(f"[{self.worker_id}] Results sent back to {msg['source']}.")

        except Exception as e:
            logger.error(f"[{self.worker_id}] Failed to spawn CLI process: {e}")
            agent_send(
                source=self.worker_id,
                target=msg['source'],
                phase=msg['phase'],
                summary=f"Error executing {msg['summary']}",
                content=str(e)
            )

if __name__ == "__main__":
    # A quick standalone test for the CLI Avatar Worker
    logging.basicConfig(level=logging.INFO)
    print("Testing CliAvatarWorker standalone mode...")

    # We use 'echo' as a dummy CLI tool to test the wrapper
    # In reality, this would be ["claude-code", "--prompt"] or ["aider", "--message"]
    dummy_cli = ["echo", "[Dummy CLI Output] Processing prompt:"]

    worker = CliAvatarWorker(
        worker_id="test_cli_worker_01",
        cli_command=dummy_cli,
        persona="Dummy Shell Executor",
        capabilities=["sys.shell", "test.dummy"]
    )

    worker.start()
    print("Worker started. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        worker.stop()
        print("Worker stopped.")
