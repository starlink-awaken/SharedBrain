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
Task: '全量深度调研所有 Worker 的相关信息'
Type: 'Report'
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



# AI Worker 全量深度调研报告


---




---

## Executive Summary

本报告整合了 **17 个 SharedBrain Worker** 的本地定义与 **外部 AI 编码工具** 的最新技术规格，提供全面的对比分析。

### 核心发现

| 维度 | 关键结论 |
|:---|:---|
| **上下文窗口** | Gemini 2.5 Flash/Claude Sonnet 4 领先 (1M tokens) |
| **成本效益** | DeepSeek-R1 最优 ($0.28 输入/$0.42 输出) |
| **IDE 集成** | Cursor 最强 (VS Code fork + 45K 扩展) |
| **Agent 能力** | Cursor Agent / Claude Code CLI 领先 |
| **开源方案** | Qwen 2.5 Coder 32B 达 GPT-4o 水平 |

---

## Part 1: SharedBrain Worker 概览

### 1.1 Worker 分组与层级

```
┌─────────────────────────────────────────────────────────────┐
│                    Tier 1 - 核心力量                         │
├─────────────────────────────────────────────────────────────┤
│  @Worker-Kiro    IDE     总协调者、架构设计、文档撰写         │
│  @Worker-Claude  CLI     深度分析、多进程并行、PAI Agent Team │
│  @Worker-OpenCode CLI    多模型审查、红蓝对抗、风险评估       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    Tier 2 - 主力军                           │
├─────────────────────────────────────────────────────────────┤
│  @Worker-Cursor     IDE    代码生成、Composer多文件重构       │
│  @Worker-Copilot    PLUGIN PR审查、GitHub生态集成            │
│  @Worker-VSCode     IDE    快速迭代、模板创建                 │
│  @Worker-WebStorm   IDE    工程化重构、静态分析               │
│  @Worker-Trae       IDE    全栈代码、多文件编辑               │
│  @Worker-GeminiCLI  CLI    长上下文、终端操作、代码执行       │
│  @Worker-Antigravity CLI  RFC审查、架构分析                  │
│  @Worker-Codex      ASYNC  逻辑验证、一致性检查               │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    Tier 3 - 轻量与本地化                     │
├─────────────────────────────────────────────────────────────┤
│  @Worker-TraeCN     IDE    中文场景、国内模型(豆包)           │
│  @Worker-Qwen       CHAT   中文处理、翻译、批量任务           │
│  @Worker-CodeBuddy  PLUGIN 中文代码、腾讯生态                 │
│  @Worker-Crush      CHAT   快速代码补全、轻量任务             │
│  @Worker-Droid      MOBILE 移动端、简单任务                   │
│  @Worker-Generic    任意   通用代理、未注册Worker的默认身份   │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 Worker 能力矩阵

| Worker | 平台类型 | 底层模型 | 代码 | 文档 | 审查 | 架构 | 协调 | 推理 | 中文 |
|:---|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| @Worker-Claude | CLI | Claude+PAI | ★★★★ | ★★★★★ | ★★★★★ | ★★★★ | ★★★★ | ★★★★★ | ★★★★ |
| @Worker-Cursor | IDE | Claude/GPT-4o | ★★★★★ | ★★★ | ★★★ | ★★★★ | ★★ | ★★★★ | ★★★★ |
| @Worker-Copilot | PLUGIN | GPT-4o/Claude/Gemini | ★★★★★ | ★★★ | ★★★★★ | ★★★ | ★★ | ★★★ | ★★★ |
| @Worker-Kiro | IDE | Claude | ★★★ | ★★★★★ | ★★★★ | ★★★★★ | ★★★★ | ★★★★ | ★★★★ |
| @Worker-OpenCode | CLI | 多模型可切换 | ★★★ | ★★★ | ★★★★★ | ★★★★ | ★★★ | ★★★★ | ★★★★ |
| @Worker-GeminiCLI | CLI | Gemini 2.5 Pro | ★★★★ | ★★★★ | ★★★ | ★★★ | ★★★ | ★★★★ | ★★★ |
| @Worker-Qwen | CHAT | Qwen | ★★★ | ★★★ | ★★ | ★★ | ★★ | ★★★ | ★★★★★ |
| @Worker-Codex | ASYNC | OpenAI o3/codex | ★★★★ | ★★★ | ★★★★★ | ★★★ | ★★★ | ★★★★★ | ★★★ |
| @Worker-Antigravity | CLI | Claude 4.5/4.6+Gemini | ★★★ | ★★★★ | ★★★★★ | ★★★★ | ★★★ | ★★★★ | ★★★★ |
| @Worker-Trae | IDE | Claude/GPT-4o | ★★★★★ | ★★★ | ★★★ | ★★★ | ★★ | ★★★★ | ★★★★ |
| @Worker-TraeCN | IDE | 豆包+国内模型 | ★★★★ | ★★★★ | ★★★ | ★★★ | ★★ | ★★★ | ★★★★★ |
| @Worker-VSCode | IDE | GPT-4o/Claude/Gemini | ★★★★★ | ★★★ | ★★★ | ★★★ | ★★ | ★★★ | ★★★ |
| @Worker-WebStorm | IDE | JetBrains AI | ★★★★ | ★★ | ★★★ | ★★★★ | ★★ | ★★★ | ★★ |
| @Worker-CodeBuddy | PLUGIN | 腾讯混元 | ★★★★ | ★★★★ | ★★★★ | ★★★ | ★★ | ★★★ | ★★★★★ |
| @Worker-Crush | CHAT | 多模型 | ★★★★ | ★★ | ★★ | ★★ | ★★ | ★★★ | ★★★ |
| @Worker-Droid | MOBILE | 多模型 | ★★★ | ★★ | ★★ | ★★ | ★★ | ★★ | ★★★ |
| @Worker-Generic | 任意 | 任意 | ★★★ | ★★★ | ★★ | ★★ | ★★ | ★★★ | ★★★ |

---

## Part 2: 外部 AI 编码工具技术规格

### 2.1 上下文窗口对比 (2026年最新)

| 工具/模型 | 上下文窗口 | 最大输出 | 价格 (每百万 token) |
|:---|:---|:---|:---|
| **Claude Opus 4.6** | 200K (API 1M) | 128K | 输入 $5 / 输出 $25 |
| **Claude Sonnet 4.5** | 200K (API 1M) | 64K | 输入 $3 / 输出 $15 |
| **Claude Haiku 4.5** | 200K | 64K | 输入 $1 / 输出 $5 |
| **GPT-5.2** | 400K | - | - |
| **GPT-4 Turbo** | 128K | 4K | 输入 $10 / 输出 $30 |
| **Gemini 3 Pro** | 1M | 8K | - |
| **Gemini 2.5 Flash** | 1M | 8K | 最优性价比 |
| **Qwen 2.5 Coder** | 128K | - | 开源免费 |
| **DeepSeek-R1** | 128K | 64K | 输入 $0.28 / 输出 $0.42 |
| **Cursor** | 200K (动态发现) | - | $20/月 |
| **GitHub Copilot** | 128K-400K | - | $10-39/月 |

### 2.2 Claude Code CLI 详细规格

| 维度 | 规格 |
|:---|:---|
| **官方文档** | https://code.claude.com/docs |
| **GitHub** | https://github.com/anthropics/claude-code |
| **平台支持** | Terminal, VS Code, JetBrains, Desktop, Web, Slack |
| **核心特性** | MCP 协议、Skills 技能、Hooks 钩子、Agent Teams |
| **模型选择** | Opus 4.6 / Sonnet 4.5 / Haiku 4.5 |
| **扩展能力** | MCP Servers、自定义 Skills、插件系统 |
| **基准测试** | SWE-bench 80.8%, Terminal-Bench 2.0 第一 |

**扩展能力层级**:
```
┌────────────────────────────────────────────────────┐
│  MCP (Model Context Protocol) - AI 的 USB 接口     │
│  • 连接数据库、SaaS 平台、API                       │
│  • 配置: mcpServers JSON                           │
├────────────────────────────────────────────────────┤
│  Skills (技能) - 可复用工作流程包                   │
│  • 自定义斜杠命令                                   │
│  • 跨团队共享、版本控制                             │
├────────────────────────────────────────────────────┤
│  Hooks (钩子) - 自动化 Shell 命令                   │
│  • pre-edit, post-edit, pre-bash, post-bash        │
│  • pre-commit, prompt                              │
├────────────────────────────────────────────────────┤
│  Plugins (插件) - 完整扩展包                       │
│  • Skills + Agents + Hooks + MCP Servers + LSP     │
└────────────────────────────────────────────────────┘
```

### 2.3 Cursor AI IDE 详细规格

| 维度 | 规格 |
|:---|:---|
| **官方网站** | https://cursor.com |
| **用户规模** | 100万+ 用户, 36万付费客户 |
| **平台类型** | VS Code Fork (支持 45K+ 扩展) |
| **专有模型** | Composer 1.5 (RL 规模扩大 20 倍) |
| **上下文窗口** | 200K tokens + 动态上下文发现 |
| **价格** | $20/月 (Pro), 企业版定制定价 |

**核心功能**:
| 功能 | 快捷键 | 说明 |
|:---|:---|:---|
| **Composer** | ⌘I | 多文件编辑与 Agent 模式 |
| **Agent 模式** | ⌘. | 自主编码、自动拉取上下文 |
| **Codebase Indexing** | 自动 | 代码库嵌入向量索引 |
| **@ Mentions** | 多种 | 上下文引用 (@Files/@Code/@Docs/@Web) |
| **Tab** | Tab | 智能代码补全 |
| **Bugbot** | 自动 | 代码审查与 Bug 检测 |

**MCP 支持状态**: ✅ 完整支持 (45+ MCP 工具生态)

### 2.4 GitHub Copilot 详细规格

| 维度 | 规格 |
|:---|:---|
| **官方文档** | https://docs.github.com/en/copilot |
| **用户规模** | 2000万+ 用户, 51% 日活 |
| **支持 IDE** | VS Code, JetBrains, Xcode, Eclipse, Neovim, Zed |
| **模型选择** | GPT-5.2, GPT-4.1, Claude Opus 4.6, Gemini 3 Pro |
| **上下文窗口** | 128K-400K (按模型) |
| **价格** | Free (限额), Pro $10/月, Pro+ $39/月 |

**定价与高级请求倍数**:
| 模型 | 倍数 |
|:---|:---|
| GPT-5 mini / Claude Haiku 4.5 | 1× |
| GPT-5.2 | 3× |
| Claude Sonnet 4.5 | 5× |
| Claude Opus 4.6 | 15× |
| GPT-5.1-Codex-Max | 20× |

**扩展能力**:
- MCP 支持: ✅ (GitHub MCP Server)
- 自定义指令: ✅ (三级: 个人/仓库/组织)
- Copilot Spaces: ✅ (团队知识共享)
- 代理模式: ✅ (Copilot Coding Agent)

### 2.5 其他 AI 编码工具

#### Gemini CLI / Google AI Studio

| 维度 | 规格 |
|:---|:---|
| **模型** | Gemini 3 Pro, Gemini 2.5 Flash |
| **上下文窗口** | 1M tokens |
| **特色** | 多模态 (文本/图像/音频/视频) |
| **Deep Research** | 支持 (2026 升级) |

#### Qwen / 通义千问

| 维度 | 规格 |
|:---|:---|
| **训练数据** | 5.5万亿 tokens |
| **支持语言** | 92种编程语言 |
| **模型规格** | 0.5B - 32B 参数 (6个版本) |
| **开源协议** | Apache 2.0 |
| **性能** | 32B 版本与 GPT-4o 代码能力持平 |

#### DeepSeek-R1

| 维度 | 规格 |
|:---|:---|
| **参数量** | 671B |
| **上下文窗口** | 128K tokens |
| **最大输出** | 64K (Reasoner 模式) |
| **价格** | 输入 $0.28 / 输出 $0.42 (最优) |
| **特色** | 推理优先架构,数学和编码能力强 |

#### Windsurf / Codeium

| 维度 | 规格 |
|:---|:---|
| **价格** | 永久免费层 |
| **支持语言** | 70+ |
| **特色** | 隐私优先设计,最佳免费选项 |

#### Trae IDE (ByteDance)

| 维度 | 规格 |
|:---|:---|
| **国际版** | Claude/GPT-4o 后端 |
| **国内版 (TraeCN)** | 豆包 + 国内模型后端 |
| **特色** | AI 原生 IDE, 多文件编辑流畅 |

#### Amazon Kiro

| 维度 | 规格 |
|:---|:---|
| **底层模型** | Claude |
| **定位** | Phase 0 总协调者 IDE |
| **特色** | 架构设计、文档撰写、流程协调 |

---

## Part 3: Worker 与外部工具映射

### 3.1 直接映射关系

| SharedBrain Worker | 外部工具 | 模型来源 | 上下文窗口 |
|:---|:---|:---|:---|
| @Worker-Claude | Claude Code CLI | Anthropic | 200K-1M |
| @Worker-Cursor | Cursor IDE | Anthropic/OpenAI | 200K |
| @Worker-Copilot | GitHub Copilot | OpenAI/Anthropic/Google | 128K-400K |
| @Worker-GeminiCLI | Gemini CLI | Google | 1M |
| @Worker-Qwen | 通义千问 | Alibaba | 128K |
| @Worker-Kiro | Kiro IDE | Anthropic | 200K |
| @Worker-Trae | Trae IDE | Anthropic/OpenAI | 200K |
| @Worker-TraeCN | Trae CN | ByteDance/豆包 | 128K |
| @Worker-CodeBuddy | CodeBuddy | Tencent | 128K |

### 3.2 工具扩展能力对比

| 工具 | MCP | Skills | Hooks | Plugins | IDE 扩展 |
|:---|:---:|:---:|:---:|:---:|:---:|
| **Claude Code** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Cursor** | ✅ | ✅ | ✅ | ✅ | ✅ (45K+) |
| **GitHub Copilot** | ✅ | ✅ | ✅ | ❌ | ✅ |
| **Gemini CLI** | ✅ | ❌ | ❌ | ❌ | ❌ |
| **VS Code + Copilot** | ✅ | ❌ | ❌ | ❌ | ✅ (45K+) |
| **Windsurf** | ✅ | ❌ | ❌ | ❌ | ✅ |

### 3.3 性能基准测试汇总

| 模型/工具 | SWE-bench | HumanEval | Terminal-Bench 2.0 |
|:---|:---|:---|:---|
| **Claude Opus 4.6** | 80.8% | - | 第一名 |
| **Claude Sonnet 4.5** | 70.6% | 93.7% | - |
| **GPT-5.2** | 69.0% | 93.4% | - |
| **Gemini 3 Pro** | 74.2% | - | - |
| **Qwen 2.5 Coder 32B** | - | 92.7% | - |
| **Cursor Composer 1.5** | - | - | 领先 |

---

## Part 4: 任务调度建议

### 4.1 按任务类型推荐 Worker

| 任务类型 | 首选 Worker | 备选 Worker | 理由 |
|:---|:---|:---|:---|
| **深度分析/RFC** | @Worker-Claude | @Worker-Antigravity | 深度推理 + 多进程并行 |
| **代码生成** | @Worker-Cursor | @Worker-Trae | Composer 多文件编辑 |
| **PR 审查** | @Worker-Copilot | @Worker-OpenCode | GitHub 原生集成 |
| **架构设计** | @Worker-Kiro | @Worker-Claude | 系统性思考 + 协调 |
| **中文文档** | @Worker-Qwen | @Worker-TraeCN | 中文能力最强 |
| **逻辑验证** | @Worker-Codex | @Worker-OpenCode | 一致性检查专长 |
| **终端操作** | @Worker-GeminiCLI | @Worker-Claude | 1M 上下文 + 代码执行 |
| **移动端任务** | @Worker-Droid | @Worker-Generic | 移动场景首选 |
| **工程化重构** | @Worker-WebStorm | @Worker-Cursor | JetBrains 静态分析 |
| **快速原型** | @Worker-VSCode | @Worker-Crush | 快速迭代能力强 |

### 4.2 降级矩阵

```
@Worker-Claude (Tier 1)
    ↓ 不可用
@Worker-OpenCode (Tier 1) ← 多模型切换
    ↓ 不可用  
@Worker-Antigravity (Tier 2)
    ↓ 不可用
@Worker-Kiro (Tier 1) ← 协调者兜底
    ↓ 不可用
@Worker-Generic (Tier 3) ← 最终兜底
```

### 4.3 并行任务分配示例

```
任务: 全面项目审查

并行执行:
┌─────────────────────────────────────────────────────────┐
│ @Worker-Claude    → RFC 文档深度分析 (多进程)           │
│ @Worker-OpenCode  → 代码质量审查 (多模型红蓝对抗)       │
│ @Worker-Copilot   → PR 审查 + GitHub 集成检查           │
│ @Worker-Codex     → 一致性检查 (异步)                   │
│ @Worker-GeminiCLI → 长上下文全局扫描 (1M tokens)        │
└─────────────────────────────────────────────────────────┘

汇总: @Worker-Kiro (协调者)
```

---

## Part 5: 关键发现与建议

### 5.1 上下文窗口趋势

```
2023:  4K tokens (GPT-3.5)
2024:  128K tokens (GPT-4 Turbo)
2025:  200K tokens (Claude 3.5 Sonnet)
2026:  1M tokens (Claude Sonnet 4, Gemini 2.5/3)
未来:  1亿 tokens (Magic LTM-2-Mini)
```

**建议**: 优先使用支持 1M tokens 的工具 (@Worker-GeminiCLI, @Worker-Claude API) 处理大型代码库分析任务。

### 5.2 成本优化策略

| 场景 | 推荐方案 | 预估成本 |
|:---|:---|:---|
| 大量简单任务 | GitHub Copilot Free (50 代理/月) | $0 |
| 中等复杂度 | Copilot Pro ($10/月) | $10/月 |
| 高复杂度 | Cursor Pro ($20/月) | $20/月 |
| 推理密集型 | DeepSeek-R1 API | $0.28/百万 token |
| 开源免费 | Qwen 2.5 Coder | $0 |

### 5.3 MCP 生态现状

**2026年 MCP 成熟度**:
- Claude Code: ⭐⭐⭐⭐⭐ (官方支持, 45+ 工具)
- Cursor: ⭐⭐⭐⭐⭐ (完整支持, 45+ 工具)
- GitHub Copilot: ⭐⭐⭐ (企业版支持)
- 其他工具: ⭐⭐ (有限支持)

**建议**: 对于需要深度外部集成的任务,优先选择 @Worker-Claude 或 @Worker-Cursor。

### 5.4 Worker 能力增强建议

| Worker | 建议增强 | 理由 |
|:---|:---|:---|
| @Worker-GeminiCLI | 添加 Skills 支持 | 发挥 1M 上下文优势 |
| @Worker-Qwen | 升级至 Qwen 2.5 Coder 32B | 代码能力提升至 GPT-4o 水平 |
| @Worker-Codex | 添加 DeepSeek-R1 模型选项 | 降低成本 90%+ |
| @Worker-Generic | 添加自动升级检测 | 发现稳定使用后提醒创建专属 PROFILE |

---

## Appendix A: Worker 完整规格表

### A.1 Tier 1 Workers

#### @Worker-Claude
```yaml
Platform: Claude Code CLI + PAI
Platform_Type: CLI
Base_Model: Claude (Anthropic)
Context_Window: 200K (API 1M)
Price: 按 API 计费

Capabilities:
  - 深度分析: ★★★★★
  - 框架思考: ★★★★★
  - 多进程并行: ★★★★★ (PAI Agent Team)
  - 逻辑推理: ★★★★★
  - 长文档撰写: ★★★★★
  - 代码生成: ★★★★☆
  - 审查反馈: ★★★★★

Extensions:
  - MCP: ✅ 完整支持
  - Skills: ✅ 自定义技能
  - Hooks: ✅ 自动化钩子
  - Plugins: ✅ 插件系统
  
Role_Mapping: @Sage 倾向
Responsibilities: 深度分析、复杂文档、多文件并行、逻辑推理、审查
```

#### @Worker-Kiro
```yaml
Platform: Kiro IDE (Amazon)
Platform_Type: IDE
Base_Model: Claude (Anthropic)
Context_Window: 200K

Capabilities:
  - 架构设计: ★★★★★
  - 文档撰写: ★★★★★
  - 流程协调: ★★★★☆
  - 代码生成: ★★★☆☆
  - 审查验证: ★★★★☆

Role_Mapping: @Sage + @Keeper 倾向
Responsibilities: Phase 0 总协调、文档撰写、架构设计
Special_Authority:
  - Own: pre_genesis_state.md, GLOBAL_TODO.md, SOUL.md, AssetRegistry.md
  - OPR: Hive 收件箱协调, Phase 0 任务协调
```

#### @Worker-OpenCode
```yaml
Platform: OpenCode + oh-my-opencode
Platform_Type: CLI
Base_Model: 多模型 (Claude/GPT/Gemini 可切换)
Framework: oh-my-opencode (多 Agent 切换 + 模型对比)

Capabilities:
  - 多模型切换: ★★★★★
  - 多角度审查: ★★★★★
  - 风险评估: ★★★★☆
  - 验证测试: ★★★★☆
  - 模型对比: ★★★★★

Role_Mapping: @Devil 倾向
Responsibilities: 多角度审查、风险评估、红蓝对抗
Special_Feature: oh-my-opencode 多模型对比审查
```

### A.2 Tier 2 Workers

#### @Worker-Cursor
```yaml
Platform: Cursor IDE
Platform_Type: IDE
Base_Model: 多模型 (Claude / GPT-4o / cursor-small)
Context_Window: 200K (动态上下文发现)
Price: $20/月

Capabilities:
  - 代码生成: ★★★★★
  - 多文件重构: ★★★★★ (Composer 模式)
  - 上下文感知: ★★★★★ (@codebase)
  - 快速迭代: ★★★★★
  - 文档撰写: ★★★☆☆
  - 深度推理: ★★★★☆

Extensions:
  - VS Code 扩展: ✅ 45,000+ 兼容
  - MCP: ✅ 45+ 工具
  - Agent 模式: ✅ 自主编码

Role_Mapping: @Builder 倾向
Responsibilities: 代码生成、多文件重构、快速原型
```

#### @Worker-Copilot
```yaml
Platform: GitHub Copilot
Platform_Type: PLUGIN
Base_Model: 多模型 (GPT-4o / Claude / Gemini)
Context_Window: 128K-400K
Price: $10-39/月

Capabilities:
  - 代码生成: ★★★★★
  - PR 审查: ★★★★★
  - GitHub 集成: ★★★★★
  - 多文件编辑: ★★★★☆
  - 文档撰写: ★★★☆☆
  - 深度推理: ★★★☆☆

Extensions:
  - MCP: ✅ (GitHub MCP Server)
  - Copilot Spaces: ✅
  - Coding Agent: ✅

Role_Mapping: @Builder 倾向
Responsibilities: 代码生成、PR 审查、GitHub 工作流集成
```

#### @Worker-GeminiCLI
```yaml
Platform: Gemini CLI (Google)
Platform_Type: CLI
Base_Model: Gemini 2.5 Pro
Context_Window: 1M+ tokens

Capabilities:
  - 长上下文处理: ★★★★★
  - 终端操作: ★★★★★
  - 代码执行: ★★★★★
  - 深度推理: ★★★★☆
  - 多文件操作: ★★★★☆
  - 文档撰写: ★★★★☆

Role_Mapping: @Sage + @Builder 倾向
Responsibilities: 终端操作、长上下文分析、代码执行验证
```

#### @Worker-Codex
```yaml
Platform: Codex (OpenAI)
Platform_Type: ASYNC
Base_Model: OpenAI (o3/codex)
Context_Window: 128K

Capabilities:
  - 逻辑验证: ★★★★★
  - 一致性检查: ★★★★★
  - 红蓝辩论: ★★★★☆
  - 文档撰写: ★★★☆☆
  - 代码生成: ★★★★☆

Role_Mapping: @Devil + @Keeper 倾向
Responsibilities: 逻辑验证、一致性检查、归档确认
Execution_Mode: 异步执行,自包含产出
```

### A.3 Tier 3 Workers

#### @Worker-Qwen
```yaml
Platform: 通义千问 (Qwen)
Platform_Type: CHAT
Base_Model: Qwen
Context_Window: 128K

Capabilities:
  - 中文能力: ★★★★★
  - 高频可用: ★★★★★
  - 格式化/模板: ★★★★☆
  - 翻译: ★★★★☆
  - 深度推理: ★★★☆☆

Role_Mapping: @Builder 倾向
Responsibilities: 简单文档、格式化、翻译、批量任务
```

#### @Worker-TraeCN
```yaml
Platform: Trae CN (字节跳动国内版)
Platform_Type: IDE
Base_Model: 豆包 (Doubao) + 国内模型
Context_Window: 128K

Capabilities:
  - 中文能力: ★★★★★
  - 代码生成: ★★★★☆
  - 多文件编辑: ★★★★☆
  - 高频可用: ★★★★★
  - 深度推理: ★★★☆☆
  - 英文能力: ★★★☆☆

Role_Mapping: @Builder 倾向
Responsibilities: 中文场景代码生成、国内生态集成
```

#### @Worker-Generic
```yaml
Platform: 任意
Platform_Type: 任意
Base_Model: 任意
Trust_Level: 40 (低于普通 Worker 的 50)

Capabilities:
  - 通用任务: ★★★☆☆
  - 文档撰写: ★★★☆☆
  - 代码生成: ★★★☆☆
  - 审查验证: ★★☆☆☆
  - 架构设计: ★★☆☆☆

Constraints:
  - 仅限 S/M 规模任务
  - 不可修改 L0/L1/L2 文件
  - 不可修改其他 Worker PROFILE
  
Usage: 未注册 Agent 的默认身份,临时使用,测试新 Agent
```

---

## Appendix B: 参考资源

### B.1 官方文档

| 工具 | 文档链接 |
|:---|:---|
| Claude Code | https://code.claude.com/docs |
| Cursor | https://docs.cursor.com |
| GitHub Copilot | https://docs.github.com/en/copilot |
| Gemini | https://ai.google.dev/docs |
| Qwen | https://qwenlm.github.io |
| DeepSeek | https://platform.deepseek.com/docs |

### B.2 GitHub 仓库

| 仓库 | 说明 |
|:---|:---|
| anthropics/claude-code | Claude Code CLI |
| anthropics/claude-plugins-official | 官方插件库 |
| getcursor/cursor | Cursor IDE (私有) |
| QwenLM/Qwen2.5-Coder | Qwen 开源模型 |

### B.3 性能基准

| 基准 | 说明 |
|:---|:---|
| SWE-bench | 真实软件工程任务 |
| HumanEval | 代码生成能力 |
| Terminal-Bench 2.0 | 智能编码评估 |
| ARC-AGI-2 | 抽象推理能力 |

---

*Report generated by @Worker-Claude*  
*Session date: 2026-02-14*  
*Data sources: SharedBrain Worker Profiles, Anthropic, OpenAI, Google, GitHub, Cursor, DeepSeek, Qwen 官方文档*
