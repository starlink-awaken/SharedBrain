---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Slug: '英文/拼音简述，使用下划线分隔'
TYPE: '类型前缀 (RES/ARC/OPS/INC)'
Type: 'General'
YYYYMMDD: 'ISO 8601 日期'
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



# Report 目录治理契约


---



> **版本**: 1.0
> **生效日期**: 2026-02-14
> **维护者**: @Worker-Kiro
> **依据**: RFC_Report_Governance.md

---

## 0. 快速上手 (Quick Start)

### 0.1 我应该在哪里创建报告？

| 报告类型 | 目录 | 说明 |
|:---|:---|:---|
| **调研报告** | `Report/Research/` | 新技术、竞品、理论研究 |
| **架构分析** | `Report/Architecture/` | 系统设计、决策权衡、深度回顾 |
| **运营报告** | `Report/Operations/` | 周报、Sprint计划、复盘、治理审计 |
| **事故复盘** | `Report/Incidents/` | Bug分析、断链修复记录 |
| **归档报告** | `Report/Archive/` | 过时或废弃的报告 |

**选择困难？** 问自己这个问题：
- "这是关于研究新技术？" → Research
- "这是关于系统架构设计？" → Architecture
- "这是关于项目运营/进度/复盘？" → Operations
- "这是关于事故/Bug/问题？" → Incidents
- "这个报告已经过时了？" → Archive

### 0.2 我应该怎么创建报告？

**步骤 1: 选择正确的目录**
根据上表选择目录

**步骤 2: 遵循命名规范**
```
格式: {YYYYMMDD}_{TYPE}_{Slug}.md

示例:
20260214_RES_AI_Engine_Analysis.md
20260214_ARC_Distributed_System.md
20260214_OPS_Weekly_Retro.md
20260214_INC_Memory_Leak.md
```

**步骤 3: 添加 Frontmatter**
```markdown
---
title: {你的标题}
date: 2026-02-14
type: Research | Architecture | Operations | Incident
status: DRAFT
author: @Worker-{你的名字}
tags: #tag1 #tag2
---

## Executive Summary
（简要描述报告目的和结论）

## 1. 背景
...

## 2. 内容
...

## 3. 结论
...
```

### 0.3 创建后流程是什么？

```
┌─────────────────────────────────────────────────────────────────┐
│                    报告生命周期流程                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────┐    提交审阅    ┌────────┐    评审通过   ┌─────────┐│
│  │ DRAFT │ ────────────→ │ REVIEW │ ────────────→ │APPROVED ││
│  └──────┘               └────────┘               └─────────┘│
│      ↑                                              │         │
│      │                                              ▼         │
│      │              ┌──────────┐    归档        ┌─────────┐ │
│      └──────────────│  需要修订 │←─────────────│ARCHIVED │ │
│                     └──────────┘               └─────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

**状态流转规则**:

| 步骤 | 动作 | 状态变更 | 通知 |
|:---|:---|:---|:---|
| 1 | 创建报告 | → DRAFT | - |
| 2 | 提交审阅 | → REVIEW | 通知评审人 |
| 3 | 评审通过 | → APPROVED | 通知作者 |
| 4 | 评审修订 | → DRAFT | 反馈意见 |
| 5 | 过时归档 | → ARCHIVED | 通知作者 |

**快速操作命令**:
```bash
# 1. 创建报告 (手动)
# 将文件放入对应目录即可

# 2. 提交审阅 (手动)
# 将 status 改为 REVIEW，通知 @Prime 或指定评审人

# 3. 归档报告 (手动)
# 移动到 Archive/ 目录，状态改为 ARCHIVED
```

---

## 1. 目录结构

```
Report/
├── _contract.md          # 本契约文件
├── README.md             # 目录索引 (自动生成)
├── Research/             # [R] 调研报告 (新技术、竞品、理论研究)
├── Architecture/         # [A] 架构分析 (系统设计、决策权衡、深度回顾)
├── Operations/          # [O] 运营报告 (周报、Sprint计划、复盘、治理审计)
├── Incidents/           # [I] 事故复盘 (Bug分析、断链修复记录)
└── Archive/             # [X] 归档区 (过时或废弃的报告)
```

---

## 2. 命名规范

### 2.1 格式

`{YYYYMMDD}_{TYPE}_{Slug}.md`

- **YYYYMMDD**: ISO 8601 日期
- **TYPE**: 类型前缀 (RES/ARC/OPS/INC)
- **Slug**: 英文/拼音简述，使用下划线分隔

### 2.2 示例

```
20260214_RES_Ralph_Loop.md
20260214_ARC_Hive_Scheduling.md
20260214_OPS_Phase1_Week1_Retro.md
20260214_INC_Broken_Link_Fix.md
```

### 2.3 禁止

- ❌ 中文文件名
- ❌ 特殊字符
- ❌ 空格

---

## 3. 内容模板

### 3.1 Frontmatter

所有报告必须包含以下元数据：

```markdown
---
title: {标题}
date: {YYYY-MM-DD}
type: Research | Architecture | Operations | Incident
status: DRAFT | REVIEW | APPROVED | ARCHIVED
author: @Worker-{Name}
tags: #{tag1} #{tag2}
---
```

### 3.2 标准章节

**Research 报告**:
- Executive Summary
- Background
- Research Methodology
- Findings
- Recommendations

**Architecture 报告**:
- Executive Summary
- Current State
- Problem Statement
- Solution Options
- Recommendation
- Implementation Plan

**Operations 报告**:
- Executive Summary
- Metrics
- Analysis
- Action Items

**Incident 报告**:
- Timeline
- Root Cause
- Impact
- Remediation
- Lessons Learned

---

## 4. 生命周期管理

| 状态 | 说明 | 迁移规则 |
|:---|:---|:---|
| DRAFT | 草稿中 | 初始状态 |
| REVIEW | 审阅中 | 提交评审后 |
| APPROVED | 已批准 | 评审通过 |
| ARCHIVED | 已归档 | 超过 90 天或被取代 |

---

## 5. 迁移规则

### 5.1 新建报告

1. 根据类型选择子目录
2. 遵循命名规范
3. 包含 Frontmatter
4. 更新 README.md

### 5.2 归档报告

1. 将状态改为 ARCHIVED
2. 移动到 Archive/ 子目录
3. 更新 _archive_index.md

---

## 6. 治理机制

### 6.1 巡检

- **频率**: 每周
- **检查项**: 命名规范、目录结构、生命周期
- **执行者**: @Worker-Kiro

### 6.2 违规处理

| 违规类型 | 处理方式 |
|:---|:---|
| 命名不规范 | 警告 + 限期修正 |
| 目录错误 | 自动迁移 + 通知 |
| 长期DRAFT | 提醒完成或归档 |

---

## 7. 自动化工具

### 7.1 CLI 工具

```bash
# 创建新报告
report new --type research --title "AI Engine Analysis"

# 检查合规性
report check

# 归档过期报告
report archive --older-than 90d
```

### 7.2 Git Hooks

- 提交前自动检查命名规范
- 阻止不合规文件提交

---

## 8. 索引维护

### 8.1 README.md

自动生成目录索引，包含:
- 文件列表
- 状态统计
- 最近更新

### 8.2 更新触发

- 新增文件
- 状态变更
- 归档操作

---

## 9. 例外情况

### 9.1 遗留文件

历史文件（2026-02-14 前）保持原样，仅进行必要的位置调整。

### 9.2 外部引用

如外部系统引用 Report 目录文件，需同步更新引用路径。

---

## 10. 修订记录

| 版本 | 日期 | 修改内容 | 作者 |
|:---|:---|:---|:---|
| 1.0 | 2026-02-14 | 初始版本 | @Worker-Kiro |

---

*本契约依据 RFC Report Governance 制定，解释权归 @Worker-Kiro*
