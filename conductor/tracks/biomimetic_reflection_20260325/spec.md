---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: 仿生反思与高级搜索 (Biomimetic Reflection & Advanced Search)

## Overview
Elevate B-OS from a simple storage system to a reasoning entity by implementing "Offline Dreaming" and "Intuitive Search". This track introduces background reflection processes that compress raw facts into high-level Mental Models and leverages Monte Carlo sampling to find non-obvious knowledge patterns.

## Functional Requirements
- **DreamEngine (Background Reflection)**:
    - Periodically scans `FactGraph` for high-density clusters of events.
    - Uses LLM to summarize clusters into reusable **Mental Models**.
- **Monte Carlo Evidence Sampling**:
    - Replace basic vector search with an "Explore-Exploit" sampling algorithm.
    - Identify "Knowledge Hotspots" (ROI) to prioritize relevant facts in complex reasoning tasks.
- **Mental Model Integration**:
    - New entity type in `D_Memory`: `MentalModel` nodes.
    - Link Mental Models to original source facts for traceability.
- **TUI Activity Heatmap**:
    - Visualize "hot" knowledge areas in the dashboard.

## Non-Functional Requirements
- **Efficiency**: "Dreaming" should only trigger when EU balance is high and system load is low.
- **Traceability**: Every mental model must link back to at least 3 supporting facts.

## Acceptance Criteria
- [ ] `D_Memory` contains at least 1 autonomously generated `MentalModel` node.
- [ ] Search queries for complex topics return synthesized mental models instead of just raw facts.
- [ ] TUI Dashboard displays a "Cognitive Load" or "Knowledge Heatmap" widget.
