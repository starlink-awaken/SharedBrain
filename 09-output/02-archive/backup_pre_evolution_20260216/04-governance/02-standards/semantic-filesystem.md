---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 09-output/INDEX.md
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



# Standard: The Semantic Filesystem (L2)

## 1. Context
The "Missing Files" incident revealed that relying on file paths for identity is fragile. In a dynamic system (Autopoiesis), files move. We need a way to track them that is invariant to location.

## 2. The Semantic ID (SID)
Every file in the SharedBrain must have a **Semantic ID (SID)** in its Frontmatter.

### 2.1 Format
```yaml
---
SID: [Layer]-[Type]-[UUID]
---
```
- **Layer**: L0, L1, L2...
- **Type**: RFC, STD, PRO, SYS...
- **UUID**: A unique 8-char hash (e.g., `a1b2c3d4`).

### 2.2 Example
```yaml
---
SID: L0-AXIOM-prime001
Type: Axiom
Title: The Prime Axiom
---
```

## 3. The Registry (Memex Index)
The **Memex** (Module F) will maintain a real-time index:
`SID -> Current File Path`

### 3.1 Operations
- **Move**: When a file moves, Memex updates the path. The SID remains constant.
- **Link**: Links should ideally use SIDs (e.g., `[[SID:L0-AXIOM-prime001]]`), resolved by a plugin or pre-processor.

## 4. Implementation
- **Phase 1**: Add SIDs to all Sacred Files (00-04).
- **Phase 2**: Update `Antibody` to check for SID integrity.
- **Phase 3**: Update `Trinity CLI` to resolve SIDs.
