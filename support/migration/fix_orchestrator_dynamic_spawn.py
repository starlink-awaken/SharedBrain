# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import re

with open("organs/D-Execution/organs/agent_orchestrator.py") as f:
    content = f.read()

replacement = """
    def _resolve_target(self, task_id: str, capability: str) -> str | None:
        if self._registry is None or TaskRequest is None:
            return None

        request = TaskRequest(
            task_id=task_id,
            required_capabilities=[capability],
        )
        instance_id = self._registry.find_best_agent(request)

        if instance_id:
            print(f"✅ [Orchestrator] 能力 '{capability}' 撮合至在线实例: {instance_id}")
            return instance_id

        # 动态扫描与拉起 (On-Demand CLI Spawning)
        print(f"⚠️ [Orchestrator] 无在线实例。尝试动态拉起外部工具补位 '{capability}'...")

        # 定义一个备用军械库 (可以从 YAML 中读取，这里硬编码演示)
        armory = {
            "code.refinement": {"cmd": "claude -p", "role": "On-Demand Coder", "id": "ondemand_claude"},
            "infra.scan": {"cmd": "echo '[Mock Aider] Scanning...'", "role": "On-Demand Scanner", "id": "ondemand_aider"}
        }

        if capability in armory:
            tool = armory[capability]
            import subprocess
            import os
            import threading

            def _spawn_cli_worker():
                print(f"🚀 [Orchestrator] 拉起按需进程: {tool['id']} ({tool['cmd']})")
                env = os.environ.copy()
                env["BOS_ROLE_NAME"] = tool['role']
                # 让 CLI 知道 MCP 服务器的入口
                env["MCP_SERVER_URL"] = "sqlite://~/.bos-mcp/messages.db"

                cmd_parts = tool["cmd"].split()
                # 这里假设外部工具知道如何处理这些变量或执行命令。
                # 由于是演示，我们用 subprocess.run 模拟它的短暂存活。
                # 真实情况中，如果这个 CLI 原生支持 MCP，它启动后会自动连上来。
                # 我们这里为了闭环，用之前写的 CliAvatarWorker 包一层。
                from engine.cli_avatar_worker import CliAvatarWorker
                worker = CliAvatarWorker(
                    worker_id=tool["id"],
                    cli_command=cmd_parts,
                    persona=tool["role"],
                    capabilities=[capability]
                )
                worker.start()
                # 我们让这个按需启动的 Worker 活 15 秒钟处理这个任务，然后自杀释放资源。
                time.sleep(15)
                worker.stop()
                print(f"💀 [Orchestrator] 按需进程 {tool['id']} 已销毁。")

            t = threading.Thread(target=_spawn_cli_worker)
            t.start()

            # 告诉 Orchestrator，包裹投递到刚拉起的这个 ID
            return tool['id']

        print(f"⚠️ [Orchestrator] 军械库中无 '{capability}' 对应工具，任务 {task_id} 进入待调度队列")
        self._registry.submit_task(request)
        return None
"""

new_content = re.sub(
    r"    def _resolve_target\(self, task_id: str, capability: str\) -> str \| None:.*?(?=    def dispatch_tasks)",
    replacement,
    content,
    flags=re.DOTALL,
)

with open("organs/D-Execution/organs/agent_orchestrator.py", "w") as f:
    f.write(new_content)
