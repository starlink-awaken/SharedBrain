---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L2
Constraint: REQUIRED
Archival: "*   \u79FB\u52A8\u81F3 `archive/` \u76EE\u5F55\u3002"
Completion: "*   \u4EA4\u4ED8\u6240\u6709 Deliverables\u3002"
Dependencies:
- Link to other projects
Execution: "*   Worker \u5728 Session \u4E2D\u5F15\u7528 Project Context\u3002"
Initiation: "*   \u57FA\u4E8E RFC \u6216\u660E\u786E\u6307\u4EE4\u521B\u5EFA\u9879\
  \u76EE\u76EE\u5F55\u3002"
RFC: '[Link to RFC] (Optional)'
Reference:
- Link to relevant L0-L2 files
Target:
- YYYY-MM-DD
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 📁 Projects — L3 项目上下文 (Project Context)


---

## 1. 定义 (Definition)

**Project** 是 SharedBrain 中为了达成特定目标 (Goal) 而组织的一系列任务 (Tasks) 和资源 (Resources) 的集合。它是 L3 上下文层的主要组织单元。

```
Project ≝ {
    Goal: <Objective>,
    RFC: <Link to RFC>,
    Owner: <Worker Role>,
    Timeline: <Start, End>,
    State: <Status>,
    Context: {<Related Files>},
    Deliverables: {<Output Files>}
}
```

## 2. 目录结构 (Structure)

所有项目按照状态分类存放：

```
06-context/02-projects/
├── active/          # 进行中的项目 (每项目一目录)
│   └── project-name/
│       ├── CONTEXT.md   # 项目上下文定义 (Schema)
│       └── ...          # 项目特定文件
├── completed/       # 已完成的项目
└── archive/         # 归档/废弃的项目
```

## 3. 项目上下文 Schema (Schema)

每个项目必须包含 `CONTEXT.md`，遵循以下 Schema：

```markdown
# 🚀 Project: [Project Name]


---

## 🎯 目标 (Goal)

- [Primary Goal]
- [Secondary Goal]

## 🔗 上下文 (Context)

- **Reference**: [Link to relevant L0-L2 files]
- **Dependencies**: [Link to other projects]

## ✅ 交付物 (Deliverables)

- [ ] [Deliverable 1]
- [ ] [Deliverable 2]

## 📅 里程碑 (Milestones)

- [ ] M1: [Description]
- [ ] M2: [Description]

---

*Last Updated: [YYYY-MM-DD]*
```

## 4. 生命周期 (Lifecycle)

1.  **Initiation**:
    *   基于 RFC 或明确指令创建项目目录。
    *   初始化 `CONTEXT.md`。
    *   在 `GLOBAL_TODO.md` 注册。
2.  **Execution**:
    *   Worker 在 Session 中引用 Project Context。
    *   更新 `CONTEXT.md` 进度。
3.  **Completion**:
    *   交付所有 Deliverables。
    *   更新状态为 `COMPLETED`。
    *   (可选) 触发 L2 归档流程。
4.  **Archival**:
    *   移动至 `archive/` 目录。

## 5. 关联协议

- **L2 Creation Protocol**: 项目的创建必须符合创造协议。
- **L2 Formatting Standard**: 文件必须符合文档标准。
- **L3 Session Context**: Session 必须关联到具体的 Project。
