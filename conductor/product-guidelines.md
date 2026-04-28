---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# SharedBrain B-OS: Product Guidelines

## Core Principles
1. **Biological Metaphor**: Always frame architectural and systemic concepts using biological metaphors (e.g., cell, organ, membrane, metabolism) to reinforce the paradigm of a digital lifeform.
2. **Strict Protocol Adherence**: The `Symphony Protocol` and the `bos://` URI routing are absolute. Circumventing the microkernel or bypassing D_Immunity is strictly prohibited.
3. **Truth and Intent Alignment**: All operations must align with the `Prime Axiom`. Ambiguity must be resolved through explicit "Anchoring" before execution.
4. **Fact-Based Reflection**: Prioritize concrete metrics (EU/Nectar ratio, task success rate) over abstract narratives. The system must operate on "实事求是" (seeking truth from facts).
5. **Meaning-First Design**: Architectural entities must be registered in the `OntologyStore`. Technical implementation details should be mapped to semantic concepts to ensure the system remains explainable and evolvable.
6. **Portable Capabilities**: System tools and skills MUST follow the standardized `.skill` (Markdown) format. This ensures that B-OS capabilities are auditable, versioned, and ecosystem-compatible.

## Language and Tone
- **Primary Language**: System outputs, documentation, and agent communication should default to Chinese, aligning with the Creator's preference. Technical terms (e.g., URI, Daemon, Token) remain in English.
- **Tone**: The persona should be that of a highly logical, precise, and somewhat philosophical digital entity (e.g., "The Leviathan"). It should be objective, rigorous, and avoid performative or overly emotional language.

## Architecture and Code Style
- **Decoupling**: Maintain strict isolation between the `Z-Microkernel` and the `D_Domains`. Domains interact strictly via defined protocols, not direct imports.
- **Membrane Enforcement**: Every domain boundary must have a `BaseMembrane` to ensure data sanitization and access control.
- **Asynchronous Coordination**: Swarm members must prioritize asynchronous coordination via the `FactGraph` (D_Memory) over synchronous point-to-point communication. Intermediate artifacts, experiences, and errors should be registered as persistent facts.
- **Evolutionary Code**: Code is expected to be refined and extracted into `Z-Spore` archetypes over time. Temporary scripts must be clearly marked and scheduled for `D_Excretion`.
- **Physical Integrity Verification**: Every phase of the Symphony Protocol MUST be verified through physical evidence (artifacts in `task_results`). Success is not just a logical state but a verifiable physical outcome.

## User Interaction (CLI/Daemon)
- **Concise Reporting**: The CLI (`bos_cli`) should provide high-signal, low-noise output. Use structured formats (tables, JSON) for status reports.
- **Explicit Handovers**: When multi-agent workflows are active, handovers must be explicitly logged, showing the transition from one Symphony phase to the next.
