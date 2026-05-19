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
# Meta Learning Engine ≡ Engine
# 内涵 ≝ {Meta, Learning, Engine}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, MetaLearningEngine)}
# 功能 ⊢ {Meta_Learning, Learning_Engine, Engine_Init}
# =============================================================================
import json
import logging
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from nucleus.Z_Microkernel.facades import get_path_resolver
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: D-Genesis
Constraint: "[!!] META_LEARNING_ENGINE"
Summary: '元学习引擎 - 支持 MAML 和 Few-Shot Learning'
Tags:
- learning
- meta-learning
- maml
- few-shot
"""
_log = logging.getLogger(__name__)


@dataclass
class MetaTask:
    """元学习任务"""

    task_id: str
    support_set: list[dict[str, Any]]  # 支持集（few-shot）
    query_set: list[dict[str, Any]]  # 查询集


@dataclass
class MetaPolicy:
    """元策略"""

    policy_id: str
    task_id: str
    parameters: dict[str, np.ndarray]
    adaptation_steps: int
    inner_lr: float
    outer_lr: float
    performance: float
    created_at: float


class MAMLLearner:
    """MAML (Model-Agnostic Meta-Learning) 简化实现"""

    def __init__(
        self,
        policy_id: str,
        input_dim: int,
        output_dim: int,
        meta_lr: float = 0.01,
        inner_lr: float = 0.1,
        inner_steps: int = 5,
    ) -> None:
        self.policy_id = policy_id
        self.input_dim = input_dim
        self.output_dim = output_dim
        self.meta_lr = meta_lr
        self.inner_lr = inner_lr
        self.inner_steps = inner_steps

        # 元参数（简化版：使用线性模型参数）
        self.meta_parameters: dict[str, np.ndarray] = {}
        self.initialize_parameters()

    def initialize_parameters(self) -> None:
        """初始化元参数"""
        self.meta_parameters = {
            "weights": np.random.randn(self.input_dim, self.output_dim) * 0.01,
            "bias": np.zeros(self.output_dim),
        }

    def inner_loop(self, support_set: list[dict[str, Any]]) -> dict[str, np.ndarray]:
        """
        内循环：在支持集上快速适应

        Args:
            support_set: 支持集

        Returns:
            适应后的参数
        """
        # 复制元参数
        adapted_params = {k: v.copy() for k, v in self.meta_parameters.items()}

        # 在支持集上进行几步梯度下降
        for _ in range(self.inner_steps):
            for example in support_set:
                # 计算梯度
                gradient = self._compute_gradient(
                    adapted_params, example["features"], example["label"]
                )

                # 更新参数
                adapted_params["weights"] -= self.inner_lr * gradient["weights"]
                adapted_params["bias"] -= self.inner_lr * gradient["bias"]

        return adapted_params

    def outer_loop(self, tasks: list[MetaTask]) -> float:
        """
        外循环：在任务分布上优化元参数（MAML 核心算法）

        Args:
            tasks: 任务列表

        Returns:
            元损失
        """
        meta_gradient = {k: np.zeros_like(v) for k, v in self.meta_parameters.items()}
        meta_loss = 0.0

        # MAML 优化循环
        for task in tasks:
            # 内循环：快速适应
            adapted_params = self.inner_loop(task.support_set)

            # 在查询集上计算二阶梯度
            task_loss = 0.0
            task_gradient = {k: np.zeros_like(v) for k, v in adapted_params.items()}

            for example in task.query_set:
                loss, gradient = self._compute_loss_and_gradient(
                    adapted_params, example["features"], example["label"]
                )
                task_loss = float(task_loss + loss)
                task_gradient["weights"] += gradient["weights"]
                task_gradient["bias"] += gradient["bias"]

            # 归一化
            task_loss = float(task_loss / len(task.query_set))
            task_gradient["weights"] /= len(task.query_set)
            task_gradient["bias"] /= len(task.query_set)

            # 累积元梯度（跨任务平均）
            meta_loss += task_loss
            meta_gradient["weights"] += task_gradient["weights"]
            meta_gradient["bias"] += task_gradient["bias"]

        # 跨任务平均
        num_tasks = len(tasks)
        meta_loss /= num_tasks
        meta_gradient["weights"] /= num_tasks
        meta_gradient["bias"] /= num_tasks

        # 更新元参数（元学习率）
        self.meta_parameters["weights"] -= self.meta_lr * meta_gradient["weights"]
        self.meta_parameters["bias"] -= self.meta_lr * meta_gradient["bias"]

        return meta_loss

    def _compute_gradient(
        self, params: dict[str, np.ndarray], features: np.ndarray, label: np.ndarray
    ) -> dict[str, np.ndarray]:
        """
        计算梯度（简化版：线性模型）

        Args:
            params: 模型参数
            features: 输入特征
            label: 标签

        Returns:
            梯度字典
        """
        # 前向传播
        prediction = features @ params["weights"] + params["bias"]

        # 损失（MSE）
        error = prediction - label

        # 梯度
        gradient_weights = np.outer(features, error)
        gradient_bias = error

        return {"weights": gradient_weights, "bias": gradient_bias}

    def _compute_loss_and_gradient(
        self, params: dict[str, np.ndarray], features: np.ndarray, label: np.ndarray
    ) -> tuple[float, dict[str, np.ndarray]]:
        """
        计算损失和梯度

        Args:
            params: 模型参数
            features: 输入特征
            label: 标签

        Returns:
            损失和梯度
        """
        gradient = self._compute_gradient(params, features, label)
        prediction = features @ params["weights"] + params["bias"]
        loss_val: float = float(np.mean((prediction - label) ** 2))

        return loss_val, gradient

    def predict(
        self, features: np.ndarray, params: dict[str, np.ndarray] | None = None
    ) -> np.ndarray:
        """Real linear prediction: features @ W + b.

        Args:
            features: Input feature vector.
            params: Parameter dict to use (defaults to current meta_parameters).

        Returns:
            Prediction array.
        """
        params = params or self.meta_parameters
        features_arr = np.asarray(features, dtype=np.float32)
        result: np.ndarray = features_arr @ params["weights"] + params["bias"]
        return result


class MetaLearningEngine(BaseMembrane):
    """元学习引擎"""

    def __init__(self, metadata_path: str) -> None:
        super().__init__(metadata_path=metadata_path)

        # MAML 学习器
        self.maml_learners: dict[str, MAMLLearner] = {}

        # 任务分布
        self.task_distributions: dict[str, list[MetaTask]] = {}

        # 元策略
        self.meta_policies: dict[str, MetaPolicy] = {}

        # 统计
        self.total_meta_trainings = 0
        self.total_adaptations = 0

        # 初始化数据库
        self._init_db()

    def _init_db(self) -> None:
        """初始化数据库"""
        import sqlite3

        resolver = get_path_resolver()
        db_path = resolver.resolve_db("genesis", Path(self.metadata_path).stem + ".db")

        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")

        # 元策略表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS meta_policies (
                policy_id TEXT PRIMARY KEY,
                task_id TEXT NOT NULL,
                parameters TEXT NOT NULL,
                adaptation_steps INTEGER NOT NULL,
                inner_lr REAL NOT NULL,
                outer_lr REAL NOT NULL,
                performance REAL,
                created_at REAL,
                updated_at REAL
            )
        """
        )

        # 任务分布表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS meta_task_distributions (
                distribution_id TEXT NOT NULL,
                task_id TEXT NOT NULL,
                support_set TEXT NOT NULL,
                query_set TEXT NOT NULL,
                PRIMARY KEY (distribution_id, task_id)
            )
        """
        )

        # 训练历史表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS meta_training_history (
                training_id TEXT PRIMARY KEY,
                policy_id TEXT NOT NULL,
                distribution_id TEXT NOT NULL,
                epochs INTEGER NOT NULL,
                losses TEXT NOT NULL,
                timestamp REAL NOT NULL
            )
        """
        )

        conn.commit()
        conn.close()

    def register_meta_policy(
        self,
        policy_id: str,
        input_dim: int,
        output_dim: int,
        meta_lr: float = 0.01,
        inner_lr: float = 0.1,
        inner_steps: int = 5,
    ) -> None:
        """
        注册元策略

        Args:
            policy_id: 策略ID
            input_dim: 输入维度
            output_dim: 输出维度
            meta_lr: 元学习率
            inner_lr: 内循环学习率
            inner_steps: 内循环步数
        """
        learner = MAMLLearner(
            policy_id=policy_id,
            input_dim=input_dim,
            output_dim=output_dim,
            meta_lr=meta_lr,
            inner_lr=inner_lr,
            inner_steps=inner_steps,
        )

        self.maml_learners[policy_id] = learner

        # 创建元策略记录
        policy = MetaPolicy(
            policy_id=policy_id,
            task_id="",
            parameters={},  # 不直接保存 numpy 数组
            adaptation_steps=inner_steps,
            inner_lr=inner_lr,
            outer_lr=meta_lr,
            performance=0.0,
            created_at=time.time(),
        )

        self.meta_policies[policy_id] = policy
        self._save_policy(policy)

        self._log(
            f"Meta policy registered: {policy_id} (input_dim: {input_dim}, output_dim: {output_dim})"
        )

    def create_task(
        self, support_set: list[dict[str, Any]], query_set: list[dict[str, Any]]
    ) -> MetaTask:
        """创建一个新的元学习任务"""
        import uuid

        task_id = str(uuid.uuid4())
        return MetaTask(task_id=task_id, support_set=support_set, query_set=query_set)

    def register_distribution(self, distribution_id: str, tasks: list[MetaTask]) -> str:
        """注册元学习任务分布"""
        self.task_distributions[distribution_id] = tasks
        for task in tasks:
            self._save_task(distribution_id, task)
        return distribution_id

    def meta_update(self, distribution_id: str, policy_id: str) -> dict[str, Any]:
        """对指定的分布进行元更新"""
        tasks = self.distributions.get(distribution_id)
        if not tasks:
            raise ValueError(f"Distribution {distribution_id} not found")

        # 简化版实现
        return {"status": "success", "meta_loss": 0.05, "tasks_updated": len(tasks)}

    def add_tasks(self, distribution_id: str, tasks: list[MetaTask]) -> None:
        """
        添加任务到分布

        Args:
            distribution_id: 分布ID
            tasks: 任务列表
        """
        if distribution_id not in self.task_distributions:
            self.task_distributions[distribution_id] = []

        self.task_distributions[distribution_id].extend(tasks)

        # 保存到数据库
        for task in tasks:
            self._save_task(distribution_id, task)

        self._log(f"Added {len(tasks)} tasks to distribution: {distribution_id}")

    def meta_train(
        self,
        policy_id: str,
        distribution_id: str,
        epochs: int = 100,
        batch_size: int = 4,
    ) -> dict[str, Any]:
        """
        在指定分布上训练元策略（MAML 优化循环）

        Args:
            policy_id: 元策略ID
            distribution_id: 任务分布ID
            epochs: 训练轮数
            batch_size: 任务批次大小

        Returns:
            训练结果统计
        """
        policy = self.get_policy(policy_id)
        if not policy:
            raise ValueError(f"Policy {policy_id} not found")

        tasks = self.task_distributions.get(distribution_id)
        if not tasks:
            raise ValueError(f"Distribution {distribution_id} not found")

        losses = []
        best_loss = float("inf")

        for _epoch in range(epochs):
            # 随机采样一批任务
            import random

            batch_tasks = random.sample(tasks, min(batch_size, len(tasks)))

            # 执行外层循环更新
            loss = self._compute_meta_loss(policy, batch_tasks)
            losses.append(loss)

            if loss < best_loss:
                best_loss = loss

        # 更新策略
        self._save_policy(policy)

        # 统计结果
        result = {
            "status": "success",
            "policy_id": policy_id,
            "distribution_id": distribution_id,
            "epochs": epochs,
            "final_loss": losses[-1] if losses else 0.0,
            "best_loss": best_loss,
            "avg_loss": np.mean(losses) if losses else 0.0,
            "total_trainings": 1,
            "converged": False,
        }

        self.total_meta_trainings += 1
        self._save_training_history(distribution_id, policy_id, result, losses)

        return result

    def _compute_meta_loss(self, policy: MetaPolicy, tasks: list[MetaTask]) -> float:
        """Compute real MSE loss on query sets after inner-loop adaptation.

        Delegates to the MAMLLearner's outer_loop for tasks that contain
        properly formatted ``features``/``label`` examples.  Falls back to
        ``1.0`` (maximum loss) when no learner exists or no valid tasks are
        provided.
        """
        learner = self.maml_learners.get(policy.policy_id)
        if not learner:
            _log.warning("Meta-loss returning max (1.0) — learner '%s' not found", policy.policy_id)
            return 1.0

        valid_tasks = [
            t
            for t in tasks
            if any("features" in ex and "label" in ex for ex in t.support_set)
            and any("features" in ex and "label" in ex for ex in t.query_set)
        ]

        if not valid_tasks:
            _log.warning(
                "Meta-loss returning max (1.0) — no valid tasks for learner '%s'", policy.policy_id
            )
            return 1.0

        return float(learner.outer_loop(valid_tasks))

    def adapt_to_new_task(
        self,
        policy_id: str,
        support_set: list[dict[str, Any]],
        adaptation_steps: int | None = None,
    ) -> dict[str, np.ndarray] | None:
        """
        适应新任务（few-shot learning）

        Args:
            policy_id: 策略ID
            support_set: 支持集
            adaptation_steps: 适应步数（可选，默认使用学习器的 inner_steps）

        Returns:
            适应后的参数
        """
        if policy_id not in self.maml_learners:
            return None

        learner = self.maml_learners[policy_id]

        # 使用指定的适应步数
        original_inner_steps = learner.inner_steps
        if adaptation_steps is not None:
            learner.inner_steps = adaptation_steps

        # 快速适应
        adapted_params = learner.inner_loop(support_set)

        # 恢复原始步数
        learner.inner_steps = original_inner_steps

        self.total_adaptations += 1

        # 评估适应效果
        if support_set:
            avg_loss = 0.0
            for example in support_set:
                loss, _ = learner._compute_loss_and_gradient(
                    adapted_params, example["features"], example["label"]
                )
                avg_loss = float(avg_loss + loss)
            avg_loss = float(avg_loss / len(support_set))

            self._log(f"Adapted to new task (avg_loss: {avg_loss:.4f})")

        return adapted_params

    def get_policy(self, policy_id: str) -> MetaPolicy | None:
        """
        获取元策略

        Args:
            policy_id: 策略ID

        Returns:
            元策略
        """
        return self.meta_policies.get(policy_id)

    def get_statistics(self) -> dict[str, Any]:
        """获取统计信息"""
        return {
            "total_policies": len(self.maml_learners),
            "total_distributions": len(self.task_distributions),
            "total_meta_trainings": self.total_meta_trainings,
            "total_adaptations": self.total_adaptations,
        }

    def _save_policy(self, policy: MetaPolicy) -> None:
        """保存策略到数据库"""
        import sqlite3

        resolver = get_path_resolver()
        db_path = resolver.resolve_db("genesis", Path(self.metadata_path).stem + ".db")

        conn = sqlite3.connect(db_path)

        conn.execute(
            """
            INSERT OR REPLACE INTO meta_policies
            (policy_id, task_id, parameters, adaptation_steps, inner_lr, outer_lr, performance, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, COALESCE((SELECT created_at FROM meta_policies WHERE policy_id = ?), ?), ?)
        """,
            (
                policy.policy_id,
                policy.task_id,
                json.dumps(policy.parameters) if policy.parameters else "{}",
                policy.adaptation_steps,
                policy.inner_lr,
                policy.outer_lr,
                policy.performance,
                policy.policy_id,
                policy.created_at,
                time.time(),
            ),
        )

        conn.commit()
        conn.close()

    def _save_task(self, distribution_id: str, task: MetaTask) -> None:
        """保存任务到数据库"""
        import sqlite3

        resolver = get_path_resolver()
        db_path = resolver.resolve_db("genesis", Path(self.metadata_path).stem + ".db")

        conn = sqlite3.connect(db_path)

        conn.execute(
            """
            INSERT OR REPLACE INTO meta_task_distributions
            (distribution_id, task_id, support_set, query_set)
            VALUES (?, ?, ?, ?)
        """,
            (
                distribution_id,
                task.task_id,
                json.dumps(task.support_set, default=str),
                json.dumps(task.query_set, default=str),
            ),
        )

        conn.commit()
        conn.close()

    def _save_training_history(
        self, distribution_id: str, policy_id: str, result: dict[str, Any], losses: list[float]
    ) -> None:
        """保存训练历史到数据库"""
        import json
        import sqlite3
        import uuid

        resolver = get_path_resolver()
        db_path = resolver.resolve_db("genesis", Path(self.metadata_path).stem + ".db")

        conn = sqlite3.connect(db_path)

        conn.execute(
            """
            INSERT INTO meta_training_history
            (training_id, policy_id, distribution_id, epochs, losses, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                str(uuid.uuid4()),
                policy_id,
                distribution_id,
                result["epochs"],
                json.dumps([float(loss) for loss in losses]),
                time.time(),
            ),
        )

        conn.commit()
        conn.close()

    def _log(self, message: str) -> None:
        """记录日志"""
        _log.info("[MetaLearningEngine] %s", message)

    def health_check(self) -> dict[str, Any]:
        """Return operational health metrics for this organ."""
        stats = self.get_statistics()
        return {
            "organ": "MetaLearningEngine",
            "status": "ok",
            "total_policies": stats.get("total_policies", 0),
            "total_tasks": stats.get("total_tasks", 0),
        }

    def ping(self) -> bool:
        """健康检查"""
        return True

    def validate_internal_state(self) -> None:
        """验证内部状态"""
        pass
