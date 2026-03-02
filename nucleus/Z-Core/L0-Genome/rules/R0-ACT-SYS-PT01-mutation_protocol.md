---
Class: Gene
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Summary: 'Auto-distilled logic for R0-ACT-SYS-PT01-mutation_protocol.md via Shadow Reasoning.'
Tags:
- gene
- differentiated
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md

---

# 🧬 05-基因突变协议 (The Mutation Protocol)
## 0. 形式化摘要 ≝

```logic
Protocol ≡ Constraints + Implementation + Verification
Standard ≡ Interface + Contract + Validation
Authority ≡ nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-AX01-01_prime_axiom.md
```



## 🤖 AI Semantic Context
> **AI 指引**: 严禁直接修改 `Z-Spore/dna/` 下的任何文件。任何对系统根基因的修改必须遵循本协议定义的“四阶段流程”。如果你违反此流程，系统审计将判定你的操作非法。

## 1. 突变四阶段流程 (The Four-Phase Flow)

### 1.1 提案阶段 (Proposal)
- **动作**: 在 `Z-Spore/dna/` 创建一个新文件，文件名后缀带 `-PROPOSAL`。
- **要求**: 必须明确 `Reason` (修改动机) 和 `Impact` (预期影响范围)。

### 1.2 模拟验证阶段 (Shadow Testing)
- **动作**: 创建虚拟空间（如 `Shadow-BOS/`），将包含提案的 `Z-Spore` 复制进去。
- **执行**: 运行 `python3 Z-Spore/bootstrap.py`。
- **判准**: 必须实现 100% 的物理分化与点火成功。

### 1.3 主权签署阶段 (Ratification)
- **动作**: 将测试报告提交给 @Prime。
- **执行**: 必须获得来自 @Prime 意志的显式签署（通过 `declare_will` 接口）。

### 1.4 物理转录阶段 (Transcription)
- **动作**: 使用 `Toolkit.write_hifi_node` 将提案覆盖正式 DNA。
- **执行**: 归档旧版本，系统自增 Version。

## 2. 紧急制动机制 (The Kill Switch)
如果在转录后 3 个心跳周期内系统稳定性下降超过 0.2，`InquisitionEngine` 将强制执行基因回滚（Rollback）。

---
*“有序的突变是进化，无序的突变是毁灭。”*