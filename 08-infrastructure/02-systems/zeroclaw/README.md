---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L3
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



# ZeroClaw (Reflex Brain Runtime)

## 1. Overview
ZeroClaw is the **Reflex Brain** implementation for SharedBrain. It is a high-performance, Rust-based runtime responsible for:
- **L1/L2 Routing**: Directing intents to the right processor.
- **Heartbeat**: Maintaining the system pulse (replacing Cronos).
- **Immunity**: Hosting the Antibody logic.

## 2. Architecture
- **Language**: Rust
- **Core**: Event Loop + Actor Model
- **Integration**: Connects to `genesis-cortex-bridge` (Node.js) and `Memex` (SQLite).

## 3. Roadmap
- **Sprint 2.5**: Initial Deployment & Routing Logic.
- **Sprint 2.6**: Heartbeat Migration.
