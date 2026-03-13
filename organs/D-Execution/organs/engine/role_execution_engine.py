from __future__ import annotations

import logging
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from typing import Any


# ---------------------------------------------------------------------------
# Path bootstrap – consolidate sys.path manipulation into one place so that
# modules can be found regardless of the working directory.  We only insert
# each path once to keep sys.path clean.
# ---------------------------------------------------------------------------
def _ensure_paths() -> None:
    _root = Path(__file__).parent.parent.parent.parent.parent  # SharedBrain root
    _entries = [
        str(_root / "nucleus" / "interfaces"),
        str(_root / "nucleus" / "Z-Microkernel" / "organs"),
        str(_root / "organs" / "D-Memory" / "organs"),
        str(Path(__file__).parent.parent / "mapping"),
    ]
    for _entry in _entries:
        if _entry not in sys.path:
            sys.path.insert(0, _entry)

_ensure_paths()

from synapse import MessageEnvelope
from synapse_registry import SynapseRegistry, get_synapse_registry
from synapse_router import SynapseRouter, get_synapse_router

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Role_Execution_Engine
# 内涵 ≝ {Execute, Orchestrate, Synthesize}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Role_Tasks)}
# 功能 ⊢ {RoleTaskExecution, ContextSynthesis, MemoryIntegration, ResultAggregation}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/interfaces/synapse.py
Layer: L3
Summary: 'Role Execution Engine - Bridge between Role system and Synapse workers'
Tags:
- role
- execution
- synapse
- orchestration
---
"""

_log = logging.getLogger(__name__)

# Import role components
try:
    from role_manager import RoleManager
    from role_profile import RoleProfile, RoleState, RoleType  # noqa: F401

    HAS_ROLE_SYSTEM = True
except ImportError:
    HAS_ROLE_SYSTEM = False
    RoleProfile = None
    RoleManager = None

try:
    from role_worker_mapper import RoleWorkerMapper

    HAS_MAPPER = True
except ImportError:
    HAS_MAPPER = False
    RoleWorkerMapper = None

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass



@dataclass
class ExecutionContext:
    """执行上下文"""

    role_id: str
    role_profile: Any | None  # RoleProfile
    session_id: str
    memory_context: dict[str, Any]
    eu_budget: float
    task_history: list[dict[str, Any]]


@dataclass
class ExecutionResult:
    """执行结果"""

    success: bool
    output: Any
    consumed_eu: float
    execution_time: float
    synapse_id: str | None
    error: str | None = None


class RoleExecutionEngine(BaseMembrane):
    """
    角色执行引擎 - 连接Role系统和突触执行层

    核心功能:
    1. Role→Synapse路由 - 将角色任务路由到合适的突触
    2. 上下文合成 - 整合角色记忆和人格到任务
    3. 结果聚合 - 收集和整理执行结果
    4. 能量追踪 - 监控EU消耗

    执行流程:
    1. assume_role(role_id) → 加载角色上下文
    2. execute_task(task_content) → 路由到突触执行
    3. release_role() → 保存状态和记忆
    """

    def __init__(
        self,
        role_manager: Any = None,
        registry: SynapseRegistry = None,
        router: SynapseRouter = None,
        memory_manager: Any = None,
    ):
        """
        初始化执行引擎

        Args:
            role_manager: RoleManager实例
            registry: SynapseRegistry实例
            router: SynapseRouter实例
            memory_manager: 记忆管理器实例
        """
        super().__init__()
        self.role_manager = role_manager
        self.registry = registry or get_synapse_registry()
        self.router = router or get_synapse_router(registry)
        self.memory_manager = memory_manager

        # 活动会话
        self._active_sessions: dict[str, ExecutionContext] = {}
        self._lock = Lock()

        # 任务类型映射
        self._task_type_mapping = self._build_task_type_mapping()

        _log.info("RoleExecutionEngine initialized")

    def _build_task_type_mapping(self) -> dict[str, str]:
        """构建任务类型到突触能力的映射"""
        return {
            # 分析任务
            "analyze": "llm_quick_query",
            "review": "llm_quick_query",
            "summarize": "llm_quick_query",
            # 代码任务
            "code": "code_generation",
            "implement": "code_generation",
            "refactor": "code_generation",
            "debug": "code_generation",
            # 外部任务
            "cli": "external_cli_task",
            "external": "external_cli_task",
            "shell": "external_cli_task",
            # 编排任务
            "orchestrate": "symphony_orchestration",
            "coordinate": "symphony_orchestration",
            "plan": "symphony_orchestration",
        }

    def assume_role(self, role_id: str, eu_budget: float = 100.0) -> tuple[bool, str]:
        """
        角色登录 - 加载角色上下文并创建会话

        Args:
            role_id: 角色ID
            eu_budget: EU预算

        Returns:
            (success, session_id or error_message)
        """
        if not HAS_ROLE_SYSTEM or not self.role_manager:
            # 简化模式 - 没有Role系统时使用
            session_id = f"sess_{role_id}_{int(time.time())}"
            with self._lock:
                self._active_sessions[session_id] = ExecutionContext(
                    role_id=role_id,
                    role_profile=None,
                    session_id=session_id,
                    memory_context={},
                    eu_budget=eu_budget,
                    task_history=[],
                )
            _log.info(f"Simplified role assumption: {role_id} -> {session_id}")
            return True, session_id

        # 获取角色档案
        role_profile = self.role_manager.get_role(role_id)
        if not role_profile:
            _log.error(f"Role not found: {role_id}")
            return False, f"Role {role_id} not found"

        # 加载记忆上下文
        memory_context = {}
        if self.memory_manager:
            try:
                memory_context = self.memory_manager.load_context(role_id)
                _log.info(f"Loaded memory context for role {role_id}")
            except (TypeError, ValueError, AttributeError) as e:
                _log.warning(f"Failed to load memory context: {e}")

        # 创建会话
        session_id = f"sess_{role_id}_{int(time.time())}"

        with self._lock:
            self._active_sessions[session_id] = ExecutionContext(
                role_id=role_id,
                role_profile=role_profile,
                session_id=session_id,
                memory_context=memory_context,
                eu_budget=eu_budget,
                task_history=[],
            )

        _log.info(f"Role assumed: {role_id} -> {session_id}")
        return True, session_id

    def execute_task(
        self,
        session_id: str,
        task_content: str,
        task_type: str = None,
        eu_budget: float = None,
        context: dict[str, Any] = None,
    ) -> ExecutionResult:
        """
        执行任务

        Args:
            session_id: 会话ID
            task_content: 任务内容
            task_type: 任务类型（如果未提供则自动推断）
            eu_budget: 本次任务的EU预算（覆盖会话预算）
            context: 额外上下文

        Returns:
            ExecutionResult
        """
        start_time = time.time()

        # 获取会话
        with self._lock:
            exec_context = self._active_sessions.get(session_id)

        if not exec_context:
            return ExecutionResult(
                success=False,
                output=None,
                consumed_eu=0,
                execution_time=0,
                synapse_id=None,
                error="Session not found",
            )

        # 确定预算
        budget = eu_budget or exec_context.eu_budget

        # 确定任务类型
        if not task_type:
            task_type = self._infer_task_type(task_content)

        # 构建消息信封
        envelope = self._build_envelope(
            exec_context=exec_context, task_content=task_content, eu_budget=budget, context=context
        )

        # 路由并执行
        _log.info(f"Executing task via synapse router: type={task_type}, budget={budget}")
        success, result = self.router.route(envelope=envelope, task_type=task_type)

        execution_time = time.time() - start_time

        # 更新会话状态
        with self._lock:
            exec_context.task_history.append(
                {"task": task_content[:100], "success": success, "timestamp": time.time()}
            )
            if result.get("estimated_eu"):
                exec_context.eu_budget -= result["estimated_eu"]

        if success:
            return ExecutionResult(
                success=True,
                output=result,
                consumed_eu=result.get("estimated_eu", 0),
                execution_time=execution_time,
                synapse_id=result.get("synapse_id"),
            )
        else:
            return ExecutionResult(
                success=False,
                output=result,
                consumed_eu=0,
                execution_time=execution_time,
                synapse_id=None,
                error=result.get("message", "Unknown error"),
            )

    def release_role(self, session_id: str, save_memory: bool = True) -> bool:
        """
        释放角色会话

        Args:
            session_id: 会话ID
            save_memory: 是否保存记忆

        Returns:
            True if successful
        """
        with self._lock:
            exec_context = self._active_sessions.pop(session_id, None)

        if not exec_context:
            return False

        # 保存记忆
        if save_memory and self.memory_manager and exec_context.role_id:
            try:
                # 总结任务历史
                summary = self._summarize_session(exec_context)
                self.memory_manager.save_context(exec_context.role_id, summary)
                _log.info(f"Saved memory for role {exec_context.role_id}")
            except (TypeError, ValueError, AttributeError) as e:
                _log.warning(f"Failed to save memory: {e}")

        _log.info(f"Role released: {exec_context.role_id} ({session_id})")
        return True

    def _infer_task_type(self, task_content: str) -> str:
        """从任务内容推断任务类型"""
        content_lower = task_content.lower()

        for keyword, task_type in self._task_type_mapping.items():
            if keyword in content_lower:
                return task_type

        # 默认
        return "llm_quick_query"

    def _build_envelope(
        self,
        exec_context: ExecutionContext,
        task_content: str,
        eu_budget: float,
        context: dict[str, Any],
    ) -> MessageEnvelope:
        """构建消息信封"""
        # 合成上下文
        synthesized_context = self._synthesize_context(exec_context, task_content)

        # 合并额外上下文
        if context:
            synthesized_context.update(context)

        payload = {
            "content": task_content,
            "role_id": exec_context.role_id,
            "session_id": exec_context.session_id,
            "memory_context": exec_context.memory_context,
            "synthesized_context": synthesized_context,
        }

        return MessageEnvelope(
            source=f"role_execution_engine:{exec_context.role_id}",
            target="synapse_pool",
            type="ROLE_TASK",
            payload=payload,
            eu_budget=eu_budget,
            ttl=300,  # 5分钟TTL
        )

    def _synthesize_context(
        self, exec_context: ExecutionContext, task_content: str
    ) -> dict[str, Any]:
        """合成上下文 - 整合角色人格和记忆"""
        context = {}

        if exec_context.role_profile:
            # 添加角色人格特征
            if hasattr(exec_context.role_profile, "personality"):
                personality = exec_context.role_profile.personality
                context["personality"] = {
                    "traits": getattr(personality, "traits", []),
                    "communication_style": getattr(personality, "communication_style", "neutral"),
                    "expertise_areas": getattr(personality, "expertise_areas", []),
                }

            # 添加权限信息
            if hasattr(exec_context.role_profile, "permissions"):
                perms = exec_context.role_profile.permissions
                context["permissions"] = {
                    "access_level": getattr(perms, "access_level", 1),
                    "allowed_operations": getattr(perms, "allowed_operations", []),
                }

        # 添加记忆上下文（如果相关）
        if exec_context.memory_context:
            # 简单启发式：检查任务是否涉及历史记忆
            keywords = ["remember", "previous", "last time", "before", "history"]
            if any(kw in task_content.lower() for kw in keywords):
                context["relevant_memories"] = exec_context.memory_context

        return context

    def _summarize_session(self, exec_context: ExecutionContext) -> dict[str, Any]:
        """总结会话用于记忆存储"""
        return {
            "role_id": exec_context.role_id,
            "session_id": exec_context.session_id,
            "task_count": len(exec_context.task_history),
            "tasks": exec_context.task_history,
            "remaining_eu": exec_context.eu_budget,
            "timestamp": time.time(),
        }

    def get_session_info(self, session_id: str) -> dict[str, Any] | None:
        """获取会话信息"""
        with self._lock:
            exec_context = self._active_sessions.get(session_id)

        if not exec_context:
            return None

        return {
            "role_id": exec_context.role_id,
            "session_id": exec_context.session_id,
            "eu_budget": exec_context.eu_budget,
            "task_count": len(exec_context.task_history),
            "task_history": exec_context.task_history,
        }

    def list_active_sessions(self) -> list[dict[str, Any]]:
        """列出所有活动会话"""
        with self._lock:
            return [
                {
                    "session_id": sess.session_id,
                    "role_id": sess.role_id,
                    "eu_budget": sess.eu_budget,
                    "task_count": len(sess.task_history),
                }
                for sess in self._active_sessions.values()
            ]


# 简化API
class SimpleRoleExecutor(BaseMembrane):
    """
    简化角色执行器 - 无Role系统的独立模式

    用法:
        executor = SimpleRoleExecutor()
        session_id = executor.login("developer", eu_budget=200)
        result = executor.execute(session_id, "Implement a function")
        executor.logout(session_id)
    """

    def __init__(self):
        super().__init__()
        self.engine = RoleExecutionEngine()

    def login(self, role_id: str, eu_budget: float = 100.0) -> str:
        """登录角色"""
        success, result = self.engine.assume_role(role_id, eu_budget)
        if success:
            return result
        raise RuntimeError(f"Failed to login: {result}")

    def execute(self, session_id: str, task: str, task_type: str = None) -> ExecutionResult:
        """执行任务"""
        return self.engine.execute_task(session_id, task, task_type)

    def logout(self, session_id: str):
        """登出角色"""
        self.engine.release_role(session_id)


# 全局执行引擎实例
_global_engine: RoleExecutionEngine | None = None


def get_role_execution_engine(
    role_manager: Any = None, registry: SynapseRegistry = None, router: SynapseRouter = None
) -> RoleExecutionEngine:
    """获取全局执行引擎实例"""
    global _global_engine
    if _global_engine is None:
        _global_engine = RoleExecutionEngine(role_manager, registry, router)
    return _global_engine
