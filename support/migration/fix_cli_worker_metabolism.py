
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import re

with open('organs/D-Execution/organs/engine/cli_avatar_worker.py') as f:
    content = f.read()

# Make sure metabolism is imported
if 'from engine.context_injector import ContextInjector' in content:
    content = content.replace(
        'from engine.context_injector import ContextInjector',
        'from engine.context_injector import ContextInjector\n            import sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__)))); from D_Economy.organs.metabolism import MetabolicMonitor, StarvationError'
    )
elif 'import logging' in content:
    content = content.replace('import logging', 'import logging\nimport traceback\n')

# Inject the MetabolicMonitor around the subprocess
replacement = """
        try:
            logger.info(f"[{self.worker_id}] Spawning {self.cli_command[0]} in {sandbox_path}")

            # Retrieve budget from message or default to 30 EU
            budget_eu = float(msg.get('budget', 30.0))

            # Execute with STRICT Workdir and ENV
            process = subprocess.Popen(
                cmd,
                env=env,
                cwd=sandbox_path,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            # Attach the OS-level metabolic kill switch
            monitor = MetabolicMonitor(pid=process.pid, worker_id=self.worker_id, budget_eu=budget_eu)
            monitor.start()

            stdout, stderr = process.communicate()

            # Harvest EU consumed
            consumed_eu = monitor.stop()

            if process.returncode == -9 or process.returncode == 9: # SIGKILL
                logger.warning(f"[{self.worker_id}] Execution terminated due to starvation.")
                result_content = f"EXECUTION TERMINATED: StarvationError. Budget of {budget_eu} EU exceeded."
            elif process.returncode == 0:
                logger.info(f"[{self.worker_id}] Execution successful (Consumed: {consumed_eu:.2f} EU).")
                result_content = f"Process exited successfully (Consumed {consumed_eu:.2f} EU). Output:\\n{stdout[-1000:]}"
            else:
                logger.warning(f"[{self.worker_id}] Execution failed (Code: {process.returncode}).")
                result_content = f"EXECUTION FAILED (Consumed {consumed_eu:.2f} EU).\\nSTDOUT: {stdout}\\nSTDERR: {stderr}"

            wm.cleanup_workspace(self.worker_id, task_id)

            agent_send(
                source=self.worker_id,
                target=msg['source'],
                phase=msg['phase'],
                summary=f"Result: {msg['summary']}",
                content=result_content
            )
"""

# Regex substitution
new_content = re.sub(
    r'        try:\n            logger\.info\(f"\[self\.worker_id\] Spawning \{self\.cli_command\[0\]\}.*?            agent_send\(.*?\)',
    replacement,
    content,
    flags=re.DOTALL
)

with open('organs/D-Execution/organs/engine/cli_avatar_worker.py', 'w') as f:
    f.write(new_content)

