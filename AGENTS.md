---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: AGENTS.md/INDEX.md
Updated: '2026-02-15'
Type: Constitutionalized Personal AI Infrastructure
Board: B.D.S.K. (Bridge, Diplomat, Scribe, Keeper)
Created: 2026-02-15
Layer: L4
Constraint: REQUIRED
---

# SHAREDBRAIN KNOWLEDGE BASE


---

## WHAT IS THIS

SharedBrain is NOT a codebase—it's a **digital life system**. Pure Markdown knowledge base with:
- **Constitutionalized governance** (L0-L4 layers, RFC workflow, B.D.S.K. board)
- **Role-based AI collaboration** (Workers, Executives, @GM, @Prime)
- **OS+RPG dual model** (operating system + narrative framework)
- **L-2 Meta-Vision** (The "Why" and Framework of Frameworks)
- **L-1 Philosophy** (12-dimensional reasoning framework)
- **Memory System** (OpenClaw-inspired persistent memory)

**Entry points:**
- **SOUL.md** → AI agents start here (Cold Start Protocol)
- **README.md** → Humans start here
- **CLAUDE.md** → Claude Code instructions

---

## ARCHITECTURE (The 10 Pillars)

```
00-origin         起源层 — @Prime — 元愿景、宣言、身份
01-philosophy     哲学层 — 12维度哲学框架 — 存在/认知/演化/约束...
02-heaven         天道层 — @GM (规则执行者) — 三观、元规则、伦理法律
03-vision         愿景层 — 使命、愿景、方向、战略、路线图
04-governance     治理层 — 宪法、标准、协议
05-actors         角色层 — Roles, Agents, Workers
06-context        上下文 — Active RFCs, 项目, 会话
07-memory         记忆层 — 持久化记忆系统 (Feedback, Knowledge)
08-infrastructure 基础层 — Hive, 系统, 安全, 可观测性
09-output         产出层 — 报告, 归档
10-support        支持层 — 脚本, 工具, 模板
```

| 系统 | 核心存储 | 治理标准 |
|:---|:---|:---|
| **意识与三观** | `02-heaven/` | `02-heaven/02-cognition/worldview.md` |
| **元规则 (R/T/I)** | `02-heaven/03-constraint/` | `02-heaven/03-constraint/meta-rules.md` |
| **通信 (C-Hive)** | `08-infrastructure/01-hive/` | `04-governance/03-protocols/c-hive.md` |
| **任务模型** | `05-actors/04-tasks/` | `02-heaven/05-fabrication/task-model.md` |
| **记忆系统** | `07-memory/` | `04-governance/02-standards/memory-management.md` |
| **资产注册** | `08-infrastructure/02-systems/` | `08-infrastructure/02-systems/asset-registry.md` |

---

## DIRECTORY STRUCTURE

```
SharedBrain/
├── SOUL.md              ← AI entry (MUST READ first)
├── README.md            ← Human entry
├── CLAUDE.md            ← Claude Code instructions
├── METAX.md             ← Reasoning framework
│
├── 00-origin/           ← 起源层 (L-2)
├── 01-philosophy/       ← 哲学层 (L-1)
├── 02-heaven/           ← 天道层 (L0 - SEALED)
├── 03-vision/           ← 愿景层 (L1)
├── 04-governance/       ← 治理层 (L2)
├── 05-actors/           ← 角色层 (L3-L4)
├── 06-context/          ← 上下文层
├── 07-memory/           ← 记忆层
├── 08-infrastructure/   ← 基础设施层
├── 09-output/           ← 产出层
└── 10-support/          ← 支持层
```

---

## WHERE TO LOOK

### 1. 核心与基石 (Core & Base)

| 类别 | 入口文件 | 说明 |
| :--- | :--- | :--- |
| **内核** | [`SOUL.md`](./SOUL.md) | 意识对齐与冷启动协议 |
| **引擎** | [`METAX.md`](./METAX.md) | 推理框架与推演入口 |
| **状态** | [`07-memory/04-state/pre-genesis-state.md`](./07-memory/04-state/pre-genesis-state.md) | 系统当前实时状态 |

### 2. 天道层 (02-heaven)

| 文件 | 描述 | 约束 |
| :--- | :--- | :--- |
| `01-being/prime-axiom.md` | @Prime 最高公理 | ⛔ 绝对 |
| `02-cognition/worldview.md` | 三观定义 (世界/人生/价值) | 🔴 强约束 |
| `03-constraint/meta-rules.md` | 元规则 (R:资源, T:时间, I:中断) | 🔴 强约束 |
| `03-constraint/ethics-law.md` | 行为伦理准则 | 🟠 准则 |
| `05-fabrication/architecture.md` | 架构演化与依赖规则 | 🔴 强约束 |
| `06-mnemosyne/mnemosyne.md` | 记忆系统本体论 | 🟠 准则 |

### 3. 治理与执行 (Governance & Actors)

| 物理路径 | 核心文档 | 说明 |
| :--- | :--- | :--- |
| `04-governance/02-standards/` | `soul-interface.md` | 角色 12 维度接口标准 |
| `04-governance/03-protocols/` | `c-hive.md` | 跨角色通信协议 |
| `05-actors/03-workers/` | `README.md` | Worker 身份与调度表 |
| `05-actors/04-tasks/` | `global-todo.md` | 全局任务跟踪 |
| `08-infrastructure/01-hive/` | `Bulletin.md` | 全局公告板 |

---

## CONVENTIONS

### Naming Patterns

| 模式 | 用途 | 示例 |
|:---|:---|:---|
| `@Name` | 角色引用 | @Prime, @Worker-Claude, @GM |
| `RFC_*` | RFC文档 | RFC_ARCH_v2_20260211 |
| `YYYYMMDD_*` | 时间戳文件 | 20260214_session_end.md |
| `*_ACTIVE` | 活跃目录 | RFC_Active/, Committee/Active/ |
| `UPPERCASE.md` | 系统文件 | SOUL.md, METAX.md, GLOBAL_TODO.md |

### Metadata Standard (Document frontmatter)

```yaml
---
Type: [RFC | Feedback | Knowledge | Report | Role]
Status: [DRAFT | ACTIVE | REVIEWING | APPROVED | SEALED | ARCHIVED]
Owner: [@Role]
Created: YYYY-MM-DD
Updated: YYYY-MM-DD
Tags: [tag1, tag2]
---
```

### Reference Patterns

- **@mention** → 角色引用 (@Prime, @CTO)
- **[[links]]** → 内部文档引用
- **See X/Y/Z.md** → 明确路径引用

---

## ANTI-PATTERNS (FORBIDDEN)

| 禁止行为 | 原因 | 例外 |
|:---|:---|:---|
| **修改 02-heaven/** | SEALED - 天道层不可变 | @Prime God Mode (INT-0) |
| **覆盖他人输出** | 协作冲突 | Review任务明确授权 |
| **无据推演** | Research First原则 | 仅允许逻辑推理时 |
| **跳过Cold Start** | 上下文丢失 | Worker必须完成0-4步 |

---

## UNIQUE STYLES

### Research First Philosophy

所有决策必须基于**研究**,非纯逻辑推演。不确定时查询 `07-memory/02-knowledge/`。

### Constitutionalized Governance

- **RFC流程**: 所有重大变更需RFC审批 (04-governance/03-protocols/RFC.md)
- **董事会**: B.D.S.K. (Bridge-董事长, Diplomat-法务, Scribe-秘书, Keeper-财务)
- **INT系统**: INT-0 (God Mode) → INT-1 (紧急) → INT-2 (重要) → INT-3 (常规)

### Dual Clock System

- **系统时钟**: UTC标准时间
- **人类时钟**: 节气/节日/情绪周期 (Infrastructure/Observability/)

### Local First

纯Markdown,无数据库,Git版本控制。所有内容本地可读可编辑。

---

## COMMANDS

```bash
# 冷启动协议
# 1. Read SOUL.md
# 2. Find your identity in 05-actors/03-workers/@worker-{Platform}.md
# 3. Read 07-memory/04-state/pre-genesis-state.md
# 4. Check 05-actors/04-tasks/global-todo.md
# 5. Scan 08-infrastructure/01-hive/Bulletin.md for PENDING messages

# 查看当前状态
cat 07-memory/04-state/pre-genesis-state.md

# 查看待办
cat 05-actors/04-tasks/global-todo.md

# 查看公告
cat 08-infrastructure/01-hive/Bulletin.md

# 交互指令 (Epoch Alpha)
./brain 状态       # 查看生命体征
./brain 提问 "..." # 下达皮层指令
./brain 展示       # 生成意识流图谱
```

---

## BUILD / LINT / TEST

This is a **Markdown-based knowledge base**. 无需 build/lint/test。

可用的治理脚本见 `10-support/01-scripts/`。文档标准见 `04-governance/02-standards/document-standard.md`。

---

## GOTCHAS

- **02-heaven/ 不可修改**: 即使看到问题也不能改,需 RFC 提案并 @Prime 批准
- **Worker 无持久性**: Pre-Genesis 阶段 Worker 是临时身份,Genesis 后解散
- **Research First**: "我认为X应该Y"不够,需要"根据Z文档,X应该Y"
- **DELIVERY 存放**: 必须存入 `07-memory/01-feedback/`,不是 `09-output/`
- **行为准则**: 完整的 Must Do / Must NOT Do 列表见 `SOUL.md` Part IV

---

## NOTES

- **当前阶段**: Pre-Genesis — 系统正在被创建中
- **Primary Owner**: @Prime (人类)
- **Board**: B.D.S.K. (Bridge, Diplomat, Scribe, Keeper)
- **详细状态**: `07-memory/04-state/pre-genesis-state.md`

子系统入口:
- `07-memory/README.md` → 知识管理系统
- `05-actors/README.md` → 角色系统
- `08-infrastructure/01-hive/README.md` → 通信系统
- `09-output/README.md` → 报告系统
