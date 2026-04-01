---
Type: Design Document
Status: IMPLEMENTED
Version: 1.0.0
Layer: D-Logos
Component: Self-Verification
Owner: '@Prime'
Constraint: '[!!] GOVERNANCE'
Summary: 'Self-verification loop design for D-Logos phase 2'
Tags:
- self-verification
- design
- d-logos
Authority: organs/D-Logos/AGENTS.md
---

# 自验证闭环设计

**版本**: 1.0.0
**状态**: 已实现
**作者**: @Kiro
**日期**: 2026-03-05

---

## 概述

自验证闭环（Self-Verification Loop）是 D-Logos 文档基因组的核心机制之一，实现"验证验证者"的元验证。

## 闭环流程

```
┌─────────────────────────────────────────────────────────┐
│                    AlignmentEngine                        │
│              (文档-代码对齐验证)                          │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                  MetaValidateEngine                      │
│              (验证对齐结果的正确性)                        │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────┴───────────┐
         ▼                       ▼
    置信度 ≥ 阈值             置信度 < 阈值
         │                       │
         ▼                       ▼
    结果可信                触发人工审核
         │                       │
         ▼                       ▼
    结束流程               人工审核结果
                                 │
                                 ▼
                     ┌───────────────────┐
                     │  更新 Ground Truth │
                     └─────────┬─────────┘
                               │
                               ▼
                     ┌───────────────────┐
                     │  MetaValidate学习  │
                     └─────────┬─────────┘
                               │
                               ▼
                     ┌───────────────────┐
                     │  更新验证规则      │
                     └─────────┬─────────┘
                               │
                               ▼
                        回到 AlignmentEngine
```

## 置信度阈值策略

### 动态阈值

```
初始阈值: 0.85

根据以下因素动态调整:
- 项目规模: 大型项目 → 降低阈值至 0.75
- 变更频率: 高频变更 → 降低阈值至 0.80
- 历史准确率: 准确率高 → 提高阈值至 0.90
- 风险级别: 高风险 → 提高阈值至 0.95
```

### 置信度衰减

```
每次使用后，置信度轻微衰减:
decay_factor = 0.99
new_confidence = old_confidence * decay_factor

定期（每 100 次验证）运行基准测试重置置信度
```

## Ground Truth 管理

### 存储格式

```json
{
  "ground_truths": [
    {
      "id": "GT-001",
      "project": "SharedBrain",
      "version": "1.0.0",
      "timestamp": 1234567890.0,
      "files": {
        "docs/README.md": {...},
        "organs/module.py": {...}
      },
      "expected_alignment": {...},
      "source": "human_audit"  // human_audit, benchmark, synthetic
    }
  ]
}
```

### 来源分类

| 来源 | 说明 | 置信度权重 |
|------|------|-----------|
| **human_audit** | 人工审核 | 1.0 |
| **benchmark** | 基准测试 | 0.9 |
| **synthetic** | 合成数据 | 0.7 |

## 学习机制

### 从错误中学习

```
当检测到误报或漏报时:

1. 记录错误案例
2. 分析错误原因:
   - 规则过于严格？
   - 规则过于宽松？
   - 特征提取不足？
   - 分类器偏差？
3. 调整验证规则:
   - 调整阈值
   - 新增特征
   - 更新权重
4. 验证改进效果:
   - 在历史数据上回测
   - 确认准确率提升
```

### 规则版本管理

```
规则版本化:
- v1.0: 初始规则
- v1.1: 调整阈值（降低误报）
- v1.2: 新增特征（提高召回率）
- v2.0: 重构分类器

支持回滚到任意版本
```

## 监控指标

### 核心指标

| 指标 | 说明 | 目标 |
|------|------|------|
| **Precision** | 精确率 | ≥ 0.90 |
| **Recall** | 召回率 | ≥ 0.85 |
| **F1-Score** | F1 分数 | ≥ 0.87 |
| **FalsePositiveRate** | 误报率 | ≤ 0.10 |
| **FalseNegativeRate** | 漏报率 | ≤ 0.15 |
| **HumanAuditRate** | 人工审核率 | ≤ 0.20 |

### 告警规则

```
告警条件:
- Precision < 0.85 → 高优先级告警
- Recall < 0.80 → 高优先级告警
- FalsePositiveRate > 0.15 → 中优先级告警
- HumanAuditRate > 0.30 → 中优先级告警
```

---

**[@Kiro 签名]**
Version: 1.0.0
Status: IMPLEMENTED
