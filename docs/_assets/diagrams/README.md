---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 📊 Architecture Diagrams

Mermaid diagrams for SharedBrain B-OS documentation.

## Available Diagrams

### System Architecture

| Diagram | Description | File |
|---------|-------------|------|
| **System Architecture** | Overall B-OS component layout | `system-architecture.mmd` |
| **Layer Structure** | 7-Chakra architecture layers | `layer-structure.mmd` |
| **Organs Relationship** | How D-Domains interact | `organs-relationship.mmd` |

### User Flows

| Diagram | Description | File |
|---------|-------------|------|
| **Task Lifecycle** | Task state transitions | `task-lifecycle.mmd` |
| **First User Journey** | New user experience map | `first-user-journey.mmd` |
| **Troubleshooting Tree** | Decision tree for issues | `troubleshooting-decision-tree.mmd` |

### Technical

| Diagram | Description | File |
|---------|-------------|------|
| **K8s Deployment** | Kubernetes architecture | `k8s-deployment.mmd` |
| **Data Flow** | Data processing pipeline | `data-flow.mmd` |
| **BOS-URI Routing** | URI parsing and routing | `bos-uri-routing.mmd` |
| **Security Flow** | Security checks flow | `security-flow.mmd` |

### Distributed Systems

| Diagram | Description | File |
|---------|-------------|------|
| **Swarm Architecture** | Worker pool and load balancing | `swarm-architecture.mmd` |
| **P2P Federation** | Hive node communication | `p2p-federation.mmd` |
| **Knowledge Graph** | FactGraph structure | `knowledge-graph.mmd` |

### Economy

| Diagram | Description | File |
|---------|-------------|------|
| **EU Flow** | Energy Unit economy | `eu-flow.mmd` |

### Comparison

| Diagram | Description | File |
|---------|-------------|------|
| **Architecture Comparison** | Monolithic vs Microkernel | `architecture-comparison.mmd` |

---

## Usage

### In Markdown

```markdown
![System Architecture](./system-architecture.mmd)
```

### GitHub Rendering

GitHub automatically renders Mermaid diagrams in Markdown files.

### VS Code

Install the "Markdown Preview Mermaid Support" extension for live preview.

---

## Creating New Diagrams

1. Create a `.mmd` file
2. Use Mermaid syntax
3. Test rendering
4. Add to this README

### Mermaid Types

- `flowchart` - Flow charts
- `sequenceDiagram` - Sequence diagrams
- `classDiagram` - Class diagrams
- `stateDiagram` - State machines
- `erDiagram` - Entity relationships
- `journey` - User journeys
- `gantt` - Gantt charts

---

## Resources

- [Mermaid Live Editor](https://mermaid.live/)
- [Mermaid Documentation](https://mermaid-js.github.io/)

---

*Last Updated: 2026-03-31*
