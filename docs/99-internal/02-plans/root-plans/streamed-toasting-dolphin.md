---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain D-*/Z-* 架构优化计划 (v2 — 经 Critic 审查修订)

## Context

用户要求对 SharedBrain 的所有 D-* 和 Z-* 进行深度分析，识别可优化点，代码保持 SOLID。

**审查发现原计划存在严重错误，必须修订后执行。**

---

## ⚠️ 原计划关键错误（已修订）

| 错误 | 原计划 | 修订后 |
|------|--------|--------|
| Phase 1 命名方向 | 未明确 canonical form | 确定：underscore (D_Execution) 为 canonical |
| Symlink 数量 | 7 个 | **27+ 个**（严重低估） |
| 执行顺序 | Phase 5 在 Phase 1 之后 | **Phase 5 必须在 Phase 1 之前**（核间 symlink 依赖 Z-Spore 目录） |
| Phase 4 | 列为独立 phase | **合并到 Phase 1**（dna/ 文件已由命名规则分类） |
| 验证方案 | 3 个 import 检查 | 需完整 pytest + rollback 方案 |

---

## 第一步：全量 Symlink 审计（Phase 0）

**在执行任何重命名之前必须完成此步骤**

```bash
# 审计所有 symlink
find /Volumes/Work/Workspace/SharedBrain/organs -type l -printf '%p -> %l\n'
find /Volumes/Work/Workspace/SharedBrain/nucleus -type l -printf '%p -> %l\n'
```

**已发现的 symlink 分布：**

| 位置 | 数量 | 指向 |
|------|------|------|
| `nucleus/Z-Microkernel/organs/` | ~27 | D-Execution/organs/engine/, Z-Spore/init/ |
| `nucleus/Z-Spore/organs/` | ~17 | D-Execution/organs/, D-Immunity/organs/ |
| `organs/` (根目录) | ~17 | D-* → D_* (反之亦然) |
| **总计** | **60+** | |

**所有 symlink 必须在 Phase 1 之前完成审计和修复计划。**

---

## Phase -1: 核间 Symlink 修复（优先于任何重命名）

**目的**: 解除 Z-Microkernel/organs/ 和 Z-Spore/organs/ 对 D-* 目录的 symlink 依赖

**方案**: 将 symlink 转为正式 Python import 或移动到共享模块

```python
# 原来 (symlink): nucleus/Z-Microkernel/organs/base_membrane.py → ../../Z-Spore/init/base_membrane.py

# 修改为: 在 Z-Microkernel/organs/ 下创建实际文件
from nucleus.Z_Spore.init.base_membrane import BaseMembrane  # 假设 Z-Spore 已重命名

# 或移动到 nucleus/shared/base_membrane.py
from nucleus.shared.base_membrane import BaseMembrane
```

**验证**: 所有核间 import 在重命名前后都必须可工作

---

## Phase 1: 命名规范统一

### 决策：确定 canonical form

| 现状 | 统计 |
|------|------|
| `from organs.D_Governance` (underscore import) | 250+ 文件 |
| `from organs.D-Governance` (hyphen import) | 102 文件 |
| 物理目录 D-Governance/ | 18 个 |
| 物理目录 D_Harvest/, D_KnowledgeIntegration/ | 2 个 |
| underscore symlink | 17 个 |

**决定：underscore (D_Execution) 为 canonical**

**理由**: Python import 必须用 underscore，symlink 只是桥接hack，250+ 文件已用 underscore

### 执行步骤

```bash
# 1. 准备：确保所有 D_* symlink 指向正确的物理目录

# 2. 统计需要更新的 hyphen import 文件
rg -l "from organs\.D-[A-Z]" --type py | wc -l  # 约 102 文件

# 3. 批量替换 hyphen import → underscore import
# (rg + sed 或 Python 脚本批量处理)

# 4. 删除不再需要的 symlink
rm organs/D_Continuity organs/D_Economy organs/D_Excretion
rm organs/D_Execution organs/D_Extension organs/D_Gateway
rm organs/D_Genesis organs/D_Governance organs/D_Harness
rm organs/D_Immunity organs/D_Intelligence organs/D_Logos
rm organs/D_Memory organs/D_Monitoring

# 5. 重命名物理目录（如果仍有 hyphenated 目录）
# mv D-Execution D_Execution (如需要)

# 6. 同步处理 nucleus/ 下的 Z-* 目录命名
```

### 需要更新的 import 类型

```python
# 类型1: from organs.D-Governance → from organs.D_Governance
# 类型2: import D-Gateway → import D_Gateway
# 类型3: from ..D-Execution → from ..D_Execution
```

### 验证方案

```bash
# 1. 基础 import 检查（关键文件）
python -c "from organs.D_Governance.organs.audit_trail import AuditTrail"
python -c "from organs.D_Execution.organs.agent_orchestrator import AgentOrchestrator"
python -c "from organs.D_Memory.organs.fact_graph import FactGraph"
python -c "from nucleus.Z_Spore.init.base_membrane import BaseMembrane"

# 2. 完整测试套件（必须全部通过）
pytest tests/ -x -q --tb=short

# 3. 特定 organ 测试
pytest organs/D_Governance/tests/ -q
pytest organs/D_Execution/tests/ -q
pytest organs/D_Memory/tests/ -q

# 4. CI 检查（如果有）
```

### Rollback 方案

```bash
# 如果 Phase 1 失败
git reset --hard HEAD~1
git checkout main
# 恢复 symlink
```

---

## Phase 2: D-Gateway 扁平结构重组

### ⚠️ 审查意见：需先审计

Critic 指出 D-Gateway/organs/ 已有完整子目录结构 (`adapters/`, `core/`, `discovery/`, `models/`, `services/`, `utils/`)，根目录的"扁平"可能是**设计选择**。

**操作**: 先审计 D_Gateway/organs/ 的文件分布，确认根目录文件确实是职责混乱还是有意为之。

```bash
# 审计 D_Gateway/organs/ 根目录文件
ls -la D_Gateway/organs/*.py | head -30
```

**如果审计后确认需要重组**，采用以下结构：

```
D_Gateway/
  auth/           # oauth2, jwt, mcp_auth, rate_limiter, soul_handshake
  protocols/     # umbilical_protocol, mqtt_protocol, api_routing_mixin
  routing/       # dht_routing_table, peer_discovery, federation_router
  mcp_server/    # (已存在)
  interfaces/     # (已存在)
  tools/         # (已存在)
```

**注意**: `dht_routing_table.py` 只能放在一个地方，不能同时放 routing/ 和 p2p/

---

## Phase 3: D-Governance 扁平结构重组

### 审查意见：GovernanceEngine 拆分需具体化

**现状**: GovernanceEngine 约 621 行（不是 900+）

**拆分方案**（需进一步设计）:

```
GovernanceEngine (621 行)
  ├─ PolicyEngine (~200 行)       # 策略执行
  ├─ ConflictResolver (~150 行)   # 冲突解决
  ├─ PriorityManager (~100 行)   # 优先级计算
  └─ AuditLogger (~100 行)        # 审计日志
```

**前提**: 需先分析所有导入 GovernanceEngine 的文件（~20 个），确保拆分后兼容

### 建议结构

```
D_Governance/
  decision/       # execution_strategy, decision_policy
  audit/          # audit_trail, audit_query, reasoning_chain_auditor
  compliance/     # policy_registry, permission_matrix, risk_classifier
  voting/         # voting_framework, vote_tallying
  cognitive/      # cognitive_loop, rl_cognitive_loop
  lifecycle/      # rfc_lifecycle_manager, phase_manager
  governance/     # governance_engine, collective_mind, committee (已存在)
  routes/         # (已存在)
```

**注意**: 必须保留现有 `governance/` 子目录及其内容

---

## Phase 4: SOLID 持续改进（合并到其他 Phase）

**原 Phase 6 取消独立设 phase，并入各 Phase**

### 需要改进的具体项

| 原则 | 文件 | 问题 | 行动 |
|------|------|------|------|
| ISP | D_Governance/organs/__init__.py | wildcard import `*` | 显式 `__all__` |
| OCP | harvest_scheduler.py | 硬编码模块发现 | 插件模式（但已被 importlib 缓解） |
| DIP | 多处 | 直接 import 具体模块 | 依赖 interfaces/ 抽象 |

---

## 执行顺序（修订后）

```
Phase -1: 核间 Symlink 修复（最高优先级）
    ↓
Phase 1: 命名规范统一（D-*/Z-* → D_* / Z_*）
    ↓
Phase 2: D-Gateway 扁平结构重组（需先审计）
    ↓
Phase 3: D-Governance 扁平结构重组
    ↓
Phase 4: SOLID 改进（融入各 Phase）
```

---

## Phase 3b: D-Governance 架构整理（进行中）

**扫描结果**: 6/10

### 发现的问题

| 问题 | 严重程度 | 说明 |
|------|---------|------|
| governance/ 目录臃肿 | 高 | 22+ 文件，职责过多 |
| .py/.pyi 重复 | 中 | 多个 .pyi stub 与子目录 .py 重复 |
| 类名冲突 | 中 | ADRRecord, FederatedLearning 等需别名 |
| register_governance_routes 重复 | 低 | uri/ 和 governance/routes/ 各有一份 |

### 改进方案

```
governance/
├── core/           # 核心引擎类 (governance_engine.py 等)
├── consensus/      # 共识机制 (consensus_mechanism.py, committee*.py)
├── collaboration/  # 协作协议 (collab_protocol.py, collective_mind.py)
├── emergency/     # 紧急机制 (emergency_stop.py, human_in_the_loop.py)
├── ai/            # AI 辅助 (ai_assisted_committee.py, thinking_paths.py)
├── routes/        # 路由 (已存在)
└── federation/    # 联邦学习 (federated_learning.py, family_hive.py)
```

---

## Phase 3c: D-Memory 架构整理（待执行）

**扫描结果**: 6/10

### 发现的问题

| 问题 | 严重程度 | 说明 |
|------|---------|------|
| ClosureTableIndex 重复 | 高 | graph/ 和 fact_graph_index/ 各有一份 |
| 空目录存在 | 中 | models/, adapters/ 为空 |
| nks/ 过于庞大 | 中 | 16 文件，50+ 导出符号 |
| 根目录文件过多 | 中 | ~85 个文件堆积 |

### 改进方案

```
D_Memory/
├── nks/
│   ├── extractors/   # 提取器
│   ├── search/      # 搜索
│   └── policy/      # 策略解析
├── graph/           # 图相关
├── services/        # 服务层
├── vector_backends/ # 向量后端
└── core/            # 核心
```

---

## Phase 3d: D-Execution 架构整理（待扫描）

---

## 已确定跳过的项

| 项 | 原因 |
|------|------|
| Z-Spore/dna/ 重组（原 Phase 4） | 26 个 .md 文件已由命名规则（AX*, GN*, PT*, ST*）自动分类，无需移动 |
| D_Voice 决策 | 约 2 个文件，严重不成比例，需用户决策是否删除/合并 |
| D_Harvest/D_Intelligence 合并 | 评估后收益不明朗，暂不处理 |

---

## 关键风险

| 风险 | 影响 | 缓解 |
|------|------|------|
| Phase 1 import 更新遗漏 | 运行时 ImportError | 全量 pytest 验证 |
| symlink 未全量审计 | 目录重命名后 dangling symlink | Phase 0 全量审计 |
| D-Gateway 重组破坏 API 兼容性 | 外部调用方断裂 | 仅重组内部文件，保持接口稳定 |
| GovernanceEngine 拆分破坏兼容性 | 20+ 导入方需同步更新 | 渐进式拆分，保持 API 兼容 |

---

## 验证检查清单

- [ ] Phase 0: 所有 symlink 已审计并有修复计划
- [ ] Phase 1: `pytest tests/ -x -q` 全部通过
- [ ] Phase 2: D_Gateway 原有接口兼容性测试通过
- [ ] Phase 3: D_Governance 原有接口兼容性测试通过
- [ ] 文档更新: docs/codemaps/ 中相关引用已更新
