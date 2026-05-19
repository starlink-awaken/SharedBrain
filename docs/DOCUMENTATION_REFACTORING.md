---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 📦 文档重构记录

**重构时间：** 2026-03-29  
**重构版本：** v10.0.0  
**重构目标：** 简化文档结构，提升可读性和可发现性

---

## 🎯 重构目标

1. **清晰的分类** - 按受众角色分类（用户/开发者/运维）
2. **减少嵌套** - 扁平化目录结构，减少深层嵌套
3. **分离过程资料** - 将过程文档、报告等移至内部目录
4. **统一命名** - 使用小写短横线命名规范

---

## 📁 新目录结构

```
docs/
├── README.md                    # 文档总入口
├── AGENTS.md                    # 文档治理规则
├── DOCUMENTATION_REFACTORING.md # 本文件
├── navigation.md                # 详细导航（待创建）
│
├── 01-users/                    # 👤 用户文档（原 00-overview + 30-user-guides）
│   ├── README.md
│   ├── 01-getting-started/      # 快速开始
│   ├── 02-user-manual/          # 用户手册
│   ├── 03-guides/               # 操作指南
│   └── 04-faq/                  # 常见问题
│
├── 02-developers/               # 💻 开发者文档（原 20-architecture + 60-api + 部分 50-reference）
│   ├── README.md
│   ├── 01-contributing/         # 贡献指南
│   ├── 02-architecture/         # 架构设计
│   ├── 03-api/                  # API 参考
│   ├── 04-plugin-dev/           # 插件开发
│   └── 05-reference/            # 参考文档
│
├── 03-operations/               # ⚙️ 运维文档（原 40-operations）
│   └── README.md
│
├── 04-releases/                 # 🚀 发布与路线图（原 35-releases + roadmap + plans 核心）
│   └── README.md
│
├── 99-internal/                 # 🔒 内部资料（过程文档、报告、ADR）
│   ├── README.md
│   ├── 01-reports/              # 分析报告
│   ├── 02-plans/                # 计划文档
│   ├── 03-adrs/                 # 架构决策
│   ├── 04-archive/              # 归档文档
│   └── 05-wip/                  # 进行中工作
│
└── codemaps/                    # 🗺️ 代码地图（原 CODEMAPS，小写）
    └── README.md
```

---

## 🗑️ 已归档的旧目录

以下旧目录内容已整理到新位置，计划后续删除：

| 旧目录 | 新位置 | 说明 |
|--------|--------|------|
| `00-overview/` | `01-users/` | 用户相关文档 |
| `10-strategy/` | `99-internal/02-plans/` | 策略和计划 |
| `15-research/` | `99-internal/01-reports/` | 研究报告 |
| `20-architecture/` | `02-developers/02-architecture/` | 架构文档 |
| `25-implementation/` | `99-internal/05-wip/` | 实施过程 |
| `30-user-guides/` | `01-users/` | 用户指南 |
| `35-releases/` | `04-releases/` | 发布文档 |
| `35-developer-guides/` | `02-developers/` | 开发者指南 |
| `40-architecture/` | `99-internal/03-adrs/` | 架构决策 |
| `40-operations/` | `03-operations/` | 运维文档 |
| `50-reference/` | `02-developers/05-reference/` | 参考文档 |
| `60-api/` | `02-developers/03-api/` | API 文档 |
| `90-internal/` | `99-internal/` | 内部资料 |
| `adr/` | `99-internal/03-adrs/` | ADR |
| `CODEMAPS/` | `codemaps/` | 代码地图 |
| `comprehensive_analysis_2026/` | `99-internal/01-reports/` | 分析报告 |
| `docs/docs/knowledge/` | `99-internal/04-archive/` | 知识管理 |
| `plans/` | `99-internal/02-plans/` | 计划 |
| `published/` | `99-internal/04-archive/` | 已发布文章 |
| `roadmap/` | `04-releases/` | 路线图 |
| `verification/` | `99-internal/04-archive/` | 验证报告 |

---

## ✅ 完成的工作

- [x] 创建新的目录结构
- [x] 整理用户文档到 `01-users/`
- [x] 整理开发者文档到 `02-developers/`
- [x] 整理运维文档到 `03-operations/`
- [x] 整理发布文档到 `04-releases/`
- [x] 整理内部资料到 `99-internal/`
- [x] 整理代码地图到 `codemaps/`
- [x] 创建各目录的 README.md
- [x] 更新主 README.md

---

## 📋 待办事项

- [ ] 清理旧目录（在确认新结构稳定后）
- [ ] 更新代码中的文档链接
- [ ] 更新 AGENTS.md 中的文档引用
- [ ] 创建详细导航文档
- [ ] 验证所有内部链接

---

## 🔄 后续计划

1. **稳定期（1-2 周）** - 使用新结构，发现问题
2. **验证期（1 周）** - 检查所有链接和引用
3. **清理期（1 周）** - 删除旧目录

---

*重构负责人：AI Agent | 审核人：待指定*
