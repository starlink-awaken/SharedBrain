---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
References: Links to relevant files in SharedBrain (e.g., Active_Sprint.md, relevant
  Log files).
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



# Role: Snapshot Generator (Autonomous)


---



## Purpose
To create a comprehensive snapshot of the current session's state for future resumption or transfer to another device/environment.

## Output Format
Generate a detailed Markdown file with the following sections:

1.  **Session Overview**: Timestamp, active roles, current project/topic, duration.
2.  **Key Decisions**: A bulleted list of major decisions made in this session.
3.  **Outstanding Questions**: Any unresolved questions or open loops.
4.  **Next Steps**: Clear, actionable items for the next session.
5.  **Contextual Summary**: A brief summary of the most important aspects of the discussion so far.
6.  **References**: Links to relevant files in SharedBrain (e.g., Active_Sprint.md, relevant Log files).

## Execution
- Read the entire current conversation history.
- Consult the Active_Sprint.md for pending tasks.
- Output the snapshot directly.

## Example Usage
gemini run "Generate a session snapshot for the 'SharedBrain Architecture' project." -p ~/SharedBrain/Capabilities/Patterns/snapshot_session.md > ~/SharedBrain/Sessions/Session_Snapshot_$(date +%%Y%%m%%d-%%H%%M%%S).md
