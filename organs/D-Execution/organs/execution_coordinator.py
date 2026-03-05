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
Version: 2.0.0
Owner: '@Kiro'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L2
Constraint: "[!!] EXECUTION_COORDINATOR_BOS_URI"
---

Execution Coordinator - 执行协调器

职责:
- 协调 Agent 和 Tool 的交互
- Agent 可以通过此协调器调用 Tool
- 实现 BOS-URI 路由

作者: Kiro (Phase 3 - T3.3)
日期: 2026-03-01
状态: 生产就绪
"""

import sys
import time
import os
from typing import Any

sys.path.insert(0, "nucleus/Z-Microkernel/organs")
from base_membrane import BaseMembrane


class ExecutionCoordinator(BaseMembrane):
    """执行协调器 - 协调 Agent 和 Tool 之间的交互"""

    def __init__(self, agent_orchestrator=None, tool_dispatcher=None):
        """
        初始化执行协调器

        Args:
            agent_orchestrator: AgentOrchestrator 实例
            tool_dispatcher: ToolDispatcher 实例
        """
        super().__init__(metadata_path="D-Execution/organs/execution_coordinator.py")

        # 延迟导入以避免循环依赖
        if agent_orchestrator is None:
            from organs.D_Execution.organs.agent_orchestrator import Orchestrator

            agent_orchestrator = Orchestrator

        if tool_dispatcher is None:
            from organs.D_Execution.organs.tool_dispatcher import Dispatcher

            tool_dispatcher = Dispatcher

        self.agent_orchestrator = agent_orchestrator
        self.tool_dispatcher = tool_dispatcher
        self.execution_log: list[dict[str, Any]] = []

        # 注入资源锁注册表 (Surgery 7: Semantic Locking)
        try:
            from organs.D_Execution.organs.resource_lock import ResourceLockRegistry

            self.lock_registry = ResourceLockRegistry()
        except ImportError:
            self.lock_registry = None

        print("[*] ExecutionCoordinator initialized")

    def call(self, uri: str, params: dict[str, Any] = None) -> Any:
        """
        通过 BOS-URI 调用资源

        支持的 URI 格式:
        - bos://agent/{agent_id}/start
        - bos://agent/{agent_id}/stop
        - bos://agent/{agent_id}/status
        - bos://tool/{tool_id}/{action}
        - bos://execution/status
        - bos://execution/log

        Args:
            uri: BOS-URI 字符串
            params: 调用参数

        Returns:
            result: 调用结果 (类型取决于具体资源)
        """
        # 执行代谢检查
        self._constraint_check(f"uri_call: {uri}")

        try:
            # 使用 BOSUri 进行严谨解析
            from nucleus.interfaces.bos_uri import BOSUri
            parsed = BOSUri.parse(uri)
            domain = parsed.domain
            resource = parsed.resource
            action = parsed.action

        except Exception as e:
            return {"status": "error", "message": f"URI Parse Error: {str(e)}"}

        start_time = time.time()
        
        # Task Workspace Injection (Harness V2)
        sandbox_dir = None
        task_id = None
        if params and isinstance(params, dict):
            task_id = params.get("_task_id")
            if task_id:
                try:
                    from nucleus.Z_Microkernel.engine.workspace_manager import Manager as ws_manager
                    ws_res = ws_manager.get_or_create_workspace(task_id)
                    if ws_res.get("status") == "success":
                        sandbox_dir = ws_res.get("path")
                        params["_sandbox_dir"] = sandbox_dir # 传递给 ToolDispatcher
                except Exception as e:
                    print(f"⚠️ [Coordinator] Failed to allocate workspace for {task_id}: {e}")

        # 记录执行日志
        log_entry = {
            "timestamp": start_time,
            "uri": uri,
            "domain": domain,
            "resource": resource,
            "action": action,
            "params": params,
            "workspace": sandbox_dir
        }

        # 路由到对应的处理器
        try:
            if domain == "agent":
                result = self._handle_agent_call(resource, action, params)
            elif domain == "tool":
                result = self._handle_tool_call(resource, action, params)
            elif domain == "execution":
                result = self._handle_execution_call(resource, params)
            elif domain == "economy":
                result = self._handle_economy_call(resource, action, params)
            elif domain == "genesis":
                # Delegate directly to genesis via local import for test/prototype
                from organs.D_Genesis.organs.evolution_forge import global_forge
                result = global_forge._handle_archetype_distill(params or {})
            else:
                result = {"status": "error", "message": f"Unknown domain: {domain}"}

            log_entry["result"] = result
            log_entry["status"] = result.get("status", "unknown")

        except Exception as e:
            result = {"status": "error", "message": str(e)}
            log_entry["result"] = result
            log_entry["status"] = "error"

        # 记录全链路追踪
        try:
            from nucleus.Z_Microkernel.engine.trace_provider import Tracer
            duration_ms = (time.time() - start_time) * 1000
            
            # 使用 parent_span_id（如果 params 中显式传递），否则为 None
            parent_span_id = params.get("_parent_span_id") if isinstance(params, dict) else None
            
            Tracer.record_span(
                trace_id=parsed.trace_id,
                span_id=parsed.span_id,
                parent_span_id=parent_span_id,
                uri=uri,
                status=result.get("status", "unknown"),
                duration_ms=duration_ms,
                agent_id=os.environ.get("BOS_AGENT_ID", "UNKNOWN"),
                metadata={"action": action}
            )
        except ImportError:
            pass

        # 保存日志
        self.execution_log.append(log_entry)

        # 限制日志大小
        if len(self.execution_log) > 1000:
            self.execution_log = self.execution_log[-1000:]

        return result

    def _handle_agent_call(
        self, agent_id: str, action: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        """处理 Agent 相关的调用"""
        if action == "start":
            instance_id = self.agent_orchestrator.start_agent(agent_id)
            return {"status": "success", "instance_id": instance_id, "agent_id": agent_id}

        elif action == "stop":
            success = self.agent_orchestrator.stop_agent(agent_id)
            return {"status": "success" if success else "error", "agent_id": agent_id}

        elif action == "status":
            status = self.agent_orchestrator.get_status()
            # 过滤出指定的 agent
            agent_info = next((a for a in status["agents"] if a["id"] == agent_id), None)
            if agent_info:
                return {"status": "success", "agent": agent_info}
            else:
                return {"status": "error", "message": f"Agent '{agent_id}' not found"}

        else:
            return {"status": "error", "message": f"Unknown agent action: {action}"}

    def _handle_tool_call(
        self, tool_id: str, action: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        """处理 Tool 相关的调用"""
        if not action:
            return {"status": "error", "message": "Tool action is required"}

        return self.tool_dispatcher.call(tool_id, action, params)

    def _handle_execution_call(self, resource: str, params: dict[str, Any]) -> dict[str, Any]:
        """处理 Execution 相关的调用"""
        if resource == "status":
            agent_status = self.agent_orchestrator.get_status()
            tool_list = self.tool_dispatcher.list_tools()

            return {
                "status": "success",
                "agents": agent_status,
                "tools": {"total": len(tool_list), "list": tool_list},
                "execution_log_size": len(self.execution_log),
            }

        elif resource == "log":
            limit = params.get("limit", 100) if params else 100
            return {"status": "success", "logs": self.execution_log[-limit:]}

        else:
            return {"status": "error", "message": f"Unknown execution resource: {resource}"}

    def _handle_economy_call(
        self, resource: str, action: str, params: dict[str, Any]
    ) -> dict[str, Any]:
        """处理 Economy 相关的调用"""
        try:
            # 动态导入以避免循环依赖
            sys.path.insert(0, "organs/D-Economy/organs")
            from energy_ledger import EnergyLedger

            # 当前使用单例或新实例 (简化版：假设 Ledger 是无状态或有自己持久化的)
            ledger = EnergyLedger()

            if resource == "ledger":
                return ledger.call(action, params)
            else:
                return {"status": "error", "message": f"Unknown economy resource: {resource}"}
        except Exception as e:
            return {"status": "error", "message": f"Economy bridge error: {str(e)}"}

    def agent_call_tool(
        self, agent_id: str, tool_id: str, action: str, params: dict[str, Any] = None
    ) -> dict[str, Any]:
        """
        Agent 调用 Tool 的便捷方法

        Args:
            agent_id: 调用方 Agent ID
            tool_id: 目标工具 ID
            action: 工具动作
            params: 参数

        Returns:
            result: 工具调用结果
        """
        # 1. 语义锁检查 (Phase 1 Evolution)
        uri = f"bos://tool/{tool_id}/{action}"
        if hasattr(self, "lock_registry") and self.lock_registry:
            lock = self.lock_registry.get_lock(uri)
            if lock and lock["agent_id"] != agent_id:
                return {
                    "status": "error",
                    "message": f"Resource is locked by another agent: {lock['agent_id']}",
                }

        # Task Workspace Injection
        if params and isinstance(params, dict):
            task_id = params.get("_task_id")
            if task_id and "_sandbox_dir" not in params:
                try:
                    from nucleus.Z_Microkernel.engine.workspace_manager import Manager as ws_manager
                    ws_res = ws_manager.get_or_create_workspace(task_id)
                    if ws_res.get("status") == "success":
                        params["_sandbox_dir"] = ws_res.get("path")
                except Exception:
                    pass

        # 2. 记录调用来源
        log_entry = {
            "timestamp": time.time(),
            "type": "agent_call_tool",
            "agent_id": agent_id,
            "tool_id": tool_id,
            "action": action,
            "params": params,
        }

        # 调用工具
        result = self.tool_dispatcher.call(tool_id, action, params)

        log_entry["result"] = result
        log_entry["status"] = result.get("status", "unknown")

        # 保存日志
        self.execution_log.append(log_entry)

        return result

    def get_execution_log(self, limit: int = 100) -> list[dict[str, Any]]:
        """
        获取执行日志

        Args:
            limit: 返回的日志条数

        Returns:
            logs: 执行日志列表
        """
        return self.execution_log[-limit:]

    def clear_log(self) -> None:
        """清空执行日志"""
        self.execution_log = []
        print("[*] Execution log cleared")

    def validate_internal_state(self) -> bool:
        """验证内部状态"""
        return self.agent_orchestrator is not None and self.tool_dispatcher is not None


# 全局单例
Coordinator = ExecutionCoordinator()
