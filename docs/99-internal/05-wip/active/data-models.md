---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: Data model specification for the role-worker decoupling implementation project.
Tags:
- implementation
- data-models
- roles
- workers
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerDataModels) :
    Define(Goal)    : 约束 role-worker decoupling 项目的核心数据模型
    Define(Scope)   : 实体结构、状态关系、持久化字段与模型边界
□ (Data_Model_Clear ↔ Contributors_can_reason_about_storage_and_runtime_shape_consistently)
Constraint: "[!!] Data model specs must stay consistent with implementation boundaries and persistence semantics"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及 role-worker 数据结构、持久化模型或对象关系时，参考本页。
>
> **使用时机**:
> 1. 设计数据模型时
> 2. 评审字段、状态和关系约束时
>
> **禁止行为**:
> - 不要让模型文档与 API 文档或实现状态出现明显冲突

# 数据模型技术规格

## 1. 角色档案 (RoleProfile)

### 1.1 基本结构

| 字段 | 类型 | 描述 | 约束 |
|------|------|------|------|
| role_id | string | 唯一标识符 | 格式: `{type}-{hash}` |
| name | string | 显示名称 | 非空 |
| type | enum | 角色类型 | 见 1.2 |
| version | string | 版本号 | 默认 "1.0.0" |
| created_at | datetime | 创建时间 | UTC |
| updated_at | datetime | 更新时间 | UTC |
| personality | object | 人格特征 | 见 1.3 |
| permissions | object | 权限配置 | 见 1.4 |
| state | object | 运行时状态 | 见 1.5 |
| metadata | object | 扩展元数据 | 可选 |

### 1.2 角色类型 (RoleType)

- `architect`: 架构师，负责系统设计
- `developer`: 开发者，负责代码实现
- `analyst`: 分析师，负责需求分析
- `tester`: 测试工程师，负责质量保障
- `operator`: 运维工程师，负责系统运行
- `manager`: 项目经理，负责流程管理
- `custom`: 自定义角色

### 1.3 人格特征 (Personality)

| 字段 | 类型 | 描述 |
|------|------|------|
| traits | list[string] | 性格特质标签 |
| communication_style | string | 沟通风格描述 |
| decision_making | string | 决策模式描述 |
| expertise_areas | list[string] | 专业领域列表 |
| work_style | string | 工作方式描述 |

### 1.4 权限配置 (Permissions)

| 字段 | 类型 | 描述 |
|------|------|------|
| access_level | int | 访问级别 (1-10) |
| allowed_operations | list[string] | 允许的操作列表 |
| resource_quota | map[string, int] | 资源配额 (如 EU/day) |
| domain_access | list[string] | 可访问的域列表 |

### 1.5 运行时状态 (RoleState)

| 字段 | 类型 | 描述 |
|------|------|------|
| current_task | string? | 当前正在执行的任务 ID |
| active_worker | string? | 当前绑定的 Worker ID |
| last_active | datetime | 最后活跃时间 |
| session_count | int | 累计会话次数 |
| status | string | active / idle / hibernated / deleted |

## 2. 数据库 Schema

### 2.1 role_profiles 表

```sql
CREATE TABLE role_profiles (
    role_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    version TEXT NOT NULL DEFAULT '1.0.0',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    personality TEXT NOT NULL, -- JSON
    permissions TEXT NOT NULL, -- JSON
    state TEXT NOT NULL,       -- JSON
    metadata TEXT,             -- JSON
    status TEXT NOT NULL DEFAULT 'active',
    last_active REAL NOT NULL
);
```

### 2.2 索引

- `idx_role_type`: ON role_profiles(type)
- `idx_role_status`: ON role_profiles(status)
- `idx_role_last_active`: ON role_profiles(last_active)
- `idx_role_name`: ON role_profiles(name)
