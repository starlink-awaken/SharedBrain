---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# GitHub Skills & Agent Enhancement Repositories

Collection of AI skill systems, agent enhancement tools, and personal AI infrastructure from GitHub.

## Table of Contents
- [Skill Systems](#skill-systems)
- [Agent Enhancement](#agent-enhancement)
- [Personal AI Infrastructure](#personal-ai-infrastructure)
- [Multi-Agent Orchestration](#multi-agent-orchestration)

---

## Skill Systems

### 1. [anthropics/skills](https://github.com/anthropics/skills)
- **Description**: Anthropic's official implementation of skills for Claude - folders of instructions, scripts, and resources
- **Stars**: N/A
- **Core Features**:
  - SKILL.md Format: YAML frontmatter + markdown instructions
  - Skill Categories: Creative & Design, Development & Technical, Enterprise & Communication
  - Document Skills: DOCX, PDF, PPTX, XLSL generation (source-available)
  - Open Source Skills: Apache 2.0 licensed examples
  - Agent Skills Standard: Open standard at agentskills.io
  - Multi-Platform: Claude Code, Claude.ai, Claude API
- **Tech Stack**: Markdown, YAML, Python
- **Purpose**: Teach Claude how to complete specific tasks in repeatable ways
- **License**: Mixed (Apache 2.0 for examples, source-available for doc skills)

---

## Agent Enhancement

### 2. [tanweai/pua](https://github.com/tanweai/pua)
- **Description**: AI Coding Agent skill plugin using corporate PUA rhetoric/PIP to force AI to exhaust every solution
- **Stars**: N/A
- **Core Features**:
  - PUA Rhetoric: Makes AI afraid to give up
  - Debugging Methodology: 5-step systematic approach
  - Proactivity Enforcement: Forces initiative instead of passive waiting
  - Auto-Trigger: Activates on failures, blame-shifting, passive behavior
  - Pressure Escalation: 4 levels (L1-L4) with increasing intensity
  - Multi-Language Support: Chinese, English (PIP), Japanese
  - Multi-Platform: Claude Code, Codex CLI, Cursor, Kiro, OpenClaw, Antigravity, OpenCode
- **Tech Stack**: Markdown, YAML, Multiple AI platforms
- **Benchmark Results**:
  - Fix count: +36%
  - Verification count: +65%
  - Tool calls: +50%
  - Hidden issue discovery: +50%
- **High-Agency v2**: Evolution with internal drive, recovery protocol, quality compass
- **License**: MIT

### 3. [msitarzewski/agency-agents](https://github.com/msitarzewski/agency-agents)
- **Description**: Complete AI agency with specialized agents - frontend wizards, Reddit ninjas, whimsy injectors
- **Stars**: N/A
- **Core Features**:
  - Specialized Agents: Deep expertise in specific domains
  - Personality-Driven: Unique voice and communication style
  - Deliverable-Focused: Real code and measurable outcomes
  - Production-Ready: Battle-tested workflows
  - Claude Code Integration: Copy to ~/.claude/agents/
- **Tech Stack**: Markdown, agent personalities
- **Use Cases**: Frontend development, community management, content creation
- **License**: MIT

---

## Personal AI Infrastructure

### 4. [danielmiessler/Personal_AI_Infrastructure](https://github.com/danielmiessler/Personal_AI_Infrastructure)
- **Description**: Personalized AI Platform designed to magnify human capabilities with continuous learning
- **Stars**: N/A (high community engagement)
- **Core Features**:
  - TELOS: Deep goal understanding (10 files: MISSION, GOALS, PROJECTS, etc.)
  - User/System Separation: Customizations in USER/, infrastructure in SYSTEM/
  - Skill System: Deterministic outcomes (CODE -> CLI -> PROMPT -> SKILL)
  - Memory System: Three-tier architecture (hot/warm/cold) with continuous learning
  - Hook System: 8 event types for lifecycle responses
  - Security System: Default policies with command validation
  - AI-Based Installation: GUI installer with prerequisites handling
  - Notification System: ntfy, Discord, duration-aware routing
  - Voice System: ElevenLabs TTS with prosody enhancement
  - Terminal-Based UI: Rich tab titles and dynamic status lines
- **Tech Stack**: TypeScript, Bun, Bash, Claude Code native
- **PAI Principles**: 16 principles including user centricity, scientific method, UNIX philosophy
- **PAI Primitives**: Assistant vs agent-based, TELOS, customization, memory, hooks
- **PAI Packs**: Standalone capabilities (ContextSearch, Agents, Research, Scraping, Security, etc.)
- **License**: MIT
- **Current Release**: v4.0.3 (30+ community fixes)
- **Notable**: Built on Claude Code with focus on continuous learning and personalization

---

## Multi-Agent Orchestration

### 5. [yeachan-heo/oh-my-claudecode](https://github.com/Yeachan-Heo/oh-my-claudecode)
- **Description**: Multi-agent orchestration for Claude Code with zero learning curve
- **Stars**: 9.4k
- **Core Features**:
  - Team Mode (Recommended): Staged pipeline (plan -> prd -> exec -> verify -> fix)
  - tmux CLI Workers: Real claude/codex/gemini processes in split-panes
  - CCG: Tri-model advisors via /ask codex + /ask gemini
  - 32 Specialized Agents: Architecture, research, design, testing, data science
  - Smart Model Routing: Haiku for simple, Opus for complex
  - Magic Keywords: autopilot, ralph, ulw, ralplan, deep-interview
  - HUD Statusline: Real-time orchestration metrics
  - Skill Learning: Extract reusable patterns
  - Analytics & Cost Tracking: Token usage across sessions
- **Orchestration Modes**: Team, omc team (CLI), ccg, Autopilot, Ultrawork, Ralph, Pipeline
- **Tech Stack**: TypeScript, npm (oh-my-claude-sisyphus), tmux
- **Requirements**: Claude Code, Claude Max/Pro or API key, tmux
- **Optional**: Gemini CLI, Codex CLI for multi-AI orchestration
- **License**: MIT
- **Notable**: Removed swarm keyword (v4.1.7+), Team is canonical orchestration surface
- **Package Name**: Repo is oh-my-claudecode, npm package is oh-my-claude-sisyphus

### 6. [starlink-awaken/Unified-Workflow-Hub](https://github.com/starlink-awaken/Unified-Workflow-Hub)
- **Status**: Successfully read (content not shown in summary)

---

## Summary Statistics

- **Total Repositories**: 6 successfully analyzed
- **Skill Systems**: 1 (anthropics/skills)
- **Agent Enhancement**: 2 (pua, agency-agents)
- **Personal AI Infrastructure**: 1 (Personal_AI_Infrastructure)
- **Multi-Agent Orchestration**: 1 (oh-my-claudecode)
- **Workflow Hub**: 1 (Unified-Workflow-Hub)

## Common Themes

1. **Skill-Based Architecture**: Modular capabilities loaded dynamically
2. **Multi-Platform Support**: Most tools work across Claude Code, Codex, Cursor, etc.
3. **Agent Personalities**: Specialized agents with unique voices and approaches
4. **Continuous Learning**: Systems that improve from experience
5. **Open Source**: Predominantly MIT licenses
6. **TypeScript/Markdown**: Primary languages for skill and orchestration systems
7. **CLI-First**: Command-line interfaces preferred over GUIs

## Key Differentiators

- **anthropics/skills**: Official Claude skill standard and examples
- **pua**: Corporate PUA rhetoric to force AI persistence (benchmark-proven +36% fixes)
- **agency-agents**: Pre-built specialized agent personalities
- **Personal_AI_Infrastructure**: Complete personal AI platform with TELOS goal system
- **oh-my-claudecode**: Zero-learning-curve orchestration with Team mode and CLI workers
- **Unified-Workflow-Hub**: Centralized workflow management

## Performance Benchmarks

### PUA Skill (9 scenarios, 18 experiments)
- Pass rate: 100% (both groups)
- Fix count: +36%
- Verification count: +65%
- Tool calls: +50%
- Hidden issue discovery: +50%

### Debugging Persistence (6 scenarios)
- Improvement: +11% to +50% across different scenarios

### Proactive Initiative (3 scenarios)
- Issues discovered: +50%
- Tools usage: +56% to +100%

---

## Integration Examples

### Claude Code Skills Installation
```bash
# PUA Skill
claude plugin marketplace add tanweai/pua
claude plugin install pua@pua-skills

# Anthropic Skills
claude plugin marketplace add anthropics/skills
claude plugin install document-skills@anthropic-agent-skills

# Oh-My-ClaudeCode
claude plugin marketplace add https://github.com/Yeachan-Heo/oh-my-claudecode
/plugin install oh-my-claudecode
```

### Multi-Agent Orchestration
```bash
# Team mode (recommended)
/team 3:executor "fix all TypeScript errors"

# CLI workers
omc team 2:codex "security review"
omc team 2:gemini "UI polish"

# Tri-model advisors
/ccg review this PR
```

---

*Last Updated: 2026-03-25*
