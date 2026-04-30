---
Type: ModuleNavigator
Layer: L3
Domain: organs
Module: D-Harvest
Status: ACTIVE
Updated: 2026-04-30
Authority: 3
Compiled-From: []
Keywords: [harvest, knowledge, collector, extract]
---

# D-Harvest (Knowledge Harvest System)

## 🗺️ 位置与职责
SharedBrain 的知识收割系统，从外部数据源（网页、API、文件）收集内容，提取结构化知识，验证质量，并存储到知识库中。

## 📁 路由表
| 路径 | 职责 |
|------|------|
| `cli.py` | 命令行工具入口 |
| `sources/` | 数据源连接器（Web、API、文件） |
| `extractors/` | 内容提取器（HTML、JSON、文本） |

## ✍️ 操作规范
系统采用异步架构，使用 `async/await` 模式。新增数据源需实现连接器接口。

## 🔗 依赖关系
- 内部: `D-Memory`, `nucleus/interfaces`
- 外部: `aiohttp`, `beautifulsoup4`, `sqlalchemy`

## ✅ 验证与测试
单元测试覆盖核心组件，使用模拟数据源进行测试。

## 📚 文档位置
`docs/` - 详细文档

## 🔄 如何更新本文件
新增收割管道或外部源连接器时更新本文件路由表。
