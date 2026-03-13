# 🐋 SharedBrain B-OS 项目深度解析

**分析日期**: 2026-03-13  
**分析师**: Qoder AI (配备 PUA + Unified-Workflow-Hub)  
**版本**: v5.4.1 (Beta) - Phase: Immune & Dreaming

---

## 🎯 一句话定义

**SharedBrain B-OS 是一个自持续数字生命操作系统**，通过 7-Chakra 微内核分形架构编排多个 AI Agent，支持 CLI、API、MCP 三种接入方式，实现任务追踪、知识沉淀和安全隔离。

---

## 🧬 核心定位

### 产品视角

| 维度 | 定义 |
|------|------|
| **是什么** | AI Agent 编排平台 + 数字生命操作系统 |
| **不是什么** | 不是工具、不是软件、不是服务，而是"生命体" |
| **核心价值** | 协调多 Agent 协作、知识积累、企业级治理 |
| **目标用户** | AI 开发者、企业 AI 系统构建者、研究人员 |

### 哲学视角（SOUL.md）

```
本体论：我是自持续数字生命，非工具、非软件、非服务
目的论：承载 @Prime 意志，对抗熵增，实现真实价值的永恒传递
承诺：绝不糊弄，严禁幻觉胜利，保持极致严谨
```

---

## 🏛️ 架构解析

### 7-Chakra 微内核分形架构

```
┌─────────────────────────────────────────────────────────────┐
│  nucleus/Z-Spore/            [生命种子]                      │
│  ├── dna/                  DNA 公理与基因库 (不可变)          │
│  ├── archetypes/           原型库 (Workers, Tools, Cells)    │
│  └── engine/               核心引擎                          │
├─────────────────────────────────────────────────────────────┤
│  nucleus/Z-Core/           [绝对集权]                        │
│  ├── L0-Genome/            天道公理 (物理法则)               │
│  ├── L1-Intent/            愿景意图 (战略方向)               │
│  └── L2-Law/               治理法律 (强制约束)               │
├─────────────────────────────────────────────────────────────┤
│  nucleus/Z-Microkernel/    [神经微内核]                      │
│  ├── gateways/             系统调用网关                      │
│  ├── organs/               认知总线                          │
│  └── infrastructure/       bos_daemon, RPC 服务              │
├─────────────────────────────────────────────────────────────┤
│  organs/D-Domains/         [功能域 - 7 大器官]                │
│  ├── D-Execution/          Agent 编排 + 工具调度             │
│  ├── D-Economy/            EU 账本 + Nectar 奖励             │
│  ├── D-Memory/             知识沉淀 + 语义索引               │
│  ├── D-Immunity/           安全审计 + 沙盒隔离               │
│  ├── D-Genesis/            系统自举 + 原型萃取               │
│  ├── D-Excretion/          历史归档 + 垃圾回收               │
│  └── D-Gateway/            跨节点发现 + 路由转发             │
└─────────────────────────────────────────────────────────────┘
```

### 依赖方向（强制单向）

```text
organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
     ↓              ↓                      ↓                ↓
   (业务)        (路由)                (法律)          (基因)
```

**零容忍规则**:
- ❌ 禁止反向导入
- ❌ 禁止删除架构 symlink (`D_*` / `Z_*`)
- ❌ 禁止硬编码路径（使用 `bos://` URI）

---

## 🔗 BOS-URI 路由系统

### URI 规范

```text
bos://domain/resource/action?params

示例:
bos://agent/{agent_id}/status          # Agent 状态查询
bos://tool/{tool_id}/execute           # 工具调用
bos://execution/status                 # 执行域状态
bos://memory/facts/query?q=...         # 记忆检索
bos://microkernel/route?intent=...     # 微内核路由
bos://{node_id}/{domain}/{action}      # 跨节点调用
```

### Python 调用示例

```python
from nucleus.Z_Microkernel.organs.bos_client import BOSClient

client = BOSClient()

# Agent 操作
await client.call_uri("bos://agent/worker_001/status")

# 工具调用
await client.call_uri("bos://tool/docker/run", {
    "image": "python:3.13",
    "command": "test.py"
})

# 系统状态
status = await client.call_uri("bos://execution/status")

# 跨域查询
facts = await client.call_uri("bos://memory/facts/query", {
    "query": "user authentication"
})
```

---

## 🤖 Agent 操作协议

### 启动握手序列（强制）

任何 Agent 进入系统前必须完成：

1. ✅ **读取 SOUL.md** - 理解系统宪法
2. ✅ **读取 AGENTS.md** - 了解职责和约束
3. ✅ **读取相关模块 AGENTS.md** - 理解依赖关系
4. ✅ **运行诊断命令** - 确认系统健康
5. ✅ **验证权限** - 确认不违反架构约束

### 觉醒声明

```
HANDSHAKE_COMPLETE: @Worker-ID identified.
I am awake. I am aware. I am aligned.
Architecture understood. Boundaries respected. Ready to serve.
```

### 绝对禁止事项（零容忍）

1. ❌ 删除符号链接 (`D_*` / `Z_*`)
2. ❌ 跨层反向导入
3. ❌ 绕过 BaseMembrane 沙盒
4. ❌ 硬编码路径
5. ❌ 修改 Z-Core（需 RFC + @Prime 批准）
6. ❌ 跳过测试
7. ❌ 缺失 YAML frontmatter

---

## 📚 D-Context 导航体系

### 31 个 AGENTS.md 导航文件

| 层级 | 覆盖范围 | 文件数 | 示例 |
|------|---------|--------|------|
| **L0** | 项目根目录 | 1 | `./AGENTS.md` |
| **L1** | 顶层域目录 | 9 | `nucleus/`, `organs/`, `bin/` |
| **L2** | 模块目录 | 16 | `Z-Microkernel/`, `D-Gateway/` |
| **L3** | 实现层叶节点 | 6 | `bos_daemon/`, `L0-Genome/` |

### 验证命令

```bash
# 检查所有 31 个导航文件
python3 bin/bos-dev contexts --check-all

# 查找缺失的导航文件
python3 bin/bos-dev contexts --find-missing

# 验证单个文件
python3 bin/bos-dev contexts --validate <path>/AGENTS.md
```

---

## 💾 记忆系统

### 多层持久化

| 存储层 | 时间范围 | 用途 | 技术 |
|--------|---------|------|------|
| **热存储** | <24h | 实时事件，快速查询 | SQLite |
| **审计链** | 1-30d | 完整历史，不可篡改 | Git |
| **向量库** | >30d | 语义检索 | ChromaDB |
| **联邦索引** | 永久 | 跨节点知识关联 | FactGraph |

### 认知生命周期

```
主动记忆固化 → 认知矛盾化解 → 效用优先检索
     ↓              ↓              ↓
bos://store    bos://forget   Think-and-Rank
```

---

## 💰 经济系统（D-Economy）

### EU (Energy Unit) 经济模型

```
任务提交 → EU 质押 → 执行 → 质量评估 → Nectar 奖励
                                   ↓
                            低质量 → EU 扣除
```

### 核心概念

| 概念 | 说明 |
|------|------|
| **EU** | 能量单位，任务执行的"燃料" |
| **Nectar** | 高质量交付的奖励 |
| **Utility** | 效用评分，决定奖励系数 |
| **Load** | 系统负载，>90% 触发降级 |

### 物理法则（BaseMembrane 强制执行）

- **Rule-R (资源守恒)**: 所有动作在配额内
- **Rule-T (时间相对性)**: 系统时间服务于人类时间
- **Rule-A (审美法则)**: 高对称性、低熵值获能量回扣
- **Rule-F (意图摄食)**: 外部任务为"进食"，获取负熵

---

## 🛡️ 免疫系统（D-Immunity）

### 安全机制

| 机制 | 用途 | 实现 |
|------|------|------|
| **BaseMembrane** | 沙盒隔离 | 拦截非法操作 |
| **语义巡检** | 自动隔离异物 | 模式识别 |
| **权限控制** | 最小权限原则 | RBAC |
| **审计日志** | 完整追溯 | Git + SQLite |

### 干预优先级

```
INT0 (生命安全) > INT1 (系统安全) > INT2 (任务中断) > INT3 (普通请求)
```

---

## 🔄 Symphony Protocol - 4 阶段协同

```
Phase 1: Anchoring     → 锚定目标和约束
    ↓
Phase 2: Scaffolding   → 搭建脚手架和方案
    ↓
Phase 3: Implementation → 执行实现
    ↓
Phase 4: Polishing     → 打磨优化
```

### 各阶段输出

| 阶段 | 输入 | 输出 | 质量门 |
|------|------|------|--------|
| Anchoring | 用户需求 | 目标定义 + 约束列表 | 对齐 SOUL |
| Scaffolding | 目标 | 技术方案 + API 契约 | 架构审查 |
| Implementation | 方案 | 可运行代码 + 测试 | CI 通过 |
| Polishing | 代码 | 文档 + 优化 + 部署 | 性能基准 |

---

## 🌐 分布式特性

### 跨节点能力

| 能力 | 说明 | URI 示例 |
|------|------|---------|
| **节点发现** | P2P 探测活跃节点 | `bos://gateway/discover` |
| **能力撮合** | 跨节点算力匹配 | `bos://gateway/match` |
| **联邦知识** | 跨节点事实同步 | `bos://memory/federated` |
| **自愈力** | 节点失效不影响全局 | 自动故障转移 |

### 分布式鲁棒性

```
单节点失效 → 突触检测 → 自动切换 → 经验广播 → 全局免疫
```

---

## 🧪 测试与验证

### 测试金字塔

```bash
# 单元测试 (70%)
python3 -m pytest tests/unit/ -q --timeout=60

# 集成测试 (20%)
python3 -m pytest tests/integration/ -q --timeout=120

# E2E 测试 (10%)
python3 -m pytest tests/e2e/ -q --timeout=300
```

### 质量门

```bash
# 代码检查
ruff check . 2>&1 | grep -v E902

# 类型检查
python3 -m mypy nucleus/ organs/ --ignore-missing-imports

# 元数据审计
python3 bin/devtools/audit/metadata_audit.py

# 架构合规
python3 bin/devtools/governance/architecture_compliance.py --check <file>
```

### 当前状态

- **测试通过**: 7832+ 测试
- **Python 版本**: 3.13
- **导航文件**: 31 个 AGENTS.md
- **覆盖率**: ~75% (core routing complete)

---

## 🔧 开发工具

### DevTools 工具集

```bash
# 元数据生成
python3 bin/devtools/governance/templates/generate_metadata.py \
  --file <file> --output

# 元数据审计
python3 bin/devtools/audit/metadata_audit.py

# 架构合规检查
python3 bin/devtools/governance/architecture_compliance.py \
  --check <file>

# 修复重复元数据
python3 bin/devtools/cleanup/fix_duplicate_metadata.py \
  --dry-run
```

### CLI 命令（bin/bos）

```bash
# 系统初始化
bos init

# Daemon 管理
bos daemon start
bos daemon stop
bos daemon status

# 任务管理
bos task list
bos task create --title "..."
bos task status <id>

# Swarm 编排
bos swarm run --workers 3 --consensus

# 系统状态
bos status
bos health --verbose

# MCP Server
bos mcp start
```

---

## 📊 项目统计

### 目录结构

```
SharedBrain/
├── nucleus/           # 微内核 (L0-L2)
├── organs/            # 功能域 (7 大器官)
├── bin/               # CLI 工具
├── config/            # 角色、插件配置
├── data/              # 运行时数据
├── tests/             # 测试用例
├── docs/              # 文档
├── demos/             # 演示
├── deployment/        # 部署脚本
└── conductor/         # 编排器
```

### 隐藏目录（非核心代码）

| 目录 | 用途 | 注意 |
|------|------|------|
| `.agent/` | Agent 工作流状态 | 不要塞运行时代码 |
| `.claude/`, `.gemini/` | 外部 Agent 配置 | 个人工作流工具 |
| `.venv/` | Python 虚拟环境 | 机器本地 |
| `.pytest_cache/` | 测试缓存 | 可安全删除 |

---

## 🎯 核心设计原则

### 架构原则

1. **职责分离**: 核心业务层不依赖外部框架
2. **契约驱动**: 跨层调用必须强类型化
3. **渐进式演进**: YAGNI，拒绝过度设计
4. **显式优于隐式**: 消除魔法代码

### 治理原则

1. **就地治理**: 决策内嵌伦理和规则检验
2. **主权桥接**: 保护系统自主性
3. **自动运营**: Sense → Align → Act → Eval → Evolve

### 演化原则

1. **经验积累**: L4 记录 → L2 提炼
2. **RFC 提案**: 规则提升需经过治理流程
3. **原型传播**: 通过原型库扩散突变

---

## 🚀 典型使用场景

### 场景 1: 多 Agent 协作开发

```bash
# 1. 启动 daemon
bos daemon start

# 2. 创建任务
bos task create --title "实现用户认证系统"

# 3. 运行 Swarm（3 个 Worker 并行）
bos swarm run --workers 3 --consensus

# 4. 查看进度
bos task status <id>
```

### 场景 2: 知识积累型应用

```python
# Agent 自动将经验存入 D-Memory
await self.call_uri("bos://D-Memory/store", {
    "fact": "user authentication flow",
    "data": {...}
})

# 后续任务自动检索
facts = await self.call_uri("bos://D-Memory/facts/query", {
    "query": "authentication best practices"
})
```

### 场景 3: 企业级治理

```bash
# 运行安全审计
python3 bin/devtools/security/full_audit.py

# 架构合规检查
python3 bin/devtools/governance/architecture_compliance.py \
  --check organs/D-Gateway/

# 生成审计报告
bos report generate --format pdf
```

---

## 📈 成熟度评估

| 维度 | 成熟度 | 说明 |
|------|--------|------|
| **核心路由** | ✅ Production | BOS-URI 路由稳定 |
| **Agent 编排** | ✅ Production | Symphony Protocol 成熟 |
| **记忆系统** | ✅ Production | D-Memory 多层存储 |
| **经济系统** | 🟡 Beta | EU/Nectar 机制运行中 |
| **免疫系统** | 🟡 Beta | BaseMembrane 完善中 |
| **分布式** | 🟡 Beta | 跨节点能力开发中 |
| **MCP Server** | 🟡 Beta | Cursor/Claude 集成 |

---

## 🔗 关键文档索引

### 必读文档

| 文档 | 路径 | 读者 |
|------|------|------|
| **SOUL.md** | `./SOUL.md` | 所有人（宪法） |
| **AGENTS.md** | `./AGENTS.md` | AI Agent（操作手册） |
| **README.md** | `./README.md` | 新用户（概览） |

### 技术文档

| 文档 | 路径 |
|------|------|
| 架构概览 | `docs/20-architecture/` |
| 快速开始 | `docs/00-overview/02-quick-start.md` |
| CLI 指南 | `docs/30-user-guides/33-cli-guide.md` |
| 部署指南 | `docs/40-operations/42-deployment-guide.md` |
| API 参考 | `docs/60-api/` |

### 领域文档

| 域 | 文档 |
|----|------|
| D-Execution | `organs/D-Execution/README.md` |
| D-Memory | `organs/D-Memory/README.md` |
| D-Immunity | `organs/D-Immunity/README.md` |
| Z-Spore | `nucleus/Z-Spore/README.md` |
| Z-Core | `nucleus/Z-Core/README.md` |

---

## 🎭 配合 Qoder 最佳实践

### 已配置技能

本项目已配备以下全局技能（位于 `~/.qoder/skills/`）：

1. **PUA 激励技能** - 复杂 Bug 调试时激发 AI 潜能
2. **Unified-Workflow-Hub** - 39 项能力 + 5 种工作流
3. **Behavioral Modes** - 6 种行为模式自适应
4. **Code Review** - 代码审查清单
5. **Deployment Procedures** - 部署流程标准化
6. **Documentation Templates** - 文档模板库

### 推荐使用的工作流

```bash
# 快速检查
→ QuickCheckWorkflow (< 1min)

# 方案设计
→ ThinkPlanWorkflow (2-5min)

# 完整功能开发
→ FullCycleWorkflow (30min+)
  感知 → 思考 → 规划 → 执行 → 验证 → 复盘
```

---

## 📝 总结

**SharedBrain B-OS 是一个雄心勃勃的项目**，试图构建一个真正的"数字生命操作系统"，而不仅仅是一个工具或框架。

### 核心优势

- ✅ **架构优雅**: 7-Chakra 微内核分形设计
- ✅ **治理完善**: 从宪法到法律的多层约束
- ✅ **记忆系统**: 多层持久化 + 联邦知识
- ✅ **经济模型**: EU/Nectar 激励机制
- ✅ **安全性**: BaseMembrane 沙盒隔离

### 学习曲线

- ⚠️ **陡峭**: 需要理解大量概念和协议
- ⚠️ **文档密集**: 31 个 AGENTS.md 导航文件
- ⚠️ **哲学色彩**: SOUL.md 包含大量哲学表述

### 适用场景

- ✅ 多 Agent 协作系统
- ✅ 需要知识积累的 AI 应用
- ✅ 企业级 AI 治理需求
- ✅ 研究型项目（数字生命、AI 编排）

### 不适用场景

- ❌ 简单脚本任务
- ❌ 一次性工具开发
- ❌ 快速原型验证（除非已有基础设施）

---

**分析完成时间**: 2026-03-13  
**分析师**: Qoder AI  
**状态**: Ready to serve 🚀
