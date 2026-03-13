---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for technical-spec.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# Role-Worker 协作机制增强技术方案

## 文档信息

| 属性 | 值 |
|------|-----|
| 版本 | v1.0.0 |
| 状态 | DRAFT |
| 创建日期 | 2026-03-03 |
| 目标受众 | @Architect, @Devil, @Sage, @Keeper |
| 关联文档 | docs/20-architecture/21-role-worker-decoupling.md |

---

## 一、问题总结

### 1.1 架构设计问题

| ID | 问题 | 严重性 | 位置 |
|----|------|--------|------|
| A1 | Role 包含运行时状态 (active_worker, current_task)，导致身份与执行强耦合 | 高 | role_profile.py:73 |
| A2 | 绑定策略只按负载排序，忽略 symphony_phase 匹配 | 高 | binding_strategies.py:48 |
| A3 | 能力匹配只检查第一个权限要求 | 高 | role_worker_mapper.py:152 |
| A4 | Role.access_level (1-10) 定义但未使用 | 中 | role_profile.py:59 |

### 1.2 执行流程问题

| ID | 问题 | 严重性 | 位置 |
| B1 | 内存上下文加载了但没有推送到 Worker | 高 | role_worker_mapper.py:170 |
| B2 | 状态更新不是原子操作，失败时无法回滚 | 高 | role_worker_mapper.py:217 |
| B3 | assume_role 不传递任务上下文和 Symphony Phase | 高 | role_worker_mapper.py:126 |

### 1.3 并发与一致性

| ID | 问题 | 严重性 | 位置 |
| C1 | 选出 Worker 后没有锁定，存在竞态条件 | 高 | role_worker_mapper.py:161 |
| C2 | HybridBinding.should_rebind 不使用 role_profile 参数 | 中 | binding_strategies.py:106 |
| C3 | 会话只走内存缓存，无持久化，无故障恢复 | 高 | role_worker_mapper.py:123 |

### 1.4 缺失功能

| ID | 功能 | 状态 |
|------|------|------|
| D1 | 角色间通信协议 | 未实现 |
| D2 | 记忆版本控制 | 未实现 |
| D3 | 权限审计集成 | 部分实现 |
| D4 | 资源配额执行 | 未实现 |
| D5 | 故障自动转移 | 未实现 |

---

## 二、解决方案设计

### 2.1 核心原则

```
原则 1: Role = 身份 + 权限 + 元数据（不含运行时状态）
原则 2: 运行时状态独立存储，通过 Session 管理
原则 3: 绑定决策需要多维度评分（Phase + 能力 + 负载 + 亲和性）
原则 4: 所有状态变更必须原子化，支持回滚
原则 5: 内存上下文必须真正推送到 Worker
```

### 2.2 数据模型重构

#### 2.2.1 RoleProfile 净化

```python
# 删除运行时状态字段
@dataclass
class RoleProfile:
    # 静态定义（不变）
    role_id: str
    name: str
    type: RoleType
    version: str

    # 能力定义（定义时确定）
    personality: Personality      # 定义行为模式，不含运行时数据
    permissions: Permissions      # 定义权限边界
    capabilities: list[str]      # 所需能力（与 Worker 匹配）
    symphony_phase: int          # 偏好的 Symphony 阶段

    # 元数据（不变）
    metadata: dict
    created_at: datetime
    updated_at: datetime

# 新增：运行时状态独立存储
@dataclass
class RoleRuntimeState:
    """Role 运行时状态 - 独立于 Role 定义"""
    role_id: str
    current_worker: str | None
    current_task: TaskContext | None
    session_id: str | None
    last_active: datetime
    binding_strategy: str        # on_demand / long_term / hybrid
    accumulated_load: float      # 用于成本计算
```

#### 2.2.2 任务上下文结构

```python
@dataclass
class TaskContext:
    """任务上下文 - 完整的任务描述"""
    task_id: str
    task_type: str               # anchoring / scaffolding / implementation / polishing
    symphony_phase: int          # 当前 Symphony 阶段
    required_capabilities: list[str]
    priority: int                # 1-10
    budget_eu: float
    deadline: datetime | None
    constraints: dict
    parent_task_id: str | None
```

#### 2.2.3 会话持久化结构

```python
@dataclass
class RoleWorkerSession:
    """会话 - 完整的运行时上下文"""
    session_id: str               # UUID
    role_id: str
    worker_id: str
    task_context: TaskContext     # 完整任务上下文

    # 状态
    started_at: datetime
    last_active: datetime
    status: SessionStatus         # active / suspended / completed / failed

    # 内存上下文
    memory_snapshot: dict         # 加载时的记忆快照
    working_data: dict            # 运行时工作数据

    # 持久化状态
    persistence_version: int
    checkpoint_enabled: bool
    last_checkpoint: datetime | None
```

### 2.3 绑定策略增强

#### 2.3.1 多维度评分算法

```python
class MultiDimensionBindingStrategy:
    """
    多维度绑定策略 - 综合考虑多个因素
    """

    def __init__(
        self,
        phase_weight: float = 40.0,      # Symphony Phase 匹配权重
        capability_weight: float = 30.0,  # 能力匹配权重
        affinity_weight: float = 15.0,    # 亲和性权重
        load_weight: float = 10.0,       # 负载权重
        history_weight: float = 5.0,      # 历史表现权重
    ):
        self.weights = {
            "phase": phase_weight,
            "capability": capability_weight,
            "affinity": affinity_weight,
            "load": load_weight,
            "history": history_weight,
        }

    def score_worker(
        self,
        worker: WorkerAbstract,
        role: RoleProfile,
        task: TaskContext,
        history: WorkerHistory | None,
    ) -> float:
        """计算 Worker 对任务的适配分数"""
        total_score = 0.0

        # 1. Symphony Phase 匹配 (最高优先级)
        phase_score = self._score_phase_match(worker, task.symphony_phase)
        total_score += phase_score * self.weights["phase"]

        # 2. 能力匹配
        cap_score = self._score_capability_match(
            worker, task.required_capabilities
        )
        total_score += cap_score * self.weights["capability"]

        # 3. 亲和性
        affinity_score = self._score_affinity(worker, role)
        total_score += affinity_score * self.weights["affinity"]

        # 4. 当前负载 (负载越低分数越高)
        load_score = 1.0 - (worker.metrics.current_load / worker.max_concurrency)
        total_score += load_score * self.weights["load"]

        # 5. 历史表现
        if history:
            history_score = history.success_rate * history.avg_rating
            total_score += history_score * self.weights["history"]

        return total_score

    def _score_phase_match(
        self,
        worker: WorkerAbstract,
        required_phase: int
    ) -> float:
        """计算 Phase 匹配分数"""
        # 从 worker metadata 获取 symphony_phase
        worker_phase = worker.metadata.get("symphony_phase", 0)

        if worker_phase == required_phase:
            return 1.0  # 完全匹配
        elif abs(worker_phase - required_phase) <= 1:
            return 0.5  # 相邻阶段
        else:
            return 0.0

    def _score_capability_match(
        self,
        worker: WorkerAbstract,
        required_capabilities: list[str],
    ) -> float:
        """计算能力匹配分数"""
        if not required_capabilities:
            return 1.0

        matches = 0
        for req_cap in required_capabilities:
            if worker.matches_capability(req_cap):
                matches += 1

        return matches / len(required_capabilities)

    def select_worker(
        self,
        role: RoleProfile,
        task: TaskContext,
        available_workers: list[WorkerAbstract],
    ) -> WorkerAbstract | None:
        """选择最优 Worker"""
        # 获取历史数据
        history_map = self._get_worker_history_map()

        # 计算每个 Worker 的分数
        scored_workers = []
        for worker in available_workers:
            history = history_map.get(worker.worker_id)
            score = self.score_worker(worker, role, task, history)
            scored_workers.append((worker, score))

        # 选择最高分
        if not scored_workers:
            return None

        scored_workers.sort(key=lambda x: x[1], reverse=True)
        return scored_workers[0][0]
```

#### 2.3.2 智能绑定策略

```python
class SmartBindingStrategy:
    """
    智能绑定策略 - 支持动态调整
    """

    def __init__(self):
        self._role_binding_history: dict[str, str] = {}  # role_id -> worker_id
        self._worker_load_history: dict[str, list[float]] = {}  # worker_id -> [load values]
        self._lock = Lock()

    def select_worker(
        self,
        role: RoleProfile,
        task: TaskContext,
        available_workers: list[WorkerAbstract],
    ) -> WorkerAbstract | None:
        """智能选择 Worker"""
        with self._lock:
            # 决定使用哪种策略
            strategy = self._determine_strategy(role, task)

            if strategy == "long_term":
                return self._select_long_term(role, available_workers)
            elif strategy == "on_demand":
                return self._select_on_demand(role, available_workers)
            else:  # hybrid
                return self._select_hybrid(role, task, available_workers)

    def _determine_strategy(
        self,
        role: RoleProfile,
        task: TaskContext,
    ) -> str:
        """决定绑定策略"""
        # 基于任务特性决定
        if task.symphony_phase in [1, 2]:  # 锚定、脚手架阶段
            return "long_term"  # 需要上下文连续性
        elif task.priority >= 8:  # 高优先级任务
            return "long_term"  # 保证稳定性
        elif task.budget_eu < 10:  # 小任务
            return "on_demand"  # 快速完成
        else:
            return "hybrid"

    def should_rebind(
        self,
        role_id: str,
        current_worker: WorkerAbstract,
        task: TaskContext,
    ) -> bool:
        """判断是否需要重新绑定"""
        # Worker 离线
        if current_worker.status == WorkerStatus.OFFLINE:
            return True

        # 任务阶段变化
        if current_worker.metadata.get("symphony_phase") != task.symphony_phase:
            # 阶段变化可能需要切换 worker
            pass  # 可配置

        # 负载过高
        if current_worker.metrics.current_load >= current_worker.max_concurrency:
            return True

        # 定期检查（可选）
        # 可以基于时间或任务数触发

    def _acquire_worker_lock(self, worker_id: str) -> bool:
        """获取 Worker 锁（防止竞态）"""
        # 使用分布式锁或数据库锁
        pass

    def _release_worker_lock(self, worker_id: str):
        """释放 Worker 锁"""
        pass
```

### 2.4 原子化状态管理

#### 2.4.1 事务性状态更新

```python
class AtomicStateManager:
    """
    原子状态管理器 - 保证状态更新的原子性
    """

    def __init__(self, session_storage: SessionStorage):
        self.storage = session_storage
        self._locks: dict[str, Lock] = {}

    def assume_role_atomic(
        self,
        role_id: str,
        worker_id: str,
        task_context: TaskContext,
    ) -> tuple[bool, str | None]:
        """
        原子化执行角色绑定
        返回: (success, error_message)
        """
        session_id = str(uuid.uuid4())

        # 开始事务
        try:
            # 1. 检查并锁定 Role
            if not self._acquire_role_lock(role_id):
                return False, "Role is locked by another process"

            # 2. 检查并锁定 Worker
            if not self._acquire_worker_lock(worker_id):
                self._release_role_lock(role_id)
                return False, "Worker is locked by another process"

            # 3. 创建会话（预提交）
            session = RoleWorkerSession(
                session_id=session_id,
                role_id=role_id,
                worker_id=worker_id,
                task_context=task_context,
                started_at=datetime.now(timezone.utc),
                last_active=datetime.now(timezone.utc),
                status=SessionStatus.PREPARING,
            )
            self.storage.create_session(session)

            # 4. 更新 Worker 状态
            self._update_worker_status(worker_id, WorkerStatus.BUSY)

            # 5. 创建检查点
            self._create_checkpoint(session_id, "assume_role")

            # 6. 提交会话状态
            self.storage.update_session_status(
                session_id,
                SessionStatus.ACTIVE
            )

            # 7. 释放锁
            self._release_role_lock(role_id)
            self._release_worker_lock(worker_id)

            return True, session_id

        except Exception as e:
            # 回滚所有操作
            self._rollback(role_id, worker_id, session_id)
            return False, str(e)

    def release_role_atomic(
        self,
        session_id: str,
    ) -> tuple[bool, str | None]:
        """原子化执行角色释放"""
        try:
            # 1. 获取会话
            session = self.storage.get_session(session_id)
            if not session:
                return False, "Session not found"

            # 2. 锁定会话
            if not self._acquire_session_lock(session_id):
                return False, "Session is locked"

            # 3. 保存最终状态
            self._save_final_state(session)

            # 4. 清理 Worker 状态
            self._update_worker_status(session.worker_id, WorkerStatus.IDLE)

            # 5. 标记会话结束
            self.storage.end_session(session_id)

            # 6. 释放锁
            self._release_session_lock(session_id)

            return True, None

        except Exception as e:
            return False, str(e)

    def _rollback(
        self,
        role_id: str,
        worker_id: str,
        session_id: str | None,
    ):
        """回滚所有更改"""
        # 清理会话
        if session_id:
            try:
                self.storage.delete_session(session_id)
            except:
                pass

        # 恢复 Worker 状态
        try:
            self._update_worker_status(worker_id, WorkerStatus.IDLE)
        except:
            pass

        # 释放锁
        self._release_role_lock(role_id)
        self._release_worker_lock(worker_id)
```

### 2.5 内存上下文推送机制

#### 2.5.1 Worker 内存接口

```python
class WorkerMemoryInterface(Protocol):
    """Worker 内存接口 - 定义 Worker 必须实现的内存相关方法"""

    def load_personality(self, personality: Personality) -> bool:
        """加载角色人格配置"""
        ...

    def load_memory_context(
        self,
        context: RoleMemoryContext
    ) -> bool:
        """加载角色记忆上下文"""
        ...

    def save_memory_context(
        self,
    ) -> RoleMemoryContext:
        """保存当前工作内存"""
        ...

    def clear_context(self):
        """清理上下文（释放时调用）"""
        ...


class RoleMemoryContext:
    """角色记忆上下文"""

    # 工作记忆（短期）
    working_memory: dict

    # 情景记忆（最近的事件）
    episodic_memory: list[Episode]

    # 语义记忆（知识）
    semantic_memory: dict

    # 关系记忆（与其他角色的关系）
    relationship_memory: dict
```

#### 2.5.2 推送流程实现

```python
class MemoryPushService:
    """内存推送服务 - 确保记忆真正推送到 Worker"""

    def __init__(
        self,
        memory_manager: IRoleMemoryManager,
        worker_interface: WorkerMemoryInterface,
    ):
        self.memory_manager = memory_manager
        self.worker = worker_interface

    def push_context(
        self,
        role_id: str,
        task_context: TaskContext,
    ) -> bool:
        """推送完整的上下文到 Worker"""

        # 1. 获取角色人格
        personality = self.memory_manager.get_personality(role_id)

        # 2. 加载角色记忆
        memory_context = self.memory_manager.load_context(role_id)

        # 3. 推送到 Worker（分步骤，确保每步成功）

        # 3.1 先加载人格
        if not self.worker.load_personality(personality):
            raise MemoryPushError("Failed to load personality")

        # 3.2 再加载记忆
        if not self.worker.load_memory_context(memory_context):
            raise MemoryPushError("Failed to load memory context")

        # 4. 验证推送成功
        if not self._verify_context_loaded():
            raise MemoryPushError("Context verification failed")

        logger.info(f"Successfully pushed context for role {role_id}")
        return True

    def pull_context(
        self,
        role_id: str,
    ) -> bool:
        """从 Worker 拉取更新后的上下文"""

        # 1. 从 Worker 获取更新后的上下文
        updated_context = self.worker.save_memory_context()

        # 2. 增量更新到记忆系统
        self.memory_manager.update_context(role_id, updated_context)

        return True

    def _verify_context_loaded(self) -> bool:
        """验证上下文是否成功加载"""
        # 可以通过心跳或状态查询验证
        return True
```

### 2.6 故障转移机制

```python
class FailoverManager:
    """故障转移管理器"""

    def __init__(
        self,
        mapper: RoleWorkerMapper,
        registry: WorkerRegistry,
        session_storage: SessionStorage,
    ):
        self.mapper = mapper
        self.registry = registry
        self.storage = session_storage

    def on_worker_failure(
        self,
        worker_id: str,
    ) -> list[tuple[str, str]]:
        """
        处理 Worker 故障
        返回: [(role_id, new_session_id), ...]
        """
        failed_sessions = self.storage.get_sessions_by_worker(worker_id)
        results = []

        for session in failed_sessions:
            # 1. 尝试恢复会话
            new_session_id = self._attempt_recovery(session)

            if new_session_id:
                results.append((session.role_id, new_session_id))
            else:
                # 2. 无法恢复，标记会话失败
                self.storage.mark_session_failed(
                    session.session_id,
                    reason="worker_failure",
                )

        return results

    def _attempt_recovery(
        self,
        session: RoleWorkerSession,
    ) -> str | None:
        """尝试恢复会话"""

        # 1. 找到可用的替代 Worker
        available_workers = self.registry.find_available_workers(
            role=session.role_id,
            exclude=[session.worker_id],
        )

        if not available_workers:
            return None

        # 2. 选择最优替代
        # 需要加载之前的任务上下文
        task_context = session.task_context

        # 3. 在新 Worker 上恢复会话
        try:
            # 创建新会话
            new_session_id = self.mapper.recreate_session(
                role_id=session.role_id,
                worker_id=available_workers[0].worker_id,
                previous_session=session,
            )

            # 4. 标记原会话为恢复
            self.storage.mark_session_recovered(
                session.session_id,
                new_session_id,
            )

            return new_session_id

        except Exception as e:
            logger.error(f"Failed to recover session: {e}")
            return None
```

---

## 三、实施计划

### Phase 1: 数据模型重构 (Week 1-2)

| 任务 | 负责人 | 验收标准 |
|------|--------|----------|
| 创建 RoleRuntimeState 数据类 | @Devil | 可独立存储和加载运行时状态 |
| 创建 TaskContext 数据类 | @Devil | 包含完整的任务描述字段 |
| 创建 EnhancedSession 数据类 | @Devil | 支持持久化和检查点 |
| 更新 RoleProfile - 删除运行时字段 | @Devil | RoleProfile 不含 active_worker 等字段 |
| 编写迁移脚本 | @Devil | 现有数据可迁移到新结构 |

### Phase 2: 绑定策略增强 (Week 3-4)

| 任务 | 负责人 | 验收标准 |
|------|--------|----------|
| 实现 MultiDimensionBindingStrategy | @Architect | 支持 Phase + 能力 + 负载多维度评分 |
| 实现 SmartBindingStrategy | @Architect | 支持动态策略调整和锁机制 |
| 集成 Symphony Phase 匹配 | @Architect | Phase 1-4 正确匹配 Worker |
| 添加 Worker 锁机制 | @Architect | 防止竞态条件 |
| 性能测试 | @Sage | 1000次绑定 < 1秒 |

### Phase 3: 状态管理原子化 (Week 5-6)

| 任务 | 负责人 | 验收标准 |
|------|--------|----------|
| 实现 AtomicStateManager | @Devil | 支持事务性状态更新和回滚 |
| 实现会话持久化 | @Devil | 重启后会话可恢复 |
| 实现检查点机制 | @Devil | 支持断点续传 |
| 集成 D-Economy 能量核算 | @Keeper | 任务执行扣除 EU |
| 故障恢复测试 | @Sage | 模拟 Worker 宕机可自动恢复 |

### Phase 4: 内存推送增强 (Week 7-8)

| 任务 | 负责人 | 验收标准 |
|------|--------|----------|
| 定义 WorkerMemoryInterface | @Architect | 标准化的内存操作接口 |
| 实现 MemoryPushService | @Devil | 真正推送上下文到 Worker |
| 实现增量同步 | @Devil | 只同步变更部分 |
| 内存验证机制 | @Sage | 确保推送成功 |
| 集成 D-Memory | @Devil | 与现有记忆系统对接 |

### Phase 5: 安全与审计 (Week 9-10)

| 任务 | 负责人 | 验收标准 |
|------|--------|----------|
| 集成权限检查 | @Keeper | 每次操作检查权限 |
| 完善审计日志 | @Keeper | 记录所有关键操作 |
| 实现资源配额执行 | @Keeper | 超出配额拒绝执行 |
| 安全测试 | @Keeper | 通过渗透测试 |
| 文档更新 | @Sage | 完整的技术文档 |

---

## 四、验收标准

### 4.1 功能验收

| ID | 功能 | 验收条件 | 测试方法 |
|----|------|----------|----------|
| F1 | 角色绑定 | Role 绑定到 Worker 后，Worker 可获取完整的 Role 信息 | 单元测试 |
| F2 | 多维度匹配 | Phase 1 任务只分配给 Phase 1 Worker | 集成测试 |
| F3 | 状态原子性 | assume_role 失败时，Worker 和 Role 状态都不变 | 故障注入测试 |
| F4 | 会话持久化 | 重启后未完成的会话可恢复 | 重启测试 |
| F5 | 内存推送 | Worker 加载后可通过 API 查询到 Role 记忆 | API 测试 |
| F6 | 故障转移 | Worker 宕机后 30 秒内恢复会话 | 故障测试 |
| F7 | 资源配额 | EU 不足时拒绝任务执行 | 配额测试 |

### 4.2 性能验收

| ID | 指标 | 目标 | 测试方法 |
|----|------|------|----------|
| P1 | 绑定延迟 | < 100ms | 压力测试 |
| P2 | 并发绑定 | 100 并发无竞态 | 并发测试 |
| P3 | 内存推送 | < 500ms (1MB 上下文) | 性能测试 |
| P4 | 故障恢复 | < 30s | 故障注入 |

### 4.3 安全验收

| ID | 检查项 | 目标 |
|----|--------|------|
| S1 | 权限绕过 | 无法绕过权限执行操作 |
| S2 | 审计完整 | 所有操作有日志记录 |
| S3 | 隔离性 | Role 间内存完全隔离 |

---

## 五、风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 迁移数据丢失 | 高 | 先备份再迁移，可回滚 |
| 新旧系统兼容 | 中 | 保持向后兼容接口 |
| 性能退化 | 中 | 持续性能监控 |
| 死锁 | 高 | 锁超时机制 |

---

## 六、后续规划

### 6.1 Phase 2 目标

- 角色间通信协议 (D1)
- 记忆版本控制 (D2)
- 高级故障预测

### 6.2 Phase 3 目标

- 多 Worker 并发执行同一 Role
- 跨集群会话迁移
- 自适应绑定策略学习

---

**文档状态**: DRAFT - 待多角色 Review

**Review 清单**:
- [ ] @Architect: 架构设计审查
- [ ] @Devil: 实现可行性审查
- [ ] @Sage: 性能与测试审查
- [ ] @Keeper: 安全与合规审查
