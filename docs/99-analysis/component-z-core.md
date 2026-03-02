---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# Z-Core - 绝对集权组件详解

## 组件概述

Z-Core 是 SharedBrain 的**绝对集权中心**，定义系统的本质、方向和治理框架。

## 目录结构

```
nucleus/Z-Core/
├── L0-Genome/                     # 基因组层 (公理层)
│   ├── rules/                     # 元规则和物理法则
│   │   ├── R0-ACT-SYS-AX01-01_prime_axiom.md
│   │   ├── R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
│   │   ├── R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md
│   │   ├── R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
│   │   ├── R0-ACT-SYS-AX01-16_archetype_library_axiom.md
│   │   ├── R0-ACT-SYS-ST01-01_architecture_standard.md
│   │   ├── R0-ACT-SYS-GN01-01_differentiation_protocol.md
│   │   ├── R0-ACT-SYS-ON01-06_existence_ontology.md
│   │   ├── R0-ACT-SYS-PH01-01_worldview.md
│   │   ├── R0-ACT-SYS-PH01-03_ethics.md
│   │   ├── R0-ACT-SYS-XX01-05_autopoietic_loop.md
│   │   ├── R0-ACT-SYS-MG01-01_meta_rules.md
│   │   ├── R0-ACT-SYS-MV01-01_membrane_protocol.md
│   │   └── [20+ 其他基因公理]
│   └── README.md
│
├── L1-Intent/                     # 意图层 (战略层)
│   ├── HIVE_WISDOM.md             # 蜂群智慧
│   ├── COMPUTE_FRAMEWORK.md       # 计算框架
│   ├── rules/                     # 意图规则
│   └── README.md
│
├── L2-Law/                        # 法律层 (治理层)
│   ├── rules/                     # 治理协议 (90+ 法律)
│   │   ├── law_01_meta_rules.md
│   │   ├── law_02_mvc_standard.md
│   │   ├── law_04_great_inquisition_standard.md
│   │   ├── law_10_hive_protocol.md
│   │   ├── law_40_ecu_whitepaper_v0.md
│   │   ├── law_61_operator_manual.md
│   │   ├── law_82_synapse_protocol.md
│   │   ├── [80+ 其他法律]
│   │   └── README.md
│   ├── laws/                          # 法律记录
│   └── ACT-env.yaml              # 环境配置
└── README.md
```

## 核心职责

### 1. L0-Genome (基因组层)

**职责：** 管理系统的 20+ 核心基因公理

**公理分类：**

| 类别 | 公理 | 描述 |
|------|------|------|
| **最高权力** | Prime Axiom | @Prime 是造物主 |
| **架构** | Microkernel Fractal Axiom | 微内核分形 |
| **功能** | Semantic CPU Axiom | 语义 CPU 公理 |
| **路由** | Holographic Metadata Axiom | 全息路由公理 |
| **原型** | Archetype Library Axiom | 原型库公理 |
| **标准** | Architecture Standard | 架构标准 |
| **分化** | Differentiation Protocol | 分化协议 |
| **哲学** | Existence Ontology | 存在论 |
| **伦理** | Ethics | 伦理标准 |
| **演化** | Autopoietic Loop | 自我创造循环 |

### 2. L1-Intent (意图层)

**职责：** 定义战略意图和演化路线图

**核心文档：**
- `HIVE_WISDOM.md` - 蜂群智慧总结
- `COMPUTE_FRAMEWORK.md` - 计算框架设计

### 3. L2-Law (法律层)

**职责：** 管理 90+ 治理协议，提供系统治理框架

**法律分类：**

| 类别 | 范围 | 说明 |
|------|------|------|
| **基础法律** | Law 01-10 | 基础法律 (Meta Rules, MVC, Agents, etc.) |
| **法律修订** | Law 11-20 | 修订机制 (Amendments, Ratification, etc.) |
| **系统规范** | Law 21-30 | 系统规范 (AOS Roles, Autonomous Boundary, etc.) |
| **协议定义** | Law 31-40 | 协议定义 (Decision, Transparency, etc.) |
| **高级协议** | Law 41-50 | 高级协议 (LPP, LTP, etc.) |
| **规范完善** | Law 51-60 | 规范完善 (Review, RFC, etc.) |
| **进阶机制** | Law 61-70 | 进阶机制 (RFC, Session, etc.) |
| **协议完善** | Law 71-90 | 协议完善 (Policy, Protocol, etc.) |

**核心法律：**
- `law_40_ecu_whitepaper_v0.md` - EU 能量单位白皮书
- `law_82_synapse_protocol.md` - Synapse 协议
- `law_10_hive_protocol.md` - Hive 协议

### 4. RFC 机制

**职责：** 提供提案驱动开发机制

**流程：** Proposal → Review → Approval → Implementation

**特点：**
- 所有变更必须通过 RFC 流程
- 支持 Amendment（修订）机制
- 具备 Ratification（批准）检查清单

## 与其他组件的关系

- **到 Z-Spore**: 接收基因和原型，作为真值源
- **到 Z-Microkernel**: 定义系统规范和协议
- **到 D-Domains**: 所有 D-Domains 必须遵守 Z-Core 定义的法律
- **对上层**: 仅 @Prime 可修改，最高级写保护

## 总结

Z-Core 是系统的绝对集权中心，承载着：
1. 20+ 核心基因公理
2. 3 层治理架构（意图、法律）
3. 90+ 治理协议
4. RFC 提案驱动开发机制

它确保了 SharedBrain 系统的一致性和可治理性。
