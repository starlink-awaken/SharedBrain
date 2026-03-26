# 📚 SharedBrain B-OS Documentation

> B-OS v8.0.0-OMEGA | canonical docs index | kebab-case

## 目录原则

`docs/` 只做文档导航和权威说明，不承载运行代码。当前结构按“对外入口 → 设计与实现 → 使用与参考 → 内部治理 → 归档”分层组织。

## 主导航

| 目录 | 角色 | 读者 |
|------|------|------|
| [00-overview/](00-overview/) | 产品入口、快速开始、术语与贡献 | 新读者 |
| [10-strategy/](10-strategy/) | 战略、路线图、需求与决策 | 决策者 |
| [15-research/](15-research/) | 研究、评估、外部分析 | 研究人员 |
| [20-architecture/](20-architecture/) | 当前架构、协议、蓝图 | 架构师 |
| [25-implementation/](25-implementation/) | 活跃实施、里程碑、模板 | 开发者 |
| [30-user-guides/](30-user-guides/) | 用户手册、CLI、扩展指南 | 操作用户 |
| [35-releases/](35-releases/) | 发布说明、版本变更 | 所有人 |
| [40-architecture/](40-architecture/) | 架构决策、补充架构文档 | 架构评审者 |
| [40-operations/](40-operations/) | 运维、部署、排障、演练 | 运维/SRE |
| [50-reference/](50-reference/) | 稳定参考、标准、白皮书 | 开发者/架构师 |
| [60-api/](60-api/) | API、OpenAPI、集成参考 | 集成开发者 |
| [plans/](plans/) | 临时计划、策略草案 | 规划者 |
| [knowledge/](knowledge/) | 知识管理子系统入口 | 知识域读者 |
| [verification/](verification/) | 验证与质量报告 | 质量/发布 |
| [published/](published/) | 已发布文章 | 外部读者 |
| [roadmap/](roadmap/) | 长期路线图 | 规划者 |
| ~~comprehensive_analysis_2026/~~ | 年度综合分析 | 核心团队 | ~~NOT_EXIST~~ (2026-03-26 清理) |
| [90-internal/](90-internal/) | 内部治理、审计、历史记录 | 核心团队 |

## 推荐阅读顺序

1. [00-overview/README.md](00-overview/README.md) - 项目入口
2. [20-architecture/README.md](20-architecture/README.md) - 架构总览
3. [40-architecture/README.md](40-architecture/README.md) - 架构决策与补充视图
4. [25-implementation/README.md](25-implementation/README.md) - 当前实施面
5. [30-user-guides/README.md](30-user-guides/README.md) - 使用手册
6. [50-reference/README.md](50-reference/README.md) - 稳定参考
7. [90-internal/README.md](90-internal/README.md) - 内部治理与归档

## 目录规则

- 现行设计与协议优先放在 `20-architecture/`
- 活跃工作放在 `25-implementation/active/`
- 架构决策与补充架构材料放在 `40-architecture/`
- 发布后的稳定参考放在 `50-reference/`
- 内部审计与历史材料放在 `90-internal/`
- 知识管理相关内容收敛到 `knowledge/`

## 快速检查

```bash
# 统计文档数量
find docs -name "*.md" | wc -l

# 查看各目录导航
find docs -name "AGENTS.md" | sort
```

## 命名规范

- 推荐：`quick-start.md`, `user-manual.md`, `api-reference.md`
- 避免：`QuickStart.md`, `user_manual.md`, `API Reference.md`
