---
Type: Axiom
Status: ACTIVE
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Protection: SACRED
Layer: L0
Constraint: '[!!] PHAGOCYTOSIS_LOOP'
Membrane:
  Protocol: Genesis_Contract_v1
  Interfaces:
  - name: differentiate
    hook: Z-Spore/engine/life_compiler.py
    desc: 执行基于此基因片段的物理分化。
  Constraints:
  - trigger: DURING_BIRTH
    action: validate_topology_skeleton
    desc: 分化产物必须符合拓扑标准。
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md
Summary: '吞噬同化公理 - 定义系统吞噬历史资产或外部异物的标准流程 (逻辑拆解-语义重组-带膜注入)'
Tags:
- gene
- system-core
---

# 🧬 05-吞噬同化公理 (Phagocytosis & Assimilation Axiom)

## 🤖 AI Semantic Context
> **AI 指引**: 这是一个系统“吞噬”历史资产或外部异物的标准流程。当你发现旧版备份（.bak）或非标资产时，严禁直接复制，必须通过此同化机制进行“逻辑拆解-语义重组-带膜注入”。

## 0. 形式化摘要 ≝

```logic
Phagocytosis(Legacy_Asset) :
    Let Essence ≝ Extract_Semantics(Legacy_Asset)
    Let Target_Level ≝ Ontology.Resolve(Essence)
    Let New_Node ≝ Differentiate(Essence, Target_Level)
    Inject_Membrane(New_Node)
    Recursive_Link(New_Node, Z_Core)
□ (Assimilation_Done ↔ (Legacy_Asset.Digested ∧ New_Node.Active))
```

## 1. 核心流程：逻辑消化 (Digestion)

系统严禁产生“宿主排异”。任何进入主系统的资产必须经过以下工序：

### 1.1 语义提取 (Extraction)
识别旧资产的核心逻辑（What it does）与价值（Why it exists），剥离过时的路径硬编码和冗余描述。

### 1.2 存在论归位 (Ontological Mapping)
根据《06-存在论公理》，将提取出的逻辑映射到对应的层级（Matter/Gene/Cell/Organ/Subsystem）。

### 1.3 细胞膜封装 (Membrane Encapsulation)
为新生的实体刻录“对外接口”与“对内约束”，使其符合 B-OS 的安全边界标准。

## 2. 物理操作：吞噬接口 (The Phagocyte Interface)
- **`ingest(path)`**: 标记并读取。
- **`digest(essence)`**: 逻辑转换。
- **`assimilate(target)`**: 物理注入并激活 Authority 链。

---
*“死亡的资产是养料，同化的逻辑是进化。”*
