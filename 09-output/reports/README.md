# 📁 Report 目录 — 报告治理中心

> SharedBrain 分析报告集中管理目录
> **维护者**: @Worker-Kiro
> **最后更新**: 2026-02-14

---

## ⚡ 快速入口

| 我需要...      | 去哪里                            |
| :------------- | :-------------------------------- |
| **创建新报告** | 📖 阅读 `_contract.md` 第 0 章     |
| **查找报告**   | 📂 查看下方目录结构                |
| **了解规范**   | 📋 阅读 `_contract.md` 完整版      |
| **贡献指南**   | 🤝 阅读 `_contract.md` §0 快速上手 |

---

## 📂 目录结构

```
Report/
├── _contract.md          📖 报告治理契约 (新人必读!)
├── README.md             📋 本索引文件
├── Research/             🔬 调研报告 (新技术、竞品、理论研究)
├── Architecture/         🏗️ 架构分析 (系统设计、决策权衡)
├── Operations/           📊 运营报告 (周报、Sprint、复盘)
├── Incidents/            🐛 事故复盘 (Bug分析、断链修复)
└── Archive/              📦 归档报告 (过时或废弃)
```

---

## 📋 快速上手 (3 步)

### 步骤 1: 选择目录

```
报告类型 → 目录
─────────────────
新技术研究 → Research/
系统设计 → Architecture/
项目复盘 → Operations/
Bug分析 → Incidents/
```

### 步骤 2: 命名文件

```
格式: {YYYYMMDD}_{TYPE}_{Slug}.md

示例:
20260214_RES_AI_Engine.md
20260214_ARC_Distributed_System.md
20260214_OPS_Weekly_Retro.md
```

### 步骤 3: 添加元数据

```markdown
---
title: 你的标题
date: 2026-02-14
type: Research | Architecture | Operations | Incident
status: DRAFT
author: @Worker-你的名字
tags: #tag1 #tag2
---

## Executive Summary
...
```

> 📖 **详细指南**: 请阅读 `_contract.md` 第 0 章

---

## 📊 当前统计

| 目录          | 文件数 |
| :------------ | :----: |
| Research/     |   8    |
| Architecture/ |   18   |
| Operations/   |   31   |
| Incidents/    |   0    |
| Archive/      |   0    |
| **总计**      | **57** |

---

## 🔄 报告生命周期

```
DRAFT (草稿) → REVIEW (审阅中) → APPROVED (已批准) → ARCHIVED (已归档)
```

- 创建时: DRAFT
- 提交审阅: REVIEW
- 评审通过: APPROVED
- 过时: ARCHIVED

---

## 📞 需要帮助？

1. **如何创建报告？** → 阅读 `_contract.md` §0
2. **命名规范？** → 阅读 `_contract.md` §2
3. **模板格式？** → 阅读 `_contract.md` §3
4. **治理规则？** → 阅读 `_contract.md` §6

---

*📢 重要: 创建报告前请先阅读 `_contract.md` 第 0 章！*

*最后更新: 2026-02-14*
*维护者: @Worker-Kiro*
