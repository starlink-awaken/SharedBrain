---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-26
Layer: L4
---

# Specification - RFC-028 Phase A: Structural Memory (SQLite Migration)

## Overview
Migration of the semantic vector cache from a single 37MB JSON file to a structured Standard SQLite database. This transition aims to achieve millisecond-level retrieval performance, reduce memory overhead, and ensure architectural consistency with the SharedBrain V5 data layer.

## Functional Requirements
- **SQLite Vector Store**:
    - Implement `07-memory/03-vector/embeddings.sqlite` as the primary semantic memory.
    - Define a schema including:
        - `path` (TEXT PRIMARY KEY): Unique file path.
        - `content_hash` (TEXT): For incremental indexing.
        - `vector` (BLOB): Binary representation of the BGE-M3 embedding.
        - `metadata` (JSON): Enriched attributes (layer, pillar, title).
        - `usage_stats` (JSON): Tracking access frequency and last-hit timestamps.
- **Seamless Migration**:
    - Implement an `Auto-Migrate` bridge that detects the legacy `.brain/vectors.json`.
    - Automatically ingest JSON data into SQLite on the first `synapse build` run.
    - Deprecate and eventually remove the JSON cache once verified.
- **Enhanced Retrieval (Flash Search)**:
    - Update `SemanticSovereigntyEngine` to perform SQL-based lookups.
    - Support partial loading of vectors to minimize I/O.

## Non-Functional Requirements
- **Architectural Consistency & Taste**:
    - The implementation must favor clean SQL abstractions over manual file manipulation.
    - Database operations must be atomic and handle concurrent access via the Ring 2 `ServiceGuard`.
    - Zero-Footprint: Minimize external dependencies (prefer standard library `sqlite3`).
- **Performance Targets**:
    - Database load time: < 10ms (vs ~3s for current JSON).
    - Incremental hash check: < 1ms per node.

## Acceptance Criteria
- [ ] Legacy `vectors.json` is successfully migrated to `embeddings.sqlite`.
- [ ] `./brain find` execution time significantly reduced (benchmarked).
- [ ] No loss of semantic accuracy compared to the JSON-based system.

## Out of Scope
- Implementation of the `sqlite-vec` extension (deferred to a later phase if needed).
- Real-time visualization of the vector space.
