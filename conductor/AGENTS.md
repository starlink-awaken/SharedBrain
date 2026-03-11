---
Type: DomainNavigator
Layer: L1
Domain: conductor
Status: ACTIVE
Updated: 2026-03-10
Authority: 4
Compiled-From: []
Keywords: [conductor, symphony, orchestration, multi-agent, phase, track, SSOT]
---

# 🎼 conductor — 编排治理与支撑工具层

## ⚡ 快查

- 修改 Symphony Phase 流程 → `phases/` 或 `symphony/`
- 修改 Agent 编排协议 → `orchestrator.py`
- 修改 track 命名/SSOT 文档 → `docs/` 或本目录 README
- 新增 Phase → 遵循 `{phase_number}-{name}.py` 命名规则

## 🗺️ 位置与职责

> `conductor/` 是 B-OS 的**编排治理与产品决策**层，存储工作流定义、技术选型、产品指南和工作轨道。它以 Markdown 文档为主，同时允许少量与编排、评估、开发流程直接相关的支撑代码；这里不是业务运行时主层。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `index.md` | 编排索引——所有编排文档的入口导航 | 了解 conductor 整体结构时 |
| `product.md` | 产品指南核心——产品目标、原则和边界 | 需要产品决策依据时 |
| `product-guidelines.md` | 扩展产品指南——详细产品规范和用户需求 | 深入了解产品要求时 |
| `tech-stack.md` | 技术选型决策——语言、框架、工具链选择及理由 | 技术选型决策时的权威参考 |
| `workflow.md` | 工作流定义——开发、测试、部署的标准工作流程 | 了解标准工作流程时 |
| `tracks.md` | 工作轨道总览——所有活跃工作轨道的索引 | 了解当前工作方向和优先级时 |
| `tracks/` | 单独轨道定义目录——每个工作轨道的详细规范 | 查看或定义具体工作轨道时 |
| `arena/` | Arena 历史兼容入口——保留旧导入路径，真实实现已迁至 `organs/D-Execution/organs/arena_harness.py` | 维护历史导入兼容或定位迁移归属时 |
| `code_styleguides/` | 代码风格指南（`python.md` 等） | 查阅语言特定编码规范时 |
| `setup_state.json` | 系统设置状态持久化 | 读取或更新系统初始化状态时 |

## ✍️ 操作规范

### 命名规范

- 顶层文档：`kebab-case.md`（如 `tech-stack.md`、`product-guidelines.md`）
- 轨道定义：`tracks/{descriptive-name-YYYYMMDD}/`（如 `test_infra_hardening_20260306/`）
- 风格指南：`code_styleguides/{language}.md`（如 `python.md`）
- 状态文件：`*.json`（结构化 JSON，有对应 schema 时）

### 约束

- **这里不是业务运行时主层**：不在 `conductor/` 放领域逻辑、守护进程逻辑或新的根级运行时模块
- 允许的可执行内容仅限**编排/评估/开发流程支撑代码**，且必须有清晰文档入口与边界说明
- `tech-stack.md` 是技术选型的**单一权威来源（SSOT）**：工具链变更必须先在此更新
- `product.md` / `product-guidelines.md` 的变更需要产品决策者审批
- 工作轨道目录名称包含日期（`YYYYMMDD`），确保历史可追溯
- `setup_state.json` 由系统自动写入，不得手动编辑

### 工作轨道（tracks）结构

```
tracks/
└── {track_name}_{YYYYMMDD}/
    ├── README.md     ← 轨道目标和当前状态
    ├── tasks.md      ← 具体任务列表
    └── notes.md      ← 实施笔记（可选）
```

新建轨道时：
1. 在 `tracks/` 下创建 `{name}_{YYYYMMDD}/` 目录
2. 在 `tracks.md` 中添加索引条目
3. 创建 `README.md` 描述目标和验收标准

### Arena 配置

`arena/arena.py` 现在是兼容导入壳，真实的 arena 编排与评估 harness 位于 `organs/D-Execution/organs/arena_harness.py`。修改 agent 评估环境时，优先修改正式实现，并同步检查 `bin/devtools/arena_engine.py` 是否仍与这里的语义一致。

## 🔗 依赖关系

- **依赖于**: 核心运行时约束（架构/接口语义），以及少量兼容壳/文档映射（`arena/` 为历史兼容入口）
- **被依赖于**: 所有开发工作（技术决策参考），`bin/devtools/`（遵循风格指南），`nucleus/`（遵循架构原则），测试与评估工具链（读取编排/arena 约定），CI/CD（workflow 定义参考）
- **对外接口**:
  - Markdown 文档（人类可读）
  - `setup_state.json`（机器可读状态）
  - `arena/arena.py`（历史兼容编程接口）

## ✅ 验证与测试

```bash
# 验证 conductor 文档结构
python3 -m pytest tests/unit/conductor/ -q --override-ini="addopts=" --timeout=60 2>/dev/null || echo "No unit tests for conductor"

# 验证 setup_state.json 格式
python3 -c "import json; json.load(open('conductor/setup_state.json')); print('✅ setup_state.json valid')"

# 检查 tracks 目录命名规范
ls conductor/tracks/ | grep -E '^[a-z_]+_[0-9]{8}$' && echo "✅ Track naming OK" || echo "⚠️  Check track names"

# 验证 arena 模块可导入
python3 -c "import sys; sys.path.insert(0, '.'); from conductor.arena import arena; print('✅ arena OK')"
```

## 📚 文档位置

- `conductor/index.md` — 编排文档索引（本域入口）
- `conductor/tech-stack.md` — **技术选型权威文档**
- `conductor/product.md` — **产品决策权威文档**
- `conductor/workflow.md` — 标准工作流程
- `docs/` — 系统文档（更广泛的参考）

## 🔄 如何更新本文件

新增 Phase/track 时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate conductor/AGENTS.md`
