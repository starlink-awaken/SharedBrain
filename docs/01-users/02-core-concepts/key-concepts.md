---
Type: Reference
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-21'
Authority: docs/AGENTS.md
Layer: L2
Summary: Essential terminology and concepts for understanding SharedBrain B-OS - BOS-URI, Organs, DNA, Spore, EU, and more.
Tags:
  - concepts
  - terminology
  - glossary
  - reference
---

## 0. 形式化摘要 ≝

```logic
Document(KeyConcepts) :
    Define(Goal)    : 定义 B-OS 核心术语和概念，消除歧义
    Define(Scope)   : 所有关键概念的定义、关系和示例
□ (Concepts_Understood ↔ User_can_define_each_term_correctly)
```

---

# Key Concepts

> **Quick Reference**: Bookmark this page - you'll come back to it often!

---

## System Architecture Concepts

### B-OS

**Definition**: The SharedBrain Operating System - a distributed AI operating system inspired by biological systems.

**In Practice**: The software you're installing and running.

```bash
bos --version  # Shows B-OS version
```

---

### The 7-Chakra Architecture

B-OS is organized into 7 layers (inspired by chakra energy centers):

```
Layer 7: Consciousness  (Hive/Collective)
Layer 6: Intuition       (Vision/Prediction)
Layer 5: Expression      (Gateway/Communication)
Layer 4: Love            (Swarm/Coordination)
Layer 3: Power           (Microkernel/Routing)
Layer 2: Emotion         (Core/Law)
Layer 1: Root            (Spore/DNA)
```

**Key Insight**: Information flows upward (from data to wisdom), control flows downward (from intent to action).

---

### Z-Spore (Layer 1 - Root)

**Definition**: The immutable foundation containing DNA (constants) and Archetypes (templates).

**Components**:
- **DNA**: System constants and axioms that never change
- **Archetypes**: Reusable templates for organs and agents
- **Engine**: Core runtime that bootstraps everything

**Analogy**: Like DNA in biology - defines what the system *is*.

---

### Z-Core (Layer 2 - Law)

**Definition**: The governance layer containing rules and constraints.

**Components**:
- **L0-Genome**: Path resolution and constants
- **L1-Intent**: Message schema and routing rules
- **L2-Law**: Constraints and validation rules

**Analogy**: Like the nervous system's reflexes - automatic responses to stimuli.

---

### Z-Microkernel (Layer 3 - Power)

**Definition**: The routing and coordination layer.

**Components**:
- **BOS-URI Router**: Address and route messages
- **Symphony**: Task orchestration
- **Cognitive Bus**: Message passing between components

**Analogy**: Like the spinal cord - routes signals between brain and body.

---

### D-Domains (Layer 4+ - Organs)

**Definition**: Specialized subsystems that perform specific functions.

| Domain | Function | Analogy |
|--------|----------|---------|
| **D-Execution** | Run tasks | Muscles |
| **D-Memory** | Store knowledge | Brain/memory |
| **D-Economy** | Manage resources | Metabolism |
| **D-Immunity** | Security | Immune system |
| **D-Genesis** | Evolution/growth | Reproduction |
| **D-Excretion** | Cleanup | Waste removal |
| **D-Gateway** | Communication | Nervous system |
| **D-Harvest** | Data collection | Senses |
| **D-Governance** | Rules/policies | Governance |
| **D-Knowledge** | Reasoning | Cognition |
| **D-Logos** | Documentation | Memory/records |
| **D-Monitoring** | Observability | Awareness |

---

## Addressing and Communication

### BOS-URI

**Definition**: The addressing scheme for B-OS resources.

**Format**: `bos://<domain>/<resource>/<action>`

**Examples**:
```
bos://D-Memory/fact/query
bos://D-Execution/worker/submit
bos://Z-Spore/dna/get
```

**Key Points**:
- Universal addressing across the system
- Works across distributed nodes
- Human-readable and machine-parseable

---

### Intent

**Definition**: A high-level description of what you want to achieve.

**Examples**:
```bash
# Instead of precise commands:
bos task submit --intent "analyze sales data and create a chart"

# The system figures out:
# - Which tools to use
# - What parameters to set
# - How to chain operations
```

**Vs Command**:
| Command | Intent |
|---------|--------|
| `python analyze.py --file sales.csv` | "analyze my sales data" |
| `docker run -p 8080:80 nginx` | "start a web server" |
| `git clone https://...` | "get the source code" |

---

## Resources and Economy

### EU (Energy Unit)

**Definition**: The native currency of B-OS - represents computational resources.

**Characteristics**:
- Spent to run tasks
- Earned by providing value
- Traded in the Nectar market
- Limited supply creates scarcity

**Analogy**: Like ATP in biology - energy currency of cells.

**Example**:
```bash
# Check your EU balance
bos economy balance

# A task might cost 10 EU
# Successful completion earns 15 EU
# Net profit: 5 EU
```

---

### Nectar

**Definition**: The resource marketplace where EU is traded.

**Functions**:
- Task pricing
- Resource allocation
- Value exchange

---

## Knowledge and Memory

### FactGraph

**Definition**: The knowledge storage system using graph database.

**Features**:
- Stores facts as nodes
- Relationships as edges
- Semantic search
- Persistent across sessions

**Example**:
```
[Task: analyze_sales] --produced--> [Report: Q1_analysis]
[Report: Q1_analysis] --contains--> [Insight: revenue_up_20%]
```

---

### Memory Tiers

**Definition**: Different storage layers for different access patterns.

| Tier | Speed | Capacity | Use Case |
|------|-------|----------|----------|
| **Working** | Fastest | Smallest | Active tasks |
| **Short-term** | Fast | Medium | Recent results |
| **Long-term** | Normal | Large | Historical data |
| **Archive** | Slow | Unlimited | Cold storage |

---

## Tasks and Execution

### Task

**Definition**: A unit of work submitted to the system.

**Lifecycle**:
```
PENDING → ASSIGNED → RUNNING → COMPLETED/FAILED
```

**Properties**:
- Task ID (unique identifier)
- Intent (what to do)
- Priority (importance)
- Status (current state)
- Result (output)

---

### Worker

**Definition**: An entity that executes tasks.

**Types**:
- **Local Worker**: Runs on same machine
- **Remote Worker**: Distributed node
- **Specialized Worker**: Has specific skills

---

### Swarm

**Definition**: A coordinated group of workers.

**Characteristics**:
- Self-organizing
- Fault-tolerant
- Scalable
- Collaborative

---

## Security and Governance

### Immunity

**Definition**: The security subsystem that protects against threats.

**Functions**:
- Threat detection
- Quarantine suspicious tasks
- Pattern analysis
- Recovery procedures

---

### Possession

**Definition**: When an AI agent takes on a role and its associated capabilities.

**Example**:
```bash
bos possess @Developer
# Now you have access to Developer capabilities
```

---

### Role

**Definition**: A defined set of capabilities and constraints.

**Built-in Roles**:
- `@Prime` - System administrator
- `@Architect` - System design
- `@Developer` - Code development
- `@Operator` - System operations

---

## Federation and Distribution

### Hive

**Definition**: A federation of B-OS instances.

**Characteristics**:
- Peer-to-peer discovery
- Knowledge sharing
- Task distribution
- No central authority

---

### Node

**Definition**: A single B-OS instance in a Hive.

**Properties**:
- Unique identity
- Configurable capabilities
- Can join/leave Hive dynamically

---

### P2P (Peer-to-Peer)

**Definition**: Direct communication between nodes without central server.

**Benefits**:
- Resilient (no single point of failure)
- Scalable
- Private
- Efficient

---

## Quick Reference Table

| Concept | Category | One-Line Definition |
|---------|----------|-------------------|
| B-OS | System | Distributed AI operating system |
| BOS-URI | Addressing | Universal resource addressing |
| Intent | Interface | High-level goal description |
| EU | Economy | Energy/currency unit |
| Organ | Architecture | Specialized subsystem |
| DNA | Foundation | Immutable system constants |
| Task | Execution | Unit of work |
| Worker | Execution | Task executor |
| Swarm | Coordination | Worker collective |
| FactGraph | Knowledge | Graph-based storage |
| Immunity | Security | Threat protection |
| Hive | Federation | Node network |

---

## Learn More

- **[Architecture Intro](architecture-intro.md)** - Visual architecture guide
- **[User Manual](../02-user-manual/user-manual.md)** - Feature details
- **[CLI Guide](../03-guides/cli-guide.md)** - Command reference

---

*Last Updated: 2026-03-21*
