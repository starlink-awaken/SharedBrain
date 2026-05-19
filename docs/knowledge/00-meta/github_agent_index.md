---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# GitHub Agent Repositories

Collection of AI agent frameworks and orchestration systems from GitHub.

## Table of Contents
- [Agent Frameworks](#agent-frameworks)
- [Multi-Agent Systems](#multi-agent-systems)
- [Agent Orchestration](#agent-orchestration)

---

## Agent Frameworks

### 1. [bytedance/trae-agent](https://github.com/bytedance/trae-agent)
- **Description**: LLM-based agent for general purpose software engineering tasks with transparent, modular architecture
- **Stars**: N/A
- **Core Features**:
  - Lakeview: Short and concise summarization for agent steps
  - Multi-LLM Support: OpenAI, Anthropic, Doubao, Azure, OpenRouter, Ollama, Google Gemini
  - Rich Tool Ecosystem: File editing, bash execution, sequential thinking
  - Interactive Mode: Conversational interface for iterative development
  - Trajectory Recording: Detailed logging of all agent actions
  - Flexible Configuration: YAML-based configuration
- **Tech Stack**: Python 3.12+, YAML, Multiple LLM APIs
- **Research-Friendly**: Designed for studying AI agent architectures and conducting ablation studies
- **License**: MIT

### 2. [microsoft/agent-framework](https://github.com/microsoft/agent-framework)
- **Description**: Comprehensive multi-language framework for building, orchestrating, and deploying AI agents with .NET and Python support
- **Stars**: N/A
- **Core Features**:
  - Graph-based Workflows: Data flows with streaming, checkpointing, human-in-the-loop
  - AF Labs: Experimental packages for benchmarking, reinforcement learning
  - DevUI: Interactive developer UI for agent development and debugging
  - Python and C#/.NET Support: Full framework support for both languages
  - Observability: Built-in OpenTelemetry integration
  - Multiple Agent Provider Support: Various LLM providers
  - Middleware: Flexible middleware system
- **Tech Stack**: Python, .NET/C#, OpenTelemetry
- **Documentation**: Comprehensive MS Learn documentation and tutorials
- **License**: N/A

### 3. [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)
- **Description**: Self-improving AI agent with built-in learning loop, memory system, and cross-platform support
- **Stars**: N/A
- **Core Features**:
  - Real Terminal Interface: Full TUI with multiline editing, slash-command autocomplete
  - Multi-Platform Support: Telegram, Discord, Slack, WhatsApp, Signal, CLI
  - Closed Learning Loop: Agent-curated memory with periodic nudges
  - Autonomous Skill Creation: Creates skills from complex tasks
  - Scheduled Automations: Built-in cron scheduler
  - Delegates and Parallelizes: Spawn isolated subagents
  - Runs Anywhere: Six terminal backends (local, Docker, SSH, Daytona, Singularity, Modal)
- **Tech Stack**: Python, Node.js, Docker
- **Research-Ready**: Batch trajectory generation, RL environments
- **License**: MIT

---

## Multi-Agent Systems

### 4. [bytedance/deer-flow](https://github.com/bytedance/deer-flow)
- **Description**: Super agent harness orchestrating sub-agents, memory, and sandboxes with extensible skills
- **Stars**: Achieved #1 GitHub Trending (February 28, 2026)
- **Core Features**:
  - Skills & Tools: Structured capability modules with progressive loading
  - Sub-Agents: Spawns isolated subagents with scoped context
  - Sandbox & File System: Isolated Docker containers with full filesystem
  - Context Engineering: Isolated sub-agent context, summarization
  - Long-Term Memory: Persistent memory across sessions
  - Claude Code Integration: Interact directly from Claude Code
  - Embedded Python Client: Direct in-process access
- **Tech Stack**: Python 3.12+, Node.js 22+, Docker, LangGraph, LangChain
- **Recommended Models**: Long context windows (100k+ tokens), reasoning capabilities, multimodal inputs
- **License**: MIT
- **Key Contributors**: Daniel Walnut, Henry Li

---

## Agent Orchestration

### 5. [vectorize-io/hindsight](https://github.com/vectorize-io/hindsight)
- **Description**: Agent memory system built to create smarter agents that learn over time
- **Stars**: N/A
- **Core Features**:
  - Biomimetic Data Structures: World facts, experiences, mental models
  - Three Operations: Retain (store), Recall (retrieve), Reflect (analyze)
  - State-of-the-Art Performance: Best performance on LongMemEval benchmark
  - Multiple Retrieval Strategies: Semantic, keyword, graph, temporal
  - Per-User Memories: Personalized AI chatbots
  - LLM Wrapper: Add memory with 2 lines of code
- **Tech Stack**: Python, Node.js, Docker, PostgreSQL
- **Architecture**: Uses world facts, experiences, and mental models (not just vector search)
- **License**: MIT

### 6. [modelscope/sirchmunk](https://github.com/modelscope/sirchmunk)
- **Description**: Raw data to self-evolving intelligence with embedding-free search
- **Stars**: N/A
- **Core Features**:
  - Embedding-Free: Works directly with raw data, no pre-processing
  - Self-Evolving: Dynamic knowledge clusters that evolve with data
  - Monte Carlo Evidence Sampling: Three-phase exploration-exploitation
  - Real-Time & Massive: High-scale throughput with real-time awareness
  - Knowledge Clusters: Reusable knowledge units with confidence scoring
  - MCP Server: Model Context Protocol support
  - Web UI: Chat, knowledge analytics, system monitoring
- **Tech Stack**: Python 3.10+, FastAPI, Next.js 14, DuckDB, ripgrep-all
- **Retrieval**: Agentic search with FAST mode (2-5s) and DEEP mode (10-30s)
- **License**: Apache 2.0

### 7. [zzatpku/AgentFactory](https://github.com/zzatpku/AgentFactory)
- **Status**: Repository not found (404 error)

---

## Notable Mentions

### [wesm/agentsview](https://github.com/wesm/agentsview)
- **Status**: Repository not found (404 error)

---

## Summary Statistics

- **Total Repositories**: 7 successfully analyzed
- **Agent Frameworks**: 3 (trae-agent, agent-framework, hermes-agent)
- **Multi-Agent Systems**: 1 (deer-flow)
- **Agent Orchestration**: 2 (hindsight, sirchmunk)
- **Not Found**: 3 (agentsview, AgentFactory, TreeSearch)

## Common Themes

1. **Multi-LLM Support**: Most frameworks support multiple LLM providers
2. **Memory Systems**: Persistent memory and learning across sessions
3. **Tool Integration**: Rich ecosystem of tools and capabilities
4. **Research-Ready**: Designed for studying and improving agent architectures
5. **Open Source**: Predominantly MIT or Apache licenses
6. **Python-First**: Most frameworks built with Python
7. **Docker Support**: Containerization for isolation and deployment

## Key Differentiators

- **trae-agent**: Research-friendly with transparent architecture
- **agent-framework**: Microsoft's comprehensive .NET/Python solution
- **hermes-agent**: Self-improving with closed learning loop
- **deer-flow**: Super agent harness with sandboxed execution
- **hindsight**: Biomimetic memory system (world/experiences/mental models)
- **sirchmunk**: Embedding-free with self-evolving knowledge clusters

---

*Last Updated: 2026-03-25*
