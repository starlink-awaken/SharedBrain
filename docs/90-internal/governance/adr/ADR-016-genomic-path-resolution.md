---
id: ADR-016
title: Genomic Path Resolution
status: DECIDED
date: 2026-03-15
---

# ADR-016: Genomic Path Resolution Implementation

## Context
SharedBrain B-OS suffers from "Path Fragmentation," where domains resolve database and configuration paths using inconsistent heuristics. This prevents clean productization and environment portability.

## Decision
We implement `PathResolver` as a foundational genomic component in `nucleus/Z-Core/L0-Genome`.

## Implementation
- Single source of truth for all physical paths.
- Support for `BOS_DATA_DIR` and `BOS_CONFIG_DIR` environment overrides.
- Backward-compatible shim provided in `nucleus/Z-Microkernel/organs/paths.py`.

## Status
APPROVED (Emergency Productization Phase)
