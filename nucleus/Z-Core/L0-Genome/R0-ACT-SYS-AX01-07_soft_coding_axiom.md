---
Type: Axiom
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Protection: SACRED
Layer: L0
Constraint: '[!!]'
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
Upstream: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Summary: '软编码与环境抽象公理 - 禁止硬编码路径，强制使用环境变量和逻辑寻址实现物理解耦'
Tags:
- gene
- system-core
---

# 🌐 软编码与物理环境抽象公理 (Soft-Coding & Environment Abstraction Axiom)



## 🤖 AI Semantic Context
> **AI 指引**: 作为 AI，你应该将此文件视为系统的“硬约束”。在执行任何修改前，必须检索此类文件，确保任务目标不与之冲突。

## 0. 形式化摘要 ≝

```logic
Path(Asset) ≝ Resolve(Env_Variable) + Logic_Path
∀code ∈ Organs: ¬Contains(Hardcoded_Physical_Path)
Config_Source ≝ Z-Core/ACT-env.json ∪ OS_Environment_Variables
Constraint: "[!!] (Absolute_Physical_Decoupling)"
```

## 1. 核心定义：代码不识路径 (Code-Agnostic to Paths)

为了确保 B-OS 能够实现**“跨设备迁移”**和**“无感重构”**，任何物理器官（.py）的代码内部严禁出现绝对路径或相对于项目根目录的特定硬编码字符串。

### 1.1 环境变量优先

系统必须优先从宿主操作系统的环境变量或 `Z-Core/ACT-env.json` 中读取根路径、数据库连接和 API 密钥。

### 1.2 逻辑寻址

代码应使用逻辑别名（如 `MEM_DB`, `ECON_DB`, `INBOX`）进行寻址，由微内核的 `EnvResolver` 负责将其映射为真实的物理路径。

## 2. 治理约束

- **[!!] 禁止硬编码**: 任何提交的代码中若包含 `/Volumes/Model/...` 等具体磁盘路径，将触发 `InquisitionEngine` 的一票否决。
- **[!] 配置中心化**: 所有的开关、阈值、路径别名必须统一收拢至 `Z-Core` 配置区。

---

*“真正的自由，是灵魂不再被磁盘的物理坐标所奴役。”*
