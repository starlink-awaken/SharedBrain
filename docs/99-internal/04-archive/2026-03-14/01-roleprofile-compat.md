---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: RoleProfile 兼容修改方案 for the role-worker collaboration enhancement project.
Tags:
- implementation
- design
- roles
- workers
- roleprofile
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerEnhancementRoleprofile) :
    Define(Goal)    : 描述 RoleProfile 兼容修改方案与边界
    Define(Scope)   : 兼容策略、字段调整与适配边界
□ (Component_Design_Clear ↔ Contributors_can_implement_the_component_with_clear_design_boundaries)
Constraint: "[!!] Detailed design docs must keep component boundaries, dependencies, and assumptions explicit"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及《RoleProfile 兼容修改方案》对应的组件或方案时，参考本页。
>
> **使用时机**:
> 1. 需要理解该组件/方案的实现边界时
> 2. 评审该组件的实现边界和依赖时
>
> **禁止行为**:
> - 不要把详细设计退化成仅有愿景、没有实现约束的说明

# RoleProfile 兼容修改方案

## 1. 问题分析

### 1.1 当前状态

```python
@dataclass
class RoleState:
    current_task: str | None      # 运行时状态 ❌
    active_worker: str | None    # 运行时状态 ❌
    last_active: datetime        # 可保留
    session_count: int           # 可保留
    status: str                  # 可保留
```

### 1.2 问题

- `current_task` 和 `active_worker` 是运行时状态，不应存储在静态定义中
- 直接删除会影响现有代码，需要迁移策略

## 2. 解决方案

### 2.1 设计原则

```
原则 1: 向后兼容 - 旧代码继续工作
原则 2: 渐进迁移 - 不破坏现有数据
原则 3: 明确标记 - deprecated 字段清晰标识
原则 4: 分离关注 - 运行时状态独立存储
```

### 2.2 实现方案

#### 方案 A: 添加运行时引用（推荐）

```python
@dataclass
class RoleState:
    # 保留兼容性字段（deprecated，但仍可用）
    current_task: str | None = None      # @deprecated 使用 runtime_state
    active_worker: str | None = None     # @deprecated 使用 runtime_state

    # 新增：运行时状态引用
    runtime_state_id: str | None = None  # 指向 RoleRuntimeState 的 ID

    # 保留字段
    last_active: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    session_count: int = 0
    status: str = "idle"  # idle/active/hibernated

@dataclass
class RoleProfile:
    # ... 现有字段 ...

    # 新增：运行时状态管理
    runtime_state: RoleRuntimeState | None = None  # 运行时状态（内存中）

    def get_active_worker(self) -> str | None:
        """获取当前活跃的 Worker"""
        # 优先使用新的运行时状态
        if self.runtime_state and self.runtime_state.current_worker:
            return self.runtime_state.current_worker
        # 兼容旧字段
        return self.state.active_worker

    def set_active_worker(self, worker_id: str | None):
        """设置当前活跃的 Worker"""
        if self.runtime_state:
            self.runtime_state.current_worker = worker_id
        self.state.active_worker = worker_id

    def migrate_to_runtime(self) -> str:
        """迁移到新的运行时状态系统"""
        if self.state.active_worker or self.state.current_task:
            # 创建新的运行时状态
            runtime = RoleRuntimeState(
                role_id=self.role_id,
                current_worker=self.state.active_worker,
                current_task_id=self.state.current_task,
            )
            self.runtime_state = runtime
            self.state.runtime_state_id = runtime.role_id  # 使用 role_id 作为 ID

        # 清空旧字段
        self.state.active_worker = None
        self.state.current_task = None

        return self.state.runtime_state_id
```

#### 方案 B: 装饰器兼容

```python
class RoleProfile:
    @property
    def active_worker(self) -> str | None:
        """获取当前 Worker（兼容模式）"""
        if self.runtime_state:
            return self.runtime_state.current_worker
        return self._legacy_active_worker

    @active_worker.setter
    def active_worker(self, value: str | None):
        """设置当前 Worker（兼容模式）"""
        if self.runtime_state:
            self.runtime_state.current_worker = value
        self._legacy_active_worker = value
```

## 3. 迁移策略

### 3.1 迁移流程

```
1. 部署新代码（向后兼容）
   ↓
2. 首次访问时自动迁移
   ↓
3. 验证迁移成功
   ↓
4. 清理旧字段（可选）
```

### 3.2 迁移方法

```python
def migrate_role(role_data: dict) -> dict:
    """迁移角色数据"""

    state = role_data.get("state", {})

    # 检查是否需要迁移
    if state.get("active_worker") or state.get("current_task"):
        # 创建运行时状态
        runtime_state = {
            "role_id": role_data["role_id"],
            "current_worker": state.get("active_worker"),
            "current_task_id": state.get("current_task"),
            "last_active": state.get("last_active"),
            "version": 1,
        }

        # 添加引用
        state["runtime_state_id"] = role_data["role_id"]

        # 清空旧字段（可选，保留兼容）
        # state.pop("active_worker", None)
        # state.pop("current_task", None)

    return role_data
```

## 4. 验收标准

| ID | 测试项 | 验收条件 |
|----|--------|----------|
| T1 | 旧数据兼容 | 现有 RoleProfile 数据可正常加载 |
| T2 | 新字段添加 | runtime_state_id 字段正确添加 |
| T3 | 属性兼容 | active_worker 属性行为不变 |
| T4 | 迁移方法 | migrate_to_runtime() 正确迁移 |
| T5 | 运行时更新 | 运行时状态正确更新 |

## 5. 实施计划

| 步骤 | 任务 | 预计时间 |
|------|------|----------|
| 1 | 修改 RoleState 添加 runtime_state_id | 30min |
| 2 | 修改 RoleProfile 添加 runtime_state 属性 | 30min |
| 3 | 添加兼容属性 | 30min |
| 4 | 添加迁移方法 | 30min |
| 5 | 编写测试 | 1h |
| 6 | 验证兼容性 | 1h |

## 6. Review 要点

- [ ] @Architect: 设计是否符合架构原则
- [ ] @Devil: 实现复杂度是否可接受
- [ ] @Sage: 测试覆盖是否充分
- [ ] @Keeper: 安全性是否有影响
