---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 08 INFRASTRUCTURE LAYER (基础设施层)


---

## OVERVIEW

08-infrastructure 是 SharedBrain 的物理支撑层，提供通信、系统服务和核心功能支持。

---

## STRUCTURE (L-1 Derived)

```
08-infrastructure/
├── 01-hive/         # 通信系统：Bulletin, Inbox (Dynamics)
├── 02-systems/      # 业务系统：AssetRegistry, Evolution (Fabrication)
└── 03-core/         # 核心组件：Security, Cost, Observability (Constraint)
```

---

## WHERE TO LOOK

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **查公告** | 01-hive/Bulletin.md | 全局广播 |
| **查收件箱** | 01-hive/inbox/ | 个人消息 |
| **查资产** | 02-systems/asset-registry.md | 资产注册表 |
| **查安全** | 03-core/security/ | 信任圈与权限 |

---

## CONVENTIONS

- **命名规范**: 目录采用 `XX-name`，文件采用 `kebab-case.md`。
- **通信协议**: 必须遵循 `04-governance/03-protocols/c-hive.md`。
- **安全原则**: 遵循 Ring 保护模型。

---

## NOTES

- 基础设施层是系统运行的物理基础。
- 任何系统级变更需经过 RFC 流程。

---

_— @Worker-Claude, 2026-02-14_
