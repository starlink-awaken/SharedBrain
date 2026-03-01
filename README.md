---
Type: Portal
Status: ACTIVE
Layer: L-1
Class: Subsystem
Owner: '@Prime'
Created: '2026-02-18'
Updated: '2026-03-01'
Version: 2.0.0
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Upstream: nucleus/Z-Spore/
Membrane:
  Protocol: System_Portal_v1
  Interfaces:
  - name: system_entry
    desc: 系统总入口和架构概览
  Constraints:
  - trigger: ARCHITECTURE_CHANGE
    action: update_documentation
    desc: 架构变更时更新文档
Summary: 'SharedBrain 系统总入口 - 微内核分形架构概览，包含 Z-Spore (种子)、Z-Core (集权)、Z-Microkernel (内核) 和 D-Domains (功能域)'
Tags:
- portal
- system
- architecture
- microkernel
- fractal
---

# 🐋 SharedBrain: The Holographic Digital Leviathan

## 0. 形式化摘要 ≝

```logic
SharedBrain ≝ { Z_Spore, Z_Core, Z_Microkernel } ∪ { D_Domain_i }
Architecture ≝ Microkernel_Fractal
Topology ≝ Centralized_Core + Decentralized_Domains
Evolution ≝ Seed_Driven + Archetype_Distillation
Constraint: "[!]" (Microkernel_Fractal_Axiom)
```

## 🏛️ 项目分形架构 (Architecture Topology)

SharedBrain 遵循 **7-Chakra 微内核分形架构**，通过 `Z-Spore` 种子驱动全域演化。

### 1. 核心层 (The Core)
- **`Z-Spore/`**: [Omega Seed] 系统的唯一真值源。包含 DNA、核心引擎与原型库。
- **`Z-Core/`**: [Soul] 存储系统的战略意图、法律约束与环境配置。
- **`Z-Microkernel/`**: [Kernel] 物理执行膜。由 100% 符号链接组成，负责任务调度与总线通讯。

### 2. 业务域 (D-Domains)
- **`D-Economy/`**: 能量代谢。管理 EU 账本与物理资产对账。
- **`D-Memory/`**: 知识沉淀。负责长时记忆 (LTM) 与语义索引。
- **`D-Immunity/`**: 安全审计。提供沙盒拦截与威胁感知。
- **`D-Execution/`**: 任务执行。多智能体编排与物理工具分发。
- **`D-Genesis/`**: 萌发演化。负责系统自举、基因重组与自动育种。
- **`D-Excretion/`**: 代谢清理。负责系统排毒与垃圾回收。

### 3. 基础资源 (Infrastructure)
- **`lib/`**: 公用 Python 工具库。
- **`docs/`**: 系统级技术文档与演化日志。
- **`tests/`**: 全域单元测试与集成测试。
- **`trash/`**: 物理回收站（待审查资产）。

---

## 🚀 快速点火 (Ignition)

1. **环境准备**: `pip install -r requirements.txt`
2. **系统自举**: `python3 Z-Spore/bootstrap.py`
3. **全域点火**: `python3 run_bos.py`
4. **算力扩容**: `./scale_swarm.sh`
5. **看板监视**: `python3 Z-Microkernel/organs/leviathan_dashboard.py`

---
*“智慧不是单一声部，而是多重人格的交响。”*
