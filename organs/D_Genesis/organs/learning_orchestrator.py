from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Learning Orchestrator ≡ Orchestrator
# 内涵 ≝ {Learning, Orchestrator}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, LearningOrchestrator)}
# 功能 ⊢ {Learning_Orchestrator, Init_Learning, Validate_Orchestrator}
# =============================================================================
import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.facades import get_path_resolver

_resolver = get_path_resolver()
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: D-Genesis
Constraint: "[!!] LEARNING_ORCHESTRATOR"
Summary: '学习编排器 - 协调和管理所有学习引擎'
Tags:
- learning
- orchestration
- rl
- meta-learning
"""
_log = logging.getLogger(__name__)


@dataclass
class LearningTask:
    """学习任务"""

    task_id: str
    task_type: str  # 'exploration', 'rl', 'meta_learning'
    state: dict[str, Any]
    reward: float | None = None
    done: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class LearningPolicy:
    """学习策略"""

    policy_id: str
    task_id: str
    parameters: dict[str, Any]
    performance: float = 0.0
    created_at: float = field(default_factory=lambda: datetime.now().timestamp())


@dataclass
class LearningSession:
    """学习会话"""

    session_id: str
    task_id: str
    start_time: float
    end_time: float | None = None
    total_steps: int = 0
    total_reward: float = 0.0
    status: str = "running"  # running, completed, failed


class LearningOrchestrator(BaseMembrane):
    """学习编排器 - 协调和管理所有学习引擎"""

    def __init__(self, metadata_path: str) -> None:
        super().__init__(metadata_path=metadata_path)

        # 学习引擎
        self.exploration_engine = None
        self.rl_engine = None
        self.meta_learning_engine = None

        # 任务管理
        self.active_tasks: dict[str, LearningTask] = {}
        self.completed_tasks: list[str] = []

        # 策略管理
        self.policies: dict[str, LearningPolicy] = {}

        # 会话管理
        self.active_sessions: dict[str, LearningSession] = {}

        # 统计
        self.total_tasks = 0
        self.total_rewards = 0.0
        self.total_steps = 0

        # 初始化数据库
        self._init_db()

    def _init_db(self) -> None:
        """初始化数据库"""
        import sqlite3

        db_path = self._get_db_path()

        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")

        # 任务表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS learning_tasks (
                task_id TEXT PRIMARY KEY,
                task_type TEXT NOT NULL,
                state TEXT NOT NULL,
                reward REAL,
                done BOOLEAN,
                metadata TEXT,
                created_at REAL,
                updated_at REAL
            )
        """
        )

        # 策略表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS learning_policies (
                policy_id TEXT PRIMARY KEY,
                task_id TEXT NOT NULL,
                parameters TEXT NOT NULL,
                performance REAL,
                created_at REAL,
                updated_at REAL
            )
        """
        )

        # 会话表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS learning_sessions (
                session_id TEXT PRIMARY KEY,
                task_id TEXT NOT NULL,
                start_time REAL NOT NULL,
                end_time REAL,
                total_steps INTEGER,
                total_reward REAL,
                status TEXT
            )
        """
        )

        conn.commit()
        conn.close()

    def _get_db_path(self) -> str:
        """Resolve the orchestrator state DB under data/db/organs/genesis."""
        metadata_path = Path(self.metadata_path)
        if not metadata_path.is_absolute():
            metadata_path = (_resolver.get_root() / metadata_path).resolve()

        parts = metadata_path.parts

        for index in range(len(parts) - 2):
            if parts[index] == "organs" and parts[index + 1].startswith("D-") and parts[index + 2] == "organs":
                root = Path(*parts[:index])
                break
        else:
            for index in range(len(parts) - 1):
                if parts[index].startswith("D-") and parts[index + 1] == "organs":
                    root = Path(*parts[:index])
                    break
            else:
                root = metadata_path.parent
                if "organs" in parts:
                    organs_index = parts.index("organs")
                    root = Path(*parts[:organs_index])

        db_dir = root / "data" / "db" / "organs" / "genesis"
        db_dir.mkdir(parents=True, exist_ok=True)
        return str(db_dir / f"{metadata_path.stem}.db")

    def register_exploration_engine(self, engine: object) -> None:
        """注册探索引擎"""
        self.exploration_engine = engine
        self._log(f"Exploration engine registered: {type(engine).__name__}")

    def register_rl_engine(self, engine: object) -> None:
        """注册强化学习引擎"""
        self.rl_engine = engine
        self._log(f"RL engine registered: {type(engine).__name__}")

    def register_meta_learning_engine(self, engine: object) -> None:
        """注册元学习引擎"""
        self.meta_learning_engine = engine
        self._log(f"Meta-learning engine registered: {type(engine).__name__}")

    def create_task(
        self, task_id: str, task_type: str, state: dict[str, Any], metadata: dict[str, Any] = None
    ) -> LearningTask:
        """
        创建学习任务

        Args:
            task_id: 任务ID
            task_type: 任务类型
            state: 初始状态
            metadata: 元数据

        Returns:
            学习任务
        """
        task = LearningTask(
            task_id=task_id, task_type=task_type, state=state, metadata=metadata or {}
        )

        self.active_tasks[task_id] = task
        self.total_tasks += 1

        # 保存到数据库
        self._save_task(task)

        self._log(f"Task created: {task_id} (type: {task_type})")
        return task

    def execute_task(self, task_id: str, steps: int = 1) -> dict[str, Any]:
        """
        执行学习任务

        Args:
            task_id: 任务ID
            steps: 执行步数

        Returns:
            执行结果
        """
        if task_id not in self.active_tasks:
            return {"error": f"Task not found: {task_id}"}

        task = self.active_tasks[task_id]

        results = []
        total_reward = 0.0

        for _ in range(steps):
            if task.done:
                break

            # 根据任务类型选择引擎
            if task.task_type == "exploration":
                if self.exploration_engine:
                    result = self._execute_exploration_task(task)
                else:
                    result = {"error": "Exploration engine not registered"}

            elif task.task_type == "rl":
                if self.rl_engine:
                    result = self._execute_rl_task(task)
                else:
                    result = {"error": "RL engine not registered"}

            elif task.task_type == "meta_learning":
                if self.meta_learning_engine:
                    result = self._execute_meta_learning_task(task)
                else:
                    result = {"error": "Meta-learning engine not registered"}

            else:
                result = {"error": f"Unknown task type: {task.task_type}"}

            if "error" in result:
                results.append(result)
                continue

            results.append(result)
            total_reward += result.get("reward", 0.0)

            # 更新任务状态
            if "next_state" in result:
                task.state = result["next_state"]
            task.reward = result.get("reward")
            task.done = result.get("done", False)

            if task.done:
                break

        # 更新统计
        self.total_steps += len(results)
        self.total_rewards += total_reward

        # 更新数据库
        self._update_task(task)

        return {
            "task_id": task_id,
            "steps": len(results),
            "total_reward": total_reward,
            "done": task.done,
            "results": results,
        }

    def _compute_task_reward(self, result: dict[str, Any]) -> float:
        """Compute a deterministic reward from task execution result.

        Priority: explicit reward_signal > quality_score > status-based.
        Always clamped to [0.0, 1.0].
        """
        if "reward_signal" in result:
            return max(0.0, min(1.0, float(result["reward_signal"])))
        if "quality_score" in result:
            return max(0.0, min(1.0, float(result["quality_score"])))

        status = str(result.get("status", "")).lower()
        if status in ("success", "completed"):
            return 1.0
        if status == "partial":
            return 0.5
        return 0.0

    def _execute_exploration_task(self, task: LearningTask) -> dict[str, Any]:
        """执行探索任务"""
        arms = task.state.get("arms", [])

        if not arms:
            return {"error": "No arms available"}

        selected_arm = self.exploration_engine.select_action_ucb(arms)

        # Derive reward from engine signal or task state
        if hasattr(self.exploration_engine, "get_reward_signal"):
            reward = max(
                0.0, min(1.0, float(self.exploration_engine.get_reward_signal(selected_arm)))
            )
        else:
            reward = self._compute_task_reward(task.state)

        self.exploration_engine.update_reward(selected_arm, reward)

        return {"action": selected_arm, "reward": reward, "done": False, "next_state": task.state}

    def _execute_rl_task(self, task: LearningTask) -> dict[str, Any]:
        """执行强化学习任务"""
        action = self.rl_engine.select_action(task.task_id, task.state)

        if action is None:
            return {"error": "No action available"}

        next_state = task.state.copy()
        next_state["step"] = next_state.get("step", 0) + 1
        done = next_state["step"] >= task.state.get("max_steps", 100)

        # Derive reward from caller-injected signal or task state
        reward = float(task.state.get("reward_signal", 0.0))
        if reward == 0.0:
            reward = self._compute_task_reward(task.state)

        self.rl_engine.add_experience(
            task_id=task.task_id,
            state=task.state,
            action=action,
            reward=reward,
            next_state=next_state,
            done=done,
        )

        return {"action": action, "reward": reward, "done": done, "next_state": next_state}

    def _execute_meta_learning_task(self, task: LearningTask) -> dict[str, Any]:
        """执行元学习任务"""
        support_set = task.state.get("support_set", [])

        if not support_set:
            return {"error": "No support set available"}

        adapted_params = self.meta_learning_engine.adapt_to_new_task(
            policy_id=task.task_id, support_set=support_set
        )

        reward = self._compute_task_reward(task.state)

        return {
            "reward": reward,
            "done": False,
            "next_state": task.state,
            "adapted_params": adapted_params,
        }

    def get_policy(self, task_id: str) -> LearningPolicy | None:
        """获取任务的学习策略"""
        return self.policies.get(task_id)

    def save_policy(self, policy: LearningPolicy) -> None:
        """保存学习策略"""
        self.policies[policy.policy_id] = policy
        self._save_policy(policy)

    def create_session(self, task_id: str) -> LearningSession:
        """
        创建学习会话

        Args:
            task_id: 任务ID

        Returns:
            学习会话
        """
        import uuid

        session_id = str(uuid.uuid4())

        session = LearningSession(
            session_id=session_id, task_id=task_id, start_time=datetime.now().timestamp()
        )

        self.active_sessions[session_id] = session
        self._save_session(session)

        self._log(f"Session created: {session_id} for task: {task_id}")
        return session

    def get_statistics(self) -> dict[str, Any]:
        """获取学习统计"""
        return {
            "total_tasks": self.total_tasks,
            "active_tasks": len(self.active_tasks),
            "completed_tasks": len(self.completed_tasks),
            "total_rewards": self.total_rewards,
            "total_steps": self.total_steps,
            "policies": len(self.policies),
            "active_sessions": len(self.active_sessions),
        }

    def _save_task(self, task: LearningTask) -> None:
        """保存任务到数据库"""
        import sqlite3

        db_path = self._get_db_path()

        conn = sqlite3.connect(db_path)
        now = datetime.now().timestamp()

        conn.execute(
            """
            INSERT OR REPLACE INTO learning_tasks
            (task_id, task_type, state, reward, done, metadata, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, COALESCE((SELECT created_at FROM learning_tasks WHERE task_id = ?), ?), ?)
        """,
            (
                task.task_id,
                task.task_type,
                json.dumps(task.state),
                task.reward,
                task.done,
                json.dumps(task.metadata),
                task.task_id,
                now,
                now,
            ),
        )

        conn.commit()
        conn.close()

    def _update_task(self, task: LearningTask) -> None:
        """更新任务"""
        import sqlite3

        db_path = self._get_db_path()

        conn = sqlite3.connect(db_path)
        now = datetime.now().timestamp()

        conn.execute(
            """
            UPDATE learning_tasks
            SET state = ?, reward = ?, done = ?, updated_at = ?
            WHERE task_id = ?
        """,
            (json.dumps(task.state), task.reward, task.done, now, task.task_id),
        )

        conn.commit()
        conn.close()

    def _save_policy(self, policy: LearningPolicy) -> None:
        """保存策略到数据库"""
        import sqlite3

        db_path = self._get_db_path()

        conn = sqlite3.connect(db_path)
        now = datetime.now().timestamp()

        conn.execute(
            """
            INSERT OR REPLACE INTO learning_policies
            (policy_id, task_id, parameters, performance, created_at, updated_at)
            VALUES (?, ?, ?, ?, COALESCE((SELECT created_at FROM learning_policies WHERE policy_id = ?), ?), ?)
        """,
            (
                policy.policy_id,
                policy.task_id,
                json.dumps(policy.parameters),
                policy.performance,
                policy.policy_id,
                policy.created_at,
                now,
            ),
        )

        conn.commit()
        conn.close()

    def _save_session(self, session: LearningSession) -> None:
        """保存会话到数据库"""
        import sqlite3

        db_path = self._get_db_path()

        conn = sqlite3.connect(db_path)

        conn.execute(
            """
            INSERT OR REPLACE INTO learning_sessions
            (session_id, task_id, start_time, end_time, total_steps, total_reward, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (
                session.session_id,
                session.task_id,
                session.start_time,
                session.end_time,
                session.total_steps,
                session.total_reward,
                session.status,
            ),
        )

        conn.commit()
        conn.close()

    def _log(self, message: str) -> None:
        """记录日志"""
        _log.info("[LearningOrchestrator] {message}")

    def health_check(self) -> dict[str, Any]:
        """Return operational health metrics for this organ."""
        stats = self.get_statistics()
        return {
            "organ": "LearningOrchestrator",
            "status": "ok",
            "total_tasks": stats.get("total_tasks", 0),
            "completed_tasks": stats.get("completed_tasks", 0),
            "active_sessions": stats.get("active_sessions", 0),
        }

    def ping(self) -> bool:
        """健康检查"""
        return True
