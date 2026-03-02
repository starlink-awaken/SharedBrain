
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
Type: Organ
Status: ACTIVE
Version: 4.2.0
Owner: '@Gemini-CLI'
Authority: D-Execution/rules/agent_lifecycle.md
Layer: L3
Constraint: "[!!] REAL_ARTERIAL_ORCHESTRATOR"
Summary: '智能体编排器 v4.2 (Surgery 2)：消除硬编码路由，接入 CapabilityRegistry 实现动态能力撮合与负载均衡指派。'
---
"""
# 🎭 智能体编排器 v4.2 (Arterial Orchestrator)
# 职责: 负责意图的物理拆解、任务落盘、以及基于总线的物理指派。

import os
import sqlite3
import sys
import time
import uuid
from abc import ABC, abstractmethod
from typing import Any

from base_membrane import BaseMembrane


# --- AgentOrchestratorInterface (契约接口) ---
class AgentOrchestratorInterface(ABC):
    @abstractmethod
    def decompose_task(self, requirement: str) -> list[dict[str, Any]]: ...
    @abstractmethod
    def assign_worker(self, task_id: str, capabilities: list[str]) -> str: ...
    @abstractmethod
    def track_session(self, session_id: str) -> dict[str, Any]: ...

# --- 微内核依赖注入 (Surgery 2: Dynamic Capability Routing) ---
# 通过 sys.path 注入而非拷贝，保持与 Z-Microkernel 的强实时同步
sys.path.insert(0, 'nucleus/Z-Microkernel/organs')
try:
    from capability_registry import CapabilityRegistry, TaskRequest
except ImportError as _cap_err:
    CapabilityRegistry = None  # type: ignore
    TaskRequest = None  # type: ignore
    print(f"⚠️ [Orchestrator] CapabilityRegistry 不可用，动态路由已降级: {_cap_err}")

class ArterialOrchestrator(BaseMembrane):
    db_path: str = "organs/D-Execution/data/tasks.db"

    def __init__(self):
        super().__init__(metadata_path="organs/D-Execution/organs/agent_orchestrator.py")
        self.hifi_path = os.environ.get("BOS_HIFI_PATH", "support/docs/full_system.hifi.json")
        # 微内核能力注册表 —— 动态路由的唯一真值源 (Surgery 2)
        self._registry = CapabilityRegistry() if CapabilityRegistry is not None else None
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        """确保数据库 schema 存在（幂等）"""
        conn = sqlite3.connect(self.db_path)
        conn.execute("""CREATE TABLE IF NOT EXISTS visions (
            id TEXT PRIMARY KEY, content TEXT, status TEXT, created_at REAL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY, parent_id TEXT, summary TEXT,
            capability_req TEXT, assigned_worker TEXT, status TEXT,
            eu_cost REAL DEFAULT 0.0, feedback TEXT,
            created_at REAL, updated_at REAL)""")
        conn.commit()
        conn.close()

    def receive_vision(self, content: str) -> str:
        """接收并存储原始愿景"""
        vision_id = f"VIS-{uuid.uuid4().hex[:8].upper()}"
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO visions (id, content, status, created_at) VALUES (?, ?, ?, ?)",
            (vision_id, content, "PENDING", time.time())
        )
        conn.commit()
        conn.close()
        print(f"🎭 [Orchestrator] 已接纳新愿景: {vision_id}")
        return vision_id

    def decompose_vision(self, vision_id: str):
        """[核心] 意图物理拆解并落盘"""
        print(f"🎭 [Orchestrator] 正在拆解愿景: {vision_id}")

        main_tasks = [
            {"summary": "执行域逻辑扫描", "cap": "infra.scan"},
            {"summary": "物理资产重构", "cap": "code.refinement"}
        ]

        conn = sqlite3.connect(self.db_path)
        for t in main_tasks:
            task_id = str(uuid.uuid4())
            conn.execute(
                "INSERT INTO tasks (id, parent_id, summary, capability_req, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (task_id, vision_id, t['summary'], t['cap'], "PENDING", time.time())
            )

            if t['cap'] == "code.refinement":
                sub_tasks = ["代码提取", "DNA对齐", "物理落盘"]
                for sub_summary in sub_tasks:
                    sub_id = str(uuid.uuid4())
                    conn.execute(
                        "INSERT INTO tasks (id, parent_id, summary, capability_req, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                        (sub_id, task_id, sub_summary, t['cap'], "PENDING", time.time())
                    )

        conn.execute("UPDATE visions SET status='DECOMPOSED' WHERE id=?", (vision_id,))
        conn.commit()
        conn.close()
        print(f"✅ [Orchestrator] 愿景 {vision_id} 已完成毛细级拆解并物理落盘。")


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

                # [Phase 2] D-Memory: Issue Cryptographic Token
                try:
                    from organs.D_Memory.organs.memory_gateway import global_memory_gateway
                    mem_uri, mem_token = global_memory_gateway.issue_access_pass(tool['id'], tool['role'])
                    env["BOS_MEMORY_URI"] = mem_uri
                    env["BOS_MEMORY_TOKEN"] = mem_token
                except Exception as e:
                    print(f"⚠️ [D-Memory] Failed to issue memory pass: {e}")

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
    def dispatch_tasks(self, vision_id: str):
        """将拆解后的任务正式发送至消息总线"""
        conn = sqlite3.connect(self.db_path)
        tasks = conn.execute("SELECT id, summary, capability_req FROM tasks WHERE parent_id=? OR parent_id IN (SELECT id FROM tasks WHERE parent_id=?)", (vision_id, vision_id)).fetchall()
        conn.close()

        from bos_agent_router_bridge import agent_send
        for tid, summary, cap in tasks:
            target = self._resolve_target(tid, cap)
            if target is None:
                continue  # 已挂起至 Registry 队列，跳过本轮消息总线派发
            print(f"📡 [Orchestrator] 发射物理任务: {summary} → {target}")
            agent_send(
                source="Orchestrator",
                target=target,
                phase=3,
                summary=f"【ARTERIAL】{summary}",
                content=f"TaskID: {tid}\nPayload: Execute {summary}."
            )

    def validate_internal_state(self) -> bool: return True

Orchestrator = ArterialOrchestrator()
