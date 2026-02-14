# SHAREDBRAIN KNOWLEDGE BASE

**Generated:** 2026-02-14  
**Updated:** 2026-02-14 (L-2+L-1+L0 Structural Refactor v3.0)
**Status:** Pre-Genesis Phase  
**Type:** Constitutionalized Personal AI Infrastructure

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

### Six Cross-Cutting Concerns

| 系统 | 位置 | 作用 |
|:---|:---|:---|
| 双时钟 | 08-infrastructure/core/observability/ | 系统时钟(UTC) + 人类时钟(节气/情绪) |
| 价值成本账本 | 08-infrastructure/core/cost/ | 资源守恒(R-规则) |
| 中断系统 | 02-heaven/meta-rules.md | INT-0(God Mode) → INT-3优先级 |
| 信任圈 | 08-infrastructure/systems/trust-circles.md | Identity + Access + Trust评分 |
| 演化 | 10-support/iteration/ | 自我修改协议 |
| 知识圈 | 07-memory/ | 知识管理与辩证思考 + 记忆系统 (L-1 Theory) |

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

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **冷启动** | SOUL.md → 05-actors/roles/workers/@worker-{platform}.md | 找到你的身份 |
| **当前状态** | 07-memory/state/pre-genesis-state.md | 系统当前阶段 |
| **待办任务** | 05-actors/tasks/global-todo.md | 全局任务跟踪 |
| **L0 三观** | 02-heaven/worldview.md | 世界观/人生观/价值观 |
| **L0 元规则** | 02-heaven/meta-rules.md | R-资源, T-时间, I-中断 |
| **L1 愿景** | 03-vision/ | Mission/Vision/Direction/Strategy/Roadmap |
| **L-1 哲学** | 01-philosophy/ | 12维框架 + theory/ |
| **RFC流程** | 04-governance/protocols/rfc.md + 06-context/rfc/ | 提案审批 |
| **通信** | 08-infrastructure/hive/bulletin.md (公告) + inbox/ | Agent通信 |
| **交付记录** | 07-memory/feedback/ | 任务DELIVERY输出 |
| **知识库** | 07-memory/knowledge/ | 研究发现 |
| **记忆系统** | 07-memory/ | 记忆存储 (L-1 Theory) |
| **角色定义** | 05-actors/roles/ | 角色定义 |
| **治理标准** | 04-governance/standards/soul-interface.md | 12维角色接口 |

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
| **修改 L0/** | SEALED - 天道层不可变 | @Prime God Mode (INT-0) |
| **覆盖他人输出** | 协作冲突 | Review任务明确授权 |
| **无据推演** | Research First原则 | 仅允许逻辑推理时 |
| **直接提交代码** | 未经Review | Pre-Genesis阶段无代码 |
| **跳过Cold Start** | 上下文丢失 | Worker必须完成0-4步 |

---

## UNIQUE STYLES

### Research First Philosophy

所有决策必须基于**研究**,非纯逻辑推演。不确定时查询 `Memories/Knowledge/`。

### Constitutionalized Governance

- **RFC流程**: 所有重大变更需RFC审批 (Protocols/RFC.md)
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
# 2. Find your identity in Roles/Workers/@Worker-{Platform}.md
# 3. Read Memories/STATE/pre_genesis_state.md
# 4. Check Agents/Implementation/Active/GLOBAL_TODO.md
# 5. Scan Hive/Bulletin.md for PENDING messages

# 查看当前状态
cat Memories/STATE/pre_genesis_state.md

# 查看待办
cat Agents/Implementation/Active/GLOBAL_TODO.md

# 查看公告
cat Hive/Bulletin.md

# 发布SESSION_END消息
# (手动添加到 Hive/Bulletin.md)
```

---

## BUILD / LINT / TEST

This is a **Markdown-based knowledge base**, not a code repository. No build, lint, or test commands apply.

### If Code Is Introduced

If this system later gains code components, follow these conventions:

```bash
# Build (example for Node.js)
npm run build

# Lint
npm run lint

# Test
npm test

# Run single test
npm test -- --testPathPattern="filename.test"

# Type check (TypeScript)
npm run typecheck
```

---

## CODE STYLE GUIDELINES

### General Principles

- **Research First**: All decisions must be based on research, not pure logic
- **Local First**: Pure Markdown, no database, Git version control
- **Constitutionalized**: Follow RFC workflow for major changes

### Document Standards

| Element | Convention |
|:---|:---|
| **Frontmatter** | Required on all documents (see Metadata Standard above) |
| **Line Length** | Max 120 characters per line |
| **Headings** | Use ATX-style (# ## ###) |
| **Lists** | Use - for unordered, 1. for ordered |
| **Links** | Use [text](url) for external, [[links]] for internal |
| **Code** | Use fenced code blocks with language identifier |

### Memory System (L-1 Theory)

> per L-1_Philosophy/Theory/memory_system.md

| 组件 | 描述 |
|:---|:---|
| **Markdown 优先** | 所有记忆以 Markdown 格式存储 |
| **Watch→Index→Search→Compact** | 四大记忆流程 |
| **混合搜索** | 70% 向量 + 30% BM25 |
| **跨会话持久化** | iCloud 同步 |

### Naming Conventions

| Type | Pattern | Example |
|:---|:---|:---|
| Files | kebab-case | `project-plan.md` |
| Directories | kebab-case | `active-rfcs/` |
| Roles | @Name | `@Prime`, `@Worker-Claude` |
| RFCs | RFC_* | `RFC_ARCH_v2_20260211` |
| Timestamps | YYYYMMDD_* | `20260214_session_end.md` |

### Import / Reference Patterns

- **Internal**: `[[document-name]]` or `See path/to/file.md`
- **External**: Full URL with description
- **Roles**: `@RoleName`

### Error Handling

- Document errors in `Memories/Feedback/`
- Use RFC process for systemic issues
- Follow INT priority system for interruptions

### Anti-Patterns

| Forbidden | Reason |
|:---|:---|
| Modify L0/ | SEALED - 天道层不可变 |
| Skip Cold Start | Context loss |
| Unapproved changes | RFC workflow required |
| Commit without review | Governance violation |

---

## GOTCHAS

- **L0不可修改**: 即使看到问题也不能改,需RFC提案并@Prime批准
- **Worker无持久性**: Pre-Genesis阶段Worker是临时身份,Genesis后解散
- **时间相对性**: T-规则 - 系统时间与人类时间不同步
- **Research First**: "我认为X应该Y"不够,需要"根据Z文档,X应该Y"
- **档案存储**: DELIVERY必须存入 `Memories/Feedback/`,不是 `Report/`

---

## NOTES

- **当前阶段**: Pre-Genesis - 系统正在被创建中
- **Next Phase**: Phase 0-B (待验收Phase 0-A)
- **Primary Owner**: @Prime (人类)
- **Active Workers**: @Worker-Claude, @Worker-Cline, @Worker-Cursor
- **Board**: B.D.S.K. (Bridge, Diplomat, Scribe, Keeper)

查看子系统详细文档:
- Memories/AGENTS.md → 知识管理系统
- Roles/AGENTS.md → 角色系统
- Hive/AGENTS.md → 通信系统
- Report/AGENTS.md → 报告系统
