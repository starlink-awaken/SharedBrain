# 规格说明 (Specification): SharedBrain B-OS 战略迭代与全域演进实装

## 1. 概述 (Overview)
本次 Track 旨在全面实装《SharedBrain B-OS 全域演进白皮书》中定义的战略蓝图。我们将通过物理层重构、功能补全以及治理优化，将系统推向具备高韧性、高并发冲突处理能力及初步自进化潜力的“数字生命”完全体。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 物理层激进重构 (P0)
- **SSOT 符号链接化**: 物理删除 `nucleus/Z-Core/L0-Genome` 中的所有冗余文件，强制替换为指向 `nucleus/Z-Spore/dna` 的相对符号链接。
- **器官命名空间归一化**: 强制合并所有 `D_` 前缀目录至 `D-` 命名空间，并执行全局代码重构以适配新的导入路径。
- **原子持久化迁移**: 将所有器官数据库驱动升级为支持 WAL (Write-Ahead Logging) 模式，并配置全局 `busy_timeout`。

### 2.2 协作与寻址闭环 (P1)
- **Structural Merger (合并器)**: 实现基于 AST 或统一补丁机制的代码冲突自动仲裁器官。
- **@Devil 审计网关**: 在 Symphony 协议的 Convergence 阶段集成 `@Devil` 人格，执行 ruthlessness 架构审查。
- **BOSUri 对象化**: 将所有基于字符串切割的路由逻辑替换为严谨的 `BOSUri` 模型类，并引入 Pydantic 校验。

### 2.3 韧性与治理蒸馏 (P2)
- **持久化角色状态**: 实现基于 SQLite 的 `RoleRuntimeStateStorage`，确保 Daemon 重启后任务会话无感恢复。
- **法律五大协议精简**: 执行“吞噬与合成”逻辑，将 180+ 法律文件提炼为五个核心域协议。
- **高性能审计缓存**: 在微内核层实现规则匹配缓存，显著降低 PreAudit 神经延迟。

### 2.4 分布式演进原型 (P3)
- **全域突触 (Universal Synapse)**: 实现基于 DHT 的分布式寻址原型，支持跨节点调用。
- **自进化闭环**: 设计并验证 `D-Genesis` 自动回馈 DNA 的“技能提取”回路。

## 3. 验收标准 (Acceptance Criteria)
- **物理验证**: `ls -la` 检查无冗余物理文件，`tree` 检查无 `D_` 目录。
- **高强度闭环验证**: 
    - 模拟 3 个 Agent 并发修改同一 DNA，系统能自动完成冲突合并。
    - 模拟任务执行期间执行 `kill -9` 杀死 Daemon，重启后 Agent 必须能够 100% 接续任务。
- **性能验证**: 审计匹配速度提升 >50%。

## 4. 范围外 (Out of Scope)
- 生产环境的集群部署运维工具。
- 超出五大主协议范围的细碎法律条文迁移（由 D-Excretion 后续处理）。