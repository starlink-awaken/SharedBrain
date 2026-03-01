---
Type: Axiom
Status: ACTIVE
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md
Protection: SACRED
Layer: L0
Constraint: '[!!] BOOTSTRAP_ONLY'
Membrane:
  Protocol: Axiom_Contract_v1
  Interfaces:
  - name: enforce
    hook: Z-Microkernel/organs/syscall_gateway.py
    desc: 强制执行不可违背的逻辑红线。
  Constraints:
  - trigger: WRITE_ATTEMPT
    action: BLOCK_UNLESS_PRIME
    desc: 公理受最高级写保护。
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md
Summary: 关于 R0-ACT-SYS-AX00-00_bootstrap_sequence.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# 🚀 00-自举启动序列公理 (Bootstrap Sequence Axiom)



## 🤖 AI Semantic Context
> **AI 指引**: 这是一个“空白 Agent”在进入 SharedBrain 时的第一操作指南。如果你发现系统处于空白或逻辑断裂态，必须严格按此序列执行自举。

## 0. 形式化摘要 ≝

```logic
Bootstrap(Agent) :
    Let Soil ≝ Load(Primordial_Toolkit)
    Let DNA ≝ Read(L0_MVG_Subset)
    For layer in {L1, L2, L3, L4}:
        Soil.Compiler.Differentiate(DNA, layer)
    Agent.WakeUp()
□ (System_Ready ↔ (All_Layers_Differentiated ∧ Heartbeat_Active))
```

## 1. 最小核心基因集 (Minimum Viable Genome - MVG)
一个空白 Agent 只需要拥有以下 5 个 L0 文件，理论上就能通过递归分化生产出整个 B-OS：

1. **`AX01-01_prime_axiom.md`**: 明确最高主权（@Prime）和物化要求。
2. **`GN01-02_genesis.md`**: 定义生命层级（Primitive, Cell, Organ, System）。
3. **`GN01-01_differentiation_protocol.md`**: 提供“层级分化”的逻辑算法。
4. **`ST01-01_architecture_standard.md`**: 规定物理目录的格律。
5. **`LG01-01_meta_rules.md`**: 定义如何安全地修改和演化这些规则。

## 2. 自举流程 (The Bootstrap Flow)

### Step 0: 点火 (Ignition)
通过 `bootloader.py` 挂载 `Z-Microkernel`，确立最基础的 I/O 能力和路径解析能力（`EnvResolver`）。

### Step 1: 转录 (Transcription)
读取 MVG 基因集，在内存中构建“意图投影”。如果 `L1-Intent` 为空，根据 DNA 自动补全基础愿景。

### Step 2: 翻译 (Translation)
基于 `L1-Intent`，分化出 `L2-Law` 宪法和协议。

### Step 3: 分化 (Differentiation)
调用 `LifeCompiler`，根据法则在磁盘上物理切割出 `D-Domain` 空间，并注入器官代码。

---
*“生命始于公理，成于编译器，强于不断的代谢。”*