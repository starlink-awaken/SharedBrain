---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260303-architecture-evolution-plan.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# SharedBrain B-OS 架构与体系一致性演进计划 (Aggressive Strategy)

> **版本**: 1.0.0
> **状态**: 提案 (Proposed)
> **日期**: 2026-03-03
> **策略**: 激进演进 (Aggressive) - 快速剥离、重构与强制对齐

## 1. 核心目标 (Strategic Objectives)

基于架构审查报告，本计划旨在通过**激进重构**手段，在最短时间内消除架构偏差，建立绝对的体系一致性。

1.  **架构一致性 (Architectural Consistency)**: 严格执行 7-Chakra 微内核分形架构，清除任何跨层级污染。
2.  **体系一致性 (System Consistency)**: 统一接口标准、依赖管理、错误处理与安全策略。
3.  **内核纯净性 (Kernel Purity)**: 将所有非核心业务逻辑（如 MCP 服务、具体执行编排）移出微内核。

## 2. 演进路线图 (Evolution Roadmap)

我们将采用并行推进的策略，分为三个紧密衔接的阶段。

### 阶段一：基础固化与依赖锁定 (Phase 1: Foundation & Lockdown)
**目标**: 消除环境不确定性，为重构提供稳固地基。

*   **T1.1 依赖锁定**:
    *   废弃 `requirements.txt` (散乱模式)。
    *   引入 `requirements/core.txt`, `requirements/dev.txt`, `requirements/domains/*.txt` 分层管理。
    *   解决 `sentence-transformers` 等冲突，锁定核心版本。
*   **T1.2 目录结构清理**:
    *   移除项目根目录下的临时脚本 (`scripts/`, 散落的 `test_*.py`)。
    *   强制归档旧文档与临时数据到 `organs/D-Excretion/data/archive/`。
*   **T1.3 统一接口定义**:
    *   在 `nucleus/` 下创建 `interfaces/` 包（作为 `Z-Microkernel` 的逻辑延伸但物理分离）。
    *   定义 `IWorker`, `IRole`, `IMemory`, `ISecurity` 等核心 ABC。

### 阶段二：内核外科手术 (Phase 2: Microkernel Surgery)
**目标**: 实现微内核的绝对纯净与服务化。

*   **T2.1 MCP 服务剥离**:
    *   将 `nucleus/Z-Microkernel/organs/mcp_server` 移动至 `bin/services/mcp_server` 或 `organs/D-Gateway`。
    *   微内核仅保留 `BOS-URI` 路由表与能力注册表引用。
*   **T2.2 编排逻辑下沉**:
    *   审查 `Z-Microkernel`，将任何涉及具体任务执行步骤的代码移至 `organs/D-Execution`。
    *   微内核只负责"信号转发"，不负责"业务编排"。
*   **T2.3 接口重构**:
    *   修改所有 `D-Domains` 的导入路径，指向新的 `nucleus/interfaces`。
    *   消除 `sys.path.append` 魔法，使用相对导入或包安装模式。

### 阶段三：安全与治理强制化 (Phase 3: Enforcement & Governance)
**目标**: 将规则从"文档"变为"代码"。

*   **T3.1 强制安全网关**:
    *   在 `Z-Microkernel` 实现 `SyscallGateway`。
    *   拦截所有 `BaseMembrane` 的 IO 调用，强制进行 `D-Immunity` 鉴权。
*   **T3.2 统一错误处理**:
    *   定义 `BOSError` 及其子类体系。
    *   所有 Organ 必须抛出标准异常，禁止裸露的 `Exception`。
*   **T3.3 自动化架构守护**:
    *   编写 CI 脚本，在 PR 阶段检查目录结构合规性与依赖引用方向（禁止 D-Domain 互相直接引用）。

## 3. 详细执行任务清单 (Execution Tasks)

### 3.1 立即行动 (Immediate Actions)

- [ ] **[Foundation]** 创建 `requirements/` 目录结构并拆分依赖。
- [ ] **[Cleanup]** 移动 `nucleus/Z-Microkernel/organs/mcp_server` 到 `organs/D-Gateway` (新建)。
- [ ] **[Interface]** 创建 `nucleus/interfaces` 包骨架。

### 3.2 关键重构 (Refactoring)

- [ ] **[Refactor]** 修改 `RoleWorkerMapper` 使用新的接口定义，解耦对 `RoleManager` 的直接实现依赖。
- [ ] **[Refactor]** 清理 `bos_agent_router_bridge.py` 中的硬编码路径，改为配置注入。
- [ ] **[Security]** 在 `BaseMembrane` 中集成 `ImmunityGuard.check_permission()`。

## 4. 风险评估与缓解 (Risk Assessment)

| 风险点 | 影响 | 缓解措施 |
| :--- | :--- | :--- |
| **导入路径断裂** | 系统无法启动 | 使用 `sed` 批量替换前，先建立完整的单元测试覆盖；保留兼容层 shim 暂时重定向。 |
| **数据丢失** | 迁移数据库时丢失状态 | 在执行任何文件移动前，对 `data/` 目录进行完整冷备份。 |
| **开发中断** | 重构期间功能不可用 | 采用"旁路开发"模式：新建 `v2` 目录结构，验证通过后再切换入口。 |

## 5. 成功标准 (Success Criteria)

1.  **Clean Architecture**: `Z-Microkernel` 代码行数减少 30% 以上。
2.  **No Cyclic Deps**: `pylint` 或 `import-linter` 检查无循环依赖。
3.  **Unified Ops**: 所有组件均通过 `bin/bos` 统一管理，无裸奔脚本。
4.  **Security Gate**: 100% 的敏感操作（文件写、网络发）经过免疫层审计。

---
*Plan formulated by Trae Assistant (Role: Architect)*
