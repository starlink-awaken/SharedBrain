---
Type: Portal
Status: ACTIVE
Layer: L0-L2
Class: Subsystem
Owner: '@Prime'
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Upstream: nucleus/Z-Spore/
Membrane:
  Protocol: Portal_Contract_v1
  Interfaces:
  - name: access_core
    desc: 访问系统核心层 (Genome, Intent, Law)
  Constraints:
  - trigger: CORE_MODIFICATION
    action: REQUIRE_PRIME_AUTHORITY
    desc: 核心层修改需要最高权限
Summary: 'Z-Core 入口 - 系统绝对集权层，包含 L0-Genome (公理)、L1-Intent (意图)、L2-Law (法律)'
Tags:
- portal
- core
- centralized
- genome
- intent
- law
---

# Z-Core Portal

## 0. 形式化摘要 ≝

```logic
Z_Core ≝ { L0_Genome, L1_Intent, L2_Law }
Authority(Z_Core) ≝ ABSOLUTE ∧ CENTRALIZED
Purpose(Z_Core) ≝ Define("Who_Am_I") ∧ Define("Where_To_Go")
Constraint: "[!!]" (Absolute_Centralization)
```

## 职责

Z-Core 是系统的**绝对集权层**，凌驾于所有业务域之上，定义系统的本质和方向：

### L0-Genome (基因组层)
- 绝对公理与底层基因
- 不可变的物理法则
- 系统存在的基本规则

### L1-Intent (意图层)
- 战略意图与愿景
- 演化路线图
- 长期目标和方向

### L2-Law (法律层)
- 跨领域全局宪法
- 治理协议和标准
- RFC 提案机制

## 架构原则

1. **不参与领域化**: Z-Core 不包含具体业务逻辑
2. **绝对权威**: 所有 D-Domains 必须遵守 Z-Core 定义
3. **演化驱动**: 通过 RFC 流程实现自我演化
4. **主权保护**: 最高级写保护，仅 @Prime 可修改

## 目录结构

```
Z-Core/
├── L0-Genome/          # 基因组层
│   └── rules/          # 元规则和物理法则
├── L1-Intent/          # 意图层
│   ├── HIVE_WISDOM.md
│   ├── COMPUTE_FRAMEWORK.md
│   └── rules/
├── L2-Law/             # 法律层
│   └── rules/          # 治理协议和标准
└── ACT-env.yaml        # 环境配置
```

## 访问控制

- **读取**: 所有 Agent 可读
- **写入**: 仅 @Prime 可写
- **演化**: 通过 RFC 流程并经 @Prime 批准