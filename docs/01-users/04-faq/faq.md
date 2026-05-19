---
title: FAQ — 常见问题
domain: docs
layer: documentation
status: active
Authority: docs/AGENTS.md
---

# FAQ — 常见问题 (Frequently Asked Questions)

## 一般问题

### SharedBrain B-OS 是什么？

SharedBrain B-OS 是一个 **多域数字生命操作系统**，基于宪法化 AI 原则构建。它提供完整的个人 AI 基础设施，包含自愈、治理和联邦能力。

### 与其他 AI 框架有什么区别？

| 特性 | SharedBrain B-OS | LangChain | AutoGen |
|------|-----------------|-----------|---------|
| 宪法化治理 | ✅ docs/archive/root_cleanup_20260428/SOUL.md | ❌ | ❌ |
| 自愈能力 | ✅ Immune System | ❌ | ❌ |
| URI 路由 | ✅ bos:// | ❌ | ❌ |
| 12 域架构 | ✅ | ❌ | ❌ |
| 联邦协作 | ✅ P2P | ❌ | Partial |

### 需要什么系统要求？

- Python ≥ 3.13
- 4GB+ RAM（推荐 8GB）
- macOS / Linux / WSL2
- Docker（可选，用于容器化部署）

## 安装与配置

### 如何安装？

```bash
git clone https://github.com/starlink-awaken/SharedBrain.git
cd SharedBrain
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./bin/bos doctor  # 验证安装
```

### 端口被占用怎么办？

默认端口：
- `7420` — FastAPI RPC (BOS_API_PORT)
- `7421` — MCP HTTP/SSE (BOS_MCP_SSE_PORT)
- `8080` — Health/Metrics (BOS_HEALTH_PORT)

通过环境变量修改：
```bash
export BOS_API_PORT=7420
export BOS_MCP_SSE_PORT=7421
export BOS_HEALTH_PORT=8080
```

## 架构

### 什么是 4 层架构？

```
organs/D-*  →  Z-Microkernel  →  Z-Core  →  Z-Spore
(业务逻辑)     (路由层)         (法律层)    (基因组层)
```

依赖方向**单向**，不允许反向导入。

### 什么是 `bos://` URI？

B-OS 统一资源标识符，用于跨域通信：
```
bos://D-Memory/docs/knowledge/query?topic=AI
bos://D-Execution/task/submit
bos://D-Gateway/federation/discover
```

### 12 个 Domain Organ 分别是什么？

| 域 | 职责 |
|---|------|
| D-Execution | 任务调度与 Agent 编排 |
| D-Memory | 持久化与知识图谱 |
| D-Gateway | P2P 网关与联邦 |
| D-Immunity | 安全与防御 |
| D-Economy | 资源管理 |
| D-Genesis | 自愈与进化 |
| D-Governance | 角色与策略管理 |
| D-Monitoring | 拓扑与指标监控 |
| D-Logos | 文档治理与元验证 |
| D-Harvest | 知识采集 |
| D-KnowledgeIntegration | 语义搜索与 FactGraph |
| D-Excretion | 日志与废弃物清理 |

## 开发

### 如何运行测试？

```bash
make test              # 单元测试
make test-integration  # 集成测试
make test-coverage     # 覆盖率报告
```

### 如何贡献代码？

参见 [CONTRIBUTING.md](https://github.com/starlink-awaken/SharedBrain/blob/main/CONTRIBUTING.md)。

核心步骤：
1. Fork 仓库
2. 创建特性分支
3. 通过所有测试 + lint
4. 提交 PR

### 新增 `.py` 文件有什么要求？

必须包含 YAML frontmatter：
```python
# ---
# domain: D-<Name>
# layer: organ
# status: active
# ---
from __future__ import annotations
```

## 故障排查

### `ruff check` 报告 E902 错误？

E902 通常是文件 I/O 问题，使用过滤命令：
```bash
ruff check . 2>&1 | grep -v E902
```

### Daemon 无法启动？

1. 检查端口占用：`lsof -i :7420`
2. 检查 Python 版本：`python3 --version`（需要 ≥ 3.13）
3. 运行诊断：`./bin/bos doctor`
