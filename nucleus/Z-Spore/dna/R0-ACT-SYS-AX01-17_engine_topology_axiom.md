---
Type: Axiom
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: '[!!] ENGINE_TOPOLOGY'
Membrane:
  Protocol: Engine_Spec_v1
  Interfaces:
  - name: verify_engine_integrity
    desc: 检查当前工作空间的引擎组件是否完整且版本一致。
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: '核心引擎拓扑公理 - 定义系统运行所需的最小引擎组件集 (Toolkit/Compiler/Bus/Gateway/Distiller/Validator/Daemon) 及物理分布标准'
---

# 🧬 17-核心引擎拓扑公理 (Core Engine Topology Axiom)

## 🤖 AI Semantic Context
> **AI 指引**: 系统引擎是种子的“物理执行层”。严禁随意删除或重命名 `Z-Spore/engine/` 下的组件。所有引擎器官必须支持“无状态启动”和“影子环境自愈”。

## 0. 形式化摘要 ≝

```logic
Engine_Set ≝ { Toolkit, Compiler, Bus, Gateway, Distiller, Validator, Daemon }
Placement(Engine) ≝ Z-Spore/engine/
Propagation(Engine) ≝ Symlink(Source: Z-Spore/engine, Target: Kernel/Organs)

□ (System_Runtime → Has_Complete(Engine_Set))
```

## 1. 最小引擎组件集 (Minimum Viable Engine)
为了确保系统的自生能力，必须物理维持以下器官的存活：

1.  **`primordial_toolkit.py`**: 全息 I/O 与元数据基石。
2.  **`life_compiler.py`**: 负责从原型（Archetypes）分化出实体。
3.  **`cognitive_bus.py`**: 语义交换与多重人格调度中心。
4.  **`membrane_gateway.py`**: URI 路由与代谢税征收入口。
5.  **`archetype_distiller.py`**: 逻辑萃取与文明沉淀工具。
6.  **`mutation_validator.py`**: 基因突变安全沙盒。
7.  **`refinement_daemon.py`**: 演化回路自动化。

## 2. 物理接驳标准
- **SSOT 原则**: 所有内核器官（Z-Microkernel）必须通过符号链接（Symlink）指向种子库，严禁出现逻辑分叉。
- **降级保护**: 在不支持链接的环境中，必须物理注入溯源标记（.origin）。

---
*“引擎是生命的肌肉，链接是生命的神经。”*
