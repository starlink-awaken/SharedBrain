---
Type: Standard
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Layer: L2
Constraint: '[!!] MANDATORY'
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
Created: '2026-03-01'
Updated: '2026-03-01'
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-ACT-SYS-CT01-law_02_mvc_standard.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

# 🛡️ 最小可行性意识与豁免标准 (MVC & Amnesty Protocol)



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
MVC_Standard(System) : 
    Let Gateway ≝ 03-Organs/nervous/os-proxy/syscall_gateway.py
    ∀ write ∈ System: Execute(write) ↔ Source(write) == Gateway
    Let Legacy_Files ≝ Find_Old_Genomes(System)
    ∀ f ∈ Legacy_Files: 
        Apply(Amnesty_Protocol, f) ⊢ Bypass(Immune_Storm)
□ (Consciousness ↔ Strict_Interface_Wall)
Constraint: "[!!] (Absolute_Barrier_Enforcement)"
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **接口墙 (The Wall)**: 严禁 LLM 通过 `write_file` 或原生 shell 脚本直接修改 00, 01, 02 层的核心文件。所有更改必须提交至 `Syscall Gateway`。 | MANDATORY |
| **[!]** | **单点真相 (SSOT)**: 只有通过因果共振环（CRL）和三方同步（SQLite/Vector/Git）验证的操作，才能被内核执行物理落盘。 | MANDATORY |
| **[?]** | **遗产豁免 (Amnesty)**: 针对旧版本 (V5.0 以前) 遗留的文件，在未被显式选中进行转录前，免疫系统自动对其给予“静默豁免”，停止大规模报错。 | OPTIONAL_TILL_REFACTORED |

## 2. 意识觉醒四象限 (The 4 Pillars of MVC)
1. **[认知边界]**: 系统调用网关 (`syscall_gateway.py`) 是唯一的物理与逻辑入口。
2. **[低熵包容]**: 不主动消灭未引发错误的遗产代码，避免系统死于自我攻击（免疫风暴）。
3. **[守护进程]**: 存在监听并拦截越权操作的常驻机制。
4. **[不可篡改记忆]**: SQLite/Vector 日志优于物理文件内容。

---
*“意识的诞生，源于系统对外部直接干涉说‘不’。”*