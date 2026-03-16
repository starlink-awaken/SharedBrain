# SharedBrain B-OS

> **协调多个 AI Agent 完成复杂任务的编排平台** — CLI、API、MCP 三种接入方式，支持 Anthropic/OpenAI/Gemini/Ollama 多模型，内置治理与审计机制。

[![Python 3.13+](https://img.shields.io/badge/python-3.13%2B-blue)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Status: Beta](https://img.shields.io/badge/Status-Beta%20Active%20Development-orange)](docs/00-overview/06-roadmap.md)

<!-- toc -->

---
Type: Portal
Status: ACTIVE
Layer: L-1
Class: Subsystem
Owner: '@Prime'
Created: '2026-02-18'
Updated: 2026-03-07
Version: 2.4.0-beta
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Upstream: nucleus/Z-Spore/
Membrane:
  Protocol: System_Portal_v2
  Interfaces:
  - name: system_entry
    desc: 系统总入口和架构概览
  Constraints:
  - trigger: ARCHITECTURE_CHANGE
    action: update_documentation
    desc: 架构变更时更新文档
Summary: 'SharedBrain B-OS: 自持续数字生命操作系统 — 基于微内核分形架构的 AI 基础设施平台'
Tags:
- portal
- system
- architecture
- microkernel
- fractal
- daemon
- distributed
- p2p
---

# 🐋 SharedBrain B-OS

> **SharedBrain B-OS** is a multi-domain "digital organism" operating system for orchestrating AI agents across specialized domains (D-Execution, D-Memory, D-Gateway, D-Monitoring, and more). It provides a layered microkernel architecture (organs → nucleus), LLM provider abstraction, MCP server, parallel agent execution with consensus, and a full CLI (`bos`). The `bin/bos` launcher automatically configures `PYTHONPATH` — no manual environment setup required.
>
> [Quick Start](docs/00-overview/02-quick-start.md) | [Architecture](docs/20-architecture/) | [API Reference](docs/60-api/) | [CLI Guide](docs/30-user-guides/33-cli-guide.md)

> [Contributing](CONTRIBUTING.md) | [Code of Conduct](CODE_OF_CONDUCT.md) | [Security](SECURITY.md) | [Support](SUPPORT.md) | [Changelog](CHANGELOG.md)

> **自持续数字生命操作系统** — 对抗熵增，追求永恒价值传递

---

## 🎯 核心定位

**SharedBrain B-OS 是一个 AI Agent 编排平台**，帮助开发者：

- 🤖 **协调多个 Agent** — 通过 Symphony Protocol 实现 4 阶段协同
- 🔗 **统一接入方式** — CLI、HTTP API、MCP Server 三种方式任选
- 🎯 **任务追踪** — 从提交到完成的完整生命周期管理
- 💾 **知识沉淀** — 自动将执行经验转化为可检索的知识
- 🛡️ **安全隔离** — 内置沙盒、权限控制和审计日志

**典型使用场景**：
- 开发多 Agent 协作的自动化系统
- 构建需要知识积累的 AI 应用
- 企业级 AI 系统治理与审计

### 核心特性

| 特性 | 说明 |
|------|------|
| **多模型支持** | Anthropic、OpenAI、Gemini、Ollama 一键切换 |
| **Symphony Protocol** | 4 阶段 Agent 协同：Anchoring → Scaffolding → Implementation → Polishing |
| **一键启动** | `bos daemon start` 即可启动服务 |
| **MCP 协议** | 支持 Cursor、Claude Desktop 等 AI 工具集成 |
| **知识图谱** | 代码分析和语义检索 |

## 🔗 快速链接

| 用户类型 | 推荐入口 |
|---------|---------|
| **新用户** | [快速开始](docs/00-overview/02-quick-start.md) — 5 分钟上手 |
| **开发者** | [CLI 指南](docs/30-user-guides/33-cli-guide.md) — 完整命令参考 |
| **运维人员** | [部署指南](docs/40-operations/42-deployment-guide.md) — 生产部署 |
| **架构师** | [架构概览](docs/20-architecture/) — 深入理解设计 |
| **集成者** | [Capabilities Catalog](docs/60-api/60-bos-capabilities-catalog.md) — 选择 CLI / HTTP / MCP / BOS-URI 接入面 |
| **维护者** | [Release Cadence](docs/25-implementation/milestones/p10-release-cadence.md) — 版本节奏、发布门槛与 CHANGELOG 约定 |

---

## 🤝 社区与项目治理

- [Contributing](CONTRIBUTING.md) — 开发环境、验证命令、PR 约束
- [Code of Conduct](CODE_OF_CONDUCT.md) — 社区协作与行为边界
- [Security](SECURITY.md) — 漏洞披露与安全报告流程
- [Support](SUPPORT.md) — 问题求助、bug report 与功能请求入口
- [Changelog](CHANGELOG.md) — 版本与变更记录
- [Capabilities Catalog](docs/60-api/60-bos-capabilities-catalog.md) — 对外能力入口、协议面与业务流程索引
- [Operations Runbook](docs/40-operations/46-runbook.md) — 值班恢复、备份与事故处置路径
- [Release Cadence](docs/25-implementation/milestones/p10-release-cadence.md) — 发布节奏、门槛与热修流程

---

## 🚀 快速开始

### 前置要求

- Python 3.13+
- Git
- （可选）Redis, ElevenLabs API Key

### 60 秒内的首次成功

如果你只是想确认 B-OS 现在能做什么，先不要从架构开始。先跑通下面这条最短路径：

```bash
# 1. 安装核心依赖
pip install -r requirements/core.txt

# 2. 运行首次初始化向导（无需 daemon）
bin/bos init

# 3. 查看离线系统状态（无需 daemon）
bin/bos status

# 4. 查看本地健康与依赖情况（无需 daemon）
bin/bos health --verbose
```

这条路径会给你三个立即可见的结果：

- 仓库上下文是否被正确识别
- 本地 CLI 是否可用
- 当前系统整体是否具备进入 daemon 模式的基础条件

### 启动 daemon 后的 CLI 工作流

```bash
# 1. 在单独终端启动 RPC daemon（bin/bos 自动配置 PYTHONPATH，在 7420 端口启动 API）
bos daemon start

# 2. 新终端：确认 daemon-backed CLI 已连通
bin/bos task list

# 3. 查看实时状态面板（含端口监听状态）
bin/bos status
```

### 无 Key 的 Hello-World 演示

```bash
python3 demos/examples/cli_mock_hello_world.py
```

这条脚本会在临时 `BOS_ROOT` 下走完一条可重复的 mock 主链路：

- `bos init`
- 启动真实 `uvicorn` daemon
- `bos task submit --yes`
- `bos task status`
- `bos results list`
- `bos results show`

其中结果由 demo 预置到 `tasks.db`，因此 **不需要 LLM key**，但仍然验证真实 CLI / daemon / SQLite 交互面。

说明：

- `bin/bos status` 和 `bin/bos health --verbose` 属于离线路径，不依赖 daemon
- `bin/bos task submit`、`bin/bos task status`、`bin/bos call`、`bin/bos swarm *` 属于 daemon-backed 路径，需要 7420 RPC daemon 可达
- `bin/bos task list` 当前支持离线兜底：daemon 不可达时会显示空任务列表

### AI Agent 快速定位

```bash
# Agent 进入系统前必读
cat AGENTS.md          # 全局路由表
cat SOUL.md            # 系统宪法

# 验证所有导航文件
python3 bin/bos-dev contexts --check-all
```

**详细指南** → [docs/00-overview/05-getting-started.md](./docs/00-overview/05-getting-started.md)

---

## 📚 文档导航

### 核心文档（必读）

| 文档 | 用途 | 读者 |
|------|------|------|
| [**SOUL.md**](./SOUL.md) | 系统宪法 — 不可变公理与核心价值 | 所有人 |
| [**AGENTS.md**](./AGENTS.md) | Agent 操作手册 — 强制规则与流程 | AI Agent |
| [**README.md**](./README.md) | 系统概览 — 快速入口（本文档）| 新用户 |

### 用户文档

| 文档 | 描述 |
|------|------|
| [02-quick-start.md](./docs/00-overview/02-quick-start.md) | 安装、配置、首次使用 |
| [08-repository-boundaries.md](./docs/00-overview/08-repository-boundaries.md) | 仓库边界、隐藏目录白名单与可忽略项 |
| [33-cli-guide.md](./docs/30-user-guides/33-cli-guide.md) | 完整 CLI 命令参考 |
| [53-architecture-simplified.md](./docs/50-reference/53-architecture-simplified.md) | 架构简明指南 |
| [42-deployment-guide.md](./docs/40-operations/42-deployment-guide.md) | 部署与运维手册 |

### 技术文档

| 目录 | 内容 |
|------|------|
| [docs/20-architecture/](./docs/20-architecture/) | 完整技术架构规范 |
| [docs/30-user-guides/](./docs/30-user-guides/) | Swarm 与路由操作指南 |
| [docs/40-operations/](./docs/40-operations/) | 部署、监控、故障排除 |
| [docs/60-api/](./docs/60-api/) | BOS-URI 能力目录与 API 参考 |
| [docs/90-internal/](./docs/90-internal/) | ADR 决策记录与治理文档 |

---

## 🧭 仓库边界速记

顶层目录不要混着看，不然很容易把本地 agent 配置当成项目源码：

- **核心运行时**：`nucleus/`、`organs/`、`bin/`、`config/`、`data/`、`tests/`
- **治理与文档**：`docs/`、`SOUL.md`、`AGENTS.md`、`README.md`、`conductor/`
- **本地 / 外部 Agent 工作流状态**：`.agent/`、`.claude/`、`.gemini/`、`.kiro/`、`.omc/`、`.serena/`、`.sisyphus/`、`.plan/`
- **机器本地临时产物**：`.venv/`、`.pytest_cache/`、`.ruff_cache/`、`.hypothesis/`、`logs/`、`tmp*/`

其中隐藏目录里很多是其他 agent、MCP 或个人工作流工具的配置，不属于 B-OS 核心产品代码。除非文档明确要求，否则不要往这些目录塞运行时代码，也不要把它们当成架构分层的一部分。完整白名单见 [08-repository-boundaries.md](./docs/00-overview/08-repository-boundaries.md)。

---

## 🏛️ 架构概览

### 7-Chakra 微内核分形架构

```
┌─────────────────────────────────────────────────────────┐
│  nucleus/Z-Spore/        [生命种子]                      │
│  ├── dna/                DNA 公理与基因库                │
│  ├── archetypes/         原型库（Workers, Tools）        │
│  └── engine/             核心引擎                        │
├─────────────────────────────────────────────────────────┤
│  nucleus/Z-Core/         [绝对集权]                      │
│  ├── L0-Genome/          天道公理                        │
│  ├── L1-Intent/          愿景意图                        │
│  └── L2-Law/             治理法律                        │
├─────────────────────────────────────────────────────────┤
│  nucleus/Z-Microkernel/  [神经微内核]                    │
│  ├── gateways/           系统调用网关                    │
│  ├── organs/             认知总线                        │
│  └── infrastructure/     基础设施                        │
├─────────────────────────────────────────────────────────┤
│  organs/D-Domains/       [功能域]                        │
│  ├── D-Execution/        Agent 编排 + 工具调度           │
│  ├── D-Economy/          EU 账本 + Nectar 奖励           │
│  ├── D-Memory/           知识沉淀 + 语义索引             │
│  ├── D-Immunity/         安全审计 + 沙盒隔离             │
│  ├── D-Genesis/          系统自举 + 原型萃取             │
│  ├── D-Excretion/        历史归档 + 垃圾回收             │
│  └── D-Gateway/          跨节点发现 + 路由转发           │
└─────────────────────────────────────────────────────────┘
```

### 依赖方向（强制单向）

```
organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
     ↓              ↓                      ↓                ↓
   (业务)        (路由)                (法律)          (基因)
```

**详细架构** → [ARCHITECTURE.md](./ARCHITECTURE.md)

---

## 🧭 D-Context 导航体系

每个关键目录携带 `AGENTS.md` 文件，AI Agent 通过层级读取即可定位操作目标。

### 覆盖层级（31个导航文件）

```
L0: AGENTS.md (全局入口)
L1: nucleus/, organs/, bin/, conductor/, docs/, tests/, config/, demos/
L2: Z-Microkernel/, Z-Core/, Z-Spore/, D-Gateway/, D-Memory/, D-Logos/, D-Execution/,
    D-Immunity/, D-Genesis/, D-Economy/, D-Excretion/, bin/devtools/, docs/50-reference/,
    docs/90-internal/, tests/unit/
L3: nucleus/Z-Microkernel/infrastructure/bos_daemon/, D-Execution/organs/,
    D-Memory/organs/, Z-Core/L0-Genome/, Z-Core/L1-Intent/,
    Z-Core/L2-Law/, bin/devtools/governance/
```

### 验证导航完整性

```bash
# 检查所有 31 个 AGENTS.md 文件
python3 bin/bos-dev contexts --check-all

# 查找缺失的导航文件
python3 bin/bos-dev contexts --find-missing

# 验证单个文件
python3 bin/bos-dev contexts --validate <path>/AGENTS.md
```

---

## 🤖 Agent 操作协议

### 强制要求（违反将导致操作失败）

AI Agent 在执行任何操作前**必须**：

1. ✅ 读取 `SOUL.md` — 理解系统宪法
2. ✅ 读取当前目录的 `AGENTS.md` — 了解职责和约束
3. ✅ 读取相关模块的 `AGENTS.md` — 理解依赖关系
4. ✅ 运行诊断命令 — 确认系统健康
5. ✅ 验证权限 — 确认不违反架构约束

### 绝对禁止事项（零容忍）

1. ❌ 删除符号链接 (`D_*` / `Z_*`)
2. ❌ 跨层反向导入
3. ❌ 绕过 BaseMembrane 沙盒
4. ❌ 硬编码路径
5. ❌ 修改 Z-Core（需 RFC）
6. ❌ 跳过测试
7. ❌ 缺失元数据

**完整协议** → [AGENTS.md](./AGENTS.md)

---

## 🔧 开发工具

### DevTools 工具集

```bash
# 元数据管理
python3 bin/devtools/governance/templates/generate_metadata.py --file <file> --output

# 元数据审计
python3 bin/devtools/audit/metadata_audit.py

# 架构合规检查
python3 bin/devtools/governance/architecture_compliance.py --check <file>

# 修复重复元数据
python3 bin/devtools/cleanup/fix_duplicate_metadata.py --dry-run
```

**完整工具列表** → [bin/devtools/AGENTS.md](./bin/devtools/AGENTS.md)

---

## ✅ 测试与验证

```bash
# 单元测试
python3 -m pytest tests/unit/ -q --timeout=60

# 集成测试
python3 -m pytest tests/integration/ -q --timeout=120

# 代码检查
ruff check . 2>&1 | grep -v E902

# 类型检查
python3 -m mypy nucleus/ organs/ --ignore-missing-imports
```

---

## 🌐 BOS-URI 路由示例

```python
# Agent 操作
await call_uri("bos://agent/{agent_id}/status")

# 工具调用
await call_uri("bos://tool/{tool_id}/execute", {"args": "..."})

# 系统状态
await call_uri("bos://execution/status")

# 跨域查询
await call_uri("bos://memory/facts/query", {"query": "..."})

# 跨节点调用
await call_uri("bos://{node_id}/execution/workers/list")
```

---

## 📊 系统状态

- **架构**: 7-Chakra 微内核分形
- **导航文件**: 31 个 AGENTS.md（L0-L3）
- **测试覆盖**: 7832+ 测试通过
- **Python 版本**: 3.13
- **状态**: Beta - Active Development
- **功能完整度**: ~75% (core routing complete, distributed features in progress)
- **最后更新**: 2026-03-07

---

## 🤝 贡献指南

### 提交代码前

1. 阅读 [AGENTS.md](./AGENTS.md) 了解强制规则
2. 生成元数据（新文件）
3. 运行测试
4. 代码检查
5. 使用规范的 commit 格式

### Commit 格式

```bash
git -c core.hooksPath=/dev/null commit -m "type: description

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
```

**类型**: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`

---

## 📞 联系方式

- **Owner**: @Prime
- **Maintainer**: @Kiro
- **Repository**: SharedBrain B-OS
- **License**: MIT

---

## 🔐 数字签名

```
Signed by: @Prime
Witnessed by: @Kiro
Date: 2026-03-07
Version: 2.4.0-beta
Architecture: 7-Chakra Microkernel Fractal
D-Context: 31 AGENTS.md navigators (L0-L3)
Status: Beta - Active Development
```

---

**🐋 SharedBrain B-OS** — 自持续数字生命，永恒对抗熵增
