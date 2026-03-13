---
Type: Implementation
Status: Production
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
Layer: 30
Constraint: [!!] Project_Tracking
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



# 实施层文档

## 目录结构

```
25-implementation/
├── active/           # 进行中的项目（当前活跃）
├── milestones/       # 阶段性执行计划与里程碑追踪
└── templates/        # 项目模板（可复用）
```

> **注意**：已完成的项目已移至 [`docs/90-internal/archive/implementation/`](../90-internal/archive/implementation/)。
> 技术储备文档已移至 [`docs/50-reference/technical-reserve/`](../50-reference/technical-reserve/)。

## Milestones（里程碑与执行计划）

详见 [`milestones/README.md`](milestones/README.md)，涵盖 B-OS 各个 Milestone 的具体执行路径。

详见 [`active/README.md`](active/README.md)，当前活跃项目包括：

| 项目 | 状态 | 说明 |
|------|------|------|
| [20260302-role-worker-decoupling](active/20260302-role-worker-decoupling/) | 🔄 进行中 | 角色-Worker 解耦架构 |
| [20260303-core-evolution](active/20260303-core-evolution/) | 🔄 进行中 | 核心演进（全息注册表、命名空间设计）|
| [20260303-role-worker-enhancement](active/20260303-role-worker-enhancement/) | 🔄 进行中 | Worker 增强（会话持久化、记忆推送） |
| [20260303-holo-swarm-evolution](active/20260303-holo-swarm-evolution/) | 🔄 进行中 | Holo-Swarm 演进 |

其他活跃设计文档在 `active/` 根目录下。

## Technical Templates（技术模板）

[`templates/`](templates/) 目录包含标准化项目文档模板，可复用于新实施项目：

- 项目 README 模板
- 需求文档模板
- 设计文档模板
- 任务清单模板

## 项目命名规范

格式：`YYYYMMDD-{project-name}/`

**示例**：
- `20260302-role-worker-decoupling/` - 角色-Worker 解耦项目
- `20260303-core-evolution/` - 核心演进项目

## 工作流程

1. **项目启动** — 在 `active/` 创建项目目录，使用模板创建基础文档
2. **项目执行** — 更新任务状态，记录进度和问题
3. **项目完成** — 编写总结，用 `git mv` 移动到 `docs/90-internal/archive/implementation/`

## 相关文档

- [战略规划](../10-strategy/) — 项目战略背景
- [架构设计](../20-architecture/) — 架构依据
- [技术参考](../50-reference/) — 技术储备与参考设计
- [历史归档](../90-internal/archive/implementation/) — 已完成实施记录

---

**维护者**：开发团队、项目经理
**更新频率**：每日/每周
