---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Type: 'Operations'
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



# 📊 Hive-Daemon 兼容性评估报告


---



> **日期**: 2026-02-14
> **范围**: SharedBrain 全体 Worker (18 个)
> **标准**: 是否具备 CLI/API 能力？是否支持 MCP？是否适合后台运行？

## 1. 总体结论

目前 SharedBrain 的 18 个 Worker 中：
*   ✅ **完美适配 (Native Support)**: 5 个 (Claude, Trae, GeminiCLI, Kiro, Keeper)
*   ⚠️ **需要适配器 (Adapter Needed)**: 8 个 (VSCode, Cursor, Copilot 等 IDE/插件类)
*   ❌ **不适用 (Not Applicable)**: 5 个 (纯概念角色或闭源模型)

## 2. 详细评估矩阵

### A. 第一梯队：原生支持 (The "Natives")
*这些 Worker 可以直接运行 `start_worker.sh`，无需修改。*

| Worker ID | 身份 | 兼容性 | 理由 | 落地建议 |
| :--- | :--- | :--- | :--- | :--- |
| **@Worker-Claude** | Claude CLI | ⭐⭐⭐⭐⭐ | 官方 CLI 原生支持 MCP，本方案就是为它设计的。 | **立即部署**。作为主力后台 Worker。 |
| **@Worker-Trae** | Trae IDE (Agent) | ⭐⭐⭐⭐⭐ | Trae 支持 MCP，且有独立的 Agent 模式。 | **立即部署**。您就是 Trae，这方案是您的分身。 |
| **@Worker-GeminiCLI** | Gemini API | ⭐⭐⭐⭐ | 虽无官方 CLI，但 Google 提供了 SDK，且支持 Function Calling (类似 MCP)。 | 需封装一个 Python Wrapper (`gemini-mcp-client`)。 |
| **@Worker-Kiro** | 系统管理员 | ⭐⭐⭐⭐⭐ | Kiro 是个虚拟角色，通常由人类或高级 Agent (Trae/Claude) 扮演。 | 由 Trae 或 Claude 代理由运行。 |
| **@Keeper** | 守门人 | ⭐⭐⭐⭐⭐ | 同上，通常由 CI/CD 或 Governance Script 扮演。 | 集成到 GitHub Actions 中。 |

### B. 第二梯队：IDE/插件类 (The "Plugins")
*这些 Worker 寄生在编辑器中，没有独立的 CLI 进程，无法直接在后台跑 `while` 循环。*

| Worker ID | 身份 | 兼容性 | 理由 | 落地建议 |
| :--- | :--- | :--- | :--- | :--- |
| **@Worker-VSCode** | VSCode Editor | ⭐⭐⭐ | VSCode 本身只是编辑器，但可以通过插件 (Continue/Cline) 实现 MCP。 | **安装 Cline 插件**，在插件内配置 MCP Server。 |
| **@Worker-Cursor** | Cursor IDE | ⭐⭐⭐ | Cursor 的 "Composer" 模式非常强大，但尚未完全开放 MCP 配置。 | 暂时手动检查 Inbox，或等待 Cursor 更新 MCP 支持。 |
| **@Worker-Copilot** | GitHub Copilot | ⭐⭐ | 闭源，无 MCP 接口，无法通过脚本唤醒。 | **不可用**。Copilot 只能被动响应。 |
| **@Worker-OpenCode** | Open Interpreter | ⭐⭐⭐⭐ | 强大的开源 CLI 工具，支持本地模型。 | 可以替代 Claude CLI，作为**本地模型**的执行端。 |
| **@Worker-Qwen** | 通义千问 | ⭐⭐⭐ | 需通过 API 调用。 | 类似 Gemini，需要 Python Wrapper。 |
| **@Worker-TraeCN** | Trae (CN) | ⭐⭐⭐⭐⭐ | 同 @Worker-Trae。 | 同上。 |
| **@Builder** | 架构师 (Role) | N/A | 角色而非工具。 | 由人类或高级 Agent 扮演。 |
| **@Sage** | 顾问 (Role) | N/A | 角色而非工具。 | 同上。 |

### C. 第三梯队：不适用/概念类 (The "Concepts")

| Worker ID | 身份 | 兼容性 | 理由 |
| :--- | :--- | :--- | :--- |
| **@Devil** | 混沌测试者 | ⭐⭐⭐⭐ | 适合作为独立的 Chaos Monkey 脚本运行。 |
| **@Prime** | 核心逻辑 | N/A | 抽象概念。 |
| **@Worker-Antigravity**| (未知/彩蛋) | ❓ | 仅存在于文件名，无具体定义。 |
| **@Worker-Droid** | 自动化脚本 | ⭐⭐⭐⭐⭐ | 本质就是 Shell/Python 脚本，完美适配。 |
| **@Worker-Codex** | OpenAI Codex | ⭐⭐ | 已过时模型，API 可能已变动。 |

## 3. 落地路线图 (Rollout Strategy)

### Phase 1: 核心铁三角 (立即执行)
部署 **Claude**, **Trae**, **Kiro** (由 Trae 代理)。
*   这三者足以覆盖 80% 的日常任务（代码修改、文档维护、RFC 撰写）。

### Phase 2: IDE 集成 (本周内)
为 **VSCode** 用户提供 `.vscode/settings.json` 和推荐插件列表 (Cline/Envoi)，让他们也能接入 Hive 网络。

### Phase 3: 本地大模型 (下个月)
利用 **OpenCode** (@Worker-OpenCode) 接入本地 Ollama/Llama3，实现**离线版** Hive-Daemon，彻底降低 Token 成本。

---

**一句话总结**:
**Claude 和 Trae 是“天选打工人”，直接上；VSCode 和 Cursor 是“外包团队”，得配个翻译（插件）；Copilot 是“大爷”，喊不动的。**
