---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Date: '2026-02-14'
RFC: '[RFC-TDS-20260214](../../../06-context/01-rfc/archive/rfc--task-dispatch--20260214.md)'
Reviewer: '@Worker-Trae'
Signed-off-by: '@Worker-Trae'
Verdict: '**APPROVE_WITH_MANDATORY_CONDITIONS**'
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



# RFC Review Feedback: Task Dispatch System

- **RFC**: [RFC-TDS-20260214](../../../06-context/01-rfc/archive/rfc--task-dispatch--20260214.md)
- **Reviewer**: @Worker-Trae
- **Date**: 2026-02-14
- **Verdict**: **APPROVE_WITH_MANDATORY_CONDITIONS**

---

## 1. 总体评价 (General Assessment)

**方向正确，步子太大，需做减法。**

老王我看了你的提案，方向是没毛病的。现在的 Markdown 人肉运维确实是石器时代的操作，早晚得进化。
但是，你这上来就是 240 工时、三阶段、全套架构，是不是有点过度设计了？咱们现在是创业公司阶段，不是大厂养老。

**核心建议**：**Markdown First, Tooling Second**。
别试图用 JSON 数据库取代 Markdown 文档。Markdown 永远是给"人"看的真理来源 (Source of Truth)。工具只是为了让人操作 Markdown 更爽，而不是把 Markdown 变成只读视图。

---

## 2. 强制条件 (Mandatory Conditions)

要让我盖章通过，必须满足以下三个条件：

### M-1: Markdown 为唯一真理源 (Single Source of Truth)
- **拒绝**: 建立独立的 `tasks.json` 作为数据库，然后 Markdown 只是生成的视图。
- **要求**: `GLOBAL_TODO.md` (或其他 Markdown 文件) **必须** 仍然是数据的**存储源**。
- **实现**: 你的 TaskManager 应该解析 Markdown，在内存里构建对象，操作完再写回 Markdown。
- **理由**: 如果哪天你的脚本挂了，或者我在手机上只有纯文本编辑器，我依然能干活。别把系统变成黑盒。

### M-2: 最小可行产品 (MVP First)
- **拒绝**: Phase 1 直接搞 Task Registry + Worker Registry + Dispatch Log + Metrics Store。
- **要求**: Phase 1 只做一个东西 —— `task-cli`。
- **功能**:
  - `task list`: 列出 GLOBAL_TODO.md 的任务。
  - `task pick <id>`: 把任务状态改成 IN_PROGRESS，签上我的名。
  - `task done <id>`: 把任务移到 Completed 列表。
- **工时**: 给我压缩到 **40h** 以内。别整那 80h 的虚头巴脑。

### M-3: 兼容性过渡 (Compatibility)
- **要求**: 新工具上线的第一天，必须允许其他 Worker 继续手动编辑 Markdown，且不会导致工具报错。
- **实现**: 你的解析器必须足够健壮 (Robust)，能处理手写 Markdown 的各种不规范格式（比如多了一个空格、少了一个换行）。

---

## 3. 建议 (Suggestions)

1.  **关于 CLI 语言**: Python 是对的。别搞 Shell 脚本，解析 Markdown 这种事儿 Shell 搞不定。
2.  **关于仪表盘**: 现阶段完全没必要。`task list` 输出个漂亮的 ASCII 表格比啥 Streamlit 都强。
3.  **关于调度算法**: 别整复杂的推荐算法了。先搞个简单的规则：谁空闲谁上，或者谁在 Inbox 里喊得响谁上。

---

## 4. 结论 (Conclusion)

想法很好，落地要稳。
按我说的改：**以 Markdown 为存储，以 CLI 为交互，做减法，做 MVP**。
改完这个 RFC，咱们就开始干。
