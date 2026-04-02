---
Type: LeafNavigator
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-04-01'
Authority: docs/20-architecture/40-vnext-layer-model.md
Layer: L3
Domain: docs
Summary: Controlled semantic-to-physical mapping registry for SharedBrain's high-value concerns.
Tags:
- architecture
- mapping
- ownership
- truth
- surfaces
- review
---

## 0. 形式化摘要 ≝

```logic
Document(SemanticPhysicalMappingMatrixV1) :
    Define(Goal) : 让核心语义关注点在不重排目录的前提下可追踪、可评审、可验证
    Define(Method) : owner unique ∧ truth unique ∧ surfaces plural ∧ implementation_paths plural
□ (Mapping_Useful ↔ reviewers_can_trace_owner_truth_surface_without_forcing_one_to_one_remap)
Constraint: "[!!] This is not a directory remap and does not repeal the runtime dependency law"
```

## 🗺️ 位置与职责

本文件是 SharedBrain 的 **canonical semantic-to-physical mapping registry**。  
它不重新定义层模型，而是把高价值语义 concern 映射到：

- owner domain
- truth file
- public surfaces
- canonical implementation files
- verification evidence

## 📁 路由表

| 关注点 | 主路径 | 说明 |
|---|---|---|
| layer model | `40-vnext-layer-model.md` | 层定义与 owner-domain 解释 |
| contract map | `41-hive-continuum-contract-map.md` | seam-specific truth / surface / blast radius |
| mapping registry | `42-semantic-physical-mapping-matrix.md` | concern 级受控映射真相表 |
| plain-English guide | `../50-reference/53-architecture-simplified.md` | 非技术读者解释 |
| root overview | `../../ARCHITECTURE.md` | 顶层总览与导航 |

## ✍️ 操作规范

- **不要**把本页理解成 semantic ↔ physical 的 **one-to-one** 强制映射。
- 本页的目的，是让高价值 concern **可追踪**，不是把所有文件都纳入 registry。
- **owner unique**
- **truth unique**
- public surfaces 可以有多个
- canonical implementation files 可以有多个
- 本页 **not a directory remap**
- facade / shim / projection / dashboard mirror 不能被登记为 truth

## 🔗 依赖关系

- 依赖 `40-vnext-layer-model.md`
- 依赖 `41-hive-continuum-contract-map.md`
- 依赖 `../../ARCHITECTURE.md`
- 被 `bin/metadata_audit.py` 作为高价值映射 guardrail 的输入

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/42-semantic-physical-mapping-matrix.md
python3 bin/metadata_audit.py --strict
python3 -m pytest tests/unit/bin/test_metadata_audit_semantic_mapping.py tests/unit/test_semantic_physical_mapping_docs.py -q --override-ini="addopts="
```

## 📚 文档位置

- [40-vnext-layer-model.md](./40-vnext-layer-model.md)
- [41-hive-continuum-contract-map.md](./41-hive-continuum-contract-map.md)
- [53-architecture-simplified.md](../50-reference/53-architecture-simplified.md)
- [ARCHITECTURE.md](../../ARCHITECTURE.md)

## 🔄 如何更新本文件

- 新增高价值 semantic concern 时再扩表，不要一次性全仓建卡。
- 若 owner / truth / blast radius 变化，必须同步检查 `40` 与 `41`。
- 修改后运行 `context_compiler --validate` 与 `metadata_audit --strict`。

## 1. Core invariants

- `surface != truth`
- `ingress != ownership`
- `owner unique`
- `truth unique`
- one concern may map to multiple physical files
- this registry is for reviewability, not for a one-to-one remap

## 2. Concern Registry

| Concern | Owner Domain | Truth File | Surface Files | Canonical Files | Verification |
|---|---|---|---|---|---|
| Multimodal Surface Mesh | D-Voice | organs/D-Voice/voice_session_manager.py | bin/bos_web_dashboard.py<br/>organs/D-Gateway/organs/mcp_tools.py | organs/D-Voice/voice_session_manager.py<br/>organs/D-Voice/voice_intent_digestor.py<br/>organs/D-Voice/interfaces/voice_io.py | tests/unit/test_voice_surface_contracts.py; tests/unit/test_voice_session_continuity_join.py |
| Continuity Plane | D-Continuity | organs/D-Continuity/organs/session/session_store.py | bin/bos_web_dashboard.py<br/>organs/D-Voice/voice_session_manager.py | organs/D-Continuity/organs/session/session_store.py<br/>organs/D-Continuity/organs/session/session_sync.py<br/>organs/D-Continuity/organs/continuity/context_migration.py<br/>organs/D-Continuity/organs/continuity/conflict_resolution.py | tests/unit/test_voice_session_continuity_join.py; tests/unit/test_voice_session_manager_context_projection.py |
| Federation & Collective Cognition Plane | D-Governance | organs/D-Governance/organs/governance/federation/family_hive.py | bin/bos_cli/federation.py<br/>nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py | organs/D-Governance/organs/governance/federation/family_hive.py<br/>organs/D-Governance/organs/governance/collaboration/collective_mind.py<br/>organs/D-Governance/organs/voting/approval_router.py<br/>organs/D-Governance/organs/uri/uri_registrar.py<br/>organs/D-Genesis/organs/queen_system.py | tests/unit/test_hive_sovereignty_docs.py; tests/unit/bin/test_governance_hive_cli.py |
| Legacy Continuity Subplane | D-Memory | organs/D-Memory/organs/legacy_keeper.py | bin/bos_cli/memory.py<br/>organs/D-Memory/organs/uri_registrar.py | organs/D-Memory/organs/legacy_keeper.py<br/>organs/D-Memory/organs/uri_registrar.py | tests/unit/bin/test_memory_legacy_cli.py; tests/unit/organs/D-Memory/test_legacy_keeper.py |
| Approval control-plane journey | D-Governance | nucleus/Z-Spore/interfaces/contracts/control_plane_work_items.py | bin/bos_cli/federation.py<br/>nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py<br/>organs/D-Governance/organs/governance/routes/approval.py<br/>bin/bos_web_dashboard.py | nucleus/Z-Spore/interfaces/contracts/control_plane_work_items.py<br/>organs/D-Governance/organs/voting/approval_router.py<br/>organs/D-Governance/organs/voting/approval_queue.py<br/>organs/D-Governance/organs/uri/uri_registrar.py | tests/unit/test_hive_sovereignty_docs.py; tests/unit/nucleus/Z-Microkernel/organs/test_daemon_api_compat.py |
| Knowledge & Memory Retrieval | D-Memory | organs/D-Memory/organs/unified_memory_api.py | bin/bos_cli/knowledge.py<br/>bin/bos_cli/memory.py<br/>organs/D-Gateway/mcp_server/server.py | organs/D-Memory/organs/unified_memory_api.py<br/>organs/D-Memory/organs/fact_graph.py<br/>organs/D_KnowledgeIntegration/services/knowledge_query_service.py | tests/unit/test_holo_memory_graph.py; tests/unit/test_fact_graph.py; tests/unit/bin/test_knowledge_cli.py |
| Execution & Orchestration | D-Execution | organs/D-Execution/organs/engine/task_store.py | bin/bos_cli/execution.py<br/>nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py | organs/D-Execution/organs/engine/task_store.py<br/>organs/D-Execution/organs/engine/lifecycle/manager.py<br/>organs/D-Execution/organs/execution_coordinator.py | tests/unit/organs/D-Execution/test_swarm_lifecycle_manager.py; tests/unit/test_execution_unit_bootstrap_hygiene.py |
| Intelligence & Reasoning | D-Intelligence | organs/D-Intelligence/organs/engine/reasoning_engine.py | bin/bos_cli/assistant_cmd.py<br/>organs/D_KnowledgeIntegration/api/app.py | organs/D-Intelligence/organs/engine/reasoning_engine.py<br/>organs/D-Intelligence/organs/semantic_matcher.py<br/>organs/D_KnowledgeIntegration/services/knowledge_query_service.py | tests/unit/test_smart_assistant.py; tests/unit/test_smart_assistant_extended.py |
| Extension & Tooling | D-Extension | organs/D-Extension/organs/tool/tool_registry.py | bin/bos_cli/ext_cmd.py<br/>bin/bos_cli/plugin.py | organs/D-Extension/organs/tool/tool_registry.py<br/>organs/D-Extension/organs/tool/tool_dispatcher.py<br/>organs/D-Extension/organs/tool/skill_extractor.py | tests/unit/test_extension_framework.py; tests/integration/test_m7_extension_framework.py |

## 3. What is intentionally not mapped

> Approval boundary freeze: for the **Approval control-plane journey** concern, `nucleus/Z-Spore/interfaces/contracts/control_plane_work_items.py` freezes the proposal / decision truth object, `organs/D-Governance/organs/voting/approval_router.py` holds routed approval truth, and `organs/D-Governance/organs/governance/routes/approval.py` is ingress surface only (`surface != truth`), not a second truth store.

- helper modules with no public semantic ownership
- compatibility shims and re-export facades
- dashboard-only projections
- CLI wrappers that proxy to daemon or BOS-URI without owning truth
- every single file in a domain
