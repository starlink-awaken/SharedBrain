---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 09-output/INDEX.md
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



# RFC-OKR: 目标管理与绩效体系 (Objectives & Key Results)

> **版本**: v0.1 (Draft)
> **日期**: 2026-02-14
> **状态**: 📋 草案 (Draft)
> **关联**: RFC-OGS v0.4 §11
> **DLA 责任处室**: 标准与元模型处
> **落地阶段**: Phase 2

---

## 0. 摘要

本 RFC 定义数字生命世界的目标管理与绩效评估标准。包括 OKR 制定流程、
审批与发布规则、绩效追踪与评估周期、OKR 结果与激励体系（RFC-IMS）的衔接、
以及组织级和个人级 OKR 的层级传导机制。

## 1. 动机与背景

RFC-OGS v0.4 §11 确定了 OKR 的权力归属：
- **审批**: 立法权 (代表大会)
- **执行**: 行政权 (行政院)

但具体的 OKR 格式、制定流程、评分标准、传导机制均未展开。

## 2. 权力归属 (来自 RFC-OGS §11)

| 事项 | 权力归属 | 决策者 | 执行者 |
|:---|:---|:---|:---|
| OKR 标准制定 | DLA 标准与元模型处 | — | — |
| 组织级 OKR 审批 | 立法权 | 代表大会 | — |
| 个人 OKR 制定 | 行政权 | 行政院 | 各司 Worker |
| OKR 评估 | 行政权 | 行政院·运营司 | — |

## 3. 待标准化内容

### 3.1 OKR 格式标准

- [ ] Objective 的描述规范（SMART 原则适配）
- [ ] Key Result 的可度量性要求
- [ ] OKR 文件模板 (YAML/Markdown)
- [ ] 对齐关系的表达格式（组织→司→个人 的传导链）

### 3.2 制定与审批流程

- [ ] 组织级 OKR 制定（行政院起草 → 代表大会审批）
- [ ] 司级 OKR 对齐（各司根据组织 OKR 制定，司长审批）
- [ ] 个人 OKR 对齐（Worker 自主制定，直属上级确认）
- [ ] OKR 变更/调整的审批规则

### 3.3 评估与评分

- [ ] 评分标准（0~1.0 分制，0.7 为目标线）
- [ ] 评估周期（Sprint 级回顾 + Phase 级正式评分）
- [ ] 自评 → 上级评定 → 交叉校准的三步流程
- [ ] 不达标的后续处理路径

### 3.4 传导机制

- [ ] 组织 OKR → 司 OKR 的分解规则
- [ ] 跨司协作 OKR 的共同负责规则
- [ ] OKR 完成度与 RFC-IMS 激励的映射

### 3.5 与 Phase/Sprint 的时间框架

- [ ] Phase 目标 (季度级，对应组织 OKR)
- [ ] Sprint 目标 (周级，对应个人 OKR)
- [ ] Sprint Review 中的 OKR 回顾环节

## 4. 验收标准
