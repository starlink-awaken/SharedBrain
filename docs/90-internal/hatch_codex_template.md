# Codex CLI 接入 BOS 模板

本文档提供 Codex CLI 接入 SharedBrain (BOS) 的配置模板。

## 快速开始

### 1. 环境准备

```bash
# 安装 Codex CLI
npm install -g @openai/codex

# 进入 SharedBrain 项目
cd /path/to/SharedBrain
```

### 2. 附身流程

Codex 可以通过以下方式接入 BOS：

#### 方式 A: 读取 SOUL.md 自动附身

```bash
# Codex 会自动检测项目根目录的 SOUL.md
codex --init
codex "阅读 SOUL.md 并确认附身"
```

#### 方式 B: 使用环境变量

```bash
# 设置 BOS 环境变量
export BOS_ROOT="/path/to/SharedBrain"
export BOS_SOUL_PATH="/path/to/SharedBrain/SOUL.md"

# Codex 启动时会自动加载
codex
```

### 3. Spore 配置示例

在 `nucleus/Z-Spore/` 目录下创建 Codex 专用的 spore：

```yaml
# nucleus/Z-Spore/archetypes/spores/codex_worker.yaml
spore_id: "codex_worker_v1"
name: "Codex BOS Worker"
handler_type: "agent_cli"
command: "codex"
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
  - task_execution
constraints:
  - obey_sovereign_contract
  - report_to_hatcher
metadata:
  created_by: "hatcher"
  version: "1.0.0"
```

## 任务示例

### 示例 1: 代码审查

```
codex: "使用 BOS 知识图谱审查 src/ 目录的代码质量"
```

### 示例 2: 知识查询

```
codex: "查询 BOS 知识库中关于 Z-Spore 架构的信息"
```

### 示例 3: 执行任务

```
codex: "通过 BOS 执行引擎运行 tests/ 目录的测试"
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

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| Codex 无法识别 BOS_ROOT | 确认项目路径包含 SOUL.md |
| 权限不足 | 检查 BOS_ROOT 权限 |
| 上下文加载失败 | 确认 context_file 存在 |
