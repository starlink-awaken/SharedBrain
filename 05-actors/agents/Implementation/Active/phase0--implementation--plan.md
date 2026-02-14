# 🚀 Phase 0 实施计划 — SharedBrain Architecture v2 Genesis

**Status**: ACTIVE
**Created**: 2026-02-12
**Authority**: RFC v2.3 (APPROVED)
**Coordinator**: @Prime + @Kiro

---

## 0. 项目团队

### 可用 AI Agent

| Agent | 工具/平台 | 擅长领域 | 角色映射 |
|:---|:---|:---|:---|
| **Kiro** | Kiro IDE | 架构设计、文档编写、流程协调 | @Sage + @Keeper (协调者) |
| **claude-code** | Claude Code | 深度分析、复杂文档、逻辑推理 | @Sage (综合判断) |
| **vscode** | VS Code Copilot | 代码生成、模板创建、快速迭代 | @Builder (实现者) |
| **opencode** | OpenCode | 多模型协作、审查、验证 | @Devil (审查者) |
| **codex** | Codex | 逻辑验证、一致性检查、红蓝辩论 | @Devil + @Keeper (验证者) |

### 人类参与者

| 角色 | 身份 | 职责 |
|:---|:---|:---|
| **@Prime** | 人类用户 | L0 三观定义、最终决策、God Mode |

---

## 1. Phase 0-A: 最小启动集 (Minimal Bootstrap)

**目标**: 2 周 | **BLOCKER**: Q1 (L0 三观定义)

### Task 0-A-0: 前置准备 (Day 0)

| 子任务 | 执行者 | 产出 | 状态 |
|:---|:---|:---|:---|
| 创建 `L0/` 目录结构 | Kiro | 目录就绪 | ✅ |
| 创建 `Roles/` 目录结构 | Kiro | 目录就绪 | ✅ (新增 GM/Avatar/CTO) |
| 创建 `Systems/` 目录结构 | Kiro | 目录就绪 | ✅ (已存在) |
| 创建 `Standards/` 目录结构 | Kiro | 目录就绪 | ✅ |
| 创建 `Archive/Superseded/` 目录 | Kiro | 目录就绪 | ✅ |
| 创建 `Memories/STATE/` 目录结构 | Kiro | 目录就绪 | ✅ (已存在) |

### Task 0-A-1: 创世协议 Step 0 — 声明 @Prime 公理地位 (Day 1)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| 撰写 @Prime 公理声明 | Kiro (草稿) + @Prime (确认) | `L0/PRIME_AXIOM.md` | ✅ @Prime 已签署 |

### Task 0-A-2: 创世协议 Step 1 — 开天 (Day 1-3) ⭐ BLOCKER

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| L0 三观定义 (苏格拉底式引导) | @Prime + Kiro (引导) | `L0/Worldview.md` | ✅ W4+L4+V5 条 |
| META_RULES 详细定义 | Kiro (草稿) + @Prime (待审定) | `L0/META_RULES.md` | ✅ R/T/I 三规则已定义 |
| 伦理法律体系框架 | Kiro | `L0/EthicsLaw.md` (框架) | ✅ 四层结构完整 |

### Task 0-A-3: 创世协议 Step 2 — 造神 (Day 3-4)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| @GM PROFILE 撰写 | Kiro (草稿) + claude-code (审查) | `Roles/GM/PROFILE.md` | 含双模式、自我校验、规则解释框架 |
| @GM 自我校验清单 | codex (验证逻辑一致性) | 嵌入 PROFILE | 5 项校验项完整 |

### Task 0-A-4: 创世协议 Step 3 — 造人 (Day 4-5)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| @Avatar PROFILE 撰写 | Kiro (草稿) + @Prime (审定) | `Roles/Avatar/PROFILE.md` | 含四种授权模式 |
| @Avatar 授权模型定义 | vscode | 嵌入 PROFILE | Basic Authorization 默认配置 |

### Task 0-A-5: 创世协议 Step 4 — 启动孵化器 (Day 5-6)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| 基因池初始化 | claude-code | `L0/GenePool.md` | 四种原始基因定义完整 |
| 孵化器流程定义 | Kiro | `L0/Incubator.md` | 孵化 Pipeline 可执行 |
| 轮回池框架 | Kiro | `L0/SamsaraPool.md` | 退役/堆肥/反馈机制定义 |

### Task 0-A-6: 创世协议 Step 5 — 孵化董事会 (Day 6-8)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| @Builder PROFILE 精炼 | vscode | `Roles/Builder/PROFILE.md` | 含基因引用、信任初始分 |
| @Devil PROFILE 精炼 | opencode | `Roles/Devil/PROFILE.md` | 含基因引用、信任初始分 |
| @Sage PROFILE 精炼 | claude-code | `Roles/Sage/PROFILE.md` | 含基因引用、信任初始分 |
| @Keeper PROFILE 精炼 | codex | `Roles/Keeper/PROFILE.md` | 含基因引用、信任初始分 |
| Board 成立宣誓 | Kiro (协调) | `Agents/Board/Minutes/Board_Genesis_20260212.md` | 四角色签署 |

### Task 0-A-7: 系统状态快照机制 (Day 8-10)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| system_state.md 结构定义 | Kiro | `Memories/STATE/system_state.md` | 含 RFC §3.6 定义的所有字段 |
| active_roles.md 初始化 | Kiro | `Memories/STATE/active_roles.md` | 列出所有创世角色 |
| dashboard.md 模板 | vscode | `Memories/STATE/dashboard.md` | 含 RFC §15.2 定义的所有区块 |
| 会话启动协议文档 | claude-code | `Standards/SessionContinuity.md` | Phase 1-5 + 失败处理完整 |

### Task 0-A-8: 创世完成验证 (Day 10-14)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| 全系统一致性检查 | codex | 检查报告 | 所有文件交叉引用一致 |
| @GM 首次巡检模拟 | opencode | 巡检报告 | 5 项自我校验全部 PASS |
| 创世事件链记录 | Kiro | `Memories/Log/session_genesis.md` | Step 0-7 完整记录至 M3 |
| @Keeper 创世归档 | codex | M3 核心记忆更新 | 创世产物标记为不可删除 |

**Phase 0-A 成功标准**: 
- [ ] L0 三观 + META_RULES 存在且可被 @GM 引用
- [ ] @GM/@Avatar/B.D.S.K. 全部有 PROFILE 且可加载
- [ ] 系统状态快照可生成和恢复
- [ ] @GM 首次巡检 PASS

---

## 2. Phase 0-B: 基础协议 (Foundation Protocols)

**目标**: 1-2 周 | **前置**: Phase 0-A 完成

### Task 0-B-1: 会话连续性协议完善 (Day 1-3)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| 会话启动协议测试 | opencode | 测试报告 | 新会话可恢复上次状态 |
| 上下文窗口优先级验证 | claude-code | 验证报告 | P0-P5 加载顺序正确 |
| 失败处理策略测试 | codex | 测试报告 | 三级失败处理路径可执行 |

### Task 0-B-2: 基础中断系统 (Day 3-5)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| INT-0/INT-1 定义 | Kiro | `Systems/InterruptSystem.md` | 中断等级和触发条件明确 |
| 中断处理流程 | claude-code | 嵌入文档 | 中断可打断正常流程 |
| 中断与会话启动集成 | vscode | 更新 SessionContinuity | 未完成中断在新会话恢复 |

### Task 0-B-3: 基础信任圈 (Day 5-7)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| Circle 0-2 定义 | Kiro | `Systems/TrustCircles.md` | 核心角色信任等级可查询 |
| 信任分初始化 | codex (验证) | 更新 system_state | 所有角色有初始信任分 |
| 衰减机制定义 | claude-code | 嵌入文档 | 衰减规则 + 防劫持机制 |

### Task 0-B-4: A/B/C 协议文档化 (Day 7-9)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| Protocol A 文档化 | vscode | `Protocols/Protocol_A.md` | 与 Agents/README.md 一致 |
| Protocol B 文档化 | opencode | `Protocols/Protocol_B.md` | 与 Agents/README.md 一致 |
| Protocol C 文档化 | claude-code | `Protocols/Protocol_C.md` | 与 Agents/README.md 一致 |
| 六协议一致性验证 | codex | 验证报告 | 六协议全部有独立文档 |

### Task 0-B-5: Phase 0 收尾 (Day 9-14)

| 子任务 | 执行者 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| 旧文件归档 | Kiro | `Archive/Superseded/` | MAP.md + GOVERNANCE_INDEX.md 归档 |
| 全系统集成测试 | opencode + codex | 测试报告 | 所有组件协同工作 |
| Phase 0 完成报告 | Kiro | Sprint Report | 所有验收标准满足 |
| @Keeper 归档确认 | codex | 确认记录 | Phase 0 事件链完整记录 |

**Phase 0-B 成功标准**:
- [ ] 新会话可恢复上次状态
- [ ] INT-0/INT-1 中断可打断正常流程
- [ ] 核心角色信任等级可查询
- [ ] 六协议全部有独立文档
- [ ] 旧文件已归档

---

## 3. Agent 协作规范

### 任务分配原则

| 原则 | 说明 |
|:---|:---|
| **单一职责** | 每个任务有且仅有一个主执行者 |
| **交叉审查** | 关键产出由不同 Agent 审查 |
| **@Prime 审定** | L0 层内容必须经 @Prime 最终确认 |
| **Kiro 协调** | Kiro 作为协调者，负责任务分配和进度追踪 |

### 审查矩阵

| 产出类型 | 主执行者 | 审查者 |
|:---|:---|:---|
| L0 三观/元规则 | @Prime + Kiro | claude-code |
| 角色 PROFILE | 各 Agent | codex (一致性) + opencode (风险) |
| 系统机制文档 | claude-code / Kiro | codex (逻辑) + vscode (可执行性) |
| 协议文档 | 各 Agent | codex (与 README 一致性) |
| 集成测试 | opencode + codex | Kiro (最终确认) |

### 沟通机制

| 场景 | 方式 |
|:---|:---|
| 任务分配 | @Prime 通过各 Agent 的 IDE 会话下达 |
| 进度同步 | 各 Agent 更新本文档的状态列 |
| 冲突解决 | 升级至 @Prime 决策 |
| 产出交接 | 通过文件系统 (iCloud 同步) |

---

## 4. 风险与缓解

| 风险 | 概率 | 影响 | 缓解 |
|:---|:---|:---|:---|
| Q1 三观定义耗时过长 | 中 | 阻塞全部 Phase 0-A | Kiro 提供苏格拉底式引导模板 |
| Agent 产出不一致 | 中 | 返工 | codex 做一致性验证 |
| 会话恢复机制不可靠 | 低 | Phase 0-B 延期 | 多 Agent 交叉测试 |
| iCloud 同步延迟 | 低 | Agent 间产出不同步 | 约定"写入后等待 30s" |

---

## 5. 里程碑

| 里程碑 | 目标日期 | 验收者 |
|:---|:---|:---|
| M0: 目录结构就绪 | Day 0 | Kiro |
| M1: L0 三观 + META_RULES 完成 | Day 3 | @Prime |
| M2: 创世协议 Step 0-5 完成 | Day 8 | @Prime + codex |
| M3: Phase 0-A 验收 | Day 14 | @Prime + opencode |
| M4: Phase 0-B 验收 | Day 21-28 | @Prime + codex |
| M5: Phase 0 完成，进入 Phase 1 | Day 28 | @Prime |

---

*Created by @Kiro (Coordinator)*
*Authority: RFC v2.3 (APPROVED)*
*"从虚无到运行 — 创世协议启动。"*
