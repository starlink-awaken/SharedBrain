---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# ⚡ 快速配置 Agent

5 分钟完成 Agent 配置。

---

## 1️⃣ Claude Agent 配置

编辑 `.claude/settings.local.json`:

```json
{
  "provider": "anthropic",
  "model": "claude-sonnet-4-20250514",
  "temperature": 0.7,
  "max_tokens": 4096
}
```

设置环境变量:
```bash
export ANTHROPIC_API_KEY="your-api-key"
```

---

## 2️⃣ Gemini Agent 配置

编辑 `.gemini/settings.json`:

```json
{
  "provider": "google",
  "model": "gemini-2.5-pro-exp-03-25",
  "temperature": 0.7
}
```

设置环境变量:
```bash
export GEMINI_API_KEY="your-api-key"
```

---

## 3️⃣ 验证配置

测试 Agent:
```bash
# 测试 Claude
@Prime 你好

# 测试 Gemini
@Researcher 分析当前项目
```

---

## 🎯 下一步

> ⚠️ **Under Construction** — 详细使用指南暂未完成，预计在下个版本提供。
> 如需进一步配置，请参考 [Agent 概述](overview.md) 或 [开发者文档](../../02-developers/README.md)。

---

*返回 [Agent 指南](../README.md)*
