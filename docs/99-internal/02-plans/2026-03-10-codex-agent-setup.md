---
Type: Plan
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: docs/AGENTS.md
Updated: '2026-03-14'
Summary: Implementation plan for stable local Codex agent development setup and MCP/skill wiring.
---

## 0. 形式化摘要 ≝

```logic
Document(CodexAgentSetupPlan) :
    Define(Goal)    : 为本地 Codex agent 开发环境提供稳定、可复现的配置实施计划
    Define(Scope)   : MCP wiring、skill profiles、runtime defaults 与配置漂移收敛
□ (Plan_Clear ↔ Readers_can_follow_a_reversible_setup_sequence_for_local_agent_development)
Constraint: "[!!] Setup plans must keep user-level configuration changes explicit, reversible, and scoped"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及本地 Codex agent 开发环境、MCP 接线或 skill profile 配置时，参考本页。
>
> **使用时机**:
> 1. 规划或回溯 Codex 开发环境配置时
> 2. 需要区分 runtime defaults 与 workflow-level profiles 时
>
> **禁止行为**:
> - 不要把一次性本地试验步骤写成通用、长期的开发基线



# Codex Agent Dev Setup Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Reconfigure local Codex for stable dual-stack agent development with cleaned MCP wiring, curated skills, and reproducible profiles.

**Architecture:** Keep the existing Codex installation, but reduce drift by separating concerns: `config.toml` for runtime/MCP defaults, `tool-profiles/*.json` for workflow-level skill bundles, and installed skills for targeted capabilities. Favor additive, reversible changes with backups before touching user-level config.

**Tech Stack:** Codex CLI, TOML config, JSON profile registry, MCP servers, AI Agent Skills CLI, Superpowers skills.

---

### Task 1: Snapshot current user config

**Files:**
- Read: `/Users/xiamingxing/.codex/config.toml`
- Read: `/Users/xiamingxing/.codex/tool-profiles/profiles.json`
- Read: `/Users/xiamingxing/.codex/tool-profiles/startup.json`
- Create: `findings.md`

**Step 1: Record current state**

Run:

```bash
codex mcp list
```

Expected: active MCP server inventory.

**Step 2: Save findings**

Document security issues, current MCP set, and active profile assumptions in `findings.md`.

### Task 2: Build new config draft

**Files:**
- Create: `tmp/codex-config.toml.next`
- Modify: `progress.md`

**Step 1: Draft config**

Include:
- model and personality defaults
- stable features only
- trusted project root
- MCP servers for `serena`, `openaiDeveloperDocs`, `MCP_DOCKER`
- optional research MCPs using env-var-based auth

**Step 2: Keep secret handling clean**

Replace inline tokens with env-driven settings where supported.

### Task 3: Build new workflow profiles

**Files:**
- Create: `tmp/profiles.json.next`
- Create: `tmp/startup.json.next`

**Step 1: Define profiles**

Profiles:
- `agent-core`
- `agent-research`
- `agent-ui`
- `agent-ops`

**Step 2: Set startup default**

Default profile should be `agent-core`.

### Task 4: Apply user-level config safely

**Files:**
- Modify: `/Users/xiamingxing/.codex/config.toml`
- Modify: `/Users/xiamingxing/.codex/tool-profiles/profiles.json`
- Modify: `/Users/xiamingxing/.codex/tool-profiles/startup.json`

**Step 1: Backup current files**

Copy each target file to a timestamped backup.

**Step 2: Replace with validated drafts**

Copy prepared drafts into the user config directory.

### Task 5: Install skills for Codex only

**Files:**
- Modify: `/Users/xiamingxing/.codex/skills/`

**Step 1: Install targeted skills**

Install only:
- `mcp-builder`
- `llm-application-dev`
- `python-development`
- `javascript-typescript`
- `backend-development`
- `webapp-testing`
- `code-review`

**Step 2: Avoid skill bloat**

Skip unrelated design/business/media skills.

### Task 6: Verify and document handoff

**Files:**
- Modify: `progress.md`
- Modify: `findings.md`

**Step 1: Verify**

Run:

```bash
codex mcp list
npx ai-agent-skills list --installed
```

Expected: new MCP inventory and skills visible for Codex.

**Step 2: Document usage**

Explain required environment variables and which profile to use for each workload.
