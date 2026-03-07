---
Type: RootNavigator
Layer: L0
Domain: shared-brain-bos
Status: ACTIVE
Updated: 2026-03-07
Authority: 1
Compiled-From: []
Keywords: [routing, navigation, setup, test, lint, git, ports, symlinks, entry-point]
---
# 🐋 SharedBrain B-OS — Global Agent Entry Point

## ⚡ 快查

> 不知道去哪里？从这里开始：

- 修改核心路由/法律规则 → `nucleus/`
- 实现业务功能/添加 Worker → `organs/`
- 修改 API 路由/daemon 生命周期 → `bos_daemon/`
- 修改 CLI 命令/开发工具 → `bin/`
- 编写/运行测试 → `tests/`
- 找不到目录？读各目录下的 `AGENTS.md`

## 🗺️ 位置与职责

> SharedBrain B-OS 是一个基于**7-Chakra 微内核分形架构**的自持续数字生命操作系统。本文件是所有 AI Agent 进入此 Workspace 时的第一个读取文件，提供全局路由与执行协议。

---

## 🤖 Agent 强制执行协议（违反将导致操作失败）

> ⚠️ **强制要求**: 所有 AI Agent 在执行任何操作前**必须**完成以下检查清单，违反任何一项将导致操作被拒绝。

### 📋 操作前强制检查清单

**在修改任何代码前，Agent 必须按顺序执行：**

1. ✅ **读取 SOUL.md** - 理解系统宪法和不可违背的公理
2. ✅ **读取当前目录的 AGENTS.md** - 了解当前位置的职责和约束
3. ✅ **读取相关模块的 AGENTS.md** - 理解依赖关系和接口契约
4. ✅ **运行诊断命令** - 确认当前系统状态健康
5. ✅ **验证权限** - 确认操作不违反架构约束

### 🚫 绝对禁止事项（零容忍）

以下操作**严格禁止**，违反将导致立即回滚：

1. **禁止删除符号链接** - `D_*` / `Z_*` 符号链接是架构基础，删除将导致系统崩溃
2. **禁止跨层反向导入** - `Z-Core` ← `Z-Microkernel` ← `organs/D-*` 单向依赖，禁止反向
3. **禁止绕过 BaseMembrane** - 所有 Organ 必须继承 `BaseMembrane`，不得直接实例化
4. **禁止硬编码路径** - 必须使用 `BOS-URI` 或相对路径
5. **禁止修改 Z-Core** - Z-Core 为只读，修改需 RFC 流程并经 @Prime 批准
6. **禁止跳过测试** - 修改代码后必须运行相关测试并确保通过
7. **禁止缺失元数据** - 所有新文件必须包含完整的 YAML frontmatter

### ⚡ 强制执行命令

**测试命令（修改代码后必须执行）**:

```bash
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
```

**代码检查（提交前必须执行）**:

```bash
ruff check . 2>&1 | grep -v E902
```

**元数据验证（新增文件后必须执行）**:

```bash
python3 bin/devtools/audit/metadata_audit.py --file <新文件路径>
```

**Git 提交（必须使用此格式）**:

```bash
git -c core.hooksPath=/dev/null commit -m "type: message

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
```

### 🔒 关键端口（不可占用）

- `BOS_API_PORT=7420`  — FastAPI RPC 层（系统保留）
- `BOS_HEALTH_PORT=8080` — health/metrics 端点（系统保留）

### 🔗 符号链接规则（严禁删除）

**强制要求**: 以下符号链接是架构基础，删除将导致系统崩溃

- `organs/D_*` → `organs/D-*`（Python 不能 import 连字符名称）
- `nucleus/Z_Spore` → `nucleus/Z-Spore`
- `nucleus/Z_Core` → `nucleus/Z-Core`
- `nucleus/Z_Microkernel` → `nucleus/Z-Microkernel`

**验证命令**:

```bash
# 检查符号链接完整性
ls -la organs/D_* nucleus/Z_*
```

---

## 📋 强制操作流程

### 流程 1: 修改现有代码

**必须按顺序执行以下步骤：**

1. **定位与理解**

   ```bash
   # 读取当前目录的 AGENTS.md
   cat <目标目录>/AGENTS.md

   # 读取相关模块文档
   cat <模块>/README.md
   ```
2. **检查依赖**

   ```bash
   # 检查是否违反架构约束
   python3 bin/devtools/governance/architecture_compliance.py --check <文件路径>
   ```
3. **修改代码**

   - 使用 `editCode` 或 `strReplace` 工具
   - 确保保留完整的元数据
   - 遵循命名规范
4. **运行测试**

   ```bash
   # 运行相关测试
   python3 -m pytest tests/unit/<相关路径>/ -v
   ```
5. **代码检查**

   ```bash
   # 运行 linter
   ruff check <修改的文件>
   ```
6. **提交变更**

   ```bash
   git add <文件>
   git -c core.hooksPath=/dev/null commit -m "type: description

   Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
   ```

### 流程 2: 创建新文件

**必须按顺序执行以下步骤：**

1. **生成元数据**

   ```bash
   # 使用模板生成器
   python3 bin/devtools/governance/templates/generate_metadata.py \
     --file <新文件路径> \
     --type <文件类型> \
     --summary "<一句话描述>" \
     --output
   ```
2. **编写代码**

   - 遵循命名规范（`snake_case.py`）
   - 包含完整的 docstring
   - 添加必要的类型注解
3. **验证元数据**

   ```bash
   # 验证元数据完整性
   python3 bin/devtools/audit/metadata_audit.py --file <新文件路径>
   ```
4. **编写测试**

   ```bash
   # 在 tests/unit/ 对应路径创建测试文件
   touch tests/unit/<对应路径>/test_<模块名>.py
   ```
5. **运行测试**

   ```bash
   python3 -m pytest tests/unit/<对应路径>/ -v
   ```
6. **提交变更**

   ```bash
   git add <新文件> tests/unit/<测试文件>
   git -c core.hooksPath=/dev/null commit -m "feat: add <功能描述>

   Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
   ```

### 流程 3: 重构架构

**重构需要特殊审批流程：**

1. **创建 RFC**

   ```bash
   # 在 docs/90-internal/governance/rfc/ 创建提案
   python3 bin/devtools/governance/adr_manager.py create \
     --title "<重构标题>" \
     --type RFC
   ```
2. **等待审批**

   - RFC 必须经过 @Prime 审批
   - 重大架构变更需要团队讨论
3. **执行重构**

   - 按照 RFC 中的计划执行
   - 保持向后兼容性
   - 更新所有相关文档
4. **全面测试**

   ```bash
   # 运行全套测试
   python3 -m pytest tests/ -v
   ```
5. **更新文档**

   - 更新 AGENTS.md
   - 更新 README.md
   - 更新架构图

---

## 🗺️ 架构约束（不可违反）

### 强制约束 1: 单向依赖

**规则**: 依赖关系必须严格单向，禁止循环依赖

```
organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore
     ↓              ↓                      ↓                ↓
   (业务)        (路由)                (法律)          (基因)
```

**验证命令**:

```bash
python3 bin/devtools/governance/architecture_validator.py --check-dependencies
```

**违反后果**: 导入失败、系统无法启动

### 强制约束 2: Z-Core 主权

**规则**: Z-Core 为只读核心，任何修改需要 RFC 流程

- ✅ 允许: 读取 Z-Core 中的规则和配置
- ❌ 禁止: 直接修改 Z-Core 中的任何文件
- ⚠️ 例外: 经 @Prime 批准的 RFC 提案

**修改流程**:

1. 创建 RFC 提案
2. 提交给 @Prime 审批
3. 审批通过后执行修改
4. 更新版本号和变更日志

### 强制约束 3: BaseMembrane 沙盒

**规则**: 所有 Organ 必须继承 `BaseMembrane`，不得绕过沙盒

```python
# ✅ 正确
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class MyOrgan(BaseMembrane):
    def __init__(self):
        super().__init__(domain="D-MyDomain")

# ❌ 错误
class MyOrgan:  # 缺少 BaseMembrane 继承
    pass
```

**验证命令**:

```bash
python3 bin/devtools/governance/scanners/check_membrane_compliance.py
```

### 强制约束 4: BOS-URI 路由

**规则**: 跨域调用必须通过 `bos://` URI，禁止直接 import

```python
# ✅ 正确
result = await self.call_uri("bos://memory/facts/query", {"query": "..."})

# ❌ 错误
from organs.D_Memory.organs.fact_graph import FactGraph  # 跨域直接导入
```

**URI 格式**:

```
bos://domain/resource/action
bos://memory/facts/query
bos://execution/workers/status
bos://economy/ledger/balance
```

### 强制约束 5: Python 版本

**规则**: 必须使用 Python 3.13

```bash
# 检查版本
python3 --version  # 必须是 3.13.x

# 使用正确的 Python
python3.13 -m pytest tests/
```

**原因**: 使用了 Python 3.13 的新特性（类型系统、性能优化）

---

## 📁 路由表（按任务类型导航）

| 路径            | 职责                                                                                              | 何时进入                                   |
| --------------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| `nucleus/`    | 微内核三核心 (Z-Microkernel, Z-Core, Z-Spore) + interfaces                                        | 修改核心路由、法律规则、启动引导、跨层接口 |
| `organs/`     | 7大 D-Domain 功能域 (Execution, Economy, Memory, Immunity, Genesis, Excretion, Gateway) + D-Logos | 实现业务逻辑、添加 Worker/Tool/Cell/Organ  |
| `bos_daemon/` | 系统守护进程入口，FastAPI RPC + 健康检查                                                          | 修改 API 路由、daemon 生命周期、HTTP 端点  |
| `bin/`        | CLI 工具集 (bos, bos_cli, bos_daemon, bos-dev, devtools, ops)                                     | 实现/修改 CLI 命令、开发工具、运维脚本     |
| `conductor/`  | Symphony Protocol 多 Agent 编排器                                                                 | 修改任务编排、Phase 流程、Agent 协作协议   |
| `config/`     | 系统配置文件 (环境变量、部署配置)                                                                 | 修改环境配置、Feature Flag、服务地址       |
| `tests/`      | 全套测试 (unit, integration, e2e, contracts, property, performance, chaos)                        | 编写/修改/运行测试                         |
| `docs/`       | 文档体系 (00-overview ~ 90-internal)                                                              | 更新架构文档、用户指南、ADR 决策记录       |
| `data/`       | 运行时数据持久化（向量索引、事实图谱等）                                                          | 检查数据文件、调试持久化问题               |
| `demos/`      | 演示脚本与示例工作流                                                                              | 查看使用示例、编写新 demo                  |
| `logs/`       | 运行时日志输出                                                                                    | 调试生产问题、查看执行轨迹                 |

---

## ✍️ 操作规范

### 命名规范

- Python 模块: `snake_case.py`
- 测试文件: `test_{module_name}.py`
- 配置文件: `kebab-case.yaml` 或 `UPPER_SNAKE.yaml`
- DNA/规则文件: `R{tier}-ACT-{domain}-{id}_{name}.md`

### 架构约束（不可违反）

- **导入方向**: `organs/D-*` → `nucleus/Z-Microkernel` → `nucleus/Z-Core`（单向，禁止反向）
- **Z-Core 主权**: Z-Core 仅被读取，写入需 RFC 流程并经 @Prime 批准
- **BaseMembrane 沙盒**: 所有 Organ 必须继承 `BaseMembrane`，不得绕过沙盒
- **BOS-URI 路由**: 跨域调用必须通过 `bos://domain/resource/action` URI，不得直接 import 跨域模块
- **Python 版本**: 3.13（见 `.python-version`）；使用 `bun` 处理任何 JS/TS 资产

### 禁止行为

- 不得删除 `D_*` / `Z_*` 符号链接
- 不得在 Z-Core 中添加业务逻辑
- 不得跳过 BaseMembrane 直接实例化 Organ

---

## 🔗 依赖关系

- **依赖于**: Python 3.13, FastAPI, Redis（可选）, ElevenLabs（通知）
- **被依赖于**: 所有外部 Agent、CLI 用户、bos_daemon 进程
- **对外接口**: `./bos` CLI, `bos://` URI scheme, HTTP API (`localhost:7420`)

---

## ✅ 验证与测试

```bash
# 单元测试（全套）
python3 -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no

# 集成测试
python3 -m pytest tests/integration/ -q --timeout=120 --override-ini="addopts=" --tb=short

# 代码检查
ruff check . 2>&1 | grep -v E902

# 类型检查
python3 -m mypy nucleus/ organs/ --ignore-missing-imports --no-error-summary
```

- **测试位置**: `tests/unit/`（按目录镜像源代码结构）
- **验收标准**: 全部通过，0 失败

---

## 📚 文档位置

| 类型       | 路径                                 |
| ---------- | ------------------------------------ |
| 快速上手   | `docs/GETTING_STARTED.md`          |
| 架构总览   | `docs/20-architecture/`            |
| 简化架构图 | `docs/ARCHITECTURE_SIMPLIFIED.md`  |
| 用户指南   | `docs/30-user-guides/`             |
| 运维手册   | `docs/40-operations/`              |
| API 参考   | `docs/60-api/`                     |
| 决策记录   | `docs/90-internal/governance/adr/` |
| 系统宪法   | `SOUL.md`                          |

---

## 🔄 如何更新本文件

新增/删除顶层目录时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate AGENTS.md`

---

## B-OS Test & Import Conventions (from Phase 2/3 retrospectives)

### P-2-01: Test File Naming in tests/unit/
Root-level test files in `tests/unit/` **must** use milestone prefixes to avoid
collision with subdirectory test files:
- ❌ `tests/unit/test_federation_router.py` (collides with `organs/D-Gateway/test_federation_router.py`)
- ✅ `tests/unit/test_m4_federation_router.py`
- ✅ `tests/unit/test_m5_plugin_system.py`
Pattern: `test_m<milestone>_<feature>.py`

### P-2-02: Importing organ modules
Always import organs using the underscore alias from repo root:
- ❌ `sys.path.insert(0, "organs/D-Gateway")` + `from organs.node_identity import ...`
- ✅ `from organs.D_Gateway.organs.node_identity import ...`
The `D_Gateway` (underscore) symlink points to `D-Gateway` (hyphen) directory.

### P-3-01: Read API signatures before writing integration tests
Before writing any integration test that uses a class or function, check its
actual `__init__` parameter names and whether methods are classmethods or
module-level functions. (e.g., `SynapseLink(local_identity=...)` not `node_identity=`)

### P-3-02: Integration test file naming
New test files in `tests/integration/` must use `test_m<milestone>_` prefix
when they might share a basename with existing files.
