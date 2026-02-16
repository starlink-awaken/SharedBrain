---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L2
Constraint: REQUIRED
End: "*   \u603B\u7ED3\u4EA7\u51FA\u3002"
Execution: "*   \u6267\u884C\u4EFB\u52A1\uFF0C\u9075\u5FAA Protocol-T\u3002"
Project: '[Link to Project] (Optional)'
Protocol-T: '[Tier-1 | Tier-2 | Tier-3]'
Start: "*   Worker \u521D\u59CB\u5316 Session\u3002"
Worker: '[@Worker-Name]'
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



# 📝 Sessions — L3 会话上下文 (Session Context)


---

## 1. 定义 (Definition)

**Session** 是 Worker 连续执行一系列操作的时间片段。它是系统的“短期记忆”单元，记录了 Worker 的思考过程、操作步骤和产出结果。

```
Session ≝ {
    ID: <UUID/Timestamp>,
    Worker: <Role>,
    Project: <Link to Project>,
    Goal: <Task Description>,
    Protocol: <Protocol-T Level>,
    Artifacts: {<Modified Files>}
}
```

## 2. 目录结构 (Structure)

会话记录按时间或状态存放：

```
06-context/03-sessions/
├── active/          # 当前活跃的会话 (如有)
├── history/         # 历史会话记录 (按月/周归档)
│   └── YYYY-MM/
│       └── worker-name--YYYYMMDD-HHMM.md
└── templates/       # 会话记录模板
```

## 3. 会话上下文 Schema (Schema)

每个 Session 记录文件必须遵循以下 Schema：

```markdown
# 🧵 Session: [Worker Name] - [Date]

**Session ID**: [UUID / Timestamp]
**Start Time**: [YYYY-MM-DD HH:MM]
**End Time**: [YYYY-MM-DD HH:MM]

---

## 🎯 目标 (Goal)

- [Task 1]
- [Task 2]

## 🧠 思考 (Reasoning - Protocol-T)

> [Reasoning Step 1]
> [Reasoning Step 2]

## 🛠️ 行动 (Actions)

1. **[Action Type]**: [Description]
   - *Output*: [File Path]
2. **[Action Type]**: [Description]

## ✅ 结果 (Outcome)

- [Summary of achievements]
- [List of created/modified files]

## 📝 待办 (Next Steps)

- [Action Item for next session]

---

*Verified by: @Worker-Name*
```

## 4. 生命周期 (Lifecycle)

1.  **Start**:
    *   Worker 初始化 Session。
    *   (可选) 创建 Session 文件。
    *   发布 `SESSION_START` 消息到 `Hive/Bulletin.md`。
2.  **Execution**:
    *   执行任务，遵循 Protocol-T。
    *   记录关键步骤和思考。
3.  **End**:
    *   总结产出。
    *   更新 Session 文件。
    *   发布 `SESSION_END` 消息到 `Hive/Bulletin.md`。
    *   (核心) 产出 `DELIVERY` 文档归档至 `Memories/Feedback/`。

## 5. 关联协议

- **L2 Reasoning Protocol**: 必须展示符合 Protocol-T 的思考过程。
- **L2 Asset Jurisdiction**: 操作必须符合资产管辖权。
- **Soul Interface**: 遵循 Worker 的 Profile 定义。
