---
Type: Standard
ID: GVM-031
Status: ACTIVE
Version: 1.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Created: '2026-02-26'
Layer: L2
Protection: SACRED
Membrane:
  Protocol: Constitutional_Contract_v1
  Interfaces:
  - name: query_rights
    desc: 查询 Agent 在此法框架下的权限边界。
  Constraints:
  - trigger: SENSITIVE_OP
    action: InquisitionEngine.check_authority
    desc: 敏感操作必须匹配宪法授权。
Class: Cell
Updated: '2026-03-01'
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_41_entropy_tagging_standard.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

# 🌀 SharedBrain 熵值触发标记标准 (Entropy-Triggered Tagging)
## 0. 形式化摘要 ≝

```logic
Archetype ≡ Template + Parameters + Instantiation
Interface ≡ Input + Output + State
Authority ≡ Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
```





## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

## 1. 目的 (Objective)
通过定义“高熵噪音”的自动识别与标记准则，实现认知的主动遗忘与带宽回收。本标准由系统根据 V5.2 运行态数据自发提炼而成。

## 2. 自动标记契约 (Automatic Tagging Criteria)
系统必须实时监控资产的“信噪比”，凡满足下列条件之一者，自动注入 `Memory: EPHEMERAL` 元数据。

### 2.1 引用匮乏 (Reference Drought)
- **定义**: 文件创建或最后一次修改后，经历 50 个系统脉冲（约 4 小时）未被 `synapse` 查询引用。
- **动作**: 判定为“边缘意识”，标记为易失。

### 2.2 写爆炸 (Write Flooding)
- **定义**: 在单个 `session_id` 生命周期内，文件被修改次数超过 15 次，且不具备 `Type: Knowledge` 声明。
- **场景**: 主要针对测试脚本、中间日志、临时状态文件。

### 2.3 伴生碎屑 (Derivative Artifacts)
- **定义**: 路径匹配 `**/*.db-*`、`**/*.tmp` 或其他衍生后缀的文件。
- **动作**: 默认标记为 `Type: ARTIFACT`。

## 3. 治理效应 (Governance Consequences)
被标记为 `EPHEMERAL` 或 `ARTIFACT` 的资产将受到以下限制：
1. **感知过滤**: `Synapse` 引擎停止对其进行 Embedding 计算，从语义内存中“剥离”。
2. **可视化降维**: 在 3D 引力场 Dashboard 中，此类节点质量（Mass）降为 0，不再产生引力链接。
3. **物理隔离**: `AMP` 协议有权将其移动至 `.runtime/quarantine/` 以保持根目录整洁。

## 4. 豁免权 (Exemptions)
- **Origin 核心**: 位于 `00-Soul/` 支柱下的所有文件永久豁免。
- **手动锁**: Frontmatter 中显式包含 `Status: CORE` 的文件豁免。

---
*"有智慧的生命知道如何遗忘，以保护其宝贵的思考带宽。"*

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
