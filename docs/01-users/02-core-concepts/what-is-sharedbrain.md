---
Type: Concept
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-21'
Authority: docs/AGENTS.md
Layer: L2
Summary: Overview of SharedBrain B-OS - what it is, why it exists, and the problems it solves.
Tags:
  - overview
  - introduction
  - concepts
---

## 0. 形式化摘要 ≝

```logic
Document(WhatIsSharedBrain) :
    Define(Goal)    : 解释 SharedBrain 是什么、解决什么问题、为谁服务
    Define(Scope)   : 系统定位、核心价值主张、目标用户
□ (Understanding_Complete ↔ User_can_explain_BOS_to_colleague)
```

---

# What is SharedBrain?

> **SharedBrain** is a distributed, organ-inspired AI operating system that enables autonomous agent swarms to collaborate, learn, and evolve.

## In Simple Terms

Imagine an operating system designed not for a single computer, but for a swarm of AI agents working together like organs in a body. Each "organ" (we call them **D-Domains**) has a specialized function:

- **D-Execution** runs tasks
- **D-Memory** stores knowledge
- **D-Economy** manages resources
- **D-Immunity** handles security

And they all coordinate through a **microkernel** that routes messages and maintains system integrity.

---

## The Problem We Solve

### Current AI Systems Are...

| Problem | How It Affects You |
|---------|-------------------|
| **Siloed** | Each AI tool works in isolation |
| **Static** | Can't learn or adapt over time |
| **Brittle** | Break when unexpected things happen |
| **Opaque** | Hard to understand what they're doing |
| **Expensive** | Waste resources on redundant work |

### B-OS Solves This By...

| Solution | Benefit |
|----------|---------|
| **Unified Swarm** | Agents share knowledge and coordinate |
| **Self-Evolving** | System improves through feedback loops |
| **Resilient** | Graceful degradation, self-healing |
| **Observable** | Full transparency into decisions |
| **Efficient** | Resources allocated by value |

---

## Core Value Propositions

### 1. Digital Life, Not Just Software

B-OS is designed as a **digital life form** with:
- **Metabolism**: Energy (EU) flows through the system
- **Memory**: Knowledge persists and grows
- **Immunity**: Self-protection against threats
- **Evolution**: Adapts and improves over time

```
Traditional Software          B-OS Digital Life
─────────────────────         ─────────────────
Static code    ──────────→    Self-evolving
Isolated       ──────────→    Federated swarm
Manual config  ──────────→    Self-organizing
Breaks easily  ──────────→    Self-healing
```

### 2. Federation, Not Centralization

- Multiple B-OS instances can form a **Hive**
- Knowledge and tasks flow between nodes
- No single point of failure
- Scales horizontally

### 3. Intent-Driven, Not Command-Driven

Instead of precise commands:
```bash
# Traditional
python script.py --input file.txt --output result.json --threads 4

# B-OS
bos task submit --intent "analyze this data and generate a report"
```

The system figures out **how** to achieve your intent.

---

## Who Is It For?

### AI Researchers
- Experiment with multi-agent coordination
- Study emergent behaviors
- Test new cognition models

### DevOps Engineers
- Automate complex workflows
- Monitor distributed systems
- Manage infrastructure as intent

### Product Teams
- Build AI-powered features faster
- Maintain consistent AI behavior
- Scale AI operations efficiently

### Individual Developers
- Personal AI assistants that learn
- Automated development workflows
- Knowledge management

---

## Key Differentiators

| Feature | Traditional AI | B-OS |
|---------|---------------|------|
| **Architecture** | Monolithic | Microkernel + Organs |
| **Coordination** | Centralized | Federated P2P |
| **Knowledge** | Ephemeral | Persistent FactGraph |
| **Evolution** | Manual updates | Self-evolving |
| **Economy** | Fixed costs | Dynamic EU market |
| **Security** | Perimeter-based | Immunity system |

---

## Real-World Analogies

### The Human Body
Just as your body has organs that work together:
- **Heart** (D-Economy) pumps resources
- **Brain** (D-Memory) stores knowledge
- **Immune System** (D-Immunity) protects
- **Nervous System** (Z-Microkernel) coordinates

### The Internet
Like the internet:
- Distributed nodes (B-OS instances)
- Standard protocols (BOS-URI)
- Resilient to failures
- No central control

### A City
Like a thriving city:
- Specialized districts (D-Domains)
- Transportation network (Symphony)
- Economy (EU market)
- Grows and adapts over time

---

## When to Use B-OS

### ✅ Good Fit

- Multi-agent AI systems
- Long-running autonomous workflows
- Knowledge-intensive applications
- Distributed AI infrastructure
- Self-improving systems

### ❌ Not a Good Fit

- Simple one-off scripts
- Single-agent chatbots
- Real-time systems with strict latency requirements
- Systems requiring centralized control

---

## Getting Started

Ready to explore? Continue to:

1. **[Installation](../01-getting-started/01-installation.md)** - Get B-OS running
2. **[Key Concepts](key-concepts.md)** - Learn the terminology
3. **[First Task](../01-getting-started/03-first-task.md)** - Run your first job

---

## Learn More

- **[Architecture Intro](architecture-intro.md)** - Technical deep dive
- **[Key Concepts](key-concepts.md)** - Essential terminology
- **[User Manual](../02-user-manual/user-manual.md)** - Complete feature guide

---

*Last Updated: 2026-03-21*
