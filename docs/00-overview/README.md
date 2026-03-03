---
Type: Law
Status: ACTIVE
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
Layer: L2
Constraint: "[!]"
Membrane:
  Protocol: Standard_Contract_v1
  Interfaces:
  - name: lint
    hook: Z-Spore/engine/primordial_toolkit.py
    desc: 根据此标准执行格式化或规范检查。
  Constraints:
  - trigger: POST_WRITE
    action: audit_compliance
    desc: 产出物必须 100% 符合此标准细则。
Class: Gene
Created: '2026-03-02'
Updated: '2026-03-02'
Version: 1.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
Summary: 项目概览文档，提供 SharedBrain 项目文档的导航入口和文档结构说明，包括分层信息架构（00-90系列）和使用指南
Tags:
- overview
- navigation
- documentation-structure
- getting-started
---

# 项目概览

欢迎来到 SharedBrain 项目文档！

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Documentation_Navigation(System) :
    Define(Hierarchy) : [00-Overview, 10-Strategy, 20-Architecture,
                        30-Implementation, 40-Operations, 50-Reference, 90-Internal]
    Define(Navigation) : User → Hierarchy → Relevant_Content
□ (Navigation_Complete ↔ ∀ user ∈ Users: ∃ path ∈ Hierarchy: Accessible(user, path))
Constraint: "[!]" (Hierarchical_Accessibility)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识     | 描述                                             | 级别      |
| :------- | :----------------------------------------------- | :-------- |
| **[!!]** | **导航完整性**: 所有层级必须有清晰的入口和说明。 | MANDATORY |
| **[!]**  | **受众匹配**: 内容必须明确目标受众和使用场景。   | MANDATORY |

## 快速导航

- [产品概述](01-product-overview.md) - 了解 SharedBrain 是什么
- [快速开始](02-quick-start.md) - 5 分钟上手指南
- [文档结构](#文档结构) - 了解文档组织方式

## 文档结构

本文档库采用分层信息架构，按照决策层次和时间维度组织：

```
docs/
├── 00-overview/          # 📖 项目概览（你在这里）
├── 10-strategy/          # 🎯 战略层 - 为什么做、做什么
├── 20-architecture/      # 🏗️  架构层 - 怎么设计
├── 25-implementation/    # 🔨 实施层 - 怎么执行 (旧称 30-implementation)
├── 30-user-guides/       # 📘 用户指南 - 怎么使用
├── 40-operations/        # ⚙️  运维层 - 怎么维护
├── 50-reference/         # 📚 参考层 - 技术参考
└── 90-internal/          # 🔒 内部文档
```

## 文档层次说明

### 战略层 (10-strategy/)
- **目的**：定义产品愿景、方向和路线图
- **受众**：决策者、产品经理、架构师
- **内容**：愿景文档、产品路线图、战略决策记录

### 架构层 (20-architecture/)
- **目的**：定义系统架构和设计决策
- **受众**：架构师、技术负责人、高级开发者
- **内容**：系统架构、领域架构、架构决策记录 (ADR)

### 实施层 (25-implementation/)
- **目的**：具体项目的实施计划和任务
- **受众**：开发团队、项目经理
- **内容**：进行中的项目、已完成的项目、任务模板

### 用户指南 (30-user-guides/)
- **目的**：面向最终用户的操作手册
- **受众**：Masters, Architects, Avatars
- **内容**：Holo-Swarm 手册、操作员手册

### 运维层 (40-operations/)
- **目的**：系统部署、监控和维护指南
- **受众**：运维工程师、SRE
- **内容**：部署指南、监控配置、故障排查

### 参考层 (50-reference/)
- **目的**：技术参考、API 文档和深度分析
- **受众**：所有开发者
- **内容**：API 文档、技术指南、深度剖析 (Deep Dive)

### 内部文档 (90-internal/)
- **目的**：团队内部协作和历史记录
- **受众**：核心团队
- **内容**：会议记录、迁移日志、验证报告

## 如何使用本文档

### 新成员入门
1. 阅读 [产品概述](product-overview.md)
2. 跟随 [快速开始](quick-start.md)
3. 浏览 [系统架构](../20-architecture/system/)
4. 查看 [用户指南](../50-reference/guides/)

### 开发者
1. 查看 [技术文档](../50-reference/technical/)
2. 参考 [API 文档](../50-reference/api/)
3. 了解 [当前项目](../30-implementation/active/)

### 架构师
1. 查看 [战略规划](../10-strategy/)
2. 阅读 [架构文档](../20-architecture/)
3. 参与 [架构决策](../20-architecture/adr/)

## 文档贡献

- 遵循 [命名规范](../50-reference/standards/01-naming-convention.md)
- 使用 Markdown 格式
- 保持文档简洁清晰
- 及时更新过时内容

## 迁移说明

本文档库于 2026-03-02 进行了重大重组，采用分层信息架构。

- 旧路径仍然可用（符号链接）
- 过渡期：3-6 个月
- 详见 [迁移指南](../MIGRATION_GUIDE.md)

---

**最后更新**：2026-03-02
**维护者**：架构团队
