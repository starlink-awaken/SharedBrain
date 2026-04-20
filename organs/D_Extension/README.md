---
Type: Organ Documentation
Status: Active
Version: 1.0.0
Owner: '@Prime'
Layer: D-Extension
Constraint: Must validate all extensions through sandbox before activation
Summary: '扩展生态器官 - 负责插件生命周期、工具分发与市场集成'
Tags:
- extension
- plugin
- marketplace
Authority: organs/D-Extension/AGENTS.md
---

# D-Extension - 扩展生态域

**版本**: 1.0.0
**状态**: Active
**作者**: @Copilot
**日期**: 2026-04-20

---

## 概述

D-Extension 提供统一的插件/扩展生态系统，支持多来源（本地、市场、Git、联邦）的扩展发现与安装。
扩展生命周期覆盖注册、沙箱验证、激活、升级与卸载全流程，确保系统稳定性与安全性。

MarketAPI 对接社区市场，提供评分、评论和推荐功能。ToolRegistry 负责扩展工具的统一注册与分发，
SkillExtractor 自动提取扩展的能力声明，使 Agent 可按需发现并调用第三方工具。

## 核心组件

| 组件 | 路径 | 说明 |
|------|------|------|
| MarketAPI | `organs/market_api.py` | 市场发现与下载 API |
| PluginRatingEngine | `organs/plugin_rating_engine.py` | 社区评分引擎 |
| ToolRegistry | `organs/tool/tool_registry.py` | 扩展工具注册与分发 |
| SkillExtractor | `organs/tool/skill_extractor.py` | 能力声明自动提取 |

## BOS-URI 接口

```
bos://D-Extension/market/search         — 市场搜索
bos://D-Extension/market/install         — 安装扩展
bos://D-Extension/extension/activate     — 激活扩展
bos://D-Extension/extension/deactivate   — 停用扩展
bos://D-Extension/tool/dispatch          — 工具调用分发
bos://D-Extension/skill/extract          — 能力提取
bos://D-Extension/rating/submit          — 提交评分
```

## 架构约束

- 所有扩展必须经过沙箱验证后方可激活，禁止跳过安全检查
- 扩展运行在资源受限的沙箱内，内存与 CPU 配额由 QuotaManager 管控
- ToolRegistry 注册需声明 MCP 兼容的工具 schema
- 市场 API 调用必须携带签名验证，防止供应链攻击
- 扩展卸载时必须清理所有注册的工具与事件监听

## 依赖关系

- **被依赖**: D-Execution（Agent 工具调用）、D-Gateway（外部扩展分发）
- **依赖于**: D-Immunity（沙箱安全与签名验证）、Z-Microkernel（工具路由）
