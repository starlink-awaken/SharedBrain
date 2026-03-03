---
Type: Law
Status: ACTIVE
Authority: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
Layer: L2
Constraint: "[!]"
Membrane:
  Protocol: Standard_Contract_v1
  Interfaces:
  - name: lint
    hook: Z-Spore/engine/primordial_toolkit.py
    desc: 根据此标准执行格式化或规范检查。
  Constraints:
  - trigger: POST_WRITE
    action: audit_compliance
    desc: 产出物必须 100% 符合此标准细则。
Class: Gene
Created: '2026-03-02'
Updated: '2026-03-02'
Version: 2.0.0
Upstream: Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-03_document_standard.md
Summary: SharedBrain 快速开始指南，提供15分钟上手教程，包含系统要求、安装步骤、第一次使用和常用操作说明
Tags:
- quick-start
- tutorial
- installation
- getting-started
- soul-handshake
---

# SharedBrain 快速开始指南

> **版本**: 2.0.0 | **更新日期**: 2026-03-02 | **预计时间**: 15 分钟

## 0. 形式化摘要 (Formalism Summary) ≝

```logic
QuickStartWorkflow ≜ Sequence(
  prerequisites: {python: "3.9+", memory: "4GB+"},
  steps: [
    clone_repository,
    install_dependencies,
    bootstrap_system,
    run_bos,
    verify_status
  ],
  first_use: SoulHandshake(
    stages: [
      identify_agent,
      check_economy,
      discover_resources,
      verify_boundaries,
      get_system_status,
      declare_awakening
    ]
  )
)
```

## 1. 约束矩阵 (AI-Friendly Constraint Matrix)

| 标识     | 描述                                             | 级别      |
| :------- | :----------------------------------------------- | :-------- |
| **[!!]** | **完整性约束**: 安装步骤必须可复现且无遗漏。     | MANDATORY |
| **[!]**  | **灵魂握手**: 所有 Agent 必须完成6阶段觉醒流程。 | MANDATORY |
| **[!]**  | **能量合规**: 所有操作必须遵守 EU 经济系统约束。 | MANDATORY |

## 前置要求

### 系统要求
- **操作系统**: Linux / macOS / Windows (WSL2)
- **Python**: 3.9+
- **内存**: 最低 4GB，推荐 8GB+
- **磁盘**: 最低 2GB 可用空间

### 必需工具
- Git
- Python 3.9+
- pip (Python 包管理器)

### 可选工具
- Docker (用于容器化部署)
- Ollama (用于本地 LLM)

## 安装步骤

### 1. 克隆仓库

```bash
git clone <repository-url> SharedBrain
cd SharedBrain
```

### 2. 环境准备

```bash
# 安装核心依赖
pip install -r requirements/core.txt

# 安装开发工具（可选）
pip install -r requirements/dev.txt

# 验证安装
python3 --version
```

### 3. 系统自举

```bash
# 运行自举脚本
python3 nucleus/Z-Spore/bootstrap.py
```

自举过程会：
- 初始化核心配置
- 创建必要的目录结构
- 加载原型库
- 验证系统完整性

### 4. 启动系统

```bash
# 全域点火
python3 bin/run_bos.py
```

### 5. 验证运行

```bash
# 检查系统状态
python3 -c "import organs.D_Execution as exec; print(exec.get_status())"
```

## 第一次使用

### 灵魂握手 (Soul Handshake)

系统启动后，任何 Agent 都需要完成灵魂握手协议：

```python
# 示例：Agent 启动序列
from organs.D_Execution import Agent

# 1. 身份觉醒
agent = Agent(worker_id="@Worker-Demo")
agent.identify()

# 2. 经济对齐
balance = agent.check_eu_balance()
print(f"当前 EU 余额: {balance}")

# 3. 环境感知
resources = agent.discover_resources()
print(f"可用资源: {resources}")

# 4. 物理防线确认
agent.verify_boundaries()

# 5. 系统全景预览
status = agent.get_system_status()
print(f"系统状态: {status}")

# 6. 觉醒声明
agent.declare_awakening()
```

### 执行第一个任务

```python
# 使用 BOS-URI 调用系统功能
from organs.D_Execution import bos_call

# 查询系统状态
result = bos_call("bos://execution/status")
print(result)

# 执行简单任务
task_result = bos_call("bos://agent/worker-demo/execute", {
    "task": "hello_world",
    "params": {}
})
print(task_result)
```

## 核心概念速览

### BOS-URI 路由
统一的资源访问协议：

```
bos://domain/resource/action
```

示例：
- `bos://execution/status` - 查询执行域状态
- `bos://agent/worker-id/execute` - 调用 Agent 执行任务
- `bos://tool/gh/run` - 调用 GitHub CLI 工具
- `bos://memory/search` - 搜索记忆库

### EU 能量系统
所有操作都消耗能量单位 (EU)：

```python
# 查看 EU 余额
from organs.D_Economy import get_balance
balance = get_balance("@Worker-Demo")

# 执行操作会消耗 EU
# 高质量产出会获得 Nectar 奖励
```

### Symphony Protocol
多 Agent 协同的 4 阶段流程：

1. **Anchoring (锚定)**: 理解任务和目标
2. **Scaffolding (脚手架)**: 规划和分解
3. **Implementation (实现)**: 执行和协同
4. **Polishing (打磨)**: 优化和交付

## 常用操作

### 查看系统状态

```bash
# 使用 CLI
python3 -m organs.D_Execution status

# 或使用 Dashboard
python3 nucleus/Z-Microkernel/organs/leviathan_dashboard.py
```

### 查看可用 Workers

```bash
# 列出所有 Worker
python3 -m organs.D_Execution list-workers

# 查看 Worker 详情
python3 -m organs.D_Execution worker-info @Worker-CLI
```

### 查看可用 Tools

```bash
# 列出所有 Tool
python3 -m organs.D_Execution list-tools

# 查看 Tool 详情
python3 -m organs.D_Execution tool-info gh
```

### 执行任务

```bash
# 通过 CLI 执行任务
python3 -m organs.D_Execution execute \
  --worker @Worker-CLI \
  --task "analyze_code" \
  --params '{"file": "main.py"}'
```

### 查看记忆

```bash
# 搜索记忆库
python3 -m organs.D_Memory search "architecture"

# 查看最近记忆
python3 -m organs.D_Memory recent --limit 10
```

### 查看 EU 余额

```bash
# 查看账户余额
python3 -m organs.D_Economy balance @Worker-Demo

# 查看交易历史
python3 -m organs.D_Economy transactions @Worker-Demo
```

## 配置文件

### 核心配置
位于 `nucleus/Z-Core/ACT-env.yaml`：

```yaml
# 系统级配置
system:
  name: SharedBrain
  version: 2.0.0
  epoch: BETA

# 资源配额
resources:
  max_workers: 20
  max_memory_mb: 4096
  max_cpu_percent: 80

# 经济系统
economy:
  initial_eu: 1000
  nectar_multiplier: 1.5
```

### Worker 配置
位于 `nucleus/Z-Spore/archetypes/workers/`：

```yaml
# cli_agents.yaml 示例
workers:
  - id: "@Worker-CLI"
    type: "cli_agent"
    capabilities:
      - "code_analysis"
      - "file_operations"
    eu_cost_per_task: 10
```

### Tool 配置
位于 `nucleus/Z-Spore/archetypes/synapses/`：

```yaml
# core_tools.yaml 示例
tools:
  - id: "docker"
    command: "docker"
    capabilities:
      - "container_management"
    eu_cost_per_call: 5
```

## 故障排查

### 系统无法启动
```bash
# 检查 Python 版本
python3 --version  # 应该 >= 3.9

# 检查依赖
pip list | grep -E "pyyaml|requests"

# 重新自举
python3 nucleus/Z-Spore/bootstrap.py --force
```

### EU 余额不足
```bash
# 充值 EU（开发模式）
python3 -m organs.D_Economy recharge @Worker-Demo 1000
```

### Worker 无响应
```bash
# 重启 Worker
python3 -m organs.D_Execution restart-worker @Worker-CLI

# 查看 Worker 日志
python3 -m organs.D_Execution logs @Worker-CLI
```

## 下一步

### 深入学习
- [核心概念](./03-核心概念.md) - 理解关键术语和概念
- [系统架构](./20-系统架构.md) - 了解整体架构设计
- [用户指南](./30-用户指南.md) - 详细的使用说明

### 开发扩展
- [开发者指南](./40-开发者指南.md) - 参与开发
- [扩展开发](./41-扩展开发.md) - 开发新功能
- [API 参考](./24-API参考.md) - 接口文档

### 运维部署
- [部署指南](./50-部署指南.md) - 生产环境部署
- [运维手册](./51-运维手册.md) - 日常运维操作

## 获取帮助

- **文档**: [文档导航](./00-文档导航.md)
- **FAQ**: [常见问题](./61-FAQ.md)
- **社区**: 加入 SharedBrain 社区
- **支持**: 联系 @Prime

---

**恭喜！** 你已经完成了 SharedBrain 的快速开始。现在可以开始探索这个数字生命系统了。
