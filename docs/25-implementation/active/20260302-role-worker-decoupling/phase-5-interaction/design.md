---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: 角色交互协议 phase 设计文档 for the role-worker decoupling project.
Tags:
- implementation
- roles
- workers
- interaction
- design
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerPhase5InteractionDesign) :
    Define(Goal)    : 描述 角色交互协议 阶段的实现方案
    Define(Scope)   : 角色交互协议 phase 的设计边界与依赖
□ (Phase_Artifact_Clear ↔ Readers_can_follow_the_design_boundary_and_phase_dependencies)
Constraint: "[!!] Phase design docs must stay solution-oriented and preserve phase boundaries"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务进入 角色交互协议 阶段的 设计方案 时，参考本页。
>
> **使用时机**:
> 1. 查看 角色交互协议 phase 的当前 设计方案时
> 2. 评审 phase 设计边界时
>
> **禁止行为**:
> - 不要把 design 文档写成泛化愿景说明

# Phase 5: 角色交互协议 - 设计文档

## 1. 架构设计

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────┐
│                   应用层 (Application)                   │
│           CollaborationCoordinator API                   │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  通信层 (Communication)                  │
│         MessageBroker + CommunicationChannel             │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  关系层 (Relationship)                   │
│         RelationshipManager + TrustMechanism             │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  调度层 (Scheduling)                     │
│      TaskDecomposer + TaskAllocator + ResultAggregator   │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  发现层 (Discovery)                      │
│      RoleDiscoveryService + CapabilityMatcher            │
└─────────────────────────────────────────────────────────┘
                        ↕
┌─────────────────────────────────────────────────────────┐
│                  存储层 (Storage)                        │
│              SQLite: interaction.db                      │
└─────────────────────────────────────────────────────────┘
```

### 1.2 交互模式

```
1. 点对点交互 (Peer-to-Peer)
   角色 A ──消息──> 角色 B

2. 广播交互 (Broadcast)
   角色 A ──消息──> 所有角色

3. 订阅/发布 (Pub/Sub)
   角色 A ──发布──> 主题 ──订阅──> 角色 B, C, D

4. 请求/响应 (Request/Response)
   角色 A ──请求──> 角色 B
   角色 B ──响应──> 角色 A

5. 协作任务 (Collaborative Task)
   协调者 ──分配──> 角色 A, B, C
   角色 A, B, C ──结果──> 协调者
   协调者 ──聚合──> 最终结果
```

## 2. 核心组件设计

### 2.1 消息模型

```python
from dataclasses import dataclass
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
import uuid

class MessageType(Enum):
    """消息类型"""
    REQUEST = "request"         # 请求
    RESPONSE = "response"       # 响应
    NOTIFICATION = "notification"  # 通知
    BROADCAST = "broadcast"     # 广播
    TASK_ASSIGNMENT = "task_assignment"  # 任务分配
    TASK_RESULT = "task_result"  # 任务结果

class MessagePriority(Enum):
    """消息优先级"""
    URGENT = 5      # 紧急
    HIGH = 4        # 高
    MEDIUM = 3      # 中
    LOW = 2         # 低
    BACKGROUND = 1  # 后台

@dataclass
class Message:
    """消息基类"""
    message_id: str
    message_type: MessageType
    from_role: str
    to_role: Optional[str]  # None 表示广播
    subject: str
    content: Dict[str, Any]
    priority: MessagePriority
    created_at: datetime
    expires_at: Optional[datetime]
    reply_to: Optional[str]  # 回复的消息 ID
    metadata: Dict[str, Any]

    @classmethod
    def create(cls,
              message_type: MessageType,
              from_role: str,
              to_role: Optional[str],
              subject: str,
              content: Dict,
              priority: MessagePriority = MessagePriority.MEDIUM) -> 'Message':
        """创建消息"""
        return cls(
            message_id=str(uuid.uuid4()),
            message_type=message_type,
            from_role=from_role,
            to_role=to_role,
            subject=subject,
            content=content,
            priority=priority,
            created_at=datetime.now(),
            expires_at=None,
            reply_to=None,
            metadata={}
        )

    def to_dict(self) -> Dict:
        """序列化"""
        return {
            'message_id': self.message_id,
            'message_type': self.message_type.value,
            'from_role': self.from_role,
            'to_role': self.to_role,
            'subject': self.subject,
            'content': self.content,
            'priority': self.priority.value,
            'created_at': self.created_at.isoformat(),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'reply_to': self.reply_to,
            'metadata': self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Message':
        """反序列化"""
        return cls(
            message_id=data['message_id'],
            message_type=MessageType(data['message_type']),
            from_role=data['from_role'],
            to_role=data.get('to_role'),
            subject=data['subject'],
            content=data['content'],
            priority=MessagePriority(data['priority']),
            created_at=datetime.fromisoformat(data['created_at']),
            expires_at=datetime.fromisoformat(data['expires_at']) if data.get('expires_at') else None,
            reply_to=data.get('reply_to'),
            metadata=data.get('metadata', {})
        )
```

### 2.2 通信通道

```python
from queue import Queue, PriorityQueue
from threading import Lock
from typing import Callable

class CommunicationChannel:
    """通信通道"""

    def __init__(self):
        self._p2p_queues: Dict[str, PriorityQueue] = {}  # role_id -> queue
        self._broadcast_subscribers: Dict[str, List[Callable]] = {}  # topic -> callbacks
        self._pubsub_subscribers: Dict[str, List[str]] = {}  # topic -> role_ids
        self._lock = Lock()

    def send_p2p(self, message: Message):
        """点对点发送"""
        if not message.to_role:
            raise ValueError("to_role is required for P2P message")

        with self._lock:
            if message.to_role not in self._p2p_queues:
                self._p2p_queues[message.to_role] = PriorityQueue()

            # 使用优先级队列
            priority = -message.priority.value  # 负数使高优先级排前面
            self._p2p_queues[message.to_role].put((priority, message))

    def receive_p2p(self, role_id: str, timeout: Optional[float] = None) -> Optional[Message]:
        """点对点接收"""
        if role_id not in self._p2p_queues:
            return None

        try:
            priority, message = self._p2p_queues[role_id].get(timeout=timeout)
            return message
        except:
            return None

    def broadcast(self, message: Message):
        """广播消息"""
        message.to_role = None  # 广播消息没有特定接收者

        # 通知所有订阅者
        for role_id, queue in self._p2p_queues.items():
            if role_id != message.from_role:  # 不发给自己
                priority = -message.priority.value
                queue.put((priority, message))

    def publish(self, topic: str, message: Message):
        """发布消息到主题"""
        if topic not in self._pubsub_subscribers:
            return

        # 发送给所有订阅者
        for role_id in self._pubsub_subscribers[topic]:
            if role_id != message.from_role:
                message.to_role = role_id
                self.send_p2p(message)

    def subscribe(self, topic: str, role_id: str):
        """订阅主题"""
        with self._lock:
            if topic not in self._pubsub_subscribers:
                self._pubsub_subscribers[topic] = []

            if role_id not in self._pubsub_subscribers[topic]:
                self._pubsub_subscribers[topic].append(role_id)

    def unsubscribe(self, topic: str, role_id: str):
        """取消订阅"""
        with self._lock:
            if topic in self._pubsub_subscribers:
                if role_id in self._pubsub_subscribers[topic]:
                    self._pubsub_subscribers[topic].remove(role_id)
```

### 2.3 消息代理

```python
from collections import deque

class MessageBroker:
    """消息代理"""

    def __init__(self, channel: CommunicationChannel):
        self.channel = channel
        self._pending_messages: Dict[str, deque] = {}  # message_id -> retry queue
        self._dead_letter_queue: deque = deque(maxlen=1000)
        self.max_retries = 3
        self.retry_delay = 5  # 秒

    def send_message(self, message: Message) -> bool:
        """发送消息"""
        try:
            if message.message_type == MessageType.BROADCAST:
                self.channel.broadcast(message)
            else:
                self.channel.send_p2p(message)

            # 如果需要确认，加入待确认队列
            if message.metadata.get('require_ack'):
                self._pending_messages[message.message_id] = deque([message])

            return True
        except Exception as e:
            self._handle_send_failure(message, str(e))
            return False

    def receive_message(self, role_id: str, timeout: Optional[float] = None) -> Optional[Message]:
        """接收消息"""
        message = self.channel.receive_p2p(role_id, timeout)

        if message and message.metadata.get('require_ack'):
            # 发送确认
            self._send_ack(message)

        return message

    def acknowledge_message(self, message_id: str):
        """确认消息"""
        if message_id in self._pending_messages:
            del self._pending_messages[message_id]

    def retry_failed_messages(self):
        """重试失败的消息"""
        for message_id, queue in list(self._pending_messages.items()):
            if not queue:
                continue

            message = queue[0]
            retry_count = message.metadata.get('retry_count', 0)

            if retry_count >= self.max_retries:
                # 移到死信队列
                self._dead_letter_queue.append(message)
                del self._pending_messages[message_id]
            else:
                # 重试
                message.metadata['retry_count'] = retry_count + 1
                self.send_message(message)

    def _send_ack(self, message: Message):
        """发送确认消息"""
        ack_message = Message.create(
            message_type=MessageType.NOTIFICATION,
            from_role=message.to_role,
            to_role=message.from_role,
            subject="ACK",
            content={'ack_for': message.message_id},
            priority=MessagePriority.HIGH
        )
        self.send_message(ack_message)

    def _handle_send_failure(self, message: Message, error: str):
        """处理发送失败"""
        message.metadata['error'] = error
        if message.message_id not in self._pending_messages:
            self._pending_messages[message.message_id] = deque()
        self._pending_messages[message.message_id].append(message)
```

### 2.4 角色关系管理

```python
class RelationType(Enum):
    """关系类型"""
    COLLABORATION = "collaboration"  # 协作
    SUPERVISION = "supervision"      # 监督
    CONSULTATION = "consultation"    # 咨询
    DELEGATION = "delegation"        # 委托
    PEER = "peer"                    # 同级

@dataclass
class RoleRelationship:
    """角色关系"""
    relationship_id: str
    from_role: str
    to_role: str
    relationship_type: RelationType
    trust_level: float  # 0-1
    interaction_count: int
    success_count: int
    failure_count: int
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any]

    def calculate_trust(self) -> float:
        """计算信任度"""
        if self.interaction_count == 0:
            return 0.5  # 初始信任度

        # 基于成功率
        success_rate = self.success_count / self.interaction_count

        # 基于交互次数（经验加成）
        experience_factor = min(self.interaction_count / 100, 1.0)

        # 综合计算
        trust = success_rate * 0.7 + experience_factor * 0.3

        return max(0.0, min(1.0, trust))

    def update_interaction(self, success: bool):
        """更新交互记录"""
        self.interaction_count += 1
        if success:
            self.success_count += 1
        else:
            self.failure_count += 1

        self.trust_level = self.calculate_trust()
        self.updated_at = datetime.now()

class RelationshipManager:
    """关系管理器"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._relationships: Dict[str, RoleRelationship] = {}

    def establish_relationship(self,
                              from_role: str,
                              to_role: str,
                              relationship_type: RelationType) -> str:
        """建立关系"""
        relationship_id = f"{from_role}-{to_role}-{relationship_type.value}"

        if relationship_id in self._relationships:
            return relationship_id

        relationship = RoleRelationship(
            relationship_id=relationship_id,
            from_role=from_role,
            to_role=to_role,
            relationship_type=relationship_type,
            trust_level=0.5,
            interaction_count=0,
            success_count=0,
            failure_count=0,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            metadata={}
        )

        self._relationships[relationship_id] = relationship
        self._save_relationship(relationship)

        return relationship_id

    def get_relationship(self,
                        from_role: str,
                        to_role: str,
                        relationship_type: RelationType) -> Optional[RoleRelationship]:
        """获取关系"""
        relationship_id = f"{from_role}-{to_role}-{relationship_type.value}"
        return self._relationships.get(relationship_id)

    def update_trust(self,
                    from_role: str,
                    to_role: str,
                    relationship_type: RelationType,
                    success: bool):
        """更新信任度"""
        relationship = self.get_relationship(from_role, to_role, relationship_type)
        if relationship:
            relationship.update_interaction(success)
            self._save_relationship(relationship)

    def get_trusted_roles(self,
                         role_id: str,
                         min_trust: float = 0.7) -> List[str]:
        """获取可信任的角色"""
        trusted = []
        for rel in self._relationships.values():
            if rel.from_role == role_id and rel.trust_level >= min_trust:
                trusted.append(rel.to_role)
        return trusted

    def _save_relationship(self, relationship: RoleRelationship):
        """保存关系"""
        # 实现数据库保存
        pass
```

### 2.5 协作任务调度

```python
@dataclass
class Task:
    """任务定义"""
    task_id: str
    name: str
    description: str
    required_capabilities: List[str]
    priority: int
    dependencies: List[str]  # 依赖的任务 ID
    estimated_duration: int  # 秒
    metadata: Dict[str, Any]

@dataclass
class TaskAssignment:
    """任务分配"""
    assignment_id: str
    task_id: str
    assigned_to: str
    assigned_at: datetime
    deadline: Optional[datetime]
    status: str  # pending, in_progress, completed, failed
    result: Optional[Dict]

class TaskDecomposer:
    """任务分解器"""

    def decompose(self, task: Task) -> List[Task]:
        """分解任务"""
        # 简单实现：基于任务描述分解
        # 实际可以使用 AI 进行智能分解
        subtasks = []

        # 示例：如果任务需要多个能力，分解为多个子任务
        if len(task.required_capabilities) > 1:
            for i, capability in enumerate(task.required_capabilities):
                subtask = Task(
                    task_id=f"{task.task_id}-{i}",
                    name=f"{task.name} - Part {i+1}",
                    description=f"Subtask requiring {capability}",
                    required_capabilities=[capability],
                    priority=task.priority,
                    dependencies=[],
                    estimated_duration=task.estimated_duration // len(task.required_capabilities),
                    metadata={'parent_task': task.task_id}
                )
                subtasks.append(subtask)
        else:
            subtasks = [task]

        return subtasks

class TaskAllocator:
    """任务分配器"""

    def __init__(self,
                 relationship_manager: RelationshipManager,
                 discovery_service):
        self.relationship_manager = relationship_manager
        self.discovery_service = discovery_service

    def allocate(self, task: Task, coordinator_role: str) -> Optional[TaskAssignment]:
        """分配任务"""
        # 1. 查找可用角色
        candidates = self.discovery_service.find_roles_by_capabilities(
            task.required_capabilities
        )

        if not candidates:
            return None

        # 2. 基于信任度排序
        trusted_candidates = []
        for candidate in candidates:
            rel = self.relationship_manager.get_relationship(
                coordinator_role,
                candidate,
                RelationType.COLLABORATION
            )
            trust = rel.trust_level if rel else 0.5
            trusted_candidates.append((trust, candidate))

        trusted_candidates.sort(reverse=True)

        # 3. 选择最可信的角色
        selected_role = trusted_candidates[0][1]

        # 4. 创建分配
        assignment = TaskAssignment(
            assignment_id=str(uuid.uuid4()),
            task_id=task.task_id,
            assigned_to=selected_role,
            assigned_at=datetime.now(),
            deadline=None,
            status="pending",
            result=None
        )

        return assignment

class CollaborationCoordinator:
    """协作协调器"""

    def __init__(self,
                 message_broker: MessageBroker,
                 task_decomposer: TaskDecomposer,
                 task_allocator: TaskAllocator):
        self.message_broker = message_broker
        self.task_decomposer = task_decomposer
        self.task_allocator = task_allocator
        self._assignments: Dict[str, TaskAssignment] = {}

    def coordinate_task(self, task: Task, coordinator_role: str) -> List[TaskAssignment]:
        """协调任务"""
        # 1. 分解任务
        subtasks = self.task_decomposer.decompose(task)

        # 2. 分配任务
        assignments = []
        for subtask in subtasks:
            assignment = self.task_allocator.allocate(subtask, coordinator_role)
            if assignment:
                assignments.append(assignment)
                self._assignments[assignment.assignment_id] = assignment

                # 3. 发送任务分配消息
                self._send_task_assignment(assignment, coordinator_role)

        return assignments

    def collect_results(self, task_id: str) -> List[Dict]:
        """收集结果"""
        results = []
        for assignment in self._assignments.values():
            if assignment.task_id.startswith(task_id) and assignment.status == "completed":
                if assignment.result:
                    results.append(assignment.result)
        return results

    def aggregate_results(self, results: List[Dict]) -> Dict:
        """聚合结果"""
        # 简单实现：合并所有结果
        aggregated = {}
        for result in results:
            aggregated.update(result)
        return aggregated

    def _send_task_assignment(self, assignment: TaskAssignment, from_role: str):
        """发送任务分配消息"""
        message = Message.create(
            message_type=MessageType.TASK_ASSIGNMENT,
            from_role=from_role,
            to_role=assignment.assigned_to,
            subject="Task Assignment",
            content={
                'assignment_id': assignment.assignment_id,
                'task_id': assignment.task_id,
                'deadline': assignment.deadline.isoformat() if assignment.deadline else None
            },
            priority=MessagePriority.HIGH
        )
        self.message_broker.send_message(message)
```

### 2.6 角色发现服务

```python
@dataclass
class RoleCapability:
    """角色能力"""
    role_id: str
    capabilities: List[str]
    performance_score: float  # 0-1
    availability: float  # 0-1
    metadata: Dict[str, Any]

class RoleDiscoveryService:
    """角色发现服务"""

    def __init__(self):
        self._registered_roles: Dict[str, RoleCapability] = {}

    def register_role(self, role_capability: RoleCapability):
        """注册角色"""
        self._registered_roles[role_capability.role_id] = role_capability

    def unregister_role(self, role_id: str):
        """注销角色"""
        if role_id in self._registered_roles:
            del self._registered_roles[role_id]

    def find_roles_by_capabilities(self, required_capabilities: List[str]) -> List[str]:
        """根据能力查找角色"""
        matching_roles = []

        for role_id, capability in self._registered_roles.items():
            # 检查是否具备所有必需能力
            if all(cap in capability.capabilities for cap in required_capabilities):
                matching_roles.append(role_id)

        return matching_roles

    def recommend_roles(self,
                       required_capabilities: List[str],
                       min_performance: float = 0.7) -> List[str]:
        """推荐角色"""
        candidates = self.find_roles_by_capabilities(required_capabilities)

        # 按性能和可用性排序
        scored_candidates = []
        for role_id in candidates:
            capability = self._registered_roles[role_id]
            if capability.performance_score >= min_performance:
                score = capability.performance_score * 0.6 + capability.availability * 0.4
                scored_candidates.append((score, role_id))

        scored_candidates.sort(reverse=True)

        return [role_id for score, role_id in scored_candidates]
```

## 3. 数据库 Schema

```sql
-- 消息表
CREATE TABLE messages (
    message_id TEXT PRIMARY KEY,
    message_type TEXT NOT NULL,
    from_role TEXT NOT NULL,
    to_role TEXT,
    subject TEXT NOT NULL,
    content TEXT NOT NULL,  -- JSON
    priority INTEGER NOT NULL,
    created_at REAL NOT NULL,
    expires_at REAL,
    reply_to TEXT,
    metadata TEXT,  -- JSON
    status TEXT DEFAULT 'pending',

    FOREIGN KEY (from_role) REFERENCES role_profiles(role_id),
    FOREIGN KEY (to_role) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_message_to ON messages(to_role);
CREATE INDEX idx_message_created ON messages(created_at);
CREATE INDEX idx_message_status ON messages(status);

-- 角色关系表（已在 Phase 1 创建，这里扩展）
-- 见 Phase 1 design.md

-- 任务分配表
CREATE TABLE task_assignments (
    assignment_id TEXT PRIMARY KEY,
    task_id TEXT NOT NULL,
    assigned_to TEXT NOT NULL,
    assigned_at REAL NOT NULL,
    deadline REAL,
    status TEXT NOT NULL DEFAULT 'pending',
    result TEXT,  -- JSON

    FOREIGN KEY (assigned_to) REFERENCES role_profiles(role_id)
);

CREATE INDEX idx_assignment_role ON task_assignments(assigned_to);
CREATE INDEX idx_assignment_status ON task_assignments(status);

-- 角色能力表
CREATE TABLE role_capabilities (
    role_id TEXT PRIMARY KEY,
    capabilities TEXT NOT NULL,  -- JSON array
    performance_score REAL NOT NULL,
    availability REAL NOT NULL,
    metadata TEXT,  -- JSON
    updated_at REAL NOT NULL,

    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);
```

## 4. 性能指标

| 指标 | 目标值 | 测量方法 |
|------|--------|----------|
| 消息传递延迟 | < 100ms | 性能测试 |
| 消息吞吐量 | > 1000 msg/s | 压力测试 |
| 关系查询时间 | < 50ms | 性能测试 |
| 任务分配时间 | < 200ms | 性能测试 |
| 服务发现时间 | < 100ms | 性能测试 |

---

**文档版本**：v1.0
**创建日期**：2026-03-02
**作者**：克里斯 (Chris)
