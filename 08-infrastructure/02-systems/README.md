---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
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



# ⚙️ Systems — 系统机制


---

计划存放系统级机制定义（如事件溯源）。
创世完成后按 Architecture v2 的跨切面关注点重新规划。

### 子目录与文件

| 文件/目录            | 说明                                          | 状态       |
| :------------------- | :-------------------------------------------- | :--------- |
| `AssetRegistry.md`   | 全局资产注册表 — Soul Interface §7.1 反向索引 | ✅ 活跃    |
| `InterruptSystem.md` | 中断系统 — Rule-I 四级中断与处理流程          | ✅ 活跃    |
| `EventSourcing/`     | 事件溯源机制                                  | 空，待规划 |

---

_索引义务：新增系统机制时必须更新本文件。_
