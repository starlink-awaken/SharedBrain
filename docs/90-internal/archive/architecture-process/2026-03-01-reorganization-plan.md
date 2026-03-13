---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# Docs Reorganization Plan (Z-Spore/Z-Core Architecture Alignment)

## Analysis

### Current Structure

```
docs/
├── 00-overview/           # Product overview, quick start, contributing
├── 10-strategy/           # Roadmaps, evolution plans
├── 20-architecture/       # System architecture docs
│   ├── assessments/
│   ├── technical-notes/
│   └── whitepapers/
├── 25-implementation/     # Implementation docs
│   ├── active/
│   ├── completed/
│   ├── technical-reserve/
│   └── templates/
├── 30-user-guides/
├── 40-operations/
├── 60-api/
└── tools/                 # Python documentation tools
```

### Z-Spore Architecture

```
nucleus/Z-Spore/
├── archetypes/            # Organ implementations (cells, consciousness, genes, life, organs, roles, skills, subsystems, synapses, workers)
├── dna/                   # Genetic configuration (prime axioms, protocols)
├── engine/                # Execution engine
├── membrane/              # Boundary/interface layer
└── init/                  # Initialization
```

### Z-Core Architecture

```
nucleus/Z-Core/
├── L0-Genome/             # Genetic/primitive layer (prime axioms, protocols)
├── L1-Intent/             # Intention/planning layer
└── L2-Law/                # Rules/laws layer
```

## Proposed Reorganization

### Phase 1: Create Z-Spore/Z-Core Aligned Structure

New structure for `20-architecture/`:

```
20-architecture/
├── z-spore/               # Z-Spore architecture docs (NEW)
│   ├── archetypes/        # Archetype architecture (cells, consciousness, organs, etc.)
│   ├── dna/              # DNA/axiom architecture
│   ├── engine/           # Engine architecture
│   ├── membrane/         # Membrane/boundary architecture
│   └── init/             # Initialization architecture
├── z-core/                # Z-Core architecture docs (NEW)
│   ├── l0-genome/        # L0 Genome layer (axioms, primitives)
│   ├── l1-intent/        # L1 Intent layer (planning, intention)
│   └── l2-law/           # L2 Law layer (rules, governance)
├── system/                # System-wide architecture (EXISTING - refactor)
│   ├── assessments/
│   ├── technical-notes/
│   └── whitepapers/
└── README.md
```

### Phase 2: Move Files to Appropriate Locations

| Current Location | Proposed Location |
|-----------------|-------------------|
| docs/20-architecture/20-system-architecture.md | docs/20-architecture/system/20-system-architecture.md |
| docs/20-architecture/21-b-os-architecture.md | docs/20-architecture/z-spore/21-b-os-architecture.md |
| docs/20-architecture/22-intent-metabolism-system.md | docs/20-architecture/z-core/l1-intent/22-intent-metabolism.md |
| docs/20-architecture/23-cognitive-injection-pipeline.md | docs/20-architecture/z-spore/membrane/23-cognitive-injection.md |
| docs/20-architecture/24-autonomous-phagocytosis-loop.md | docs/20-architecture/z-spore/engine/24-phagocytosis-loop.md |
| docs/20-architecture/25-functional-architecture.md | docs/20-architecture/system/25-functional-architecture.md |
| docs/20-architecture/26-universal-synapse-analysis.md | docs/20-architecture/z-spore/archetypes/synapses/26-synapse-analysis.md |
| docs/20-architecture/27-role-worker-decoupling.md | docs/20-architecture/z-spore/archetypes/workers/27-role-worker-decoupling.md |
| docs/20-architecture/28-rule-matrix-architecture.md | docs/20-architecture/z-core/l2-law/28-rule-matrix.md |
| docs/20-architecture/29-universal-synapse-architecture.md | docs/20-architecture/z-spore/archetypes/synapses/29-universal-synapse.md |
| docs/20-architecture/*-whitepaper* | docs/20-architecture/z-spore/ or z-core/ |
| docs/20-architecture/technical-notes/* | docs/20-architecture/system/technical-notes/ |
| docs/20-architecture/assessments/* | docs/20-architecture/system/assessments/ |

### Phase 3: Update 25-implementation

```
25-implementation/
├── z-spore/              # Z-Spore implementation (NEW)
│   ├── active/
│   ├── completed/
│   └── technical-reserve/
├── z-core/               # Z-Core implementation (NEW)
│   ├── active/
│   ├── completed/
│   └── technical-reserve/
├── system/               # System implementation (EXISTING - refactor)
│   ├── active/
│   ├── completed/
│   ├── technical-reserve/
│   └── templates/
└── README.md
```

### Phase 4: Move docs/tools to bin/devtools

The `docs/tools/` is a Python development tool for documentation alignment. It should be moved to `bin/devtools/docs_tools/` or similar.

| Source | Destination |
|--------|-------------|
| docs/tools/ | bin/devtools/docs_alignment/ |

## Summary of Changes

1. **Create new directories:**
   - `docs/20-architecture/z-spore/`
   - `docs/20-architecture/z-core/`
   - `docs/20-architecture/system/`
   - `docs/25-implementation/z-spore/`
   - `docs/25-implementation/z-core/`

2. **Move files** based on content and architecture alignment

3. **Move `docs/tools/`** to `bin/devtools/` as it's a development tool

4. **Update README files** to reflect new structure

5. **Update internal links** in documents that reference the old paths

## Implementation Notes

- Use symlinks where appropriate to maintain backwards compatibility
- Update any references in Python code (imports, paths)
- Update any CI/CD pipelines that reference old paths
- Create a migration script for automated execution
