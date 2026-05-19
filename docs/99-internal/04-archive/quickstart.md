---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain Knowledge Manager - 快速开始

## 概述

Knowledge Manager 是 SharedBrain B-OS 的知识管理子系统，专注于 AI 领域知识的收集、整合和应用。

## 前置要求

- Python 3.10+
- Ollama (可选，用于本地LLM)
- Git

## 初始化

```bash
# 进入项目目录
cd /path/to/SharedBrain

# 初始化知识库
python -m organs.D_KnowledgeIntegration.ui.cli init

# 兼容入口（保留，逐步废弃）
python ui/cli.py init

# 或使用 B-OS 命令 (集成后)
bin/bos knowledge init
```

## 安装依赖

```bash
# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate

# 安装知识管理依赖
pip install -r requirements/knowledge.txt
```

## 配置数据源

编辑 `config/docs/knowledge/sources.yaml`：

```yaml
rss_feeds:
  zhihu_ai:
    url: "https://zhuanlan.zhihu.com/rss"
    enabled: true
```

## 基础使用

### 命令行工具

```bash
# 查看统计
python -m organs.D_KnowledgeIntegration.ui.cli stats

# 搜索文章
python -m organs.D_KnowledgeIntegration.ui.cli search "多智能体"

# 添加文章
python -m organs.D_KnowledgeIntegration.ui.cli add \
  --title "Agent框架" \
  --source "https://..." \
  --source-type zhihu \
  --category agent
```

> 说明：根目录 `ui/cli.py` 目前只是兼容包装，正式入口是
> `organs.D_KnowledgeIntegration.ui.cli`。

### 启动 Ollama (可选)

```bash
# 安装 Ollama
# https://ollama.com

# 拉取模型
ollama pull qwen:14b

# 启动服务
ollama serve
```

### Web界面

Web UI 目前尚未落地。当前以 CLI 作为正式入口，后续如果需要再补
Streamlit / FastAPI 前端，不再复用旧的旧版 web UI 方案。

## 目录结构

```
docs/docs/knowledge/
├── zhihu/           # 知乎文章
├── wechat/          # 微信文章
├── github/          # GitHub仓库
├── _meta/           # 元数据
└── _raw/            # 原始数据
```

## 下一步

- 配置 RSS 订阅源
- 设置定时抓取任务
- 集成向量嵌入模型
- 启用 RAG 问答功能

## 故障排除

### Ollama 连接失败
```bash
curl http://localhost:11434/api/tags
ollama serve
```

### 依赖安装问题
```bash
pip install --upgrade pip
pip install chromadb
```

## 参考文档

- [知识域入口](README.md)
- [设计文档](design.md)
- [B-OS 文档](../README.md)
