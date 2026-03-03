# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import re

with open("organs/D-Execution/organs/engine/cli_avatar_worker.py") as f:
    content = f.read()

# Replace the old _execute_cli_task with the new HCI-aware version
replacement = """
    def _execute_cli_task(self, msg: dict):
        \"\"\"Spawn the CLI tool and inject the Holo-Context.\"\"\"
        logger.info(f"[{self.worker_id}] Preparing HCI Context for Phase {msg['phase']}...")

        try:
            from workspace_manager import WorkspaceManager
            from engine.context_injector import ContextInjector
        except ImportError:
            import sys, os
            sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
            from workspace_manager import WorkspaceManager
            from engine.context_injector import ContextInjector

        # 1. Allocate Physical Sandbox (Workdir)
        wm = WorkspaceManager()
        # For dynamic workers, we create a layer 1/2 sandbox based on task_id
        task_id = msg['id']
        sandbox_path = wm.allocate_agent_workspace(self.worker_id, task_id)

        # 2. Inject Holo-Context via ENV
        env = ContextInjector.prepare_environment(self.persona, sandbox_path)

        # 3. Generate Hi-Fi Density Prompt
        task_prompt = ContextInjector.generate_hifi_prompt(self.persona, msg, sandbox_path)

        cmd = self.cli_command + [task_prompt]

        try:
            logger.info(f"[{self.worker_id}] Spawning {self.cli_command[0]} in {sandbox_path}")
            start_time = time.time()

            # Execute with STRICT Workdir and ENV
            process = subprocess.Popen(
                cmd,
                env=env,
                cwd=sandbox_path, # Physical enforcement of directory
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            stdout, stderr = process.communicate()
            duration = time.time() - start_time

            if process.returncode == 0:
                logger.info(f"[{self.worker_id}] Execution successful ({duration:.2f}s).")
                # Clean up sandbox
                wm.cleanup_workspace(self.worker_id, task_id)
                result_content = "Process exited successfully. Output:\n" + stdout[-1000:]
            else:
                logger.warning(f"[{self.worker_id}] Execution failed (Code: {process.returncode}).")
                result_content = f"EXECUTION FAILED.\\nSTDOUT: {stdout}\\nSTDERR: {stderr}"

            agent_send(
                source=self.worker_id,
                target=msg['source'],
                phase=msg['phase'],
                summary=f"Result: {msg['summary']}",
                content=result_content
            )

        except Exception as e:
            logger.error(f"[{self.worker_id}] Failed to spawn CLI: {e}")
            agent_send(source=self.worker_id, target=msg['source'], phase=msg['phase'], summary="Error", content=str(e))
"""

new_content = re.sub(
    r'    def _execute_cli_task\(self, msg: dict\):.*?(?=\nif __name__ == "__main__":)',
    replacement,
    content,
    flags=re.DOTALL,
)

with open("organs/D-Execution/organs/engine/cli_avatar_worker.py", "w") as f:
    f.write(new_content)
