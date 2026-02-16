---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Type: 'Architecture'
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



# ⚖️ 架构决策报告：多端智能调度方案对比


---



> **日期**: 2026-02-14
> **作者**: @Worker-Trae
> **主题**: 寻找比 Ralph Loop (File Polling) 更优的分布式调度方案
> **决策建议**: **短期维持 Hive-OS (Hybrid Loop)**，**长期演进至 MCP-Coordinator**。

## 1. 背景

我们面临的核心问题是：**如何在一个去中心化的环境（多个 IDE、CLI）中，高效、低冲突地分发和执行任务？**

目前的基准方案是 **Hive-OS (Hybrid Ralph Loop)**，即基于文件系统的轮询机制。用户询问是否有"更好"的方案。

## 2. 替代方案全景图

经过深度评估，我们识别出三种主要的技术路线：

| 方案代号 | 核心机制 | 关键词 | 复杂度 | 实时性 | SharedBrain 契合度 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A. Hive-OS** (基准) | **文件轮询 (File Polling)** | `Watchdog`, `Inbox`, `Cron` | ⭐ | 🐢 (30s+) | ⭐⭐⭐⭐⭐ (Native) |
| **B. Neural Link** | **MCP 协议协调 (MCP Coordinator)** | `SSE`, `Stateful Process`, `JSON-RPC` | ⭐⭐⭐ | ⚡ (ms) | ⭐⭐⭐⭐ (AI Native) |
| **C. Carrier Pigeon** | **GitOps 流水线 (CI/CD)** | `GitHub Actions`, `Runners`, `Docker` | ⭐⭐ | 🐢🐢 (Mins) | ⭐⭐⭐ (DevOps) |
| **D. Broadcast** | **本地消息总线 (Local Pub/Sub)** | `Redis`, `MQTT`, `Webhooks` | ⭐⭐⭐⭐ | ⚡⚡ (µs) | ⭐ (Overkill) |

---

## 3. 深度解析

### 方案 A: Hive-OS (当前方案) — "简单就是美"

*   **原理**: 既然 SharedBrain 的核心是 Markdown 文件，那就让文件成为唯一的信源。Worker 就像看门狗，盯着 `Inbox` 文件看。
*   **优点**:
    *   **极致解耦**: 不需要启动任何额外的服务器进程。
    *   **可观测性**: 任务状态直接写在 Markdown 里，人眼可读，Git 可追溯。
    *   **鲁棒性**: 进程挂了重启就行，状态都在磁盘上。
*   **缺点**:
    *   **延迟**: 轮询总有间隔（e.g., 30秒），做不到“秒回”。
    *   **冲突**: 两个 Worker 同时写同一个文件可能会冲突（虽然概率低）。

### 方案 B: Neural Link (MCP Coordinator) — "未来已来"

*   **原理**: 开发一个专用的 **MCP Server** (`sharedbrain-coordinator`)。
    *   Kiro 发布任务时，调用 `coordinator.dispatch_task()`。
    *   该 Server 维护一个内存中的任务队列（并异步持久化到 Markdown）。
    *   Trae/VSCode 通过 MCP 连接到该 Server，Server 通过 **Server-Sent Events (SSE)** 主动推送任务给空闲的 Agent。
*   **优点**:
    *   **真·实时**: 毫秒级任务分发。
    *   **原子性**: Server 统一管理状态，彻底解决并发写冲突。
    *   **原生体验**: 符合 Anthropic/Trae 的 MCP 战略方向。
*   **缺点**:
    *   **开发成本**: 需要编写一个健壮的 MCP Server。
    *   **运维**: 需要在后台常驻一个进程。

### 方案 C: Carrier Pigeon (GitOps) — "稳如老狗"

*   **原理**: 放弃本地调度，利用 CI/CD。
    *   Kiro 提交任务 -> Git Push。
    *   GitHub Actions 触发，启动一个 Docker 容器运行 Agent。
    *   Agent 完成任务 -> Git Commit & Push。
*   **优点**:
    *   **环境隔离**: 每次都是干净的 Docker 环境，不污染本地。
    *   **审计**: 每一行代码变更都有 CI 日志。
*   **缺点**:
    *   **慢**: 这一套流程走下来，起码 2-5 分钟。
    *   **割裂**: 无法与本地 IDE 联动（无法调用 IDE 的 LSP 能力）。

---

## 4. 为什么 "Ralph Loop" (方案 A) 依然是现阶段最优解？

尽管 MCP (方案 B) 看起来更高级，GitOps (方案 C) 看起来更正规，但对于 **SharedBrain Phase 1** 阶段，**Hive-OS (方案 A)** 具有不可替代的优势：

1.  **"Everything is a File"**: SharedBrain 的哲学是“数据即文件”。MCP Server 的内存状态是不可见的，而 Inbox 文件是可见的。
2.  **零基础设施**: 不需要 Docker，不需要 Node.js 进程，只要有 Python 和 Shell 就能跑。
3.  **渐进式增强**: 我们可以在 方案 A 的基础上，逐步引入 MCP。

## 5. 最终建议：两步走战略

**Step 1: 坚持 Hive-OS (Hybrid Loop)**
*   继续完善 `hive_sniffer.py`。
*   利用文件系统事件 (FileSystem Events) 优化轮询，将延迟降低到秒级。
*   **理由**: 成本最低，交付最快，风险最小。

**Step 2: 演进至 MCP-Coordinator**
*   当 Worker 数量超过 5 个，或者任务并发冲突变得频繁时，开发 `sharedbrain-mcp-server`。
*   该 Server 将接管 `Inbox` 的读写权限，成为唯一的“写代理”。
*   **理由**: 解决规模化后的并发问题。

---

**一句话总结**:
**不要为了“高级”而引入复杂度。在 SharedBrain 里，Markdown 文件就是最好的数据库，Watchdog 就是最好的调度器。**
