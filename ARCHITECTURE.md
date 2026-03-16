# SharedBrain B-OS Architecture

## Overview

SharedBrain B-OS is a biologically-inspired operating system built on the principle of soft-coding and anatomical mapping. The system follows a strict layer dependency model: organs → Z-Microkernel → Z-Core → Z-Spore.

## Core Principles

### Single Source of Truth (SSOT)
Configuration and state managed centrally through `nucleus/Z-Microkernel/` with logical path resolution to physical locations.

### Thread-Safe State Management
All shared state protected by locks or async primitives to prevent race conditions in concurrent agent execution.

### Soft-Coding Axiom
Behavior driven by configuration rather than hardcoded logic, enabling flexible runtime adaptation.

### Materialization Axiom
Runtime behavior derived from the combination of code and configuration working together.

## System Layers

```
┌─────────────────────────────────────────┐
│         Organs (D-*)                │  ← Application Logic
│  D-Execution, D-Memory, D-Economy    │
│  D-Immunity, D-Logos, D-Excretion  │
│  D-Gateway, D-Monitoring, D-Governance  │
├─────────────────────────────────────────┤
│      Z-Microkernel                 │  ← Cross-Domain Coordination
│  PathResolver, EventBus, StateMgmt    │
│  ResourceLock, CausalityEngine      │
├─────────────────────────────────────────┤
│        Z-Core                       │  ← Core Services
│  BOSUri, ValidationHistory, Project  │
│  PathResolver, FactGraph, Metrics    │
├─────────────────────────────────────────┤
│        Z-Spore                      │  ← Primordial Base
│  BaseMembrane, BaseEvent, etc.     │
└─────────────────────────────────────────┘
```

## Key Architecture Documents

### Core Architecture
- [B-OS Architecture](docs/20-architecture/21-b-os-architecture.md) - Detailed system design with layer decomposition, domain responsibilities, and communication patterns

### Technical Blueprint
- [Technical Blueprint](docs/20-architecture/38-technical-blueprint.md) - Implementation blueprint covering component specifications, data models, and integration patterns

### Architecture Directory
- [Architecture Directory](docs/20-architecture/) - Complete collection of architecture documents including:
  - Agent execution system (22-intent-metabolism-system.md)
  - Autonomous phygocytosis loop (24-autonomous-phygocytosis-loop.md)
  - Functional decomposition (25-functional-architecture.md)
  - Universal Synapse analysis (26-universal-synapse-analysis.md)
  - Microkernel decoupling (27-microkernel-decoupling-design.md)
  - Rule matrix architecture (28-rule-matrix-architecture.md)
  - Universal Synapse architecture (29-universal-synapse-architecture.md)
  - BOS-URI protocol (30-bos-uri-contract-protocol.md)

## Domain Architecture

| Domain | Purpose | Key Components |
|---------|---------|---------------|
| D-Execution | Agent orchestration | SwarmLifecycleManager, WorkerPool, A2A Protocol |
| D-Memory | Knowledge management | FactGraph, SemanticSearch, InformationPipeline |
| D-Economy | Resource allocation | EnergyLedger, EnergyOptimizer |
| D-Gateway | External interfaces | MCP Server, HTTP RPC, Cognitive Gateway |
| D-Immunity | Security & protection | ImmunityGuard, ResourceLock, RateLimiter |
| D-Logos | Truth management | ValidationHistory, TruthAudit |
| D-Excretion | Archive & cleanup | ArchiveManager, KnowledgeDistiller |
| D-Genesis | Metabolic learning | MemRL Engine, ExplorationEngine |
| D-Monitoring | Observability | MetricsCollector, AlertRouter, SLA Calculator |
| D-Governance | Decision making | CognitiveLoop, HarvestScheduler, Evolution Metrics |

## Related Documentation

- [Quick Start](docs/00-overview/02-quick-start.md) - Get started with B-OS
- [Developer Guide](docs/50-reference/51-developer-guide.md) - Development workflow
- [Operator Manual](docs/30-user-guides/32-operator-manual.md) - Operations guide
- [API Reference](docs/60-api/) - API documentation

## Layer Assignment Rules

Each architectural component follows strict layer assignment:

1. **Organs (D-*)** - Application logic and domain-specific behaviors
2. **Z-Microkernel** - Cross-domain coordination and infrastructure
3. **Z-Core** - Core shared services and state management
4. **Z-Spore** - Primordial base types and interfaces

Components must only depend on layers at or below their own level in the hierarchy. This ensures clear separation of concerns and enables independent evolution of each layer.

## Architecture Compliance

This architecture is enforced through:

- **EnvResolver** - All paths resolved logically, no hardcoding
- **Single Source of Truth** - All code exists in seed repo, mapped to runtime locations
- **Thread-Safe Primitives** - All concurrent operations use locks or async/await
- **Materialization** - Behavior from code + configuration, never hardcoded
- **Observability** - All operations produce metrics and health signals
