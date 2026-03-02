---
Type: Implementation
Status: Production
Authority: R0-ACT-SYS-AX01-07_soft_coding_axiom.md
Layer: 30
Constraint: [!!] Project_Tracking
---

# 实施层文档

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Implementation_Layer(Ω) :
    Define(Directories) : {active, completed, templates}
    Define(Workflow) : {Start, Execute, Complete, Archive}
    Define(Project_Metadata) : [Status, Priority, Assignee, Timeline]
    Validate(Tracking) : ∀ project ∈ Projects: HasStatus(project) ∈ Workflow
    Validate(Completeness) : ∀ project ∈ Completed: HasOutcomes(project) ∧ HasLessons(project)
    Validate(Templates) : ∀ template ∈ Templates: HasStructure(template) ∧ HasGuide(template)
    Validate(Transition) : ∀ project ∈ Active: IsComplete(project) → Archive(project, completed/)
□ (Execution_Effective ↔ ∀ project ∈ Projects: Status(project) is Current ∧ Progress(project) is Tracked)
Constraint: "[!!]" (Project_Tracking: All projects tracked, outcomes documented)
```

## 1. 约束矩阵

| 约束维度 | 约束条件 | 优先级 | 处理策略 |
|---------|---------|-------|---------|
| 项目状态 | 工作流跟踪 | P0 | 状态更新 |
| 完成性 | 成果和教训 | P0 | 必须归档 |
| 模板 | 标准化 | P1 | 可复用 |
| 过渡 | 自动归档 | P1 | 完成后移动 |

## 目录结构

```
30-implementation/
├── active/           # 进行中的项目
├── completed/        # 已完成的项目
└── templates/        # 项目模板
```

## 项目状态

### 进行中 (active/)
当前正在执行的项目和任务。

**特点**：
- 频繁更新
- 包含详细的任务清单
- 跟踪进度和问题

**内容**：
- 项目 README
- 需求文档 (requirements.md)
- 设计文档 (design.md)
- 任务清单 (tasks.md)
- 进度报告

### 已完成 (completed/)
已经完成的项目，作为历史记录和参考。

**特点**：
- 只读归档
- 保留完整记录
- 可供参考学习

**内容**：
- 项目总结
- 最终文档
- 经验教训

### 项目模板 (templates/)
标准化的项目文档模板。

**内容**：
- 项目 README 模板
- 需求文档模板
- 设计文档模板
- 任务清单模板

## 项目命名规范

格式：`YYYYMMDD-{project-name}/`

**示例**：
- `20260302-role-worker-decoupling/` - 角色-Worker 解耦项目
- `20260302-architecture-evolution/` - 架构演进项目

## 项目文档结构

每个项目应包含以下文档：

```
{project-name}/
├── README.md              # 项目概述
├── requirements.md        # 需求文档（可选）
├── design.md             # 设计文档（可选）
├── tasks.md              # 任务清单
├── phase-{n}-{name}/     # 阶段目录（可选）
│   ├── tasks.md
│   ├── design.md
│   └── test-plan.md
└── SUMMARY.md            # 项目总结（完成后）
```

## 任务管理

### 任务状态
- `[ ]` - 未开始
- `[-]` - 进行中
- `[x]` - 已完成
- `[~]` - 已排队

### 任务优先级
- 必需任务：无标记
- 可选任务：`[ ]*` 或 `[ ]\*`

## 工作流程

1. **项目启动**
   - 在 `active/` 创建项目目录
   - 使用模板创建基础文档
   - 定义需求和设计

2. **项目执行**
   - 更新任务状态
   - 记录进度和问题
   - 定期同步文档

3. **项目完成**
   - 编写项目总结
   - 移动到 `completed/`
   - 归档相关资料

## 相关文档

- [战略规划](../10-strategy/) - 项目的战略背景
- [架构设计](../20-architecture/) - 项目的架构依据
- [运维指南](../40-operations/) - 项目的部署运维

---

**维护者**：开发团队、项目经理  
**更新频率**：每日/每周
