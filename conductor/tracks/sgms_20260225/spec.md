---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-20
Layer: L4
---

# Specification: Sovereign Governance & Maintenance System (SGMS)

## 1. Overview
该 Track 旨在为 SharedBrain 构建一个闭环的、高度智能化的治理与运维体系。系统将整合现有的 `synapse.py` (检索与审计)、`ils_core.py` (拦截与约束)、`gardener.py` (自愈) 等工具，形成一套涵盖“事前、事中、事后”的全链路自动化机制，确保系统在持续演化过程中始终符合 L0 核心公理。

## 2. Functional Requirements
*   **事前约束 (Pre-action Constraint)**:
    *   在任务执行前，通过 `synapse.py` 和静态扫描工具对意图进行合规性预判。
    *   强制执行命名规范和层级引用检查。
*   **事中拦截 (In-action Interception)**:
    *   强化 `ILS` 动态代理，实时拦截越权操作或违反 Rule-R/T/I 的指令。
    *   实现语义级的指令过滤。
*   **事后审计 (Post-action Audit)**:
    *   通过 `Event Bus` 记录所有关键行为的 TraceID 和数字签名。
    *   自动生成每日/每会话的合规性报告。
*   **异常修复 (Anomaly Repair)**:
    *   **Level 1**: 触发 `gardener.py` 进行物理级自动回滚。
    *   **Level 2**: 激活 LLM 智能修正模式，修复断链、语法错误及命名违规。
    *   **Level 3**: 向 @Prime 发送结构化修复建议，等待最终决策。
*   **复盘迭代 (Retro Iteration)**:
    *   从修复记录中提取“失败模式”，自动生成新的治理规则或 GENE 补丁。

## 3. Non-Functional Requirements
*   **性能 (Efficiency)**: 拦截逻辑对系统响应的延迟增加应控制在 50ms 以内。
*   **可靠性 (Reliability)**: 治理系统本身必须具备“防篡改”能力，代码锁定在 L0/L1 层。
*   **可观测性 (Observability)**: 所有治理动作必须在仪表盘实时可见。

## 4. Acceptance Criteria
*   [ ] 成功整合所有离散治理脚本到统一的 `brain` 接口。
*   [ ] 模拟一次 P0 级违规操作，系统能够 100% 拦截并触发自动回滚。
*   [ ] 能够自动修复 10+ 存量断链或命名违规并生成报告。
*   [ ] 治理仪表盘能够正确渲染实时拦截流和审计指标。

## 5. Out of Scope
*   本 Track 不涉及物理硬件层面的隔离（如真实的 Wasm 运行时隔离），仅限逻辑和文件系统级别的保护。
