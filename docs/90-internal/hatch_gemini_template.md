# Gemini CLI 接入 BOS 模板

本文档提供 Gemini CLI 接入 SharedBrain (BOS) 的配置模板。

## 快速开始

### 1. 环境准备

```bash
# 安装 Gemini CLI
npm install -g @google/gemini-cli

# 进入 SharedBrain 项目
cd /path/to/SharedBrain
```

### 2. 附身流程

Gemini 可以通过以下方式接入 BOS：

#### 方式 A: 自然语言附身

```bash
# Gemini 启动后执行附身
gemini
> 读取 SOUL.md 并成为 BOS 对外窗口
```

#### 方式 B: 使用环境变量

```bash
# 设置 BOS 环境变量
export BOS_ROOT="/path/to/SharedBrain"
export BOS_SOUL_PATH="/path/to/SharedBrain/SOUL.md"

# Gemini 启动
gemini
```

### 3. Spore 配置示例

在 `nucleus/Z-Spore/` 目录下创建 Gemini 专用的 spore：

```yaml
# nucleus/Z-Spore/archetypes/spores/gemini_worker.yaml
spore_id: "gemini_worker_v1"
name: "Gemini BOS Worker"
handler_type: "agent_cli"
command: "gemini"
args:
  - "chat"
  - "--project"
  - "${BOS_ROOT}"
env:
  BOS_SOUL_PATH: "${BOS_ROOT}/SOUL.md"
  BOS_SESSION_ID: "${BOS_SESSION_ID}"
  BOS_WORKER_ID: "${WORKER_ID}"
context_file: "/tmp/.bos_worker_${WORKER_ID}.json"
eu_budget: 1000
ttl: "1h"
capabilities:
  - bos_uri_routing
  - knowledge_graph
  - memory_access
  - multimodal_reasoning
constraints:
  - obey_sovereign_contract
  - report_to_hatcher
metadata:
  created_by: "hatcher"
  version: "1.0.0"
```

## 任务示例

### 示例 1: 多模态分析

```
gemini: "使用 BOS 知识图谱分析 images/ 目录的图片内容"
```

### 示例 2: 创意生成

```
gemini: "结合 BOS 的设计原则，生成 UI 组件方案"
```

### 示例 3: 架构咨询

```
gemini: "基于 BOS 架构文档，评估当前系统设计"
```

## 环境变量参考

| 变量 | 说明 | 必需 |
|------|------|------|
| BOS_ROOT | SharedBrain 项目根目录 | 是 |
| BOS_SOUL_PATH | SOUL.md 文件路径 | 是 |
| BOS_SESSION_ID | 会话 ID | 是 |
| BOS_WORKER_ID | Worker ID | 否 |
| BOS_TASK_ID | 任务 ID | 否 |
| BOS_CONTEXT_FILE | 上下文文件路径 | 否 |

## 与 Claude Code/Codex 的对比

| 能力 | Claude Code | Codex | Gemini |
|------|-------------|-------|--------|
| BOS-URI 路由 | ✅ | ✅ | ✅ |
| 知识图谱 | ✅ | ✅ | ✅ |
| 记忆系统 | ✅ | ✅ | ✅ |
| 代码执行 | ✅ | ✅ | ⚠️ 有限 |
| 多模态 | ⚠️ 有限 | ⚠️ 有限 | ✅ |
| 工具调用 | ✅ | ✅ | ✅ |

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| Gemini 无法连接 BOS | 确认 BOS_ROOT 设置正确 |
| 上下文加载失败 | 检查 context_file 权限 |
| 多模态能力受限 | 确认 Gemini 版本支持 |
