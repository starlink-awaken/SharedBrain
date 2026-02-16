---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 📋 全局资产注册表 (Asset Registry)

**Maintained by**: @Worker-Kiro (Pre-Genesis) → @Keeper (Post-Genesis)

---

## 0. 说明

本文件是 Soul Interface §7.1 资产管辖表的**全局反向索引** — 从资产出发，查找负责人。

每个角色的 PROFILE 中维护自己的资产管辖表（正向：角色 → 资产），本文件维护反向索引（资产 → 角色）。两者必须保持同步。

**权限类型速查**：

| 代码  | 类型        | 说明             |
| :---- | :---------- | :--------------- |
| `OWN` | Owner       | 主要维护者       |
| `GRD` | Guardian    | 守护者，监控变更 |
| `OPR` | Operator    | 流程执行者       |
| `CTR` | Contributor | 贡献者，需审批   |
| `RDR` | Reader      | 只读访问         |

---

## 1. L0 天道层资产

| 资产                | Owner  | Guardian | Operator | Contributor | Reader      | 备注                       |
| :------------------ | :----- | :------- | :------- | :---------- | :---------- | :------------------------- |
| `L0/PRIME_AXIOM.md` | @Prime | @GM      | —        | —           | 所有角色    | M3 保护，仅 @Prime 可修改  |
| `L0/Worldview.md`   | @Prime | @GM      | —        | —           | 所有角色    | M3 保护                    |
| `L0/META_RULES.md`  | @Prime | @GM      | —        | —           | 所有角色    | 元规则，修改需完整 RFC     |
| `L0/EthicsLaw.md`   | @Prime | @GM      | —        | —           | 所有角色    | 伦理法律体系               |
| `L0/GenePool.md`    | @GM    | —        | —        | —           | @Sage, @CTO | M3 保护 (原始基因不可删除) |
| `L0/Incubator.md`   | @GM    | —        | —        | —           | @Sage       | READY，待首次孵化          |
| `L0/SamsaraPool.md` | @GM    | —        | —        | —           | @Sage       | READY，待首次回收          |

## 2. 标准与治理资产

| 资产                             | Owner                  | Guardian     | Operator                   | Contributor     | Reader   | 备注                                       |
| :------------------------------- | :--------------------- | :----------- | :------------------------- | :-------------- | :------- | :----------------------------------------- |
| `Standards/SoulInterface.md`     | @Keeper                | @GM          | —                          | @Builder (RFC)  | 所有角色 | L2 标准，版本化管理                        |
| `Standards/SessionContinuity.md` | @Keeper                | @GM          | —                          | @Builder (RFC)  | 所有角色 | 会话连续性标准                             |
| `Standards/MemoryManagement.md`  | @Keeper                | @GM          | —                          | @Builder (RFC)  | 所有角色 | 记忆管理标准                               |
| `Standards/DocumentStandard.md`  | @Keeper                | @GM          | —                          | @Builder (RFC)  | 所有角色 | 文档标准 v1.0                              |
| `Standards/GovernanceOps.md`     | @Keeper                | @GM + @Prime | —                          | @Builder (RFC)  | 所有角色 | 治理运营化标准 v1.0                        |
| `Standards/SystemLayering.md`    | @Keeper                | @GM          | @Worker-Kiro (Pre-Genesis) | @Builder (RFC)  | 所有角色 | 系统分层标准 v1.0 (保护环/版本号/重载协议) |
| `Standards/Retrospective.md`     | @Keeper                | @GM          | @Worker-Kiro (Pre-Genesis) | @Builder (RFC)  | 所有角色 | 复盘标准 v1.0 (触发条件/规模/流程/模板)    |
| `Protocols/C-Hive.md`            | @Keeper                | @GM          | @Worker-Kiro (Pre-Genesis) | @Builder (RFC)  | 所有角色 | Hive 通信协议 v1.0                         |
| `Protocols/README.md`            | @Worker-Kiro → @Keeper | @GM          | —                          | @Builder (RFC)  | 所有角色 | 协议索引入口                               |
| `Hive/Bulletin.md`               | @Worker-Kiro → @Keeper | —            | 所有 Agent (写入)          | —               | 所有角色 | 全局公告板                                 |
| `Hive/Inbox/`                    | 各角色自身             | —            | @Worker-Kiro (协调)        | —               | 目标角色 | 角色收件箱目录                             |
| `Hive/Archive/`                  | @Worker-Kiro → @Keeper | —            | —                          | —               | 所有角色 | 消息归档 (按 Sprint)                       |
| `Memories/Log/Violations/`       | @Keeper                | @GM          | —                          | 所有角色        | 所有角色 | 违规日志目录                               |
| `Constitution/Charter.md`        | @Prime                 | @GM          | —                          | @Builder (修宪) | 所有角色 | 宪法                                       |
| `Constitution/Amendments.md`     | @Keeper                | @GM          | @Builder                   | —               | 所有角色 | 修正案记录                                 |
| `Constitution/GOVERNANCE_INDEX.md` | @Prime               | @GM          | —                          | @Builder (修宪) | 所有角色 | 治理索引入口                               |

## 3. 角色 PROFILE 资产

| 资产                         | Owner          | Guardian     | Contributor            | 备注                                             |
| :--------------------------- | :------------- | :----------- | :--------------------- | :----------------------------------------------- |
| `Roles/GM/PROFILE.md`        | @Prime         | @GM (自校验) | —                      | 公理角色，仅 @Prime 可修改                       |
| `Roles/Avatar/PROFILE.md`    | @Prime         | @GM          | @Avatar (自身状态更新) | 公理角色                                         |
| `Roles/Builder/PROFILE.md`   | @Builder       | @GM          | —                      | Board 成员 (INC-001, Gene-Build)                 |
| `Roles/Devil/PROFILE.md`     | @Devil         | @GM          | —                      | Board 成员 (INC-002, Gene-Critique)              |
| `Roles/Sage/PROFILE.md`      | @Sage          | @GM          | —                      | Board 成员 (INC-003, Gene-Synthesize)            |
| `Roles/Keeper/PROFILE.md`    | @Keeper        | @GM          | —                      | Board 成员 (INC-004, Gene-Observe)               |
| `Roles/Workers/DISPATCH.md`  | @Worker-Kiro   | —            | 所有 Worker            | Pre-Genesis 调度                                 |
| `Roles/Workers/@Worker-*.md` | 各 Worker 自身 | —            | @Worker-Kiro (协调)    | Worker 身份文件 (17 Workers，含 @Worker-Generic) |

## 4. 系统运行资产

| 资产                                            | Owner                  | Guardian | Contributor                         | 备注                                       |
| :---------------------------------------------- | :--------------------- | :------- | :---------------------------------- | :----------------------------------------- |
| `SOUL.md`                                       | @Worker-Kiro → @Keeper | @GM      | —                                   | 系统入口，Pre-Genesis 由 @Worker-Kiro 维护 |
| `Memories/STATE/pre_genesis_state.md`           | @Worker-Kiro           | —        | 所有 Worker                         | 系统状态快照 (Pre-Genesis 临时)            |
| `Memories/STATE/system_state.md`                | @Worker-Kiro → @Keeper | @GM      | 所有 Worker                         | 系统状态快照 (RFC §3.6 正式版)             |
| `Memories/STATE/active_roles.md`                | @Worker-Kiro → @Keeper | @GM      | 所有 Worker                         | 活跃角色列表                               |
| `Memories/STATE/dashboard.md`                   | @Worker-Kiro → @Keeper | —        | —                                   | 系统仪表盘 (RFC §15.2)                     |
| `Systems/InterruptSystem.md`                    | @Keeper                | @GM      | @Worker-VSCode                      | 中断系统 (Rule-I)                          |
| `Agents/Implementation/Active/GLOBAL_TODO.md`   | @Worker-Kiro           | —        | 所有 Worker                         | 全局任务追踪                               |
| `Memories/Feedback/`                            | 各任务执行者           | @Keeper  | —                                   | 任务反馈文件                               |
| `Memories/Log/Dispatch/`                        | @Worker-Kiro           | —        | 所有 Worker                         | 调度决策日志                               |
| `Memories/Log/genesis_archive_lock_20260212.md` | @Keeper                | @GM      | @Worker-OpenCode (代 @Worker-Codex) | 0-A-8 创世归档锁定清单 (M3)                |
| `Systems/AssetRegistry.md`                      | @Worker-Kiro → @Keeper | @GM      | 所有角色                            | 本文件                                     |

## 5. 流程资产

| 流程                   | Owner                   | Operator     | 参与者                       | 备注                     |
| :--------------------- | :---------------------- | :----------- | :--------------------------- | :----------------------- |
| RFC 流程               | @Builder                | @Builder     | @Devil (审查), Board (投票)  | 待 Board 成立            |
| RFC 流转 (Hive)        | @Worker-Kiro → @Builder | @Worker-Kiro | 审议者 (各 Worker)           | C-Hive §5 标准化         |
| 角色孵化流程           | @GM                     | @GM          | @Sage (评估), @Keeper (记录) | 待 0-A-5                 |
| 角色生命周期管理       | @GM                     | @GM          | @Prime (销毁授权)            |                          |
| @GM Patrol 巡检        | @GM                     | @GM          | —                            | 自动执行                 |
| 任务调度 (Pre-Genesis) | @Worker-Kiro            | @Worker-Kiro | 所有 Worker                  | DISPATCH.md              |
| CXO 代理 (临时)        | @Avatar                 | @Avatar      | @Prime (授权)                | 直到对应 CXO 就位        |
| 影响传播 (Hive)        | 变更者                  | 变更者       | 依赖方 (各角色)              | C-Hive §4，最大深度 3 层 |

## 6. 文档与知识资产

| 资产                                    | Owner                   | Guardian | Contributor | 备注                                                                |
| :-------------------------------------- | :---------------------- | :------- | :---------- | :------------------------------------------------------------------ |
| `Context/RFC_Active/`                   | @Keeper                 | —        | @Builder    | 活跃 RFC                                                            |
| `Context/RFC_Active/README.md`          | @Worker-Kiro → @Keeper  | —        | —           | RFC 操作速查卡                                                      |
| `Context/README.md`                     | @Worker-Kiro → @Keeper  | —        | —           | Context 总入口                                                      |
| `Agents/Committee/Active/` + `Archive/` | @Worker-Kiro → @Builder | —        | 所有审议者  | RFC 审议反馈 (按 RFC 分组: Active/RFC*{缩写}/, Archive/RFC*{缩写}/) |
| `Report/`                               | 各报告作者              | —        | —           | 分析报告                                                            |
| `Memories/Knowledge/`                   | @Keeper                 | —        | 所有角色    | 知识沉淀                                                            |
| `Memories/Learnings/`                   | @Keeper                 | —        | 所有角色    | 经验教训                                                            |
| 根 `README.md`                          | @Worker-Kiro → @Keeper  | —        | —           | 项目入口                                                            |

---

## 7. 维护规则

| 规则          | 说明                                              |
| :------------ | :------------------------------------------------ |
| 同步义务      | 本文件必须与各角色 PROFILE 中的资产管辖表保持同步 |
| 新资产登记    | 创建新资产时，创建者必须在本文件中登记            |
| 所有权变更    | 角色退役/交接时，必须更新本文件中的 Owner         |
| 巡检校验      | @GM Patrol 巡检时校验本文件与各 PROFILE 的一致性  |
| Pre→Post 过渡 | 创世完成后，标注 `→` 的 Owner 需正式交接          |

---

## 📝 更新日志

| 日期       | 更新者           | 内容                                                                                                                                                                                 |
| :--------- | :--------------- | :----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-02-12 | @Worker-Kiro     | 初始创建，登记 L0/标准/角色/系统/流程/文档资产                                                                                                                                       |
| 2026-02-12 | @Worker-Kiro     | L0 GenePool/Incubator/SamsaraPool 状态更新为已创建                                                                                                                                   |
| 2026-02-12 | @Worker-Kiro     | 新增 6 Worker PROFILE 资产: @Worker-Copilot, @Worker-Trae, @Worker-TraeCN, @Worker-GeminiCLI, @Worker-CodeBuddy, @Worker-Crush                                                       |
| 2026-02-12 | @Worker-Kiro     | DISPATCH v2.0 迭代: @Worker-Gemini 删除并替换为 @Worker-Antigravity + 新增 @Worker-Cursor/@Worker-WebStorm (总计 16 Workers) + 平台类型分类 + Worker 分组                            |
| 2026-02-12 | @Worker-Kiro     | 新增: @Worker-Generic (通用代理) + Standards/DocumentStandard.md v1.0 + Memories/Log/Dispatch/ 调度日志目录 (总计 17 Workers)                                                        |
| 2026-02-12 | @Worker-Kiro     | 新增: Standards/GovernanceOps.md v1.0 (治理运营化标准) + Memories/Log/Violations/ 违规日志目录                                                                                       |
| 2026-02-12 | @Worker-Kiro     | 新增: Protocols/C-Hive.md v1.0 (Hive 通信协议) + Hive/Bulletin.md (公告板) + Hive/Inbox/ (收件箱) + Hive/Archive/ (归档) + RFC 流转/影响传播流程资产                                 |
| 2026-02-12 | @Worker-Kiro     | 新增: Context/RFC_Active/README.md (RFC 操作速查卡) + Agents/Committee/RFC_Feedback/ (RFC 反馈唯一存储位置登记)                                                                      |
| 2026-02-12 | @Worker-Kiro     | Committee 结构标准化: RFC_Feedback/ 重构为 Active/ + Archive/ (按 RFC 分组, 22 文件迁移) + INDEX.md + README.md + Templates/ — 依据 RFC_Committee_Structure_Standardization_20260212 |
| 2026-02-12 | @Worker-Kiro     | 新增: Standards/SystemLayering.md v1.0 (系统分层标准 — 保护环/版本号/重载协议)                                                                                                       |
| 2026-02-12 | @Worker-Kiro     | 新增: B.D.S.K. Board PROFILE 资产 — @Builder (INC-001), @Devil (INC-002), @Sage (INC-003), @Keeper (INC-004) — 创世协议 Step 5                                                       |
| 2026-02-12 | @Worker-OpenCode | Task 0-A-8 代执行归档: 新增 `Memories/Log/genesis_archive_lock_20260212.md` 并标记为 M3 锁定清单（代 @Worker-Codex 完成 @Keeper 创世归档子任务）                                     |
| 2026-02-12 | @Worker-Kiro     | 新增: `Standards/Retrospective.md` v1.0 (复盘标准) — Owner: @Keeper, Guardian: @GM, Pre-Genesis Operator: @Worker-Kiro                                                               |

---

_索引义务：新增资产或所有权变更时必须更新本文件。_
_"每一份资产都有主人，每一个主人都有责任。"_
