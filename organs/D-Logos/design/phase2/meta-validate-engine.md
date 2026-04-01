---
Type: Design Document
Status: IMPLEMENTED
Version: 1.0.0
Layer: D-Logos
Component: Meta-Validate
Owner: '@Prime'
Constraint: '[!!] GOVERNANCE'
Summary: 'Meta-validate engine design for D-Logos phase 2'
Tags:
- meta-validate
- design
- d-logos
Authority: organs/D-Logos/AGENTS.md
---

# Meta-Validate - 元验证引擎设计

**版本**: 1.0.0
**状态**: 已实现
**作者**: @Kiro
**日期**: 2026-03-05

---

## 概述

Meta-Validate 是"验证验证工具"的引擎，提供双重检查机制，确保文档对齐工具本身的正确性。

## 核心原理

```
AlignmentEngine (验证文档-代码对齐)
    ↓
MetaValidateEngine (验证 AlignmentEngine 的正确性)
    ↓
Self-Verification Loop (自验证闭环)
```

## 架构设计

### 核心组件

| 组件 | 职责 |
|------|------|
| **ValidationVerifier** | 验证对齐结果的正确性 |
| **FalsePositiveDetector** | 检测误报（Type I 错误） |
| **FalseNegativeDetector** | 检测漏报（Type II 错误） |
| **BenchmarkRunner** | 运行基准测试套件 |
| **ConfidenceCalculator** | 计算验证结果的置信度 |

## API 设计

```python
class MetaValidateEngine:
    """元验证引擎"""

    def verify_alignment_result(
        self,
        alignment_report: EnhancedDiffReport,
        ground_truth: Optional[GroundTruth] = None
    ) -> ValidationVerification

    def detect_false_positives(
        self,
        alignment_report: EnhancedDiffReport
    ) -> list[FalsePositive]

    def detect_false_negatives(
        self,
        code_entities: list[CodeEntity],
        declarations: list[Declaration]
    ) -> list[FalseNegative]

    def run_benchmark(self, suite_name: str) -> BenchmarkResult

    def calculate_confidence(
        self,
        alignment_report: EnhancedDiffReport
    ) -> ConfidenceScore
```

## 验证层级

### Level 1: 语法验证
- 验证报告格式正确性
- 验证数据类型一致性
- 验证必填字段完整性

### Level 2: 逻辑验证
- 验证差异分类合理性
- 验证严重程度评估正确性
- 验证建议可行性

### Level 3: 语义验证
- 对比人工标注的 Ground Truth
- 检测误报和漏报
- 计算精确率、召回率、F1 分数

## 基准测试套件

| 套件 | 用途 | 规模 |
|------|------|------|
| **Tiny** | 单元测试 | 10 个文件 |
| **Small** | 集成测试 | 50 个文件 |
| **Medium** | 回归测试 | 200 个文件 |
| **Large** | 性能测试 | 1000+ 个文件 |

## 置信度计算

```
ConfidenceScore = 0.4 * Precision + 0.4 * Recall + 0.2 * BenchmarkPassRate

- Precision: 精确率（报告的问题中真正有问题的比例）
- Recall: 召回率（真正有问题的中被报告的比例）
- BenchmarkPassRate: 基准测试通过率
```

## 自验证闭环

```
1. AlignmentEngine 运行对齐分析
2. MetaValidateEngine 验证对齐结果
3. 如果置信度 < 阈值，触发人工审核
4. 人工审核结果作为新的 Ground Truth
5. MetaValidateEngine 从审核结果中学习
6. 更新验证规则和阈值
7. 返回步骤 1
```

## 使用示例

```python
from organs.D_Logos.organs import MetaValidateEngine

engine = MetaValidateEngine()

# 验证对齐结果
verification = engine.verify_alignment_result(alignment_report)
print(f"置信度: {verification.confidence.score}")

# 检测误报
false_positives = engine.detect_false_positives(alignment_report)
for fp in false_positives:
    print(f"误报: {fp.declaration_name}")

# 运行基准测试
benchmark = engine.run_benchmark("tiny")
print(f"通过率: {benchmark.pass_rate}")
```

---

**[@Kiro 签名]**
Version: 1.0.0
Status: IMPLEMENTED
