from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum
import time

class WorkerType(Enum):
    """Worker 类型"""
    CLAUDE = "claude"           # Claude Worker
    GPT = "gpt"                 # GPT Worker
    GEMINI = "gemini"           # Gemini Worker
    LOCAL = "local"             # 本地 Worker
    CUSTOM = "custom"           # 自定义 Worker

class WorkerStatus(Enum):
    """Worker 状态"""
    IDLE = "idle"               # 空闲
    BUSY = "busy"               # 忙碌
    OVERLOADED = "overloaded"   # 过载
    OFFLINE = "offline"         # 离线
    MAINTENANCE = "maintenance" # 维护中

@dataclass
class WorkerCapability:
    """Worker 能力描述"""
    max_context_length: int     # 最大上下文长度
    supported_languages: List[str]  # 支持的语言
    special_skills: List[str]   # 特殊技能
    performance_tier: int       # 性能等级 (1-10)
    cost_per_eu: float          # 每 EU 成本
    
    def to_dict(self) -> Dict:
        return {
            "max_context_length": self.max_context_length,
            "supported_languages": self.supported_languages,
            "special_skills": self.special_skills,
            "performance_tier": self.performance_tier,
            "cost_per_eu": self.cost_per_eu
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'WorkerCapability':
        return cls(**data)

@dataclass
class WorkerMetrics:
    """Worker 指标"""
    cpu_usage: float            # CPU 使用率
    memory_usage: float         # 内存使用率
    active_sessions: int        # 活跃会话数
    avg_response_time: float    # 平均响应时间
    error_rate: float           # 错误率
    uptime: float               # 运行时间
    
    def to_dict(self) -> Dict:
        return {
            "cpu_usage": self.cpu_usage,
            "memory_usage": self.memory_usage,
            "active_sessions": self.active_sessions,
            "avg_response_time": self.avg_response_time,
            "error_rate": self.error_rate,
            "uptime": self.uptime
        }
        
    @classmethod
    def from_dict(cls, data: Dict) -> 'WorkerMetrics':
        return cls(**data)

class WorkerAbstract(ABC):
    """Worker 抽象基类"""
    
    def __init__(self, worker_id: str, worker_type: WorkerType):
        self.worker_id = worker_id
        self.worker_type = worker_type
        self.status = WorkerStatus.IDLE
        self.capability: Optional[WorkerCapability] = None
        self.metrics: Optional[WorkerMetrics] = None
        self.last_heartbeat = time.time()
    
    @abstractmethod
    def initialize(self) -> bool:
        """初始化 Worker"""
        pass
    
    @abstractmethod
    def shutdown(self) -> bool:
        """关闭 Worker"""
        pass
    
    @abstractmethod
    def health_check(self) -> bool:
        """健康检查"""
        pass
    
    @abstractmethod
    def get_metrics(self) -> WorkerMetrics:
        """获取指标"""
        pass
    
    @abstractmethod
    def can_accept_role(self, role_profile) -> bool:
        """判断是否可以接受角色"""
        pass
    
    def get_load_score(self) -> float:
        """计算负载分数 (0-1, 越低越空闲)"""
        if not self.metrics:
            return 0.0
        
        # 综合多个指标计算负载
        cpu_score = self.metrics.cpu_usage
        memory_score = self.metrics.memory_usage
        # Normalize sessions (assuming 10 is max capacity for simple scoring)
        session_score = min(self.metrics.active_sessions / 10, 1.0)
        
        return (cpu_score * 0.4 + memory_score * 0.3 + session_score * 0.3)
    
    def to_dict(self) -> Dict:
        return {
            "worker_id": self.worker_id,
            "worker_type": self.worker_type.value,
            "status": self.status.value,
            "capability": self.capability.to_dict() if self.capability else None,
            "metrics": self.metrics.to_dict() if self.metrics else None,
            "last_heartbeat": self.last_heartbeat
        }
