---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 规格说明 (Specification): SharedBrain B-OS 全域演进端到端实装

## 1. 概述 (Overview)
本次 Track 旨在全面激活 SharedBrain B-OS 的核心演进回路。通过实装法律蒸馏（降低治理熵）、多 Agent 协作大合奏（验证合并能力）以及物理代谢落地（建立资源约束），将系统从“静态框架”推向“动态运行态”。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 法律语义蒸馏 (P0)
- **语义重组**: 利用 `D_Genesis` 自动扫描 `.trash/legacy_laws/` 中的归档文件。
- **协议填充**: 将蒸馏出的核心法律语义（如 EU 定义、审计钩子、Symphony 四阶段等）回填至 `nucleus/Z-Core/L2-Law/distilled/` 下的五个主协议文件。
- **冗余消除**: 确保新协议中不再包含 ACT/HER 重复逻辑。

### 2.2 协作大合奏验证 (P1)
- **并发重构任务**: 发起一次模拟的“大合奏”，由 3-5 个虚拟 Agent 沙盒并发修改核心模块（如 `BaseMembrane`）。
- **Structural Merger 实战**: 验证合并器能否处理 AST 级的函数新增与冲突。
- **@Devil 决策闭环**: 验证 `@Devil` 审计网关能否在合并前根据 Rule-A 美学公理拦截低质量补丁。

### 2.3 物理代谢落地 (P2)
- **资源采集器**: 在 `BaseMembrane` 中引入物理资源采集逻辑（映射至 `psutil` 或 Token 计数）。
- **动态 EU 扣减**: `EnergyLedger` 支持根据物理开销动态扣减 EU。
- **可配置熔断机制**: 
    - 模式 A (Strict): EU 耗尽强制抛出 `StarvationError` 熔断。
    - 模式 B (Advisory): 仅记录负债，供后续审计。

## 3. 验收标准 (Acceptance Criteria)
- **法律层**: 五大主协议文件内容充实，语义覆盖率达 90% 以上。
- **协作层**: 成功完成一次 3 Agent 并发重构任务，且合并后代码语法正确，功能一致。
- **代谢层**: 模拟 Hallucination 死循环任务，观察 EU 扣减情况，并验证熔断开关的有效性。

## 4. 范围外 (Out of Scope)
- 跨主机（多物理节点）的真实网络延迟模拟。
- 法律条文在 LLM 中的实时 Embedding 优化。