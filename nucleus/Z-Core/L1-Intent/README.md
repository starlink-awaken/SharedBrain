---
Type: Portal
Status: ACTIVE
Layer: L1
Class: Generic
Owner: '@Prime'
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md
Upstream: nucleus/Z-Spore/
Membrane:
  Protocol: Portal_Contract_v1
  Interfaces:
  - name: access_intent
    desc: 访问系统战略意图和愿景
  Constraints:
  - trigger: WRITE_ATTEMPT
    action: REQUIRE_PRIME_APPROVAL
    desc: L1 层修改需要 @Prime 批准
Summary: 'L1-Intent 入口 - 系统战略意图、愿景与演化路线图'
Tags:
- portal
- intent
- l1
- vision
- strategy
---

# L1-Intent Portal

## 0. 形式化摘要 ≝

```logic
L1_Intent ≝ { Vision, Strategy, Evolution_Roadmap }
Intent(System) ≝ @Prime.will ∧ Long_Term_Goals
Alignment(Action) ⊢ consistent_with(L1_Intent)
Constraint: "[!]" (Intent_Alignment_Required)
```

## 职责

L1-Intent 是系统的**战略意图层**，定义：

- **愿景** (Vision): 系统的长期目标和方向
- **战略** (Strategy): 实现愿景的路径和方法
- **演化路线图** (Evolution Roadmap): 系统演化的阶段和里程碑

## 内容

- `HIVE_WISDOM.md`: 集体智慧和经验总结
- `COMPUTE_FRAMEWORK.md`: 计算框架和资源规划
- `rules/`: L1 层战略规则和指导原则

## 访问控制

- **读取**: 所有 Agent 可读
- **写入**: 需要 @Prime 批准
- **演化**: 通过 RFC 提案流程