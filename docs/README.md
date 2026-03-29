# 📚 SharedBrain B-OS 文档中心

> B-OS v10.0.0 | 简洁、清晰、易用的文档导航

---

## 🗺️ 快速导航

根据您的角色选择入口：

| 如果您是... | 从这里开始 | 关键文档 |
|------------|-----------|---------|
| 👤 **最终用户** | [01-users/](01-users/) | [快速开始](01-users/01-getting-started/02-quick-start.md) → [用户手册](01-users/02-user-manual/user-manual.md) → [CLI 指南](01-users/03-guides/cli-guide.md) |
| 💻 **开发者** | [02-developers/](02-developers/) | [架构概览](02-developers/02-architecture/) → [API 参考](02-developers/03-api/) → [贡献指南](02-developers/01-contributing/03-contributing.md) |
| ⚙️ **运维/SRE** | [03-operations/](03-operations/) | [部署指南](03-operations/deployment.md) → [运维手册](03-operations/runbook.md) → [故障排查](03-operations/troubleshooting.md) |
| 📊 **项目经理** | [04-releases/](04-releases/) | [路线图](04-releases/roadmap.md) → [变更日志](04-releases/changelog.md) |
| 🤖 **AI Agent** | [../AGENTS/](https://github.com/starlink-awaken/SharedBrain/tree/main/AGENTS) | Agent 专属上下文 |

---

## 📁 文档结构

```
docs/
├── README.md                    # 文档总入口 (您在这里)
├── 01-users/           # 👤 用户文档
│   ├── README.md
│   ├── 01-getting-started/      # 快速开始
│   ├── 02-user-manual/          # 用户手册
│   ├── 03-guides/               # 操作指南 (CLI、Swarm 等)
│   └── 04-faq/                  # 常见问题与术语
├── 02-developers/      # 💻 开发者文档
│   ├── README.md
│   ├── 01-contributing/         # 贡献指南
│   ├── 02-architecture/         # 架构设计
│   ├── 03-api/                  # API 参考
│   ├── 04-plugin-dev/           # 插件开发
│   └── 05-reference/            # 参考文档
├── 03-operations/      # ⚙️ 运维文档
│   └── README.md
├── 04-releases/        # 🚀 发布与路线图
│   └── README.md
├── 05-agents/          # 🤖 Agent 使用指南
│   └── README.md
├── 99-internal/        # 🔒 内部资料 (过程文档、报告、ADR)
│   └── README.md
└── codemaps/           # 🗺️ 代码地图
    └── README.md
```

---

## 📖 推荐阅读路径

### 新用户入门
1. [快速开始](01-users/01-getting-started/02-quick-start.md) - 5 分钟上手
2. [用户手册](01-users/02-user-manual/user-manual.md) - 系统了解
3. [CLI 指南](01-users/03-guides/cli-guide.md) - 命令行操作
4. [故障排查](03-operations/troubleshooting.md) - 常见问题

### 开发者入门
1. [架构概览](02-developers/02-architecture/) - 理解系统设计
2. [API 参考](02-developers/03-api/) - 接口文档
3. [贡献指南](02-developers/01-contributing/03-contributing.md) - 如何参与
4. [开发工具目录](02-developers/05-reference/52-devtools-catalog.md) - 工具介绍

### 运维部署
1. [部署指南](03-operations/deployment.md) - 生产环境部署
2. [运维手册](03-operations/runbook.md) - 日常运维
3. [健康检查](03-operations/health-check.md) - 监控检查
4. [故障排查](03-operations/troubleshooting.md) - 问题解决

---

## 🔒 内部资料

[99-internal/](99-internal/) 目录包含过程文档、分析报告、ADR 等内部资料：

- **01-reports/** - 各类分析报告
- **02-plans/** - 计划和路线图草案
- **03-adrs/** - 架构决策记录
- **04-archive/** - 归档的历史文档
- **05-wip/** - 进行中工作

> ⚠️ 注意：内部资料可能包含过时信息，仅供参考。

---

## 🗺️ 代码地图

查看 [codemaps/](codemaps/) 了解各子系统代码结构：

- [D-Execution](codemaps/D-Execution.md) - 执行系统
- [D-Gateway](codemaps/D-Gateway.md) - 网关系统
- [D-Governance](codemaps/D-Governance.md) - 治理系统
- [D-Memory](codemaps/D-Memory.md) - 内存系统
- [D-Voice](codemaps/D-Voice.md) - 语音系统

---

## 🤖 AI Agent 专属

如果您是 AI Agent（Claude、Gemini 等），请访问：

👉 **[../AGENTS/](../AGENTS/)** — Agent 专属上下文和指令

包含：
- 系统宪法 (SOUL)
- 架构原则
- 硬性约束
- 当前状态
- 操作指南

---

## 📝 文档规范

- 文件命名：使用小写，短横线连接（如 `quick-start.md`）
- 文档格式：Markdown，带 YAML frontmatter
- 内部资料统一放入 `99-internal/`

---

## 🔄 文档变更

查看 [变更日志](04-releases/changelog.md) 了解文档更新历史。

重构记录：[DOCUMENTATION_REFACTORING.md](DOCUMENTATION_REFACTORING.md)

---

*最后更新：2026-03-29 | 文档重构完成*
