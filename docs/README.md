# 📚 SharedBrain B-OS Documentation

> B-OS v8.0.0-OMEGA | 完整技术文档库 | 命名规范: kebab-case

## 🗺️ 文档导航

| 目录 | 内容 | 适合读者 |
|------|------|---------|
| [00-overview/](00-overview/) | 产品概览、快速开始、术语表 | 新用户 |
| [10-strategy/](10-strategy/) | 策略规划、路线图、需求分析 | 决策者 |
| [15-research/](15-research/) | 市场研究、竞争分析、技术评估 | 研究人员 |
| [20-architecture/](20-architecture/) | 系统架构、RFC、设计蓝图 | 架构师 |
| [25-implementation/](25-implementation/) | 实施计划、里程碑、团队计划 | 开发者 |
| [30-user-guides/](30-user-guides/) | 用户手册、CLI指南、扩展开发 | 终端用户 |
| [35-releases/](35-releases/) | 发布说明、变更日志 | 所有用户 |
| [40-operations/](40-operations/) | 运维部署、故障排查 | 运维人员 |
| [50-reference/](50-reference/) | 参考文档、API规范 | 开发者 |
| [60-api/](60-api/) | API参考、OpenAPI定义 | 接口开发者 |
| [90-internal/](90-internal/) | 内部文档、审计报告 | 核心团队 |

## 🚀 快速开始

```bash
# 新用户从这里开始
cat docs/00-overview/02-quick-start.md

# 了解架构
cat docs/20-architecture/21-b-os-architecture.md

# API 参考
cat docs/60-api/60-openapi-guide.md
```

## 📝 命名规范

本文档库采用统一的 **kebab-case** 命名规范：

- ✅ 推荐: `quick-start.md`, `user-manual.md`, `api-reference.md`
- ❌ 避免: `QuickStart.md`, `user_manual.md`, `API Reference.md`

## 📊 文档统计

```bash
# 统计文档数量
find docs -name "*.md" | wc -l

# 查看最近更新
ls -lt docs/**/AGENTS.md | head -10
```

## 🔄 更新记录

- **2026-03-25**: 全面整理文档结构，统一命名规范为 kebab-case
- **2026-03-25**: 合并重复目录 (conf, examples, blueprint, analysis)
- **2026-03-25**: 为所有子目录添加 AGENTS.md 导航文件
