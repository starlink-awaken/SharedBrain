---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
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



# 🎯 L3 上下文层索引 (L3 Context Index)

---

## 1. 形式化定义 (Formal Definition)

L3 Context Layer 是 SharedBrain 的**运行时环境 (Runtime Environment)**，负责管理系统的**动态状态**。它连接了 L2 的静态规则和 L4 的具体执行。

```
L3_Context ≝ {
    Instances: {RFC_Instance, Project_Instance, Session_Instance},
    State: {Active, Archived, Pending},
    Operations: {Create, Update, Archive, Link}
}

Constraint: ∀i ∈ Instances, complies(i, L2_Protocol)
```

## 2. 核心组件 (Core Components)

L3 通过以下三个核心目录管理上下文：

### 2.1 📜 RFC Context (`01-rfc/`)
*   **定义**: 提案与变更的生命周期实例。
*   **关联协议**: `L2 RFC Protocol`
*   **用途**: 记录系统的**演化意图 (Dynamics)**。
*   **规范**: 详见 [RFC Context README](01-rfc/README.md)

### 2.2 🚀 Project Context (`02-projects/`)
*   **定义**: 目标导向的任务与资源集合。
*   **关联协议**: `L2 Creation Protocol`
*   **用途**: 组织系统的**构建活动 (Fabrication)**。
*   **规范**: 详见 [Project Context README](02-projects/README.md)

### 2.3 📝 Session Context (`03-sessions/`)
*   **定义**: Worker 的工作单元与操作快照。
*   **关联协议**: `L2 Reasoning Protocol (Protocol-T)`
*   **用途**: 记录系统的**认知过程 (Cognition)**。
*   **规范**: 详见 [Session Context README](03-sessions/README.md)

## 3. 层级映射 (Layer Mapping)

| L2 协议 (规则)    | L3 上下文 (实例)                     | L4 执行 (产出)                |
| :---------------- | :----------------------------------- | :---------------------------- |
| RFC Protocol      | `01-rfc/active/rfc--xyz.md`          | Protocol Change / New Feature |
| Creation Protocol | `02-projects/active/proj-xyz/`       | Codebase / Documentation      |
| Protocol-T        | `03-sessions/history/session-xyz.md` | Artifacts / Logs              |

## 4. 治理契约 (L2 Constraints)

- 目录契约：每个子目录必须具备 active/ archive/ templates 或历史分层（sessions 为 active/ history/YYYY-MM）。
- 元数据契约：所有文件必须包含 Frontmatter（Type/Status/Owner/Created/Updated）。
- 命名契约：采用双连字符语义前缀：`rfc--topic--YYYYMMDD.md`、`proj--slug--YYYYMMDD/`、`worker--name--YYYYMMDD-HHMM.md`。
- 生命周期契约：状态流转需与 L2 协议对齐（DRAFT/REVIEW/APPROVED/IMPLEMENTED/ARCHIVED）。

## 5. 关键文件索引 (Key Files)

- **RFC Index**: `06-context/01-rfc/README.md`
- **Project Index**: `06-context/02-projects/README.md`
- **Session Index**: `06-context/03-sessions/README.md`
- **Global Todo**: `05-actors/04-tasks/global-todo.md` (L3 状态的汇总视图)

## 6. 哲学映射 (L1 Principles)

- 熵减：严格分层与命名减少上下文噪声。
- 语义锚定：上下文对象以语义前缀和受控词汇表标识，便于检索与联结。
- 正交设计：RFC/Projects/Sessions 三类对象职责边界清晰、相互引用但不混用。

## 7. 维护与治理 (Governance)

*   **@Scribe**: 负责 RFC 的归档与索引维护。
*   **@Worker-Kiro**: 负责 Project 状态追踪与全局 Todo 更新。
*   **All Workers**: 负责生成和维护自己的 Session 记录。

---

*Verified by: @Worker-Antigravity*
