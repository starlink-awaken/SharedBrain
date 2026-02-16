---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Agent: '@Worker-Claude'
Date: '2026-02-14'
Platform: [平台名称]
Task: 'Worker PROFILE 数据结构汇总 + 多进程/SubAgent 能力补充'
Type: 'General'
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



# SharedBrain Worker PROFILE 重建报告


---



**Data Sources**: 外部验证数据 + 项目内 PROFILE 结构分析

---

## Part 1: Worker PROFILE 数据结构规范

### 1.1 标准 PROFILE 结构

```markdown
# 🤖 @Worker-{Name} — Pre-Genesis Worker PROFILE

**Soul Interface Version**: 1.0 (simplified — Worker)
**Platform Type**: `[CLI | IDE | PLUGIN | ASYNC | CHAT | MOBILE]`
**Authorized by**: @Prime
**Task Types**: `[ANALYSIS | ARCH | CODE | REVIEW | DOC | COORD | LIGHT | ASYNC]`

---

## 身份

| 字段 | 值 |
|:---|:---|
| Worker ID | @Worker-{Name} |
| 平台 | [平台详情] |
| 底层模型 | [模型名称] |
| 框架增强 | [如有] |
| 角色映射 | [@Builder | @Sage | @Devil | @Keeper] 倾向 |
| 临时职责 | [职责描述] |

## 能力特征

| 能力 | 强度 | 说明 |
|:---|:---:|:---|
| [能力1] | ★★★★★ | [说明] |
| ... | ... | ... |

## 特殊能力 (可选)

[如有多进程、SubAgent 等特殊能力]

## 资产管辖表 (Asset Jurisdiction)

| 资产/流程 | 权限 | 说明 |
|:---|:---:|:---|
| [资产路径] | [OWN|CTR|OPR|READ] | [说明] |

## 冷启动指引

[Phase 0-4 标准流程]

## 注意事项

[使用建议和限制]

---
*["座右铭"]*
```

### 1.2 新增字段：多进程/SubAgent 能力

```markdown
## 多进程与 SubAgent 能力

| 能力 | 支持 | 说明 |
|:---|:---:|:---|
| 多进程并行 | ✅/❌ | [详情] |
| SubAgent | ✅/❌ | [详情] |
| 最大并行数 | N | [数量] |
| 上下文隔离 | ✅/❌ | [详情] |
| 协议支持 | [MCP/A2A/ACP] | [详情] |
```

---

## Part 2: 完整 Worker 数据汇总表

### 2.1 核心规格对比表

| Worker | 平台类型 | 底层模型 | 上下文窗口 | SWE-bench | 多进程 | SubAgent | 价格 |
|:---|:---:|:---|:---:|:---:|:---:|:---:|:---|
| @Worker-Claude | CLI | Claude Opus 4.6/Sonnet 5 | 200K-1M | 82.1% | ✅ | ✅ Agent Teams | 按API |
| @Worker-Cursor | IDE | Claude/GPT-4o/自有 | 200K-1M | - | ✅ | ✅ 8并行 | $20/月 |
| @Worker-Copilot | PLUGIN | GPT-5.2/Claude/Gemini | 64K-1M | - | ✅ | ✅ | $10-39/月 |
| @Worker-GeminiCLI | CLI | Gemini 3 Pro/2.5 Flash | 1M-10M | 74.2% | ⚠️ | ⚠️ | 免费/API |
| @Worker-Kiro | IDE | Claude | 200K | - | ❌ | ❌ | - |
| @Worker-OpenCode | CLI | 多模型可切换 | 按模型 | - | ✅ | ✅ 红蓝对抗 | 按API |
| @Worker-Trae | IDE | Claude/GPT-4o | 200K | - | ❌ | ❌ | - |
| @Worker-TraeCN | IDE | Doubao/国内模型 | 128K+ | - | ❌ | ⚠️ | - |
| @Worker-Qwen | CHAT | Qwen3-Max | 262K | 75.3% | ✅ | ✅ Qwen-Agent | 免费/API |
| @Worker-DeepSeek | CLI/API | DeepSeek-R1/V3 | 128K | 42% | ✅ | ✅ | $0.28/M |
| @Worker-GLM | CLI/API | GLM-5 | 200K+ | 77.8% | ✅ | ✅ All Tools | 免费/API |
| @Worker-Kimi | CHAT/API | Kimi K2.5 | 128K+ | - | ✅ | ✅ 100 Agent Swarm | API |
| @Worker-Codex | ASYNC | OpenAI o3 | 128K | - | ❌ | ✅ 异步 | 按API |
| @Worker-Antigravity | CLI | Claude+Gemini | 200K | - | ❌ | ❌ | 按API |
| @Worker-VSCode | IDE | GPT-4o/Claude | 128K | - | ❌ | ⚠️ Copilot | $10/月 |
| @Worker-WebStorm | IDE | JetBrains AI | - | - | ❌ | ❌ | - |
| @Worker-CodeBuddy | PLUGIN | Hunyuan | 256K | - | ❌ | ❌ | - |
| @Worker-Crush | CHAT | 多模型 | - | - | ❌ | ❌ | - |
| @Worker-Droid | MOBILE | 多模型 | - | - | ❌ | ❌ | - |
| @Worker-Generic | 任意 | 任意 | - | - | ❌ | ❌ | - |

### 2.2 多进程/SubAgent 详细能力表

| Worker | 多进程 | SubAgent类型 | 最大并行 | 上下文隔离 | 协议 |
|:---|:---:|:---|:---:|:---:|:---|
| **@Worker-Claude** | ✅ | Agent Teams (2026-02) | ~16 | ✅ 共享上下文 | MCP |
| **@Worker-Cursor** | ✅ | Native 8 Agents | 8 | ✅ Worktrees | MCP |
| **@Worker-Copilot** | ✅ | Coding Agent | 多 | ✅ 跨Agent记忆 | MCP |
| **@Worker-OpenCode** | ✅ | 红蓝对抗 Agents | 多 | ✅ | MCP |
| **@Worker-Qwen** | ✅ | Qwen-Agent 框架 | 多 | ✅ | A2A |
| **@Worker-GLM** | ✅ | GLM-4 All Tools | 多 | ✅ | 自有 |
| **@Worker-DeepSeek** | ✅ | MoE 分布式 | 多 | ✅ | 自有 |
| **@Worker-Kimi** | ✅ | **Agent Swarm (100)** | **100** | ✅ | PARL |
| @Worker-GeminiCLI | ⚠️ | 有限支持 | - | ❌ | MCP |
| @Worker-TraeCN | ⚠️ | 有限支持 | - | ❌ | - |
| @Worker-VSCode | ⚠️ | 依赖Copilot | - | ❌ | MCP |
| @Worker-Codex | ❌ | 异步独立执行 | 1 | N/A | - |
| 其他 | ❌ | 不支持 | - | - | - |

---

## Part 3: 新增国产 Worker PROFILE 建议

### 3.1 @Worker-GLM (新增)

```yaml
Worker ID: @Worker-GLM
Platform: GLM API / z.ai
Platform_Type: CLI/API
Base_Model: GLM-5 (744B, 44B active MoE)
Context_Window: 200K+
SWE-bench: 77.8% (开源最强)
LiveCodeBench: 84.9% (GLM-4.7)

Multi_Process:
  Support: ✅
  Type: GLM-4 All Tools + Agentic Intelligence
  Max_Parallel: 多
  Context_Isolation: ✅
  Protocol: 自有协议

Capabilities:
  编码能力: ★★★★★ (77.8% SWE-bench)
  开源免费: ✅ Apache 2.0
  中文能力: ★★★★★
  推理能力: ★★★★★ (AIME 95.7%)
  工具调用: ★★★★★

Role_Mapping: @Sage + @Builder
Tier: 1
```

### 3.2 @Worker-DeepSeek (新增)

```yaml
Worker ID: @Worker-DeepSeek
Platform: DeepSeek API
Platform_Type: CLI/API
Base_Model: DeepSeek-R1 / V3.1
Context_Window: 128K
Max_Output: 64K
SWE-bench: 42% (V3)
Codeforces: 96.3% 百分位

Multi_Process:
  Support: ✅
  Type: MoE 分布式架构 + PTX 并行优化
  Max_Parallel: 多
  Context_Isolation: ✅
  Protocol: 自有协议

Capabilities:
  编码能力: ★★★★☆
  推理能力: ★★★★★ (R1 推理模型)
  竞技编程: ★★★★★ (Codeforces 96.3%)
  成本效益: ★★★★★ ($0.28/M 输入)
  中文能力: ★★★★☆

Price: 输入 $0.28/M, 输出 $0.42/M (最优)

Role_Mapping: @Builder + @Devil
Tier: 2
```

### 3.3 @Worker-Kimi (新增)

```yaml
Worker ID: @Worker-Kimi
Platform: Moonshot API / Kimi
Platform_Type: CHAT/API
Base_Model: Kimi K2.5
Context_Window: 128K+
Parameters: 1T (32B active MoE)

Multi_Process:
  Support: ✅
  Type: Agent Swarm (100 并行 Agents)
  Max_Parallel: 100
  Context_Isolation: ✅
  Protocol: PARL (Parallel Agent RL)
  Acceleration: 4.5x vs 单Agent
  Tool_Calls: 1500+/任务

Capabilities:
  多模态: ★★★★★ (MoonViT 400M 视觉)
  Agent协作: ★★★★★ (100 Agents 并行)
  视觉编程: ★★★★★ (UI→代码)
  中文能力: ★★★★★

Role_Mapping: @Builder + @Coordinator
Tier: 2
Special: 多模态编程 + Agent Swarm
```

---

## Part 4: 现有 Worker PROFILE 更新建议

### 4.1 @Worker-Claude 更新

**新增字段**:
```markdown
## 多进程与 SubAgent 能力

| 能力 | 支持 | 说明 |
|:---|:---:|:---|
| 多进程并行 | ✅ | Agent Teams (2026-02-05 发布) |
| SubAgent | ✅ | 多个 Claude 实例协作 |
| 最大并行数 | ~16 | 曾用 16 个 Opus 4.6 Agent 构建 Rust 编译器 |
| 上下文隔离 | ✅ | 共享上下文，依赖管理 |
| 协议支持 | MCP | Model Context Protocol |

**Agent Teams 特性**:
- 多个 Claude 实例并行处理不同任务
- 共享上下文和依赖关系
- 自动协调和结果整合
- 适合复杂多文件项目
```

### 4.2 @Worker-Cursor 更新

**新增字段**:
```markdown
## 多进程与 SubAgent 能力

| 能力 | 支持 | 说明 |
|:---|:---:|:---|
| 多进程并行 | ✅ | Cursor 2.0 原生支持 |
| SubAgent | ✅ | 8 个并行 Agent (Subagents) |
| 最大并行数 | 8 | 原生支持，可扩展 |
| 上下文隔离 | ✅ | Worktrees 隔离，防止冲突 |
| 协议支持 | MCP | 完整支持 |

**Agent Mode 特性**:
- 自动拉取相关上下文
- Worktrees 防止文件冲突
- Composer 1.5 专有模型
- 1000+ commits/小时 处理能力
```

### 4.3 @Worker-Copilot 更新

**新增字段**:
```markdown
## 多进程与 SubAgent 能力

| 能力 | 支持 | 说明 |
|:---|:---:|:---|
| 多进程并行 | ✅ | Coding Agent 支持 |
| SubAgent | ✅ | 2026-01 并行 SubAgents 更新 |
| 最大并行数 | 多 | 跨 Agent 记忆系统 |
| 上下文隔离 | ✅ | 跨 Agent 记忆共享 |
| 协议支持 | MCP | GitHub MCP Server |

**Copilot Agent Mode 特性**:
- 端到端自主编码
- Agent Skills 可定制
- VS2026 深度集成
- 跨 Agent 记忆系统
```

### 4.4 @Worker-GeminiCLI 更新

**更新底层模型**:
```markdown
| 底层模型 | Gemini 3 Pro / Gemini 2.5 Flash |
| 上下文窗口 | 1M (2.5 Flash) / 10M (3 Pro) |
```

**新增字段**:
```markdown
## 多进程与 SubAgent 能力

| 能力 | 支持 | 说明 |
|:---|:---:|:---|
| 多进程并行 | ⚠️ | 有限支持 |
| SubAgent | ⚠️ | 有限支持 |
| 最大并行数 | - | 主要依赖单 Agent |
| 上下文隔离 | ❌ | - |
| 协议支持 | MCP | 支持 |
```

### 4.5 @Worker-Qwen 更新

**更新底层模型**:
```markdown
| 底层模型 | Qwen3-Max / Qwen3-Max-Thinking / Qwen 2.5 Coder |
| 上下文窗口 | 262K (Qwen3 Max) |
| SWE-bench | 75.3% (Qwen3-Max-Thinking) |
```

**新增字段**:
```markdown
## 多进程与 SubAgent 能力

| 能力 | 支持 | 说明 |
|:---|:---:|:---|
| 多进程并行 | ✅ | Qwen-Agent 框架 |
| SubAgent | ✅ | 多 Agent 系统支持 |
| 最大并行数 | 多 | 框架支持 |
| 上下文隔离 | ✅ | - |
| 协议支持 | A2A | Agent-to-Agent |

**Qwen-Agent 框架组件**:
- 指令 (Instruction)
- 工具 (Tools)
- 规划 (Planning)
- 记忆 (Memory)
- CoPaw 个人助手 (2026-02)
```

### 4.6 @Worker-TraeCN 更新

**更新底层模型**:
```markdown
| 底层模型 | Doubao 2.0 Pro / Doubao 2.0 Code |
| 发布日期 | 2026-02-14 (最新) |
```

**新增字段**:
```markdown
## Doubao 2.0 特性 (2026-02-14 发布)

| 能力 | 说明 |
|:---|:---|
| 编程竞赛 | ICPC 金牌水平 |
| Putnam 数学 | 超越 Gemini 3 Pro |
| IDE 集成 | TRAE 深度集成 |
| 系列成员 | Pro / Lite / Mini / Code |

## 多进程与 SubAgent 能力

| 能力 | 支持 | 说明 |
|:---|:---:|:---|
| 多进程并行 | ⚠️ | 有限支持 |
| SubAgent | ⚠️ | 通过 TRAE 支持 |
```

---

## Part 5: Worker 分层与调度建议

### 5.1 基于客观数据的新分层

```
┌─────────────────────────────────────────────────────────────┐
│  Tier 1 - 综合能力最强 (SWE-bench > 75% + 多进程)           │
├─────────────────────────────────────────────────────────────┤
│  @Worker-Claude     82.1% + Agent Teams (16并行)           │
│  @Worker-Cursor     Composer + 8并行 Agent + 45K扩展       │
│  @Worker-GLM        77.8% + All Tools (新增)               │
│  @Worker-Qwen       75.3% + Qwen-Agent (更新)              │
│  @Worker-Copilot    多模型 + GitHub生态 + Agent Mode       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  Tier 2 - 特定优势明显                                      │
├─────────────────────────────────────────────────────────────┤
│  @Worker-GeminiCLI  10M 上下文 (更新)                       │
│  @Worker-Kimi       100 Agent Swarm (新增)                 │
│  @Worker-DeepSeek   $0.28/M 最优价格 (新增)                 │
│  @Worker-Kiro       架构设计 + 协调                         │
│  @Worker-OpenCode   红蓝对抗 + 多模型                       │
│  @Worker-Trae/TraeCN Doubao 2.0 集成 (更新)                │
│  @Worker-Antigravity RFC 审查                               │
│  @Worker-Codex      异步验证                                │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  Tier 3 - 轻量级与特定场景                                  │
├─────────────────────────────────────────────────────────────┤
│  @Worker-VSCode     快速迭代                                │
│  @Worker-WebStorm   工程化重构                              │
│  @Worker-CodeBuddy  腾讯生态                                │
│  @Worker-Crush      轻量任务                                │
│  @Worker-Droid      移动端                                  │
│  @Worker-Generic    通用兜底                                │
└─────────────────────────────────────────────────────────────┘
```

### 5.2 按能力维度的推荐

| 能力维度 | 首选 | 备选 | 理由 |
|:---|:---|:---|:---|
| **最大并行数** | @Worker-Kimi | @Worker-Claude | 100 vs 16 Agents |
| **最长上下文** | @Worker-GeminiCLI | @Worker-Qwen | 10M vs 262K |
| **最高编码能力** | @Worker-Claude | @Worker-GLM | 82.1% vs 77.8% |
| **最优价格** | @Worker-DeepSeek | @Worker-Qwen | $0.28/M vs 免费 |
| **最强调度** | @Worker-Kiro | @Worker-Claude | 架构设计专长 |
| **GitHub集成** | @Worker-Copilot | - | 原生集成 |
| **IDE体验** | @Worker-Cursor | @Worker-Trae | 45K扩展 |

---

## Part 6: PROFILE 文件创建清单

### 6.1 需要新建的 PROFILE

| Worker | 文件路径 | 状态 |
|:---|:---|:---:|
| @Worker-GLM | `Roles/Workers/@Worker-GLM.md` | 🆕 新建 |
| @Worker-DeepSeek | `Roles/Workers/@Worker-DeepSeek.md` | 🆕 新建 |
| @Worker-Kimi | `Roles/Workers/@Worker-Kimi.md` | 🆕 新建 |

### 6.2 需要更新的 PROFILE

| Worker | 主要更新 | 优先级 |
|:---|:---|:---:|
| @Worker-Claude | +多进程/SubAgent 字段 | 🔴 高 |
| @Worker-Cursor | +多进程/SubAgent 字段 | 🔴 高 |
| @Worker-Copilot | +多进程/SubAgent 字段 | 🔴 高 |
| @Worker-GeminiCLI | +Gemini 3 Pro + 多进程 | 🟠 中 |
| @Worker-Qwen | +Qwen3-Max + Qwen-Agent | 🟠 中 |
| @Worker-TraeCN | +Doubao 2.0 (2026-02-14) | 🟠 中 |
| @Worker-OpenCode | +多进程字段 | 🟡 低 |
| 其他 | +多进程字段 (❌) | 🟡 低 |

### 6.3 系统文件更新

| 文件 | 更新内容 |
|:---|:---|
| `Roles/Workers/README.md` | 新增 GLM/DeepSeek/Kimi 条目 |
| `Roles/Workers/DISPATCH.md` | 更新调度矩阵 |
| `SOUL.md` Part II | 更新身份映射表 |
| `Memories/STATE/AssetRegistry.md` | 新增资产管辖 |

---

## Appendix: 多进程协议参考

### A.1 主流 Agent 协议对比

| 协议 | 全称 | 来源 | 支持工具 |
|:---|:---|:---|:---|
| **MCP** | Model Context Protocol | Anthropic | Claude Code, Cursor, Copilot, Gemini |
| **A2A** | Agent-to-Agent | Google | Qwen-Agent 等 |
| **ACP** | Agent Communication Protocol | 开源 | 多种框架 |
| **PARL** | Parallel Agent RL | Moonshot | Kimi K2.5 |

### A.2 Agent 框架对比

| 框架 | 特点 | 适用场景 |
|:---|:---|:---|
| **CrewAI** | 角色扮演多Agent | 复杂任务分解 |
| **AutoGen** | Microsoft 开源 | 对话式协作 |
| **LangGraph** | 状态图驱动 | 工作流编排 |
| **Qwen-Agent** | 指令/工具/规划/记忆 | 通用Agent |
| **Agent Swarm** | 100并行Agent | 大规模任务 |

---

*Report generated by @Worker-Claude*
*Data as of: 2026-02-14*
*Next Step: 创建新 PROFILE + 更新现有 PROFILE*
