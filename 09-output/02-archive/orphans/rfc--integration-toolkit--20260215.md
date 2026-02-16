---
Status: 'REVISED'
Version: 1.1
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Type: 'RFC'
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



# RFC: Trinity OS Runtime Kernel via Agent Toolkit

> **RFC ID**: RFC-TRINITY-TOOLKIT-BRIDGE
> **State**: REVISED
> **Context**: Enhances `RFC-TRINITY-KERNEL-20260215`
> **Goal**: Integrate `@starlink-awaken/agent-toolkit` as the cognitive runtime engine for Trinity OS (Hybrid Strategy).

## 1. 摘要 (Abstract)

本提案建议将独立项目 `agent-toolkit` 深度集成到 SharedBrain 中，作为 Trinity OS 的 **Cognitive Kernel (认知内核)**。采用 **Hybrid Runtime (双核运行时)** 策略：保留 Python 作为治理与编排层 (Governance/Orchestration)，引入 TypeScript (Bun) 作为强大的认知与执行层 (Cognition/Execution)。

## 2. 核心价值 (Value Proposition)

当前 SharedBrain 的痛点与 Toolkit 的解法：

| SharedBrain 痛点 (The Void) | Agent Toolkit 解法 (The Substance) |
| :--- | :--- |
| **Execution Void**: 缺乏统一的执行引擎 | **AlgorithmEngine**: 提供标准的七阶段问题解决框架 |
| **Memory Gap**: 记忆存储分散 (.brain/ vs .memories/) | **Substrate**: 提供统一的知识图谱与向量记忆 |
| **Collaboration**: Agent 协作依赖手动调度 | **TeamManager**: 基于 12-Factor 的多智能体协作框架 |
| **Tooling**: 脚本零散 (synapse.py, triggers.py) | **Skills System**: 统一的技能注册与发现机制 |
| **Architecture**: 架构图依赖 Mermaid 文本绘制 | **C4Model**: 代码化的架构建模工具 |

## 3. 架构映射 (Architecture Mapping)

将 Toolkit 模块映射到 Trinity OS 的三大子系统：

### 3.1 Governance OS (法) — 约束与架构
*   **Runtime**: **Python (Primary)**
*   **Toolkit Integration**:
    *   使用 `FormalMethod (TLA+)` 验证核心协议 (Protocol-T) [Offline].
    *   使用 `ADRManager` 管理 RFC 决策记录 [Hybrid].
*   **Rationale**: 治理规则需保持绝对稳定，Python 脚本 (`governance_check.py`) 已验证且接近数据源，维持现状以降低风险。

### 3.2 Cognitive OS (心) — 记忆与知识
*   **Runtime**: **TypeScript/Bun (Primary)**
*   **Toolkit Module**: `knowledge` (Graph), `memory` (ReasoningBank), `patterns` (Fabric)
*   **Integration**:
    *   **Synapse v3**: 使用 Toolkit 的 `KnowledgeGraph` 引擎处理复杂查询。
    *   **Context**: 使用 `ContextTrimmer` 优化 prompt 上下文。
    *   **Thinking**: 使用 `Fabric Patterns` (Analyze, Extract) 增强 LTP 思考能力。

### 3.3 Execution OS (行) — 执行与闭环
*   **Runtime**: **TypeScript/Bun (Primary)**
*   **Toolkit Module**: `core` (Algorithm), `team` (Manager), `skills`, `tools`
*   **Execution**:
    *   **Dispatch**: `TeamManager` 接管 `GLOBAL_TODO.md` 的任务分发。
    *   **PCCP**: `SkillRouter` 自动触发闭环检查技能。

## 4. 集成方案 (Integration Plan)

### 4.1 目录结构与依赖

采用 `package.json` 管理依赖，而非 fragile submodule。

```
SharedBrain/
├── .brain/
├── 06-context/
├── 10-support/
│   ├── 01-scripts/
│   │   ├── trinity.py           # Python CLI (Orchestrator)
│   │   └── governance/          # Python Governance Scripts
│   ├── 02-tools/
│   │   └── package.json         # Toolkit & TS Dependencies
│   └── 03-automation/
│       └── bridge/              # TypeScript Bridge Scripts
│           └── kernel_bridge.ts # The Toolkit Runner
```

### 4.2 技术桥接: The Hybrid Bridge

采用 **Python Orchestrator + TypeScript Engine** 模式：

1.  **Trinity CLI (`trinity.py`)**:
    *   作为用户入口，负责参数解析、环境检查、Python 治理脚本调用。
    *   当需要认知能力时，通过 `subprocess` 调用 `bun run kernel_bridge.ts`。
2.  **Kernel Bridge (`kernel_bridge.ts`)**:
    *   初始化 Toolkit 环境。
    *   执行具体任务 (如 RAG 检索、图谱构建、Agent 运行)。
    *   将结果以 JSON 格式返回给 Python。

### 4.3 风险控制 (Strategic Pivot)

响应 Review 反馈，实施以下风险缓解措施：

| 风险 | 缓解措施 |
| :--- | :--- |
| **Black Box Risk** | **Verbose Logging**: Toolkit 必须将结构化日志写入 `.sisyphus/logs/`，供 Trinity 审计。 |
| **Runtime Failure** | **Graceful Fallback**: 若 Bun 运行失败，Trinity 应降级至基础 Python 逻辑 (如仅做正则检查而非语义分析)。 |
| **Governance Risk** | **Python Core**: 核心治理逻辑保留在 Python 中，不依赖 Toolkit，确保系统底线不被外部依赖破坏。 |

### 4.4 迁移路线图 (Roadmap)

#### Phase 1: 注入 (Injection)
- [ ] 在 `10-support/02-tools/` 初始化 `package.json` 并安装 `agent-toolkit`。
- [ ] 编写 `kernel_bridge.ts` 原型。
- [ ] 更新 `trinity.py` 以支持 Hybrid 调用。

#### Phase 2: 替换 (Replacement)
- [ ] **Synapse**: 将复杂图谱逻辑迁移至 Toolkit，Python 仅保留基础文件操作。
- [ ] **PCCP**: 新增复杂闭环检查 (Semantic Check) 由 Toolkit 执行。

#### Phase 3: 共生 (Symbiosis)
- [ ] 双核稳定运行。Python 守住底线 (Law)，TS 拓展上限 (Mind)。

## 5. 决策请求 (Decision Needed)

请确认：
1.  **批准 RFC**: 同意 Hybrid Runtime 策略。
2.  **批准依赖**: 同意在 `10-support` 中引入 `package.json` 和 `Bun` 运行时。

---
*Draft by @Worker-Antigravity*
