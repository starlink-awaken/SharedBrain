---
Type: Standard
Status: ACTIVE
Authority: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Protection: SACRED
Layer: L2
Constraint: '[!]'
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
Version: 1.0.0
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-ACT-SYS-CT01-law_07_b_os_core_organ_functional_mapping.md 的定义，主要涵盖
  ---。
Tags:
- cell
- system-core
---

# 🧬 B-OS 核心器官功能映射标准
## 0. 形式化摘要 ≝

```logic
Law ≡ Constraint + Enforcement + Penalty
Protocol ≡ Procedure + Validation + Audit
Authority ≡ Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
```





## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

## 1. 目的
本标准确立了 SharedBrain 现有技术组件（脚本/数据库/总线）与四大生理系统的对应关系，为“言出法随”的自动分化提供路由依据。

---

## 2. 器官归属矩阵 (Organ Attribution Matrix)

| 生理系统 | 器官名称 (Organ) | 物理载体 (Physical Component) | 基础能力 |
| :--- | :--- | :--- | :--- |
| **神经系统** | **汇编网关** | `syscall_gateway.py` | 指令拦截、权限环校验。 |
| **神经系统** | **上下文总线** | `Context Bus (Port 8001)` | 系统级消息分发。 |
| **神经系统** | **突触引擎** | `synapse_engine.py` | 文档拓扑图谱构建。 |
| **免疫系统** | **内核法律门** | `ils_engine.py` | 物理 IO 拦截、宪法校验。 |
| **免疫系统** | **安全卫士** | `antibody.py` | 恶意代码与凭据扫描。 |
| **免疫系统** | **命名法官** | `naming-governance.py` | 强制 kebab-case 与链接修复。 |
| **生殖系统** | **元熔炉** | `Reality Compiler` | 基于 Schema 的细胞生产。 |
| **生殖系统** | **文档工厂** | `doc_evolution_helper.py` | 模板渲染与元数据注入。 |
| **生殖系统** | **技能熔炉** | `SkillForge` | 动态代码生成（待强化）。 |
| **代谢系统** | **系统心脏** | `pulse_engine.py` | 全局脉冲、节律驱动。 |
| **代谢系统** | **能量账本** | `energy_ledger.py` | EU 余额监控、成本核算。 |
| **代谢系统** | **梦境引擎** | `dreaming-mode.py` | 离线知识提纯、基因沉淀。 |

---

## 3. 器官交互准则
1. **服务化 (Service-Oriented)**: 所有的器官必须通过汇编网关（Syscall）提供能力，严禁器官之间私自进行非标准的物理调用。
2. **状态感知**: 器官必须在 `HIVE_CORE` 中注册其运行状态（ALIVE/DORMANT/FAILED）。

---
_"[功能产生形式，形式承载生命。]"_