# Phase 2: 角色-Worker 映射 - 设计文档

## 1. 架构设计

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                   应用层 (Application)                   │
│              RoleWorkerMapper API                        │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  映射策略层 (Strategy)                   │
│    OnDemand | LongTerm | Hybrid Binding Strategy        │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  Worker 管理层 (Registry)                │
│              WorkerRegistry + HealthCheck                │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  状态迁移层 (Migration)                  │
│            StateMigrator + TransactionLog                │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  调度层 (Scheduler)                      │
│          LoadBalancer + IntelligentScheduler             │
└─────────────────────────────────────────────────────────┘
```

### 1.2 数据流

```
角色登录流程：
1. RoleWorkerMapper.assume_role(role_id, worker_id)
2. 验证角色和 Worker 有效性
3. 选择绑定策略
4. 分配 Worker（负载均衡）
5. 迁移角色状态到 Worker
6. 建立会话
7. 返回会话令牌

角色登出流程：
1. RoleWorkerMapper.release_role(role_id)
2. 保存角色状态
3. 清理 Worker 资源
4. 更新映射表
5. 记录审计日志
6. 返回成功状态
```

## 2. 核心组件设计

### 2.1 Worker 抽象层

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum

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

@dataclass
class WorkerMetrics:
    """Worker 指标"""
    cpu_usage: float            # CPU 使用率
    memory_usage: float         # 内存使用率
    active_sessions: int        # 活跃会话数
    avg_response_time: float    # 平均响应时间
    error_rate: float           # 错误率
    uptime: float               # 运行时间

class WorkerAbstract(ABC):
    """Worker 抽象基类"""
    
    def __init__(self, worker_id: str, worker_type: WorkerType):
        self.worker_id = worker_id
        self.worker_type = worker_type
        self.status = WorkerStatus.IDLE
        self.capability: Optional[WorkerCapability] = None
        self.metrics: Optional[WorkerMetrics] = None
    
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
        session_score = min(self.metrics.active_sessions / 10, 1.0)
        
        return (cpu_score * 0.4 + memory_score * 0.3 + session_score * 0.3)
```

### 2.2 Worker 注册表

```python
from threading import Lock
from typing import Dict, List, Optional

class WorkerRegistry:
    """Worker 注册表"""
    
    def __init__(self):
        self._workers: Dict[str, WorkerAbstract] = {}
        self._lock = Lock()
        self._health_check_interval = 30  # 秒
    
    def register(self, worker: WorkerAbstract) -> bool:
        """注册 Worker"""
        with self._lock:
            if worker.worker_id in self._workers:
                raise ValueError(f"Worker {worker.worker_id} already registered")
            
            # 初始化 Worker
            if not worker.initialize():
                raise RuntimeError(f"Failed to initialize worker {worker.worker_id}")
            
            self._workers[worker.worker_id] = worker
            return True
    
    def unregister(self, worker_id: str) -> bool:
        """注销 Worker"""
        with self._lock:
            if worker_id not in self._workers:
                return False
            
            worker = self._workers[worker_id]
            worker.shutdown()
            del self._workers[worker_id]
            return True
    
    def get_worker(self, worker_id: str) -> Optional[WorkerAbstract]:
        """获取 Worker"""
        return self._workers.get(worker_id)
    
    def list_workers(self, 
                     worker_type: Optional[WorkerType] = None,
                     status: Optional[WorkerStatus] = None) -> List[WorkerAbstract]:
        """列出 Workers"""
        workers = list(self._workers.values())
        
        if worker_type:
            workers = [w for w in workers if w.worker_type == worker_type]
        
        if status:
            workers = [w for w in workers if w.status == status]
        
        return workers
    
    def find_available_workers(self, role_profile) -> List[WorkerAbstract]:
        """查找可用的 Workers"""
        available = []
        
        for worker in self._workers.values():
            # 检查状态
            if worker.status not in [WorkerStatus.IDLE, WorkerStatus.BUSY]:
                continue
            
            # 检查健康
            if not worker.health_check():
                continue
            
            # 检查能力匹配
            if not worker.can_accept_role(role_profile):
                continue
            
            available.append(worker)
        
        # 按负载排序
        available.sort(key=lambda w: w.get_load_score())
        
        return available
    
    def health_check_all(self) -> Dict[str, bool]:
        """检查所有 Worker 健康状态"""
        results = {}
        
        for worker_id, worker in self._workers.items():
            try:
                results[worker_id] = worker.health_check()
                
                # 更新状态
                if not results[worker_id]:
                    worker.status = WorkerStatus.OFFLINE
            except Exception as e:
                results[worker_id] = False
                worker.status = WorkerStatus.OFFLINE
        
        return results
```

### 2.3 绑定策略

```python
from abc import ABC, abstractmethod

class BindingStrategy(ABC):
    """绑定策略抽象基类"""
    
    @abstractmethod
    def select_worker(self, 
                     role_profile,
                     available_workers: List[WorkerAbstract]) -> Optional[WorkerAbstract]:
        """选择 Worker"""
        pass
    
    @abstractmethod
    def should_rebind(self, role_id: str, current_worker: WorkerAbstract) -> bool:
        """判断是否需要重新绑定"""
        pass

class OnDemandBinding(BindingStrategy):
    """按需绑定策略 - 每次任务都重新分配"""
    
    def select_worker(self, role_profile, available_workers):
        """选择负载最低的 Worker"""
        if not available_workers:
            return None
        
        # 已经按负载排序，返回第一个
        return available_workers[0]
    
    def should_rebind(self, role_id, current_worker):
        """每次任务后都重新绑定"""
        return True

class LongTermBinding(BindingStrategy):
    """长期绑定策略 - 角色长期绑定到同一个 Worker"""
    
    def __init__(self):
        self._bindings: Dict[str, str] = {}  # role_id -> worker_id
    
    def select_worker(self, role_profile, available_workers):
        """优先选择之前绑定的 Worker"""
        role_id = role_profile.role_id
        
        # 检查是否有历史绑定
        if role_id in self._bindings:
            worker_id = self._bindings[role_id]
            for worker in available_workers:
                if worker.worker_id == worker_id:
                    return worker
        
        # 没有历史绑定，选择负载最低的
        if available_workers:
            selected = available_workers[0]
            self._bindings[role_id] = selected.worker_id
            return selected
        
        return None
    
    def should_rebind(self, role_id, current_worker):
        """只有在 Worker 不可用时才重新绑定"""
        return current_worker.status == WorkerStatus.OFFLINE

class HybridBinding(BindingStrategy):
    """混合策略 - 核心角色长期绑定，临时角色按需分配"""
    
    def __init__(self, core_role_types: List[str]):
        self.core_role_types = core_role_types
        self.long_term = LongTermBinding()
        self.on_demand = OnDemandBinding()
    
    def select_worker(self, role_profile, available_workers):
        """根据角色类型选择策略"""
        if role_profile.type.value in self.core_role_types:
            return self.long_term.select_worker(role_profile, available_workers)
        else:
            return self.on_demand.select_worker(role_profile, available_workers)
    
    def should_rebind(self, role_id, current_worker):
        """根据角色类型判断"""
        # 简化实现，实际需要查询角色类型
        return current_worker.status == WorkerStatus.OFFLINE
```

### 2.4 角色-Worker 映射器

```python
from datetime import datetime
from typing import Optional

@dataclass
class RoleWorkerSession:
    """角色-Worker 会话"""
    session_id: str
    role_id: str
    worker_id: str
    started_at: datetime
    last_active: datetime
    state_snapshot: Optional[Dict] = None

class RoleWorkerMapper:
    """角色-Worker 映射器"""
    
    def __init__(self, 
                 role_manager,
                 worker_registry: WorkerRegistry,
                 strategy: BindingStrategy):
        self.role_manager = role_manager
        self.worker_registry = worker_registry
        self.strategy = strategy
        self._sessions: Dict[str, RoleWorkerSession] = {}
        self._lock = Lock()
    
    def assume_role(self, role_id: str, context: Optional[Dict] = None) -> str:
        """角色登录到 Worker
        
        Args:
            role_id: 角色 ID
            context: 上下文信息
        
        Returns:
            session_id: 会话 ID
        
        Raises:
            RoleNotFoundError: 角色不存在
            NoAvailableWorkerError: 没有可用的 Worker
        """
        with self._lock:
            # 1. 获取角色档案
            role_profile = self.role_manager.get_role(role_id)
            if not role_profile:
                raise RoleNotFoundError(f"Role {role_id} not found")
            
            # 2. 查找可用 Workers
            available_workers = self.worker_registry.find_available_workers(role_profile)
            if not available_workers:
                raise NoAvailableWorkerError("No available workers")
            
            # 3. 选择 Worker
            worker = self.strategy.select_worker(role_profile, available_workers)
            if not worker:
                raise NoAvailableWorkerError("Failed to select worker")
            
            # 4. 迁移状态
            self._migrate_state_to_worker(role_profile, worker, context)
            
            # 5. 创建会话
            session_id = self._generate_session_id(role_id, worker.worker_id)
            session = RoleWorkerSession(
                session_id=session_id,
                role_id=role_id,
                worker_id=worker.worker_id,
                started_at=datetime.now(),
                last_active=datetime.now()
            )
            self._sessions[session_id] = session
            
            # 6. 更新角色状态
            self.role_manager.update_role(role_id, {
                'state': {
                    'active_worker': worker.worker_id,
                    'status': 'active',
                    'last_active': datetime.now()
                }
            })
            
            # 7. 记录日志
            self._log_operation(role_id, "ASSUME_ROLE", {
                'worker_id': worker.worker_id,
                'session_id': session_id
            })
            
            return session_id
    
    def release_role(self, session_id: str) -> bool:
        """角色登出
        
        Args:
            session_id: 会话 ID
        
        Returns:
            成功返回 True
        """
        with self._lock:
            # 1. 获取会话
            session = self._sessions.get(session_id)
            if not session:
                return False
            
            # 2. 获取角色和 Worker
            role_profile = self.role_manager.get_role(session.role_id)
            worker = self.worker_registry.get_worker(session.worker_id)
            
            if not role_profile or not worker:
                return False
            
            # 3. 保存状态
            self._migrate_state_from_worker(role_profile, worker)
            
            # 4. 清理会话
            del self._sessions[session_id]
            
            # 5. 更新角色状态
            self.role_manager.update_role(session.role_id, {
                'state': {
                    'active_worker': None,
                    'status': 'idle',
                    'last_active': datetime.now()
                }
            })
            
            # 6. 记录日志
            self._log_operation(session.role_id, "RELEASE_ROLE", {
                'worker_id': session.worker_id,
                'session_id': session_id,
                'duration': (datetime.now() - session.started_at).total_seconds()
            })
            
            return True
    
    def _migrate_state_to_worker(self, role_profile, worker, context):
        """迁移状态到 Worker"""
        # 实现状态迁移逻辑
        pass
    
    def _migrate_state_from_worker(self, role_profile, worker):
        """从 Worker 迁移状态"""
        # 实现状态迁移逻辑
        pass
    
    def _generate_session_id(self, role_id: str, worker_id: str) -> str:
        """生成会话 ID"""
        import hashlib
        import time
        data = f"{role_id}-{worker_id}-{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]
    
    def _log_operation(self, role_id: str, operation: str, details: Dict):
        """记录操作日志"""
        # 实现日志记录
        pass
```

### 2.5 状态迁移机制

```python
import json
import zlib
from typing import Any, Dict

class StateMigrator:
    """状态迁移器"""
    
    def __init__(self):
        self.compression_enabled = True
        self.encryption_enabled = False
    
    def export_state(self, role_profile) -> bytes:
        """导出角色状态
        
        Returns:
            序列化后的状态数据
        """
        # 1. 收集状态数据
        state_data = {
            'role_id': role_profile.role_id,
            'version': role_profile.version,
            'state': role_profile.state,
            'metadata': role_profile.metadata,
            'timestamp': datetime.now().isoformat()
        }
        
        # 2. 序列化
        serialized = json.dumps(state_data, ensure_ascii=False).encode('utf-8')
        
        # 3. 压缩
        if self.compression_enabled:
            serialized = zlib.compress(serialized)
        
        # 4. 加密（如果启用）
        if self.encryption_enabled:
            serialized = self._encrypt(serialized)
        
        return serialized
    
    def import_state(self, state_data: bytes) -> Dict:
        """导入角色状态"""
        # 1. 解密（如果启用）
        if self.encryption_enabled:
            state_data = self._decrypt(state_data)
        
        # 2. 解压缩
        if self.compression_enabled:
            state_data = zlib.decompress(state_data)
        
        # 3. 反序列化
        state_dict = json.loads(state_data.decode('utf-8'))
        
        # 4. 验证
        self._validate_state(state_dict)
        
        return state_dict
    
    def _validate_state(self, state_dict: Dict) -> bool:
        """验证状态完整性"""
        required_fields = ['role_id', 'version', 'state', 'timestamp']
        for field in required_fields:
            if field not in state_dict:
                raise ValueError(f"Missing required field: {field}")
        return True
    
    def _encrypt(self, data: bytes) -> bytes:
        """加密数据"""
        # 实现加密逻辑
        return data
    
    def _decrypt(self, data: bytes) -> bytes:
        """解密数据"""
        # 实现解密逻辑
        return data

class TransactionalMigrator:
    """事务性迁移器"""
    
    def __init__(self, migrator: StateMigrator):
        self.migrator = migrator
        self._transaction_log = []
    
    def migrate_with_transaction(self, 
                                 role_profile,
                                 from_worker: Optional[WorkerAbstract],
                                 to_worker: WorkerAbstract) -> bool:
        """事务性迁移"""
        transaction_id = self._begin_transaction(role_profile.role_id)
        
        try:
            # 1. 从源 Worker 导出状态
            if from_worker:
                state_data = self.migrator.export_state(role_profile)
                self._log_transaction(transaction_id, "EXPORT", state_data)
            
            # 2. 导入到目标 Worker
            # state_dict = self.migrator.import_state(state_data)
            # to_worker.load_state(state_dict)
            self._log_transaction(transaction_id, "IMPORT", None)
            
            # 3. 验证一致性
            if not self._verify_consistency(role_profile, to_worker):
                raise RuntimeError("Consistency check failed")
            
            # 4. 提交事务
            self._commit_transaction(transaction_id)
            return True
            
        except Exception as e:
            # 回滚
            self._rollback_transaction(transaction_id)
            raise RuntimeError(f"Migration failed: {e}")
    
    def _begin_transaction(self, role_id: str) -> str:
        """开始事务"""
        import uuid
        transaction_id = str(uuid.uuid4())
        self._transaction_log.append({
            'id': transaction_id,
            'role_id': role_id,
            'started_at': datetime.now(),
            'operations': []
        })
        return transaction_id
    
    def _log_transaction(self, transaction_id: str, operation: str, data: Any):
        """记录事务操作"""
        for tx in self._transaction_log:
            if tx['id'] == transaction_id:
                tx['operations'].append({
                    'operation': operation,
                    'timestamp': datetime.now(),
                    'data_size': len(data) if data else 0
                })
                break
    
    def _commit_transaction(self, transaction_id: str):
        """提交事务"""
        self._transaction_log = [tx for tx in self._transaction_log if tx['id'] != transaction_id]
    
    def _rollback_transaction(self, transaction_id: str):
        """回滚事务"""
        # 实现回滚逻辑
        self._transaction_log = [tx for tx in self._transaction_log if tx['id'] != transaction_id]
    
    def _verify_consistency(self, role_profile, worker) -> bool:
        """验证一致性"""
        # 实现一致性检查
        return True
```

### 2.6 负载均衡与调度

```python
from typing import List
import heapq

class LoadBalancer:
    """负载均衡器"""
    
    def __init__(self, worker_registry: WorkerRegistry):
        self.worker_registry = worker_registry
        self.algorithm = "weighted_round_robin"  # 或 "least_connections"
    
    def select_worker(self, 
                     available_workers: List[WorkerAbstract],
                     role_profile) -> Optional[WorkerAbstract]:
        """选择最优 Worker"""
        if not available_workers:
            return None
        
        if self.algorithm == "weighted_round_robin":
            return self._weighted_round_robin(available_workers)
        elif self.algorithm == "least_connections":
            return self._least_connections(available_workers)
        else:
            return available_workers[0]
    
    def _weighted_round_robin(self, workers: List[WorkerAbstract]) -> WorkerAbstract:
        """加权轮询"""
        # 根据性能等级和负载计算权重
        weighted_workers = []
        for worker in workers:
            if not worker.capability:
                continue
            
            # 权重 = 性能等级 * (1 - 负载分数)
            weight = worker.capability.performance_tier * (1 - worker.get_load_score())
            weighted_workers.append((weight, worker))
        
        # 选择权重最高的
        if weighted_workers:
            weighted_workers.sort(reverse=True)
            return weighted_workers[0][1]
        
        return workers[0]
    
    def _least_connections(self, workers: List[WorkerAbstract]) -> WorkerAbstract:
        """最少连接"""
        # 选择活跃会话最少的
        min_sessions = float('inf')
        selected = None
        
        for worker in workers:
            if not worker.metrics:
                continue
            
            if worker.metrics.active_sessions < min_sessions:
                min_sessions = worker.metrics.active_sessions
                selected = worker
        
        return selected if selected else workers[0]

class IntelligentScheduler:
    """智能调度器"""
    
    def __init__(self, load_balancer: LoadBalancer):
        self.load_balancer = load_balancer
        self._task_queue = []
        self._priority_weights = {
            'high': 3,
            'medium': 2,
            'low': 1
        }
    
    def schedule_task(self, 
                     role_id: str,
                     task_type: str,
                     priority: str = 'medium') -> Optional[WorkerAbstract]:
        """调度任务"""
        # 1. 获取可用 Workers
        available_workers = self.load_balancer.worker_registry.list_workers(
            status=WorkerStatus.IDLE
        )
        
        if not available_workers:
            # 加入队列等待
            self._enqueue_task(role_id, task_type, priority)
            return None
        
        # 2. 选择最优 Worker
        worker = self.load_balancer.select_worker(available_workers, None)
        
        return worker
    
    def _enqueue_task(self, role_id: str, task_type: str, priority: str):
        """任务入队"""
        priority_value = self._priority_weights.get(priority, 2)
        heapq.heappush(self._task_queue, (-priority_value, datetime.now(), role_id, task_type))
    
    def _dequeue_task(self):
        """任务出队"""
        if self._task_queue:
            return heapq.heappop(self._task_queue)
        return None
```

## 3. 数据库 Schema

```sql
-- 角色-Worker 映射表
CREATE TABLE role_worker_mappings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_id TEXT NOT NULL,
    worker_id TEXT NOT NULL,
    session_id TEXT UNIQUE NOT NULL,
    started_at REAL NOT NULL,
    ended_at REAL,
    status TEXT NOT NULL DEFAULT 'active',
    
    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_mapping_role ON role_worker_mappings(role_id);
CREATE INDEX idx_mapping_worker ON role_worker_mappings(worker_id);
CREATE INDEX idx_mapping_session ON role_worker_mappings(session_id);
CREATE INDEX idx_mapping_status ON role_worker_mappings(status);

-- Worker 注册表
CREATE TABLE worker_registry (
    worker_id TEXT PRIMARY KEY,
    worker_type TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'idle',
    capability TEXT NOT NULL,  -- JSON
    metrics TEXT,              -- JSON
    registered_at REAL NOT NULL,
    last_heartbeat REAL NOT NULL
);

CREATE INDEX idx_worker_type ON worker_registry(worker_type);
CREATE INDEX idx_worker_status ON worker_registry(status);

-- 状态迁移日志
CREATE TABLE state_migration_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id TEXT NOT NULL,
    role_id TEXT NOT NULL,
    from_worker TEXT,
    to_worker TEXT NOT NULL,
    operation TEXT NOT NULL,
    status TEXT NOT NULL,
    started_at REAL NOT NULL,
    completed_at REAL,
    error_message TEXT,
    
    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_migration_transaction ON state_migration_log(transaction_id);
CREATE INDEX idx_migration_role ON state_migration_log(role_id);
```

## 4. 性能指标

| 指标 | 目标值 | 测量方法 |
|------|--------|----------|
| 角色登录时间 | < 2s | 性能测试 |
| 角色登出时间 | < 1s | 性能测试 |
| 状态迁移时间 | < 1s | 性能测试 |
| Worker 选择时间 | < 100ms | 性能测试 |
| 负载均衡准确性 | > 90% | 统计分析 |
| 故障转移时间 | < 5s | 故障注入测试 |

## 5. 错误处理

```python
class MappingError(Exception):
    """映射系统基础异常"""
    pass

class NoAvailableWorkerError(MappingError):
    """没有可用的 Worker"""
    pass

class StateMigrationError(MappingError):
    """状态迁移失败"""
    pass

class SessionNotFoundError(MappingError):
    """会话不存在"""
    pass
```

---

**文档版本**：v1.0  
**创建日期**：2026-03-02  
**作者**：克里斯 (Chris)
