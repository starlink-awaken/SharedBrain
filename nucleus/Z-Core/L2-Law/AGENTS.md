---
Type: LeafNavigator
Layer: L2
Domain: nucleus
Module: Z-Core/L2-Law
Status: ACTIVE
Updated: 2026-03-07
Authority: 3
Compiled-From: []
Keywords: [law, RFC, governance, rfc-pipeline, rules, Authority-3, compliance]
---

# nucleus/Z-Core/L2-Law — 法规层（治理规则层）

> **L3 叶节点 · 治理法规层**：将 L0 公理实例化为可执行的治理规则和 RFC 流程。
> **Authority = 3**：此层是系统的「立法机构」，规则文件需要 RFC 流程批准。

---

## ⚡ 快查

- 提交规则变更 RFC → `python3 nucleus/Z-Core/L2-Law/rfc_pipeline.py submit`
- 查看待审 RFC → `python3 nucleus/Z-Core/L2-Law/rfc_pipeline.py list --status pending`
- 查阅当前治理规则 → `rules/`
- 查阅规则迁移历史 → `rules/LAW_REDIRECTION_NOTICE.md`

## 🗺️ 位置与职责

```
SharedBrain/
└── nucleus/Z-Core/              ← L2 模块根
    └── L2-Law/                  ← 你在这里（治理规则层）
        ├── README.md            ← 层介绍
        ├── rfc_pipeline.py      ← RFC 审批流程引擎
        └── rules/               ← 治理规则集（.md 规则文档）
```

**职责**：
1. **立法**：将 L0 公理转化为具体的治理规则（`rules/`）
2. **执法引擎**：`rfc_pipeline.py` 是规则变更的唯一审批通道
3. **重定向**：`rules/LAW_REDIRECTION_NOTICE.md` 记录规则变迁历史

---

## 📁 路由表

| 文件/目录 | 用途 | 何时操作 |
|----------|------|----------|
| `rfc_pipeline.py` | RFC 审批流程引擎 | 提交规则变更 RFC 时调用 |
| `rules/` | 治理规则集 | 查阅/新增规则时进入 |
| `rules/LAW_REDIRECTION_NOTICE.md` | 规则重定向记录 | 规则迁移时更新 |
| `README.md` | 层级介绍 | 文档更新时 |

### `rules/` 目录下的文件

当前已知关键文件：
- `LAW_REDIRECTION_NOTICE.md` — 记录哪些规则被迁移到其他位置

其余规则文件命名遵循（同 L1-Intent 规范）：
```
{域代码}-{序号}-{描述}.md

示例：
LAW-001-module-isolation.md
LAW-002-authority-boundary.md
GOV-001-rfc-approval-threshold.md
```

### `rfc_pipeline.py` 使用方式

```bash
# 提交新规则 RFC
python3 nucleus/Z-Core/L2-Law/rfc_pipeline.py submit --title "新规则名称" --file draft.md

# 查看待审 RFC
python3 nucleus/Z-Core/L2-Law/rfc_pipeline.py list --status pending

# 批准 RFC（Authority=4 权限）
python3 nucleus/Z-Core/L2-Law/rfc_pipeline.py approve --id RFC-XXX
```

---

## ✍️ 操作规范

### 写入约束

| 文件 | Authority 要求 | 修改方式 |
|------|---------------|----------|
| `rules/*.md`（新增） | 3 | RFC 提交 → 审批 → 合并 |
| `rules/*.md`（修订已有） | 3 | RFC 修订提案 → 审批 |
| `rfc_pipeline.py` | 4 | L0-Genome 级 RFC |
| `README.md` | 2 | 普通 PR |
| `rules/LAW_REDIRECTION_NOTICE.md` | 2 | 规则迁移时更新 |

### 新增规则文件完整流程

```
1. 在 docs/90-internal/ 起草 ADR 说明规则必要性
2. 创建 rules/{域}-{序号}-{描述}.md 草稿
3. 运行：python3 nucleus/Z-Core/L2-Law/rfc_pipeline.py submit
4. 等待 RFC 审批（需要至少 Authority=3 批准）
5. 审批通过后：git add + commit（附 RFC 编号）
6. 更新本 AGENTS.md 路由表
```

### 禁止事项

- ❌ 禁止直接修改 `rules/` 中已生效的规则（必须走 RFC 修订流程）
- ❌ 禁止删除 `LAW_REDIRECTION_NOTICE.md`（历史记录不可删）
- ❌ 禁止绕过 `rfc_pipeline.py` 直接将草稿合入 main

---

## 🔗 依赖关系

```
上游（只读）：
  nucleus/Z-Core/L0-Genome/       ← 公理来源（Authority=4）
  nucleus/Z-Core/L1-Intent/       ← 意图规则（转化参考）

下游（执行/消费）：
  organs/D-Logos/organs/          ← governance pipeline 读取此层规则
  organs/D-Immunity/organs/       ← RBAC 规则来源
  bin/devtools/governance/        ← governance-check 工具引用
  10-support/01-scripts/governance_check.py
```

---

## ✅ 验证与测试

```bash
# 运行 Z-Core 相关测试
python3 -m pytest tests/unit/nucleus/Z-Core/ --timeout=60 -q

# 检查 RFC pipeline 语法
python3 -c "import sys; sys.path.insert(0, '.'); from nucleus.Z_Core.L2_Law import rfc_pipeline; print('OK')"

# 检查 rules/ 命名合规（所有文件应符合命名模式）
ls nucleus/Z-Core/L2-Law/rules/

# governance 合规检查
python3 10-support/01-scripts/governance_check.py nucleus/Z-Core/L2-Law/

# 验证 AGENTS.md 本身
python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Core/L2-Law/AGENTS.md
```

---

## 📚 文档位置

| 类型 | 位置 |
|------|------|
| RFC 历史记录 | `rules/LAW_REDIRECTION_NOTICE.md` |
| 架构决策 (ADR) | `docs/90-internal/` |
| 治理规则参考 | `docs/50-reference/` |

---

## 🔄 如何更新本文件

新增 RFC 批准的规则文件时更新**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate nucleus/Z-Core/L2-Law/AGENTS.md`
