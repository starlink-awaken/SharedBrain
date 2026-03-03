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
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import numpy as np
import json
import time

# 注入路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "nucleus" / "Z-Spore" / "init"))

from base_membrane import BaseMembrane

@dataclass
class MetaTask:
    """元学习任务"""
    task_id: str
    support_set: List[Dict[str, Any]]  # 支持集（few-shot）
    query_set: List[Dict[str, Any]]    # 查询集

@dataclass
class MetaPolicy:
    """元策略"""
    policy_id: str
    task_id: str
    parameters: Dict[str, np.ndarray]
    adaptation_steps: int
    inner_lr: float
    outer_lr: float
    performance: float = 0.0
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
        inner_steps: int = 5
    ):
        self.policy_id = policy_id
        self.input_dim = input_dim
        self.output_dim = output_dim
        self.meta_lr = meta_lr
        self.inner_lr = inner_lr
        self.inner_steps = inner_steps
        
        # 元参数（简化版：使用线性模型参数）
        self.meta_parameters: Dict[str, np.ndarray] = {}
        self.initialize_parameters()
        
    def initialize_parameters(self):
        """初始化元参数"""
        self.meta_parameters = {
            "weights": np.random.randn(self.input_dim, self.output_dim) * 0.01,
            "bias": np.zeros(self.output_dim)
        }
        
    def inner_loop(
        self,
        support_set: List[Dict[str, Any]]
    ) -> Dict[str, np.ndarray]:
        """
        内循环：在支持集上快速适应
        
        Args:
            support_set: 支持集
            
        Returns:
            适应后的参数
        """
        # 复制元参数
        adapted_params = {
            k: v.copy() for k, v in self.meta_parameters.items()
        }
        
        # 在支持集上进行几步梯度下降
        for _ in range(self.inner_steps):
            for example in support_set:
                # 计算梯度
                gradient = self._compute_gradient(
                    adapted_params,
                    example["features"],
                    example["label"]
                )
                
                # 更新参数
                adapted_params["weights"] -= self.inner_lr * gradient["weights"]
                adapted_params["bias"] -= self.inner_lr * gradient["bias"]
                
        return adapted_params
        
    def outer_loop(
        self,
        tasks: List[MetaTask]
    ) -> float:
        """
        外循环：在任务分布上优化元参数
        
        Args:
            tasks: 任务列表
            
        Returns:
            元损失
        """
        meta_gradient = {
            k: np.zeros_like(v)
            for k, v in self.meta_parameters.items()
        }
        meta_loss = 0.0
        
        for task in tasks:
            # 内循环：适应每个任务
            adapted_params = self.inner_loop(task.support_set)
            
            # 在查询集上计算损失和梯度
            task_loss = 0.0
            task_gradient = {
                k: np.zeros_like(v)
                for k, v in adapted_params.items()
            }
            
            for example in task.query_set:
                loss, gradient = self._compute_loss_and_gradient(
                    adapted_params,
                    example["features"],
                    example["label"]
                )
                task_loss += loss
                task_gradient["weights"] += gradient["weights"]
                task_gradient["bias"] += gradient["bias"]
                
            task_loss /= len(task.query_set)
            task_gradient["weights"] /= len(task.query_set)
            task_gradient["bias"] /= len(task.query_set)
            
            # 累积元梯度
            meta_loss += task_loss
            meta_gradient["weights"] += task_gradient["weights"]
            meta_gradient["bias"] += task_gradient["bias"]
            
        # 平均
        meta_loss /= len(tasks)
        meta_gradient["weights"] /= len(tasks)
        meta_gradient["bias"] /= len(tasks)
        
        # 更新元参数
        self.meta_parameters["weights"] -= self.meta_lr * meta_gradient["weights"]
        self.meta_parameters["bias"] -= self.meta_lr * meta_gradient["bias"]
        
        return meta_loss
        
    def _compute_gradient(
        self,
        params: Dict[str, np.ndarray],
        features: np.ndarray,
        label: np.ndarray
    ) -> Dict[str, np.ndarray]:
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
        
        return {
            "weights": gradient_weights,
            "bias": gradient_bias
        }
        
    def _compute_loss_and_gradient(
        self,
        params: Dict[str, np.ndarray],
        features: np.ndarray,
        label: np.ndarray
    ) -> Tuple[float, Dict[str, np.ndarray]]:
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
        loss = np.mean((prediction - label) ** 2)
        
        return loss, gradient

class MetaLearningEngine(BaseMembrane):
    """元学习引擎"""
    
    def __init__(self, metadata_path: str):
        super().__init__(metadata_path=metadata_path)
        
        # MAML 学习器
        self.maml_learners: Dict[str, MAMLLearner] = {}
        
        # 任务分布
        self.task_distributions: Dict[str, List[MetaTask]] = {}
        
        # 元策略
        self.meta_policies: Dict[str, MetaPolicy] = {}
        
        # 统计
        self.total_meta_trainings = 0
        self.total_adaptations = 0
        
        # 初始化数据库
        self._init_db()
        
    def _init_db(self):
        """初始化数据库"""
        import sqlite3
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")
        
        # 元策略表
        conn.execute("""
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
        """)
        
        # 任务分布表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS meta_task_distributions (
                distribution_id TEXT NOT NULL,
                task_id TEXT NOT NULL,
                support_set TEXT NOT NULL,
                query_set TEXT NOT NULL,
                PRIMARY KEY (distribution_id, task_id)
            )
        """)
        
        # 训练历史表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS meta_training_history (
                training_id TEXT PRIMARY KEY,
                policy_id TEXT NOT NULL,
                distribution_id TEXT NOT NULL,
                epochs INTEGER NOT NULL,
                losses TEXT NOT NULL,
                timestamp REAL NOT NULL
            )
        """)
        
        conn.commit()
        conn.close()
        
    def register_meta_policy(
        self,
        policy_id: str,
        input_dim: int,
        output_dim: int,
        meta_lr: float = 0.01,
        inner_lr: float = 0.1,
        inner_steps: int = 5
    ):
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
            inner_steps=inner_steps
        )
        
        self.maml_learners[policy_id] = learner
        
        # 创建元策略记录
        policy = MetaPolicy(
            policy_id=policy_id,
            task_id="",
            parameters={k: v.tolist() for k, v in learner.meta_parameters.items()},
            adaptation_steps=inner_steps,
            inner_lr=inner_lr,
            outer_lr=meta_lr,
            created_at=time.time()
        )
        
        self.meta_policies[policy_id] = policy
        self._save_policy(policy)
        
        self._log(f"Meta policy registered: {policy_id} (input_dim: {input_dim}, output_dim: {output_dim})")
        
    def add_tasks(
        self,
        distribution_id: str,
        tasks: List[MetaTask]
    ):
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
        batch_size: int = 5
    ) -> Dict[str, Any]:
        """
        元训练
        
        Args:
            policy_id: 策略ID
            distribution_id: 分布ID
            epochs: 训练轮数
            batch_size: 批次大小
            
        Returns:
            训练结果
        """
        if policy_id not in self.maml_learners:
            return {"error": "Policy not registered"}
            
        if distribution_id not in self.task_distributions:
            return {"error": "Distribution not found"}
            
        learner = self.maml_learners[policy_id]
        tasks = self.task_distributions[distribution_id]
        
        losses = []
        for epoch in range(epochs):
            # 随机采样一批任务
            sampled_tasks = np.random.choice(
                tasks,
                size=min(batch_size, len(tasks)),
                replace=False
            )
            
            # 外循环更新
            loss = learner.outer_loop(sampled_tasks)
            losses.append(loss)
            
        self.total_meta_trainings += 1
        
        # 更新策略参数
        policy = self.meta_policies[policy_id]
        policy.parameters = {k: v.tolist() for k, v in learner.meta_parameters.items()}
        policy.updated_at = time.time()
        
        # 保存训练历史
        self._save_training_history(policy_id, distribution_id, epochs, losses)
        self._save_policy(policy)
        
        return {
            "policy_id": policy_id,
            "distribution_id": distribution_id,
            "epochs": epochs,
            "final_loss": losses[-1],
            "avg_loss": np.mean(losses),
            "total_trainings": self.total_meta_trainings
        }
        
    def adapt_to_new_task(
        self,
        policy_id: str,
        support_set: List[Dict[str, Any]]
    ) -> Optional[Dict[str, np.ndarray]]:
        """
        适应新任务（few-shot）
        
        Args:
            policy_id: 策略ID
            support_set: 支持集
            
        Returns:
            适应后的参数
        """
        if policy_id not in self.maml_learners:
            return None
            
        learner = self.maml_learners[policy_id]
        adapted_params = learner.inner_loop(support_set)
        
        self.total_adaptations += 1
        
        return adapted_params
        
    def get_policy(self, policy_id: str) -> Optional[MetaPolicy]:
        """
        获取元策略
        
        Args:
            policy_id: 策略ID
            
        Returns:
            元策略
        """
        return self.meta_policies.get(policy_id)
        
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "total_policies": len(self.maml_learners),
            "total_distributions": len(self.task_distributions),
            "total_meta_trainings": self.total_meta_trainings,
            "total_adaptations": self.total_adaptations
        }
        
    def _save_policy(self, policy: MetaPolicy):
        """保存策略到数据库"""
        import sqlite3
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            INSERT OR REPLACE INTO meta_policies
            (policy_id, task_id, parameters, adaptation_steps, inner_lr, outer_lr, performance, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, COALESCE((SELECT created_at FROM meta_policies WHERE policy_id = ?), ?), ?)
        """, (
            policy.policy_id,
            policy.task_id,
            json.dumps(policy.parameters),
            policy.adaptation_steps,
            policy.inner_lr,
            policy.outer_lr,
            policy.performance,
            policy.policy_id,
            policy.created_at,
            time.time()
        ))
        
        conn.commit()
        conn.close()
        
    def _save_task(self, distribution_id: str, task: MetaTask):
        """保存任务到数据库"""
        import sqlite3
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            INSERT OR REPLACE INTO meta_task_distributions
            (distribution_id, task_id, support_set, query_set)
            VALUES (?, ?, ?, ?)
        """, (
            distribution_id,
            task.task_id,
            json.dumps(task.support_set),
            json.dumps(task.query_set)
        ))
        
        conn.commit()
        conn.close()
        
    def _save_training_history(
        self,
        policy_id: str,
        distribution_id: str,
        epochs: int,
        losses: List[float]
    ):
        """保存训练历史到数据库"""
        import sqlite3
        import uuid
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            INSERT INTO meta_training_history
            (training_id, policy_id, distribution_id, epochs, losses, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            str(uuid.uuid4()),
            policy_id,
            distribution_id,
            epochs,
            json.dumps(losses),
            time.time()
        ))
        
        conn.commit()
        conn.close()
        
    def _log(self, message: str):
        """记录日志"""
        print(f"[MetaLearningEngine] {message}")
        
    def ping(self) -> bool:
        """健康检查"""
        return True