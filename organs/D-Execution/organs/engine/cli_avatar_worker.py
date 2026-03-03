# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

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

import asyncio
import logging
import os
import sys
import threading
import time

try:
    project_root = os.environ.get("BOS_ROOT")
    if not project_root:
        # Fallback to finding the root based on known directory structures
        current_dir = os.path.dirname(os.path.abspath(__file__))
        while current_dir != "/":
            if os.path.exists(os.path.join(current_dir, "nucleus")) and os.path.exists(
                os.path.join(current_dir, "organs")
            ):
                project_root = current_dir
                break
            current_dir = os.path.dirname(current_dir)

    if project_root and project_root not in sys.path:
        sys.path.insert(0, project_root)
except Exception:
    pass


# Standard imports
from Z_Microkernel.organs.bos_agent_router_bridge import agent_ack, agent_receive, agent_send
from Z_Microkernel.organs.capability_registry import AgentCard, CapabilityRegistry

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

    def __init__(
        self, worker_id: str, cli_command: list[str], persona: str, capabilities: list[str]
    ):
        self.worker_id = worker_id
        self.cli_command = cli_command  # e.g., ["claude", "-p"]
        self.persona = persona
        self.capabilities = capabilities
        self.registry = CapabilityRegistry()
        self._running = False
        self._thread = None

    def start(self):
        """Register the worker and start the polling loop in a background thread."""
        logger.info(
            f"[{self.worker_id}] Starting CLI Avatar Worker for '{self.persona}' using cmd: {' '.join(self.cli_command)}"
        )

        # 1. Register with CapabilityRegistry
        card = AgentCard(
            agent_id=self.worker_id,
            agent_instance_id=self.worker_id,
            persona=self.persona,
            capabilities=self.capabilities,
            max_concurrency=1,  # CLI tools usually block
            endpoint="cli_subprocess_wrapper",
        )
        self.registry.register(card)

        self._running = True

        # Run the async polling loop in a new thread to not block the main event loop
        def run_async_loop():
            import asyncio

            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self._polling_loop())

        self._thread = threading.Thread(
            target=run_async_loop, daemon=True, name=f"CliAvatar-{self.worker_id}"
        )
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    async def _polling_loop(self):
        while self._running:
            try:
                # 2. Heartbeat to keep the worker active in the Swarm registry
                self.registry.heartbeat(self.worker_id, {"current_load": 0})

                # 3. Check Inbox for Symphony tasks
                messages = agent_receive(target=self.worker_id)
                for msg in messages:
                    logger.info(
                        f"[{self.worker_id}] Task received from {msg['source']}: {msg['summary']}"
                    )

                    # Acknowledge receipt immediately so the sender knows it's being worked on
                    agent_ack(msg["id"])

                    # 4. Execute the task by spawning the external CLI process
                    await self._execute_cli_task(msg)

                await asyncio.sleep(3)
            except Exception as e:
                logger.error(f"[{self.worker_id}] Error in polling loop: {e}")
                await asyncio.sleep(3)

    async def _execute_cli_task(self, msg: dict):
        """Spawn the CLI tool and inject the Holo-Context."""
        logger.info(f"[{self.worker_id}] Preparing HCI Context for Phase {msg['phase']}...")

        try:
            import asyncio
            import sys

            from engine.context_injector import ContextInjector

            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            from D_Economy.organs.metabolism import MetabolicMonitor, StarvationError  # noqa: F401
            from workspace_manager import WorkspaceManager
        except ImportError:
            import asyncio
            import sys

            sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
            from engine.context_injector import ContextInjector

            sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            from workspace_manager import WorkspaceManager

        # 1. Allocate Physical Sandbox (Workdir)
        wm = WorkspaceManager()
        # For dynamic workers, we create a layer 1/2 sandbox based on task_id
        task_id = msg["id"]
        sandbox_path = wm.allocate_agent_workspace(self.worker_id, task_id)

        # 2. Inject Holo-Context via ENV
        env = ContextInjector.prepare_environment(self.persona, sandbox_path)

        # 3. Generate Hi-Fi Density Prompt
        task_prompt = ContextInjector.generate_hifi_prompt(self.persona, msg, sandbox_path)

        cmd = self.cli_command + [task_prompt]

        try:
            logger.info(f"[{self.worker_id}] Spawning {self.cli_command[0]} in {sandbox_path}")
            start_time = time.time()

            # Execute with STRICT Workdir and ENV using asyncio
            process = await asyncio.create_subprocess_exec(
                *cmd,
                env=env,
                cwd=sandbox_path,  # Physical enforcement of directory
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            # Start Metabolic Monitor (Rule-R)
            try:
                from D_Economy.organs.metabolism import MetabolicMonitor

                monitor = MetabolicMonitor(process.pid, self.worker_id, budget_eu=300.0)
                monitor.start()
            except ImportError:
                logger.warning(
                    f"[{self.worker_id}] MetabolicMonitor not available. Skipping Rule-R enforcement."
                )
                monitor = None

            stdout_bytes, stderr_bytes = await process.communicate()
            stdout = stdout_bytes.decode("utf-8") if stdout_bytes else ""
            stderr = stderr_bytes.decode("utf-8") if stderr_bytes else ""
            duration = time.time() - start_time

            if monitor:
                monitor.stop()

            if process.returncode == 0:
                logger.info(f"[{self.worker_id}] Execution successful ({duration:.2f}s).")
                # Clean up sandbox
                wm.cleanup_workspace(self.worker_id, task_id)
                result_content = "Process exited successfully. Output:\n" + stdout[-1000:]
            else:
                logger.warning(f"[{self.worker_id}] Execution failed (Code: {process.returncode}).")
                result_content = f"EXECUTION FAILED.\nSTDOUT: {stdout}\nSTDERR: {stderr}"
            agent_send(
                source=self.worker_id,
                target=msg["source"],
                phase=msg["phase"],
                summary=f"Result: {msg['summary']}",
                content=result_content,
            )

        except Exception as e:
            logger.error(f"[{self.worker_id}] Failed to spawn CLI: {e}")
            agent_send(
                source=self.worker_id,
                target=msg["source"],
                phase=msg["phase"],
                summary="Error",
                content=str(e),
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
        capabilities=["sys.shell", "test.dummy"],
    )

    worker.start()
    print("Worker started. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        worker.stop()
        print("Worker stopped.")
