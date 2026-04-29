---
Type: LeafNavigator
Layer: L1
Domain: nucleus
Module: Z-Core/L1-Intent
Status: ACTIVE
Updated: 2026-03-07
Authority: 3
Compiled-From: []
Keywords: [intent, rules, compute-framework, hive-wisdom, Authority-3, RFC]
---

# nucleus/Z-Core/L1-Intent — 意图层（意志规则层）

> **L3 叶节点 · 意志推理层**：将 L0-Genome 公理转化为可执行的意图规则和计算框架。
> **Authority = 3**：修改需要高级 RFC 审批，不可随意变更核心规则。

---

## ⚡ 快查

- 查阅认知计算框架 → `COMPUTE_FRAMEWORK.md`
- 查阅蜂巢智慧协议 → `HIVE_WISDOM.md`
- 查阅/新增意图规则 → `rules/`（新增需 RFC 审批）
- ⚠️ 此层修改影响所有 Agent 的意图解析行为

## 🗺️ 位置与职责

```
SharedBrain/
└── nucleus/Z-Core/              ← L2 模块根
    └── L1-Intent/               ← 你在这里（意图规则层）
        ├── README.md            ← 层概述
        ├── COMPUTE_FRAMEWORK.md ← 认知计算框架
        ├── HIVE_WISDOM.md       ← 蜂巢智慧协议
        └── rules/               ← 意图推理规则集
```

**职责**：将 L0 公理"翻译"为意图推理规则（rules/）和计算框架（COMPUTE_FRAMEWORK.md）。D-Execution 的 `intent_digestor.py` 读取此层规则来解析用户意图。

---

## 📁 路由表

| 文件/目录 | 用途 | 何时读写 |
|----------|------|----------|
| `COMPUTE_FRAMEWORK.md` | 认知计算框架：意图 → 任务的推导模型 | 修改计算范式时 |
| `HIVE_WISDOM.md` | 蜂巢智慧：多智能体集体决策协议 | 修改多 Agent 协调规则时 |
| `rules/` | 意图推理规则集（Prolog-like 规则文件）| 新增/修改意图识别规则 |
| `README.md` | 层介绍和使用说明 | 层级变更时同步更新 |

### `rules/` 目录命名规则

```
{领域}-{序号}-{描述}.md 或 {领域}-{序号}-{描述}.rules

示例：
intent-001-task-decomposition.rules
intent-002-context-binding.md
```

---

## ✍️ 操作规范

### 写入约束（Authority=3）

- 🔒 `COMPUTE_FRAMEWORK.md` 和 `HIVE_WISDOM.md` 修改需高级 RFC
- ⚠️ `rules/` 中新增规则需通过 `nucleus/Z-Core/L2-Law/rfc_pipeline.py` 审批
- ✅ `README.md` 可由普通 PR 修改（文档更新）

### 新增规则文件步骤

1. 在 `rules/` 创建草稿：命名遵循 `{领域}-{序号}-{描述}` 规则
2. 通过 RFC 流程审批（`L2-Law/rfc_pipeline.py`）
3. RFC 通过后提交文件
4. 更新本 AGENTS.md 的路由表

---

## 🔗 依赖关系

```
上游（只读）：nucleus/Z-Core/L0-Genome/   ← 公理来源
下游（读取）：organs/D-Execution/organs/intent_digestor.py
              organs/D-Execution/organs/intent_particle.py
              organs/D-Execution/organs/engine/  ← 意图→执行桥接
```

---

## ✅ 验证与测试

```bash
# 检查 rules/ 命名合规
ls nucleus/Z-Core/L1-Intent/rules/

# 验证 AGENTS.md
python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Core/L1-Intent/AGENTS.md
```

---

## 📚 文档位置

| 类型 | 位置 |
|------|------|
| RFC 草稿 | `nucleus/Z-Core/L2-Law/` |
| 意图解析使用示例 | `docs/archive/legacy_20260428/demos/` |

---

## 🔄 如何更新本文件

新增 RFC 批准的规则文件时更新**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Core/L1-Intent/AGENTS.md`
