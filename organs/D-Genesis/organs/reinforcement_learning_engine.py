"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: D-Genesis
Constraint: "[!!] REINFORCEMENT_LEARNING_ENGINE"
Summary: '强化学习引擎 - 支持 Q-Learning 和 Policy Gradient'
Tags:
- learning
- rl
- reinforcement
- q-learning
"""
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from collections import deque
import numpy as np
import json
import time

# 注入路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "nucleus" / "Z-Spore" / "init"))

from base_membrane import BaseMembrane

@dataclass
class Transition:
    """状态转移元组"""
    state: Dict[str, Any]
    action: str
    reward: float
    next_state: Dict[str, Any]
    done: bool
    timestamp: float

@dataclass
class RLTask:
    """强化学习任务"""
    task_id: str
    state_space: List[str]
    action_space: List[str]
    learning_rate: float = 0.1
    discount_factor: float = 0.95
    epsilon: float = 0.1

class QLearningAgent:
    """Q-Learning 算法实现"""
    
    def __init__(
        self,
        task_id: str,
        state_space: List[str],
        action_space: List[str],
        learning_rate: float = 0.1,
        discount_factor: float = 0.95,
        epsilon: float = 0.1
    ):
        self.task_id = task_id
        self.state_space = state_space
        self.action_space = action_space
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        
        # Q表: {state_hash: {action: q_value}}
        self.q_table: Dict[str, Dict[str, float]] = {}
        
    def _state_to_key(self, state: Dict[str, Any]) -> str:
        """将状态字典转换为哈希键"""
        # 简化处理：将离散状态转换为字符串键
        # 实际应用中可能需要更复杂的编码
        sorted_items = sorted(state.items())
        return json.dumps(sorted_items, sort_keys=True)
        
    def get_q_value(self, state: Dict[str, Any], action: str) -> float:
        """获取Q值"""
        state_key = self._state_to_key(state)
        if state_key not in self.q_table:
            self.q_table[state_key] = {a: 0.0 for a in self.action_space}
        return self.q_table[state_key][action]
        
    def set_q_value(self, state: Dict[str, Any], action: str, value: float):
        """设置Q值"""
        state_key = self._state_to_key(state)
        if state_key not in self.q_table:
            self.q_table[state_key] = {a: 0.0 for a in self.action_space}
        self.q_table[state_key][action] = value
        
    def select_action(self, state: Dict[str, Any]) -> str:
        """选择动作（epsilon-greedy）"""
        if np.random.random() < self.epsilon:
            return np.random.choice(self.action_space)
            
        # 选择Q值最大的动作
        q_values = [self.get_q_value(state, a) for a in self.action_space]
        max_q = max(q_values)
        best_actions = [a for a, q in zip(self.action_space, q_values) if q == max_q]
        return np.random.choice(best_actions)
        
    def update(
        self,
        state: Dict[str, Any],
        action: str,
        reward: float,
        next_state: Dict[str, Any],
        done: bool
    ) -> float:
        """
        更新Q值
        
        Returns:
            学习损失
        """
        current_q = self.get_q_value(state, action)
        
        if done:
            target_q = reward
        else:
            # 计算下一状态的最大Q值
            next_q_values = [
                self.get_q_value(next_state, a)
                for a in self.action_space
            ]
            max_next_q = max(next_q_values)
            target_q = reward + self.discount_factor * max_next_q
            
        # Q-Learning 更新规则
        new_q = current_q + self.learning_rate * (target_q - current_q)
        self.set_q_value(state, action, new_q)
        
        return abs(target_q - current_q)
        
    def get_policy(self) -> Dict:
        """获取当前策略"""
        return {
            "task_id": self.task_id,
            "q_table_size": len(self.q_table),
            "epsilon": self.epsilon,
            "learning_rate": self.learning_rate,
            "discount_factor": self.discount_factor
        }

class ReinforcementLearningEngine(BaseMembrane):
    """强化学习引擎"""
    
    def __init__(self, metadata_path: str):
        super().__init__(metadata_path=metadata_path)
        
        # Q-Learning 代理
        self.q_agents: Dict[str, QLearningAgent] = {}
        
        # 经验回放缓冲区
        self.replay_buffer: deque = deque(maxlen=10000)
        self.buffer_size = 10000
        
        # 训练参数
        self.batch_size = 32
        self.training_frequency = 10
        self.step_count = 0
        
        # 统计
        self.total_experiences = 0
        self.total_training_steps = 0
        
        # 初始化数据库
        self._init_db()
        
    def _init_db(self):
        """初始化数据库"""
        import sqlite3
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")
        
        # 任务表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS rl_tasks (
                task_id TEXT PRIMARY KEY,
                state_space TEXT NOT NULL,
                action_space TEXT NOT NULL,
                learning_rate REAL NOT NULL,
                discount_factor REAL NOT NULL,
                epsilon REAL NOT NULL,
                created_at REAL
            )
        """)
        
        # 经验表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS rl_experiences (
                experience_id TEXT PRIMARY KEY,
                task_id TEXT NOT NULL,
                state TEXT NOT NULL,
                action TEXT NOT NULL,
                reward REAL NOT NULL,
                next_state TEXT NOT NULL,
                done BOOLEAN NOT NULL,
                timestamp REAL NOT NULL
            )
        """)
        
        # Q表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS rl_q_table (
                task_id TEXT NOT NULL,
                state_key TEXT NOT NULL,
                action TEXT NOT NULL,
                q_value REAL NOT NULL,
                updated_at REAL,
                PRIMARY KEY (task_id, state_key, action)
            )
        """)
        
        conn.commit()
        conn.close()
        
    def register_task(
        self,
        task_id: str,
        state_space: List[str],
        action_space: List[str],
        learning_rate: float = 0.1,
        discount_factor: float = 0.95,
        epsilon: float = 0.1
    ):
        """
        注册一个学习任务
        
        Args:
            task_id: 任务ID
            state_space: 状态空间
            action_space: 动作空间
            learning_rate: 学习率
            discount_factor: 折扣因子
            epsilon: 探索概率
        """
        agent = QLearningAgent(
            task_id=task_id,
            state_space=state_space,
            action_space=action_space,
            learning_rate=learning_rate,
            discount_factor=discount_factor,
            epsilon=epsilon
        )
        
        self.q_agents[task_id] = agent
        self._save_task(agent)
        
        self._log(f"Task registered: {task_id} (state_space: {len(state_space)}, action_space: {len(action_space)})")
        
    def add_experience(
        self,
        task_id: str,
        state: Dict[str, Any],
        action: str,
        reward: float,
        next_state: Dict[str, Any],
        done: bool
    ):
        """
        添加经验到回放缓冲区
        
        Args:
            task_id: 任务ID
            state: 当前状态
            action: 执行的动作
            reward: 获得的奖励
            next_state: 下一个状态
            done: 是否结束
        """
        transition = Transition(
            state=state,
            action=action,
            reward=reward,
            next_state=next_state,
            done=done,
            timestamp=time.time()
        )
        
        self.replay_buffer.append(transition)
        self.step_count += 1
        self.total_experiences += 1
        
        # 保存到数据库
        self._save_experience(task_id, transition)
        
        # 定期训练
        if self.step_count % self.training_frequency == 0:
            self.train_from_buffer(task_id)
            
    def train_from_buffer(self, task_id: str) -> Dict[str, Any]:
        """
        从回放缓冲区训练
        
        Args:
            task_id: 任务ID
            
        Returns:
            训练结果
        """
        if len(self.replay_buffer) < self.batch_size:
            return {"error": "Not enough experiences"}
            
        if task_id not in self.q_agents:
            return {"error": "Task not registered"}
            
        agent = self.q_agents[task_id]
        
        # 随机采样一批经验
        batch = list(self.replay_buffer)
        np.random.shuffle(batch)
        batch = batch[:self.batch_size]
        
        # 批量更新
        total_loss = 0.0
        for transition in batch:
            loss = agent.update(
                state=transition.state,
                action=transition.action,
                reward=transition.reward,
                next_state=transition.next_state,
                done=transition.done
            )
            total_loss += loss
            
        avg_loss = total_loss / len(batch)
        self.total_training_steps += 1
        
        # 保存Q表
        self._save_q_table(task_id)
        
        return {
            "task_id": task_id,
            "batch_size": len(batch),
            "avg_loss": avg_loss,
            "training_steps": self.total_training_steps
        }
        
    def select_action(self, task_id: str, state: Dict[str, Any]) -> Optional[str]:
        """
        为任务选择动作
        
        Args:
            task_id: 任务ID
            state: 当前状态
            
        Returns:
            选定的动作
        """
        if task_id not in self.q_agents:
            return None
            
        agent = self.q_agents[task_id]
        return agent.select_action(state)
        
    def get_policy(self, task_id: str) -> Optional[Dict]:
        """
        获取任务的学习策略
        
        Args:
            task_id: 任务ID
            
        Returns:
            策略信息
        """
        if task_id not in self.q_agents:
            return None
            
        agent = self.q_agents[task_id]
        return agent.get_policy()
        
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "total_tasks": len(self.q_agents),
            "total_experiences": self.total_experiences,
            "buffer_size": len(self.replay_buffer),
            "total_training_steps": self.total_training_steps,
            "batch_size": self.batch_size,
            "training_frequency": self.training_frequency
        }
        
    def _save_task(self, agent: QLearningAgent):
        """保存任务到数据库"""
        import sqlite3
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            INSERT OR REPLACE INTO rl_tasks
            (task_id, state_space, action_space, learning_rate, discount_factor, epsilon, created_at)
            VALUES (?, ?, ?, ?, ?, ?, COALESCE((SELECT created_at FROM rl_tasks WHERE task_id = ?), ?))
        """, (
            agent.task_id,
            json.dumps(agent.state_space),
            json.dumps(agent.action_space),
            agent.learning_rate,
            agent.discount_factor,
            agent.epsilon,
            agent.task_id,
            time.time()
        ))
        
        conn.commit()
        conn.close()
        
    def _save_experience(self, task_id: str, transition: Transition):
        """保存经验到数据库"""
        import sqlite3
        import uuid
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            INSERT INTO rl_experiences
            (experience_id, task_id, state, action, reward, next_state, done, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(uuid.uuid4()),
            task_id,
            json.dumps(transition.state),
            transition.action,
            transition.reward,
            json.dumps(transition.next_state),
            transition.done,
            transition.timestamp
        ))
        
        conn.commit()
        conn.close()
        
    def _save_q_table(self, task_id: str):
        """保存Q表到数据库"""
        import sqlite3
        db_path = self.metadata_path.replace(".py", ".db").replace("organs", "data")
        
        if task_id not in self.q_agents:
            return
            
        agent = self.q_agents[task_id]
        
        conn = sqlite3.connect(db_path)
        
        for state_key, actions in agent.q_table.items():
            for action, q_value in actions.items():
                conn.execute("""
                    INSERT OR REPLACE INTO rl_q_table
                    (task_id, state_key, action, q_value, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    task_id,
                    state_key,
                    action,
                    q_value,
                    time.time()
                ))
        
        conn.commit()
        conn.close()
        
    def _log(self, message: str):
        """记录日志"""
        print(f"[ReinforcementLearningEngine] {message}")
        
    def ping(self) -> bool:
        """健康检查"""
        return True