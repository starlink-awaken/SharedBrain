---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: 全域体验升维与架构淬炼 (Omni-UX & Architecture Refinement)

## 1. Overview
本音轨旨在对 SharedBrain B-OS 进行一次“大满贯”级别的全域功能与体验迭代。不同于局部的修复，本次演化将同时横跨所有核心功能区（Daemon、Swarm、Memory、Ecosystem），在追求交互混合美学（TUI 与 Programmable 并重）的同时，深入架构底层进行重构、加固与测试覆盖，最终实现产品文档的全面对齐与升维。

## 2. Functional Requirements
### 2.1 全域交互美学与一致性 (REQ-UX)
- **REQ-UX1: Hybrid UX 范式**：所有 CLI 指令默认提供具备“极客美学”的 TUI 交互输出，同时必须支持严谨的 `--json` 格式以便脚本化调用。
- **REQ-UX2: 智能容错与引导**：全面增强异常捕获机制，提升 "Did you mean?" 智能补全和错误恢复的指引深度。
- **REQ-UX3: 帮助文档体系化**：重构 `bin/bos help` 体系，提供跨指令的统一、清晰、具有生物学隐喻的 Epilog 与 Example。

### 2.2 核心功能深度优化 (REQ-FUNC)
- **REQ-F1: Daemon & Lifecycle**：优化节点冷启动、守护进程生命周期管理及状态（status）反馈的颗粒度。
- **REQ-F2: Task & Swarm**：细化 `vision` 与 `task` 的执行可视化，提升任务路由和状态流转的透明度。
- **REQ-F3: Memory & Intelligence**：强化 `memory` 查询的语义关联与 CRDT 联邦同步的反馈体验。
- **REQ-F4: Ecosystem & Plugins**：标准化 `mcp` 与 `plugin` 指令，打通扩展组件与系统核心的无缝感知。

### 2.3 架构淬炼与质量护栏 (REQ-ARCH)
- **REQ-A1: 深度重构与类型收敛**：清除遗留的技术债，严格执行 Python Type Hints（PEP 484），提升代码可读性。
- **REQ-A2: 测试全覆盖**：针对本次优化的所有边界路径与核心逻辑，补充单元测试与 E2E 场景测试，确保质量闭环。

## 3. Documentation Requirements (REQ-DOCS)
- **DOC-1**: 更新并对齐 `conductor/product.md` 与 `conductor/tech-stack.md`。
- **DOC-2**: 在 `docs/` 目录下生成或更新《B-OS 用户操作手册 (User Manual)》。

## 4. Acceptance Criteria
- [ ] 所有 CLI 指令（至少 15 个子命令）通过严格的 Hybrid UX 测试（标准模式 vs JSON 模式）。
- [ ] 架构负债（TODOs/FIXMEs）在核心交互层清零。
- [ ] 自动化测试覆盖率显著提升，全量回归测试 100% 绿灯。
- [ ] 产品定义、技术栈与用户手册三维文档同步发布。