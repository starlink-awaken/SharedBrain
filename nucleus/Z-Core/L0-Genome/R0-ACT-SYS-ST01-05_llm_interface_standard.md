---
Type: Standard
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md
Layer: L0
Constraint: '[!!] INTERFACE_STABILITY'
Membrane:
  Protocol: Standard_Contract_v1
  Interfaces:
  - name: lint
    hook: Z-Spore/engine/primordial_toolkit.py
    desc: 根据此标准执行格式化或规范检查。
  Constraints:
  - trigger: POST_WRITE
    action: audit_compliance
    desc: 产出物必须 100% 符合此标准细则。
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Spore/dna/R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md
Summary: 关于 R0-ACT-SYS-ST01-05_llm_interface_standard.md 的定义，主要涵盖 ---。
Tags:
- gene
- system-core
---

# 📐 05-语义 CPU 交互标准 (S-CPU Interface Specification)
## 0. 形式化摘要 ≝

```logic
DNA ≡ Axiom + Protocol + Standard
Evolution ≡ Mutation + Differentiation + Phagocytosis
Authority ≡ SELF
```



## 0. 核心接口 Schema ≝

所有上层调用 S-CPU 必须通过 `CognitiveBus` 暴露的以下原子操作：

```yaml
S-CPU_Interfaces:
  - name: "think"
    desc: "非结构化推理，返回决策或分析结果。"
    input: { prompt: "string", context: "list", schema: "optional_json_schema" }
  - name: "scribe"
    desc: "逻辑转录，将意图转化为物理代码或文档。"
    input: { intent: "string", constraints: "list" }
  - name: "distill"
    desc: "语义压缩，提取数据中的核心价值或规律。"
    input: { raw_data: "any", focus: "string" }
```

## 1. 附身模式下的能力暴露 (Possession Capability Exposure)

当系统处于“附身模式”时，框架通过 `System_Inventory` 向 Agent 暴露其物理肌肉。

### 1.1 资产发现 (Inventory Discovery)
系统启动时向 Agent 注册：
- **`Toolkit`**: 物理 I/O 与 拓扑管理能力。
- **`EnvResolver`**: 逻辑寻址能力。
- **`Task_Registry`**: 状态管理能力。

### 1.2 物理回调 (Physical Callbacks)
Agent 在“思考”后，可以通过特定的系统调用 (Syscalls) 触发物理变更。

## 2. 自身模式下的驱动标准 (Self Mode Execution)

### 2.1 适配器标准
系统必须通过 `Z-Microkernel/organs/llm_adapters/` 提供多种模型的适配能力（如 OpenAI, Claude, Local-Llama）。

### 2.2 负熵要求
自身模式的调用必须附加 `Entropy_Cost` 审计，确保 LLM 的 Token 消耗产出了足够的负熵（价值）。

---
*“接口即契约，协议即边界。”*
