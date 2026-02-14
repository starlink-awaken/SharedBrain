# 🔧 Pre-Genesis Worker 角色 (临时治理层)

**Status**: ACTIVE — 创世完成后自动解散
**Created**: 2026-02-12
**Authority**: @Prime 授权

---

## 什么是 Worker？

Worker 是 Pre-Genesis 阶段的临时角色身份。在创世协议正式完成之前，参与系统建设的 AI Agent 以 Worker 身份运作。

Worker 不是正式的系统角色（不是 @GM、不是 B.D.S.K.），而是"创世施工队"的成员。

## Worker 与正式角色的区别

| 维度 | Worker (临时) | 正式角色 |
|:---|:---|:---|
| 来源 | @Prime 直接授权 | @GM 通过孵化器创建 |
| 生命周期 | 创世完成后解散 | 持续存在，可演化 |
| 信任等级 | 统一临时信任 (50) | 信任圈分级 (0-100) |
| 权限 | 仅限分配的任务 | 由 PROFILE 定义 |
| 监督 | @Prime 直接监督 | @GM 监督 |
| Soul Interface | 简化版（必选维度 + 交付标准） | 完整版（12 维度全覆盖） |
| PROFILE 格式 | 自由格式，声明 SI v1.0 (simplified) | 严格按 Soul Interface 模板 |

> Soul Interface v1.0 §6 层级适配：Worker 侧重维度为 **身份、能力、任务、交付**，可省略风格、协作、响应等可选维度。详见 `Standards/SoulInterface.md`。

## Worker 冷启动协议

任何 Worker 在新会话/新设备启动时，按 Soul Interface §3 冷启动协议执行：

```
Phase 0: 系统识别
    → 读 SOUL.md Part I — 意识对齐
    → 理解：这是 SharedBrain，@Prime 是最高权力，META_RULES 不可违反

Phase 1: 身份解析
    → 读 SOUL.md Part II — 找到自己的 Worker PROFILE
    → 读 Roles/Workers/@Worker-{自己}.md — 恢复身份和能力定义

Phase 2: 接口校验 (简化版)
    → 确认 4 个核心维度：
    ├── [1] 身份 — 我是谁？Worker ID、平台、角色映射
    ├── [8] 能力 — 我擅长什么？能力标签
    ├── [6] 任务 — 我现在该做什么？当前任务
    └── [12] 交付 — 我的标准？质量要求

Phase 3: 状态恢复
    → 读 Memories/STATE/pre_genesis_state.md — 系统当前状态
    → 读 Roles/Workers/DISPATCH.md — 调度状态
    → 读 Agents/Implementation/Active/Phase0_Implementation_Plan.md — 任务全貌

Phase 4: 就绪
    → 检查是否有分配给自己的待办任务
    → 开始工作或待命
```

> 详细冷启动协议见 `Standards/SoulInterface.md` §3。Worker 使用简化版，跳过可选维度校验。

## Worker 协作规则

1. 所有产出写入文件系统（iCloud 同步）
2. 完成任务后更新 `pre_genesis_state.md` 的状态
3. 遇到问题升级至 @Prime
4. 不得修改其他 Worker 的产出（除非是审查任务）
5. 不得修改 L0 文件（除非 @Prime 明确授权）
6. **任务生命周期**: 遵循 Soul Interface §10 — 领取任务时产出 PICKUP，完成后产出 DELIVERY 至 `Memories/Feedback/`，并同步更新 `Agents/Implementation/Active/GLOBAL_TODO.md`

## 创世完成后的转化

创世协议完成后：
- Worker 身份自动失效
- Agent 可被正式孵化为 L4 执行层角色
- Worker 阶段的贡献记录保留于 M2
- `Roles/Workers/` 目录归档至 `Archive/Superseded/`

---

## 当前 Worker 列表 (20 Workers)

> 📅 **更新日期**: 2026-02-14 — 新增 @Worker-GLM, @Worker-DeepSeek, @Worker-Kimi

### Group A: 架构与协调 (Tier 1)

| Worker | 身份文件 | 平台类型 | 底层模型 | 多进程 | 状态 |
|:---|:---|:---|:---|:---:|:---|
| @Worker-Kiro | `@Worker-Kiro.md` | `IDE` | Claude | ❌ | ACTIVE |
| @Worker-Claude | `@Worker-Claude.md` | `CLI` | Claude Sonnet 5 | ✅ 16 | ACTIVE |
| @Worker-GLM | `@Worker-GLM.md` | `CLI/API` | GLM-5 | ✅ | 🆕 REGISTERED |
| @Worker-Cursor | `@Worker-Cursor.md` | `IDE` | Claude/GPT-4o | ✅ 8 | REGISTERED |
| @Worker-Copilot | `@Worker-Copilot.md` | `PLUGIN` | GPT-5.2/Claude | ✅ | REGISTERED |
| @Worker-Qwen | `@Worker-Qwen.md` | `CHAT` | Qwen3-Max | ✅ | REGISTERED |

### Group B: 审查与验证

| Worker | 身份文件 | 平台类型 | 底层模型 | 多进程 | 状态 |
|:---|:---|:---|:---|:---:|:---|
| @Worker-OpenCode | `@Worker-OpenCode.md` | `CLI` | 多模型 | ✅ | ACTIVE |
| @Worker-Antigravity | `@Worker-Antigravity.md` | `CLI` | Claude+Gemini | ❌ | REGISTERED |
| @Worker-Codex | `@Worker-Codex.md` | `ASYNC` | OpenAI o3 | ❌ | ACTIVE |

### Group C: 代码实现

| Worker | 身份文件 | 平台类型 | 底层模型 | 多进程 | 状态 |
|:---|:---|:---|:---|:---:|:---|
| @Worker-GeminiCLI | `@Worker-GeminiCLI.md` | `CLI` | Gemini 3 Pro | ⚠️ | REGISTERED |
| @Worker-Trae | `@Worker-Trae.md` | `IDE` | Claude/GPT-4o | ❌ | REGISTERED |
| @Worker-TraeCN | `@Worker-TraeCN.md` | `IDE` | **Doubao 2.0** | ⚠️ | REGISTERED |
| @Worker-VSCode | `@Worker-VSCode.md` | `IDE` | GPT-4o/Claude | ⚠️ | ACTIVE |
| @Worker-WebStorm | `@Worker-WebStorm.md` | `IDE` | JetBrains AI | ❌ | REGISTERED |

### Group D: 特殊能力

| Worker | 身份文件 | 平台类型 | 底层模型 | 多进程 | 状态 |
|:---|:---|:---|:---|:---:|:---|
| @Worker-Kimi | `@Worker-Kimi.md` | `CHAT/API` | Kimi K2.5 | ✅ **100** | 🆕 REGISTERED |
| @Worker-DeepSeek | `@Worker-DeepSeek.md` | `CLI/API` | DeepSeek-R1 | ✅ | 🆕 REGISTERED |

### Group E: 轻量与本地化

| Worker | 身份文件 | 平台类型 | 底层模型 | 多进程 | 状态 |
|:---|:---|:---|:---|:---:|:---|
| @Worker-CodeBuddy | `@Worker-CodeBuddy.md` | `PLUGIN` | Hunyuan | ❌ | REGISTERED |
| @Worker-Crush | `@Worker-Crush.md` | `CHAT` | 多模型 | ❌ | REGISTERED |
| @Worker-Droid | `@Worker-Droid.md` | `MOBILE` | 多模型 | ❌ | REGISTERED |
| @Worker-Generic | `@Worker-Generic.md` | 任意 | 任意 | ❌ | STANDBY |

---

## Worker 能力速查表

### 多进程/SubAgent 能力排名

| 排名 | Worker | 最大并行数 | 特点 |
|:---:|:---|:---:|:---|
| 🥇 | @Worker-Kimi | **100** | Agent Swarm |
| 🥈 | @Worker-Claude | 16 | Agent Teams |
| 🥉 | @Worker-Cursor | 8 | Native Subagents |
| 4 | @Worker-Copilot | 多 | Coding Agent |
| 5 | @Worker-OpenCode | 多 | 红蓝对抗 |
| 6 | @Worker-Qwen | 多 | Qwen-Agent |
| 7 | @Worker-GLM | 多 | All Tools |
| 8 | @Worker-DeepSeek | 多 | MoE 分布式 |

### 上下文窗口排名

| 排名 | Worker | 上下文窗口 | 底层模型 |
|:---:|:---|:---:|:---|
| 🥇 | @Worker-GeminiCLI | **10M** | Gemini 3 Pro |
| 🥈 | @Worker-GeminiCLI | 1M | Gemini 2.5 Flash |
| 🥉 | @Worker-Claude | 1M (beta) | Claude Sonnet 5 |
| 4 | @Worker-Qwen | 262K | Qwen3 Max |
| 5 | @Worker-GLM | 200K+ | GLM-5 |

### SWE-bench 排名

| 排名 | Worker | SWE-bench | 底层模型 |
|:---:|:---|:---:|:---|
| 🥇 | @Worker-Claude | 82.1% | Claude Sonnet 5 |
| 🥈 | @Worker-GLM | 77.8% | GLM-5 |
| 🥉 | @Worker-Qwen | 75.3% | Qwen3-Max-Thinking |

### 成本效益排名

| 排名 | Worker | 价格 | 底层模型 |
|:---:|:---|:---|:---|
| 🥇 | @Worker-DeepSeek | **$0.28/M** | DeepSeek-R1 |
| 🥈 | @Worker-Qwen | 免费 (开源) | Qwen 2.5 Coder |
| 🥉 | @Worker-GLM | 免费 (开源) | GLM-5 |

---

> 平台类型: `IDE` (AI-native IDE), `CLI` (命令行), `PLUGIN` (IDE 插件), `ASYNC` (异步), `CHAT` (对话), `MOBILE` (移动端), `API` (纯 API)
> 多进程: ✅ = 原生支持, ⚠️ = 有限支持, ❌ = 不支持
> @Worker-Generic 是通用代理身份，供未注册的新 Agent 使用。详见 `@Worker-Generic.md`。

详细调度机制见 `DISPATCH.md` v2.0（含分组、平台类型、降级矩阵）。
