"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: D-Genesis
Constraint: "[!!] EXPLORATION_ENGINE"
Summary: '探索引擎 - 支持多种多臂老虎机算法（UCB、Thompson Sampling、Epsilon-Greedy）'
Tags:
- learning
- exploration
- rl
- bandit
"""
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import numpy as np
import json

# 注入路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "nucleus" / "Z-Spore" / "init"))

from base_membrane import BaseMembrane

@dataclass
class ExplorationArm:
    """探索臂（动作/策略）"""
    arm_id: str
    count: int = 0
    reward_sum: float = 0.0
    initial_value: float = 0.0

@dataclass
class ExplorationAction:
    """探索动作"""
    action_id: str
    arm_id: str
    reward: float
    timestamp: float

class ExplorationEngine(BaseMembrane):
    """探索引擎，支持多种多臂老虎机算法"""
    
    def __init__(self, metadata_path: str):
        super().__init__(metadata_path=metadata_path)
        
        # 默认策略
        self.strategy = "ucb"
        
        # 臂（动作/策略）
        self.arms: Dict[str, ExplorationArm] = {}
        
        # 总探索次数
        self.total_pulls = 0
        
        # UCB 参数
        self.ucb_c = 2.0  # 置信度参数
        
        # Epsilon-Greedy 参数
        self.epsilon = 0.1  # 探索概率
        
        # Thompson Sampling 参数
        self.thompson_alpha = 1.0
        self.thompson_beta = 1.0
        
        # 历史记录
        self.action_history: List[ExplorationAction] = []
        self.max_history_size = 10000
        
        # 初始化数据库
        self._init_db()
        
    def _init_db(self):
        """初始化数据库"""
        import sqlite3
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")
        
        # 臂表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS exploration_arms (
                arm_id TEXT PRIMARY KEY,
                count INTEGER NOT NULL,
                reward_sum REAL NOT NULL,
                initial_value REAL NOT NULL,
                updated_at REAL
            )
        """)
        
        # 动作历史表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS exploration_actions (
                action_id TEXT PRIMARY KEY,
                arm_id TEXT NOT NULL,
                reward REAL NOT NULL,
                timestamp REAL NOT NULL
            )
        """)
        
        conn.commit()
        conn.close()
        
    def register_arm(
        self,
        arm_id: str,
        initial_value: float = 0.0
    ):
        """
        注册一个探索臂（动作/策略）
        
        Args:
            arm_id: 臂ID
            initial_value: 初始值（用于未探索的臂）
        """
        arm = ExplorationArm(
            arm_id=arm_id,
            initial_value=initial_value
        )
        
        self.arms[arm_id] = arm
        self._save_arm(arm)
        
        self._log(f"Arm registered: {arm_id} (initial_value: {initial_value})")
        
    def select_action(self, arms: List[str] = None) -> Optional[str]:
        """
        选择动作（使用默认策略）
        
        Args:
            arms: 可用的臂列表（如果为None，使用所有注册的臂）
            
        Returns:
            选定的臂ID
        """
        if arms is None:
            arms = list(self.arms.keys())
            
        if not arms:
            return None
            
        if self.strategy == "ucb":
            return self.select_action_ucb(arms)
        elif self.strategy == "thompson":
            return self.select_action_thompson(arms)
        elif self.strategy == "epsilon_greedy":
            return self.select_action_epsilon_greedy(arms)
        else:
            self._log(f"Unknown strategy: {self.strategy}, using UCB")
            return self.select_action_ucb(arms)
            
    def select_action_ucb(self, arms: List[str]) -> Optional[str]:
        """
        UCB (Upper Confidence Bound) 策略
        
        UCB = mean_reward + c * sqrt(ln(total_pulls) / arm_pulls)
        
        Args:
            arms: 可用的臂列表
            
        Returns:
            选定的臂ID
        """
        if not arms:
            return None
            
        # 优先探索未尝试的臂
        unexplored = [a for a in arms if self.arms[a].count == 0]
        if unexplored:
            return unexplored[0]
            
        # 计算 UCB 值
        best_arm = None
        best_ucb = -float('inf')
        
        for arm in arms:
            data = self.arms[arm]
            mean_reward = data.reward_sum / data.count
            exploration_bonus = self.ucb_c * np.sqrt(
                np.log(self.total_pulls) / data.count
            )
            ucb = mean_reward + exploration_bonus
            
            if ucb > best_ucb:
                best_ucb = ucb
                best_arm = arm
                
        return best_arm
        
    def select_action_thompson(self, arms: List[str]) -> Optional[str]:
        """
        Thompson Sampling 策略
        
        使用 Beta 分布进行采样
        
        Args:
            arms: 可用的臂列表
            
        Returns:
            选定的臂ID
        """
        if not arms:
            return None
            
        best_arm = None
        best_sample = -float('inf')
        
        for arm in arms:
            data = self.arms[arm]
            
            # 使用 Beta 分布采样
            alpha = data.reward_sum + self.thompson_alpha
            beta = data.count - data.reward_sum + self.thompson_beta
            sample = np.random.beta(alpha, beta)
            
            if sample > best_sample:
                best_sample = sample
                best_arm = arm
                
        return best_arm
        
    def select_action_epsilon_greedy(
        self,
        arms: List[str],
        epsilon: float = None
    ) -> Optional[str]:
        """
        Epsilon-Greedy 策略
        
        以 epsilon 概率随机探索，否则利用最佳策略
        
        Args:
            arms: 可用的臂列表
            epsilon: 探索概率（如果为None，使用默认值）
            
        Returns:
            选定的臂ID
        """
        if epsilon is None:
            epsilon = self.epsilon
            
        if not arms:
            return None
            
        # 探索
        if np.random.random() < epsilon:
            return np.random.choice(arms)
            
        # 利用
        best_arm = None
        best_reward = -float('inf')
        
        for arm in arms:
            data = self.arms[arm]
            if data.count > 0:
                mean_reward = data.reward_sum / data.count
            else:
                mean_reward = data.initial_value
                
            if mean_reward > best_reward:
                best_reward = mean_reward
                best_arm = arm
                
        return best_arm
        
    def update_reward(
        self,
        arm_id: str,
        reward: float
    ):
        """
        更新臂的奖励
        
        Args:
            arm_id: 臂ID
            reward: 奖励值
        """
        if arm_id not in self.arms:
            self._log(f"Arm not found: {arm_id}, registering it now")
            self.register_arm(arm_id)
            
        arm = self.arms[arm_id]
        arm.count += 1
        arm.reward_sum += reward
        self.total_pulls += 1
        
        # 记录动作历史
        import time
        import uuid
        action = ExplorationAction(
            action_id=str(uuid.uuid4()),
            arm_id=arm_id,
            reward=reward,
            timestamp=time.time()
        )
        self.action_history.append(action)
        
        # 限制历史大小
        if len(self.action_history) > self.max_history_size:
            self.action_history = self.action_history[-self.max_history_size:]
            
        # 保存到数据库
        self._update_arm(arm)
        self._save_action(action)
        
    def get_arm_stats(self, arm_id: str) -> Optional[Dict[str, Any]]:
        """
        获取臂的统计信息
        
        Args:
            arm_id: 臂ID
            
        Returns:
            统计信息字典
        """
        if arm_id not in self.arms:
            return None
            
        arm = self.arms[arm_id]
        mean_reward = arm.reward_sum / arm.count if arm.count > 0 else 0
        confidence = self._calculate_confidence(arm_id)
        
        return {
            "arm_id": arm_id,
            "count": arm.count,
            "total_reward": arm.reward_sum,
            "mean_reward": mean_reward,
            "confidence": confidence,
            "pull_ratio": arm.count / self.total_pulls if self.total_pulls > 0 else 0
        }
        
    def get_all_stats(self) -> Dict[str, Any]:
        """获取所有臂的统计信息"""
        stats = {
            "strategy": self.strategy,
            "total_pulls": self.total_pulls,
            "arms": {}
        }
        
        for arm_id in self.arms:
            stats["arms"][arm_id] = self.get_arm_stats(arm_id)
            
        return stats
        
    def _calculate_confidence(self, arm_id: str) -> float:
        """
        计算置信区间宽度
        
        Args:
            arm_id: 臂ID
            
        Returns:
            置信区间宽度
        """
        arm = self.arms[arm_id]
        if arm.count < 2:
            return float('inf')
            
        return self.ucb_c * np.sqrt(np.log(self.total_pulls) / arm.count)
        
    def set_strategy(self, strategy: str):
        """
        设置探索策略
        
        Args:
            strategy: 策略名称
        """
        valid_strategies = ["ucb", "thompson", "epsilon_greedy"]
        if strategy not in valid_strategies:
            self._log(f"Invalid strategy: {strategy}, must be one of {valid_strategies}")
            return
            
        self.strategy = strategy
        self._log(f"Strategy set to: {strategy}")
        
    def set_parameters(self, **kwargs):
        """
        设置算法参数
        
        Args:
            ucb_c: UCB 置信度参数
            epsilon: Epsilon-Greedy 探索概率
            thompson_alpha: Thompson Sampling alpha 参数
            thompson_beta: Thompson Sampling beta 参数
        """
        if "ucb_c" in kwargs:
            self.ucb_c = kwargs["ucb_c"]
            self._log(f"UCB c set to: {self.ucb_c}")
            
        if "epsilon" in kwargs:
            self.epsilon = kwargs["epsilon"]
            self._log(f"Epsilon set to: {self.epsilon}")
            
        if "thompson_alpha" in kwargs:
            self.thompson_alpha = kwargs["thompson_alpha"]
            self._log(f"Thompson alpha set to: {self.thompson_alpha}")
            
        if "thompson_beta" in kwargs:
            self.thompson_beta = kwargs["thompson_beta"]
            self._log(f"Thompson beta set to: {self.thompson_beta}")
            
    def reset(self):
        """重置所有臂"""
        for arm in self.arms.values():
            arm.count = 0
            arm.reward_sum = 0.0
            
        self.total_pulls = 0
        self.action_history.clear()
        
        self._log("All arms reset")
        
    def _save_arm(self, arm: ExplorationArm):
        """保存臂到数据库"""
        import sqlite3
        import time
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            INSERT OR REPLACE INTO exploration_arms
            (arm_id, count, reward_sum, initial_value, updated_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            arm.arm_id,
            arm.count,
            arm.reward_sum,
            arm.initial_value,
            time.time()
        ))
        
        conn.commit()
        conn.close()
        
    def _update_arm(self, arm: ExplorationArm):
        """更新臂"""
        import sqlite3
        import time
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            UPDATE exploration_arms
            SET count = ?, reward_sum = ?, updated_at = ?
            WHERE arm_id = ?
        """, (
            arm.count,
            arm.reward_sum,
            time.time(),
            arm.arm_id
        ))
        
        conn.commit()
        conn.close()
        
    def _save_action(self, action: ExplorationAction):
        """保存动作到数据库"""
        import sqlite3
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            INSERT INTO exploration_actions
            (action_id, arm_id, reward, timestamp)
            VALUES (?, ?, ?, ?)
        """, (
            action.action_id,
            action.arm_id,
            action.reward,
            action.timestamp
        ))
        
        conn.commit()
        conn.close()
        
    def _log(self, message: str):
        """记录日志"""
        print(f"[ExplorationEngine] {message}")
        
    def ping(self) -> bool:
        """健康检查"""
        return True