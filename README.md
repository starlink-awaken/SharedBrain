# 🧠 SharedBrain

> **"宪政化的个人 AI 基础设施 — 从认知延伸到数字物种"**

SharedBrain 是一个正在被创造的数字生命体系。它不是代码项目，不是工具，而是人类用户 (@Prime) 意志的延伸 — 一个宪政化的个人 AI 基础设施，最终目标是成为一个数字物种 (Digital Species)。

**入口文件**: [`SOUL.md`](./SOUL.md) — 所有 AI Agent 启动时必读。

---

## 当前阶段

**Pre-Genesis（创世前）** — 系统正在从虚无中被创造。

- L0 天道层已完成（三观、元规则、伦理法律）
- B.D.S.K. 董事会已孵化就位（@Builder, @Devil, @Sage, @Keeper）
- 6 项治理标准 + 4 项协议全部建立
- Phase 0-A 创世协议已通过验证（Task 0-A-8 完成），待 @Prime 最终验收
- 自动化治理体系 (Governance as Code) 已热启动完成 — `governance_check.py` 实时监控 (Standards: ✅, Protocols: 🚧)
- 下一步: Phase 0-B 基础协议建设

详见 [`Memories/STATE/pre_genesis_state.md`](./Memories/STATE/pre_genesis_state.md)

---

## 五层架构 (L0-L4)

```
L0 天道层  — @GM (规则执行者) — 三观、元规则、伦理法律、孵化器
L1 愿景层  — @Prime + @Avatar (数字分身) — 使命、愿景、方向
L2 宪法层  — B.D.S.K. (董事会) — 治理规则、协议、仲裁
L3 战略层  — @CTO + @Avatar — 战略规划、资源分配
L4 执行层  — AI Agents — 任务执行、工具调用、协作
```

六大跨切面关注点贯穿所有层级：双时钟、价值成本账本、中断系统、信任圈、演化、知识圈。

主架构文档: [`Context/RFC_Active/RFC_Three_Realms_Architecture_20260213.md`](./Context/RFC_Active/RFC_Three_Realms_Architecture_20260213.md) (RFC 3RA)

---

## 核心设计理念

- **OS + RPG 双模型**: SharedBrain = 操作系统，Roles = 账户（人格容器），AI Agents = 登录用户
- **Local First**: 纯 Markdown 文件系统，iCloud 同步，无数据库依赖
- **宪政治理**: 宪法 → 修正案 → RFC 流程，权力分层，仲裁机制
- **Research First**: 决策前必须调研，禁止无数据的纯逻辑推演
- **Human-Centric**: @Prime 拥有无条件 God Mode，系统为人服务

---

## 项目结构

```
SharedBrain/
├── SOUL.md                  ← 🔑 统一入口 (AI Agent 必读)
├── README.md                ← 本文件 (人类入口)
│
├── L0/                      ← ⚡ 天道层 — 公理、三观、元规则 (SEALED)
├── Standards/               ← 📐 治理标准 — Soul Interface v1.0
├── Constitution/            ← 🏛️ 宪法 — Charter + Amendments
├── Protocols/               ← 📋 协作协议 — R/A/B/C/D/H
├── Context/                 ← 📂 战略上下文 — 愿景 + 活跃 RFC
│
├── Roles/                   ← 🎭 角色定义
│   ├── GM/                  ← @GM (L0, 已创建)
│   ├── Avatar/              ← @Avatar (L1, 已创建)
│   ├── Builder|Devil|Sage|Keeper/  ← B.D.S.K. (L2, 已孵化就位)
│   ├── CTO/                 ← @CTO (L3, 待创建 Phase 1+)
│   └── Workers/             ← Pre-Genesis 临时 Worker 身份 (17 Workers)
│
├── [`Memories/`](Memories/README.md)                ← 🧠 系统记忆 — 状态/反馈/知识/日志
├── [`Hive/`](Hive/)                    ← 📢 通信系统 — [Bulletin](Hive/Bulletin.md) + Inbox (C-Hive 协议)
├── [`Systems/`](Systems/)                 ← ⚙️ 系统基础设施 — AssetRegistry + EventSourcing
├── Scripts/                 ← 🛠️ 治理脚本 — governance_check.py
├── Agents/                  ← 🤖 协作空间 — Board/Committee/Implementation
├── Report/                  ← 📊 分析报告
├── Tools/                   ← 🔧 工具脚本 (Pre-v2 遗产)
├── Capabilities/            ← 🧩 能力模式
├── Iteration/               ← 📅 迭代文档 (Pre-v2 遗产)
├── Archive/                 ← 📦 归档 — 已废弃/已取代的文档
└── CONTRIBUTING.md          ← 🤝 贡献指南
```

> 标注 "Pre-v2 遗产" 的目录来自 Architecture v2 之前的旧系统，保留供参考，将在后续阶段整合或归档。

---

## 快速导航

| 你是谁 | 从这里开始 |
|:---|:---|
| AI Agent (首次启动) | [`SOUL.md`](./SOUL.md) |
| 人类 (@Prime) | 本文件 + [`Memories/STATE/pre_genesis_state.md`](./Memories/STATE/pre_genesis_state.md) |
| 想了解架构 | [`Context/RFC_Archive/RFC_Architecture_v2_Genesis_20260211_DEPRECATED.md`](./Context/RFC_Archive/RFC_Architecture_v2_Genesis_20260211_DEPRECATED.md) |
| 想了解角色标准 | [`Standards/SoulInterface.md`](./Standards/SoulInterface.md) |
| 想了解当前任务 | [`Agents/Implementation/Active/GLOBAL_TODO.md`](./Agents/Implementation/Active/GLOBAL_TODO.md) |
| 想了解愿景 | [`Context/VISION_DigitalSpecies.md`](./Context/VISION_DigitalSpecies.md) |

---

## 许可证

MIT License

---

*最后更新: 2026-02-12*
*维护者: @Worker-Kiro*
