---
Type: Concept
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-21'
Authority: docs/AGENTS.md
Layer: L2
Summary: Simplified architecture overview for users - how B-OS components work together without deep technical details.
Tags:
  - architecture
  - overview
  - concepts
---

## 0. 形式化摘要 ≝

```logic
Document(ArchitectureIntro) :
    Define(Goal)    : 以用户友好的方式解释 B-OS 架构
    Define(Scope)   : 组件关系、数据流、用户可见的架构
□ (Architecture_Understood ↔ User_can_trace_a_task_through_system)
```

---

# Architecture Introduction

> **For**: Users who want to understand how B-OS works  
> **Not For**: Deep technical implementation details (see [Developer Architecture](../../02-developers/02-architecture/README.md))

---

## The Big Picture

```mermaid
flowchart TB
    subgraph "You"
        CLI[CLI / API]
    end

    subgraph "B-OS System"
        MK[Microkernel Router]
        
        subgraph "Organs"
            EXEC[D-Execution]
            MEM[D-Memory]
            ECON[D-Economy]
            IMM[D-Immunity]
        end
        
        DNA[DNA / Archetypes]
    end

    subgraph "Storage"
        DB[(Database)]
        KG[(Knowledge Graph)]
    end

    CLI -->|"Submit Task"| MK
    MK -->|"Route"| EXEC
    MK -->|"Query"| MEM
    MK -->|"Charge"| ECON
    MK -->|"Validate"| IMM
    
    EXEC -->|"Store Result"| KG
    MEM -->|"Read/Write"| DB
    
    DNA -.->|"Configure"| MK
    DNA -.->|"Guide"| EXEC
```

---

## Layer by Layer

### Layer 1: The Foundation (Z-Spore)

**What It Is**: The immutable core that never changes during runtime.

**Contains**:
- **DNA**: System constants (like physical constants in physics)
- **Archetypes**: Blueprints for creating organs and agents
- **Bootstrap**: Code that starts everything else

**Analogy**: Like the laws of physics - everything else builds on top.

**User Impact**: You don't interact directly with this layer, but it defines what's possible.

---

### Layer 2: The Rules (Z-Core)

**What It Is**: The governance layer that enforces constraints.

**Contains**:
- **Path Resolution**: How to find things
- **Validation Rules**: What's allowed/not allowed
- **Message Schemas**: Communication formats

**Analogy**: Like traffic laws - defines how things should move.

**User Impact**: Ensures your tasks are valid before execution.

---

### Layer 3: The Router (Z-Microkernel)

**What It Is**: The traffic controller of the system.

**Functions**:
1. Receives your requests
2. Figures out where to send them
3. Routes to appropriate organs
4. Returns results

**Analogy**: Like a mail sorting facility - takes incoming mail and sends it to the right department.

**User Impact**: Every command you run goes through here.

**Example**:
```bash
# Your command
bos task submit --intent "analyze data"

# Router does:
# 1. Validates command
# 2. Routes to D-Execution
# 3. Returns task ID
```

---

### Layer 4+: The Organs (D-Domains)

**What They Are**: Specialized subsystems, each with a specific job.

```mermaid
flowchart LR
    Router[Microkernel Router]
    
    Router --> Exec[D-Execution<br/>Run Tasks]
    Router --> Mem[D-Memory<br/>Store Knowledge]
    Router --> Econ[D-Economy<br/>Manage Resources]
    Router --> Imm[D-Immunity<br/>Security]
    Router --> Gen[D-Genesis<br/>Evolution]
```

**Key Organs for Users**:

| Organ | What It Does | Your Interaction |
|-------|--------------|------------------|
| **D-Execution** | Runs your tasks | `bos task submit` |
| **D-Memory** | Stores results | `bos memory query` |
| **D-Economy** | Manages EU costs | `bos economy balance` |
| **D-Immunity** | Keeps system safe | Background protection |

---

## How a Task Flows Through the System

```mermaid
sequenceDiagram
    participant User as You
    participant CLI as CLI
    participant Router as Microkernel
    participant Econ as D-Economy
    participant Exec as D-Execution
    participant Mem as D-Memory
    participant DB as Database

    User->>CLI: bos task submit --intent "analyze data"
    CLI->>Router: Submit task request
    
    Router->>Econ: Check EU balance
    Econ-->>Router: Balance sufficient
    
    Router->>Econ: Reserve EU
    Econ-->>Router: Reserved 10 EU
    
    Router->>Exec: Assign task to worker
    Exec->>Exec: Execute task
    
    Exec->>Mem: Store result
    Mem->>DB: Save to database
    DB-->>Mem: Confirmed
    
    Exec-->>Router: Task complete
    Router->>Econ: Release/earn EU
    
    Router-->>CLI: Return result
    CLI-->>User: Show output
```

**What Happened**:
1. You submitted a task
2. System checked you had enough EU
3. Task was assigned to a worker
4. Worker executed the task
5. Result was stored in memory
6. You received the output

---

## Data Storage

### Where Things Live

| Data Type | Storage | Persistence |
|-----------|---------|-------------|
| **Task Results** | Knowledge Graph | Permanent |
| **Configuration** | SQLite/PostgreSQL | Permanent |
| **Logs** | Files | Rotated (30 days) |
| **Cache** | In-memory | Temporary |
| **Messages** | Message Queue | Until processed |

### Knowledge Graph Structure

```mermaid
graph LR
    Task[task_abc123<br/>Type: Analysis] --produced--> Result[Result: Report]
    Result --contains--> Insight1[Insight: Revenue +20%]
    Result --contains--> Insight2[Insight: Users +15%]
    Task --used--> Data[Data: sales.csv]
    Task --ran_on--> Worker[Worker: node-1]
```

**Why Graph?**: Captures relationships, not just raw data. Makes it searchable and meaningful.

---

## Communication Flows

### 1. User to System

```
CLI Command → BOS-URI → Router → Organ → Result
```

**Example**:
```bash
# Your command
bos memory query "sales report"

# Becomes
GET bos://D-Memory/fact/query?q="sales report"

# Router sends to D-Memory
# D-Memory queries database
# Returns matching facts
```

### 2. System to System (Federation)

```
Node A → P2P Network → Node B → Response → Node A
```

**When Used**:
- Distributed task execution
- Knowledge sharing
- Hive coordination

### 3. Internal Communication

```
Organ A → Symphony Bus → Organ B
```

**Example**:
```
D-Execution completes task
→ Notifies D-Memory to store result
→ D-Economy updates EU balance
→ D-Monitoring logs metrics
```

---

## Scaling the System

### Vertical Scaling (Bigger Machine)

```
Single Node
├── More CPU → Faster task execution
├── More RAM → More concurrent tasks
└── More Disk → More knowledge storage
```

### Horizontal Scaling (More Machines)

```mermaid
flowchart TB
    LB[Load Balancer]
    
    subgraph "B-OS Hive"
        Node1[Node 1<br/>Worker Pool: 10]
        Node2[Node 2<br/>Worker Pool: 10]
        Node3[Node 3<br/>Worker Pool: 10]
    end
    
    LB --> Node1
    LB --> Node2
    LB --> Node3
    
    Node1 <--P2P--> Node2
    Node2 <--P2P--> Node3
    Node3 <--P2P--> Node1
```

**Benefits**:
- More total workers
- Geographic distribution
- Fault tolerance
- Load distribution

---

## Security Architecture

### Defense in Depth

```
Layer 1: Immunity (Threat Detection)
    ↓
Layer 2: Law Validation (Policy Enforcement)
    ↓
Layer 3: Sandboxing (Task Isolation)
    ↓
Layer 4: Authentication (Identity)
```

### How It Protects You

1. **Input Validation**: Checks your commands are valid
2. **Resource Limits**: Prevents runaway tasks
3. **Sandboxing**: Tasks run in isolated environments
4. **Audit Logging**: Everything is recorded

---

## Key Takeaways

### For Users

1. **You interact through CLI/API** → Commands go to Microkernel
2. **Tasks are routed to D-Execution** → Workers run them
3. **Results stored in D-Memory** → Queryable knowledge graph
4. **EU managed by D-Economy** → Resources tracked
5. **Protected by D-Immunity** → Safe execution

### For Operators

1. **Z-Spore**: Immutable - updates require restart
2. **Z-Core**: Rules - changes affect validation
3. **Microkernel**: Router - critical for operation
4. **Organs**: Scalable - can add/remove workers

### For Developers

1. **BOS-URI**: Universal addressing
2. **Symphony**: Message bus for coordination
3. **BaseMembrane**: Interface for new organs
4. **FactGraph**: Knowledge storage API

---

## Next Steps

- **[Key Concepts](key-concepts.md)** - Learn the terminology
- **[First Task](../01-getting-started/03-first-task.md)** - See it in action
- **[Developer Architecture](../../02-developers/02-architecture/README.md)** - Deep technical details

---

*Last Updated: 2026-03-21*
