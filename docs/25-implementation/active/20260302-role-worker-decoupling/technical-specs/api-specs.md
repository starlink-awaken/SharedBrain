---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: API specification for the role-worker decoupling implementation project.
Tags:
- implementation
- api
- roles
- workers
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerAPISpecs) :
    Define(Goal)    : 约束 role-worker decoupling 项目的 API 交互面
    Define(Scope)   : Role Manager 相关接口、请求响应结构与实现契约
□ (API_Spec_Clear ↔ Contributors_can_build_or_review_against_a_stable_interface_definition)
Constraint: "[!!] Implementation API specs must remain contract-oriented and avoid drifting into transport trivia"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及 role-worker 项目的接口设计或对接面时，参考本页。
>
> **使用时机**:
> 1. 设计或审查 API 契约时
> 2. 将实现与接口定义对齐时
>
> **禁止行为**:
> - 不要把临时实现细节当成长期 API 契约

# Role Manager API 规格

## 1. 核心接口 (RoleManager)

### 1.1 创建角色

```python
def create_role(
    name: str,
    role_type: RoleType,
    personality: Dict[str, Any],
    permissions: Dict[str, Any],
    metadata: Optional[Dict[str, Any]] = None
) -> str
```

**参数**:
- `name`: 角色显示名称
- `role_type`: 角色类型枚举
- `personality`: 人格特征字典
- `permissions`: 权限配置字典
- `metadata`: 可选元数据

**返回**:
- `role_id` (str): 新创建的角色 ID

**异常**:
- `ValidationError`: 数据验证失败
- `RoleManagerError`: 存储层错误

### 1.2 获取角色

```python
def get_role(role_id: str) -> Optional[RoleProfile]
```

**参数**:
- `role_id`: 角色 ID

**返回**:
- `RoleProfile` 对象，如果不存在则返回 `None`

### 1.3 更新角色

```python
def update_role(role_id: str, updates: Dict[str, Any]) -> bool
```

**参数**:
- `role_id`: 角色 ID
- `updates`: 包含要更新字段的字典 (支持部分更新)

**返回**:
- `bool`: 成功返回 True，角色不存在返回 False

**异常**:
- `ValidationError`: 更新导致数据无效
- `RoleManagerError`: 存储层错误

### 1.4 删除角色

```python
def delete_role(role_id: str) -> bool
```

**参数**:
- `role_id`: 角色 ID

**返回**:
- `bool`: 成功返回 True，角色不存在返回 False

**描述**:
执行软删除，将状态标记为 `deleted`。

### 1.5 列出角色

```python
def list_roles(
    role_type: Optional[RoleType] = None,
    status: str = "active",
    limit: int = 100,
    offset: int = 0
) -> List[RoleProfile]
```

**参数**:
- `role_type`: 按类型过滤
- `status`: 按状态过滤 (默认 "active")
- `limit`: 返回数量限制
- `offset`: 分页偏移

**返回**:
- `List[RoleProfile]`: 角色列表

### 1.6 搜索角色

```python
def search_roles(query: str) -> List[RoleProfile]
```

**参数**:
- `query`: 搜索关键词 (匹配名称)

**返回**:
- `List[RoleProfile]`: 匹配的角色列表

## 2. 错误处理

### 2.1 RoleManagerError

所有角色管理相关异常的基类。

### 2.2 RoleNotFoundError

当请求的角色 ID 不存在时抛出。

### 2.3 ValidationError

当输入数据不符合 Schema 或业务规则时抛出。

### 2.4 RoleStorageError

底层存储操作失败时抛出（如数据库连接失败）。
