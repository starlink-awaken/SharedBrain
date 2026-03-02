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
Version: 3.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
Summary: SharedBrain 文档中心门户，提供分层信息架构和快速导航
Tags:
- documentation
- portal
- navigation
---

# SharedBrain 文档中心

> **版本**: 3.0.0 | **更新日期**: 2026-03-02 | **状态**: 🟢 ACTIVE

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
Documentation_Portal(Structure) :
    Define(Hierarchical_Architecture) : [00-Overview, 10-Strategy, 20-Architecture,
                                       30-Implementation, 40-Operations, 50-Reference, 90-Internal]
    Define(Navigation_System) : Quick_Links ↔ Decision_Making ↔ Technical_Depth
    Define(Information_Flow) : Strategic_Design → Implementation → Reference
□ (Portal_Complete ↔ ∀ layer ∈ Layers: Has(layer, Documentation))
Constraint: "[!]" (Layered_Information_Architecture)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识 | 描述 | 级别 |
| :--- | :--- | :--- |
| **[!!]** | **分层强制**: 文档必须按照决策层次和时间维度组织。 | MANDATORY |
| **[!]** | **导航完整性**: 必须提供快速导航到所有主要文档。 | MANDATORY |
| **[?]** | **版本跟踪**: 必须记录文档版本和更新日期。 | OPTIONAL |

## 🎯 快速导航

### 新手入门
1. **[产品概述](00-overview/product-overview.md)** - 了解 SharedBrain 是什么
2. **[快速开始](00-overview/quick-start.md)** - 5分钟上手指南
3. **[用户指南](50-reference/guides/30-user-guide.md)** - 详细使用说明

### 技术深入
1. **[系统架构](20-architecture/system/20-system-architecture.md)** - 微内核分形架构详解
2. **[开发者指南](50-reference/technical/40-developer-guide.md)** - 开发环境和扩展开发
3. **[部署指南](40-operations/deployment/50-deployment-guide.md)** - 生产环境部署

### 参考资料
1. **[项目文档总结](50-reference/project-documentation-summary.md)** - 项目完整概览
2. **[内部文档](90-internal/)** - 系统内部运行文档
3. **[战略规划](10-strategy/roadmap/)** - 演化规划和架构设计

## 📚 文档结构

本文档库采用分层信息架构，按照决策层次和时间维度组织：

```
docs/
├── 00-overview/          # 📖 项目概览
│   ├── product-overview.md
│   └── quick-start.md
│
├── 10-strategy/          # 🎯 战略层 - 为什么做、做什么
│   ├── vision/           # 产品愿景
│   ├── roadmap/          # 产品路线图
│   └── decisions/        # 战略决策记录
│
├── 20-architecture/      # 🏗️  架构层 - 怎么设计
│   ├── system/           # 系统架构
│   ├── domain/           # 领域架构
│   └── adr/              # 架构决策记录
│
├── 30-implementation/    # 🔨 实施层 - 怎么执行
│   ├── active/           # 进行中的项目
│   ├── completed/        # 已完成的项目
│   └── templates/        # 任务模板
│
├── 40-operations/        # ⚙️  运维层 - 怎么维护
│   ├── deployment/       # 部署指南
│   ├── monitoring/       # 监控配置
│   └── troubleshooting/  # 故障排查
│
├── 50-reference/         # 📚 参考层 - 技术参考
│   ├── api/              # API 文档
│   ├── technical/        # 技术文档
│   ├── guides/           # 用户指南
│   └── glossary/         # 术语表
│
└── 90-internal/          # 🔒 内部文档
    ├── DIGESTION_LEDGER.md
    ├── WORKSPACE_COGNITIVE_MAP.md
    └── full_system.hifi.json
```

## 📖 按角色导航

### 我是产品经理/决策者
**学习路径**: 产品概述 → 项目文档总结 → 战略规划 → 系统架构

- [产品概述](00-overview/product-overview.md) - 产品价值和定位
- [项目文档总结](50-reference/project-documentation-summary.md) - 完整项目概览
- [战略规划](10-strategy/roadmap/) - 产品路线图和演化规划
- [系统架构](20-architecture/system/) - 整体架构设计

### 我是架构师/技术负责人
**学习路径**: 系统架构 → 领域架构 → 架构决策 → 战略规划

- [系统架构](20-architecture/system/) - 整体架构设计
- [领域架构](20-architecture/domain/) - 领域模型和设计
- [架构决策记录](20-architecture/adr/) - ADR 文档
- [战略规划](10-strategy/roadmap/) - 演化规划和设计决策

### 我是开发者
**学习路径**: 快速开始 → 开发者指南 → 系统架构 → 当前项目

- [快速开始](00-overview/quick-start.md) - 环境搭建
- [开发者指南](50-reference/technical/40-developer-guide.md) - 开发流程和规范
- [系统架构](20-architecture/system/) - 架构理解
- [当前项目](30-implementation/active/) - 进行中的任务

### 我是运维人员
**学习路径**: 部署指南 → 监控配置 → 故障排查

- [部署指南](40-operations/deployment/) - 部署和运维
- [监控配置](40-operations/monitoring/) - 系统监控
- [故障排查](40-operations/troubleshooting/) - 问题诊断

### 我是最终用户
**学习路径**: 产品概述 → 快速开始 → 用户指南

- [产品概述](00-overview/product-overview.md) - 了解产品
- [快速开始](00-overview/quick-start.md) - 快速上手
- [用户指南](50-reference/guides/) - 详细使用

## 🗂️ 文档层次说明

### 00-overview/ - 项目概览
**目的**: 快速了解项目和上手  
**受众**: 所有人  
**更新频率**: 季度

**包含内容**:
- 产品概述
- 快速开始指南
- 文档导航

### 10-strategy/ - 战略层
**目的**: 定义产品愿景、方向和路线图  
**受众**: 决策者、产品经理、架构师  
**更新频率**: 季度/年度

**包含内容**:
- 产品愿景文档
- 产品路线图
- 战略决策记录

### 20-architecture/ - 架构层
**目的**: 定义系统架构和设计决策  
**受众**: 架构师、技术负责人、高级开发者  
**更新频率**: 月度/季度

**包含内容**:
- 系统架构文档
- 领域架构文档
- 架构决策记录 (ADR)

### 30-implementation/ - 实施层
**目的**: 具体项目的实施计划和任务  
**受众**: 开发团队、项目经理  
**更新频率**: 每日/每周

**包含内容**:
- 进行中的项目
- 已完成的项目
- 任务模板

### 40-operations/ - 运维层
**目的**: 系统部署、监控和维护指南  
**受众**: 运维工程师、SRE  
**更新频率**: 持续更新

**包含内容**:
- 部署指南
- 监控配置
- 故障排查手册

### 50-reference/ - 参考层
**目的**: 技术参考和 API 文档  
**受众**: 所有开发者  
**更新频率**: 随代码更新

**包含内容**:
- API 文档
- 技术指南
- 用户手册
- 术语表

### 90-internal/ - 内部文档
**目的**: 系统内部运行文档  
**受众**: 系统维护者  
**更新频率**: 自动生成

**包含内容**:
- 消化账本
- 认知地图
- 系统配置

## 🔗 相关资源

### 核心文档
- **[SOUL.md](../../SOUL.md)** - 数字生命宪法
- **[README.md](../../README.md)** - 系统入口和概览

### 代码资源
- **nucleus/Z-Spore/** - 生命种子和原型库
- **nucleus/Z-Core/** - 核心公理和治理规则
- **organs/D-Domains/** - 功能域实现

### 支持资源
- **bin/** - 实用工具脚本
- **support/lib/** - 公共库
- **support/tests/** - 测试用例

## 📝 文档约定

### 符号说明
- `[!]` - 重要约束，必须遵守
- `[!!]` - 神圣保护，绝对不可违背
- `≝` - 形式化定义
- `⊢` - 逻辑推导
- `→` - 流程或蕴含关系

### 状态标识
- 🟢 ACTIVE - 活跃使用中
- 🟡 BETA - 测试阶段
- 🔴 DEPRECATED - 已废弃
- ⚪ PLANNED - 计划中

### 文档命名规范
详见 [命名规范](NAMING_CONVENTION.md)

## 💡 使用建议

### 学习路径

**初学者** (1-2 周):
```
Day 1:    产品概述
Day 2-3:  快速开始 + 环境搭建
Day 4-7:  用户指南 + 实践操作
Week 2:   系统架构 + 核心概念
```

**开发者** (2-4 周):
```
Week 1:   完成初学者路径
Week 2:   开发者指南 + 环境搭建
Week 3:   实践扩展开发
Week 4:   深入架构和协议
```

**架构师** (4-8 周):
```
Week 1-2: 完成开发者路径
Week 3-4: 深入核心层和功能域
Week 5-6: 协议与标准
Week 7-8: 演化机制和设计
```

## 🔄 文档迁移说明

本文档库于 2026-03-02 进行了重大重组，采用分层信息架构。

- **过渡期**: 3-6 个月
- **旧路径**: 通过符号链接仍然可用
- **建议**: 使用新路径访问文档
- **详情**: 查看 [迁移指南](MIGRATION_GUIDE.md)

### 旧路径映射

| 旧路径 | 新路径 |
|--------|--------|
| `docs/architecture/` | `docs/20-architecture/system/` |
| `docs/plans/` | `docs/10-strategy/roadmap/` |
| `docs/task/` | `docs/30-implementation/` |
| `docs/operations/` | `docs/40-operations/deployment/` |
| `docs/technical/` | `docs/50-reference/technical/` |
| `docs/user-guides/` | `docs/00-overview/` + `docs/50-reference/guides/` |
| `docs/reference/` | `docs/00-overview/` + `docs/50-reference/` |
| `docs/internal/` | `docs/90-internal/` |

## 📞 获取支持

### 文档问题
- 发现文档错误或不清晰
- 建议添加新的文档内容
- 提交 RFC 提案

### 技术支持
- 使用问题咨询
- Bug 报告
- 功能请求

### 联系方式
- **维护者**: @Prime
- **项目**: SharedBrain Digital Life System

---

**开始探索**: 选择上方适合你的导航路径，开始 SharedBrain 之旅！

**维护者**: @Prime  
**文档版本**: 3.0.0  
**最后更新**: 2026-03-02
