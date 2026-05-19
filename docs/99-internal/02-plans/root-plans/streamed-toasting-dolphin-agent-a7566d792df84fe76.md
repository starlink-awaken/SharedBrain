---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 9个D-*目录扁平结构重组计划

## 执行顺序

| 优先级 | 目录 | 评分 | 理由 |
|--------|------|------|------|
| 1 | D_Monitoring | 3/10 | 最扁平(0子目录),27文件,需最少迁移 |
| 2 | D_Excretion | 5/10 | 最小规模(21文件),功能边界清晰 |
| 3 | D_Economy | 5/10 | 28文件,有market/子目录可作参考 |
| 4 | D_Logos | 4/10 | 32文件,已有pipeline/pipeline_steps分层 |
| 5 | D_Immunity | 4/10 | 50文件,已有policies/monitoring/l0_genome子目录 |
| 6 | D_Genesis | 4/10 | 54文件,已有memrl/instances/services子目录 |
| 7 | D_Memory | 4/10 | 70文件,已有nks/graph/services/core/vector_backends |
| 8 | D_Gateway | 4/10 | 49文件,已有discovery/interfaces/tools |
| 9 | D_Execution | 4/10 | 最大规模(92文件),已有engine/dispatch/lifecycle分层 |

---

## 目录1: D_Monitoring (评分 3/10)

**当前结构:** 27个根文件 + dashboard_v2/(7子文件)

### 文件分类方案

```
D_Monitoring/organs/
新子目录 alert_engines/
  - anomaly_detector.py (异常检测基础算法)
  - advanced_anomaly_detector.py (统计/机器学习异常检测)
  - deep_learning_anomaly_detector.py (LSTM自编码器检测)
  - cognitive_trigger.py (认知触发的异常响应)

新子目录 alerting/
  - alert_aggregator.py (告警聚合与去重)
  - alert_router.py (告警路由与自动修复动作)
  - alert_rule_validator.py (告警规则验证)

新子目录 dashboards/
  - realtime_dashboard.py (实时仪表盘)
  - dashboard_v2/ 整个子目录移入 (DashboardV2系统)

新子目录 exporters/
  - grafana_exporter.py (Grafana集成)
  - prometheus_bridge.py (Prometheus指标桥接)
  - metric_forwarder.py (指标转发)

新子目录 slos/
  - sli_slo_automation.py (SLO/SLI自动化)
  - intelligent_slo_engine.py (智能SLO基线学习)
  - sla_calculator.py (SLA计算)
  - slo_recorder.py (SLO状态记录)
  - slo_registry.py (SLO注册表)

新子目录 tracing/
  - distributed_tracing.py (分布式追踪)
  - trace_integrator.py (追踪集成)

新子目录 topology/
  - topology_graph.py (拓扑图建模)
  - topology_3d_renderer.py (3D可视化)

根目录保留文件:
  - metrics_collector.py (统一指标收集)
  - unified_metrics_facade.py (统一门面)
  - metric_cardinality_controller.py (基数控制)
  - task_monitor.py (任务监控)
  - xai_integration.py (可解释AI集成)
  - uri_registrar.py (路由注册)
```

**风险评估:**
- 影响文件数: 27个文件中25个需移动
- 涉及import变更: ~150处(每个文件的类引用)
- 循环依赖风险: 中等 — `anomaly_detector.py`被`cognitive_trigger.py`依赖,`alert_aggregator.py`依赖`anomaly_detector`
- 特殊风险: `dashboard_v2/` 子目录整体迁移,内部import链需验证

**执行顺序建议:**
1. 先建空子目录
2. 迁移 exporters/ (无内部依赖)
3. 迁移 slos/ (内部互依赖但无外部)
4. 迁移 alerting/ (无外部依赖)
5. 迁移 alert_engines/ (被alert_aggregator依赖)
6. 迁移 tracing/ + topology/ (独立)
7. 迁移 dashboards/
8. 更新根目录保留文件的import

---

## 目录2: D_Execution (评分 4/10)

**当前结构:** 92个根文件 + engine/(~60) + dispatch/(6) + lifecycle/(10) + llm/(5) + mapping/(2) + models/ + communication/ + services/ + plugins/ + symphony/(~5) + utils/ + core/ + (10个子目录)

### 文件分类方案

```
D_Execution/organs/
现有保留:
  - engine/ (核心引擎)
  - dispatch/ (调度器)
  - lifecycle/ (生命周期管理)
  - llm/ (LLM providers)
  - mapping/ (映射引擎)
  - communication/ (消息/角色消息)
  - symphony/ (交响协议)
  - models/ (数据模型)
  - plugins/ (插件系统)
  - services/ (服务)
  - utils/ (工具)
  - core/ (核心)

新子目录 orchestration/
  - agent_orchestrator.py
  - agent_orchestrator_impl.py
  - arbitrator.py
  - execution_coordinator.py

新子目录 workers/
  - universal_worker.py
  - worker_node.py
  - worker_profile.py
  - worker_registry.py
  - worker_dispatcher.py
  - worker_abstraction.py

新子目录 task_management/
  - task_manager.py
  - task_context.py
  - execution_scheduler.py
  - result_aggregator.py
  - result_summarizer.py
  - nks_task_planner.py

新子目录 capability/
  - capability_matcher.py
  - semantic_matcher.py
  - hybrid_classifier.py
  - intent_classifier.py
  - intent_classifier.py
  - intent_particle.py

新子目录 planning/
  - local_planner.py
  - task_decomposer.py
  - workflow_engine_v4.py
  - structural_merger.py

新子目录 api_clients/
  - github_api_client.py
  - npm_api_client.py
  - pypi_api_client.py

新子目录 security/
  - security_utils.py
  - isolated_process_runner.py

新子目录 synapse/
  - synapse_anthropic.py
  - synapse_ollama.py
  - synapse_github.py
  - base_synapse.py

新子目录 harness/
  - arena_harness.py
  - harness_controller.py
  - harness_logger.py
  - harness_metrics.py
  - harness_config.py

新子目录 intent/
  - intent_digestor.py
  - perception_manager.py
  - vision_manager.py
  - vision_metabolizer.py

新子目录 resource/
  - cgroup_controller.py
  - atomic_state_manager.py
  - metabolic_monitor.py

新子目录 storage/
  - session_store.py
  - session_sync.py
  - snapshot_manager.py
  - workspace_manager.py
  - workspace_sandbox.py

新子目录 governance/
  - swarm_worker_governance_controller.py
  - swarm_lifecycle_manager.py
  - policy/

新子目录 context/
  - context_migration.py
  - knowledge_extractor.py
  - output_reshaper.py

根目录保留文件:
  - main_controller.py (入口)
  - crystallization_engine.py (结晶引擎)
  - handover_log.py (交接日志)
  - distributed_message_janitor.py (分布式消息清理)
  - conflict_resolution.py + conflict_resolver.py (合并)
  - extension_interface.py, extension_loader.py, extension_manager.py (合并)
  - plugin_base.py, plugin_registry.py, plugin_worker_bridge.py (合并)
  - ils_defaults.py, ils_engine.py, ils_plugins.py, ils_types.py (合并为ils/)
  - message_janitor.py (合并到communication/)
  - lead_agent.py (保留或归入orchestration/)
  - metaphor/

保留跨领域stub文件(通过__getattr__代理):
  - metric_monitor.py -> 迁移到 resource/
  - metabolic_monitor.py -> 迁移到 resource/
  - perception_manager.py -> 迁移到 intent/
  - voice_session_particle_queue.py -> 迁移到 intent/
  - rl_optimizer.py -> 迁移到 planning/
  - synthesis_engine.py -> 迁移到 orchestration/
  - mapping_engine.py -> 迁移到 mapping/
  - model_validator.py -> 迁移到 planning/
  - role_matcher.py -> 迁移到 capability/
  - vision_metabolizer.py -> 迁移到 intent/
```

**风险评估:**
- 影响文件数: 92个根文件中约60个需重新组织
- 涉及import变更: ~500处
- 循环依赖风险: **高** — `orchestration/`依赖`synapse/`,`capability/`,`task_management/`,而这些可能反过来依赖orchestration的核心类
- 特殊风险: 大量__getattr__懒加载代理模式,移动时需同步更新lazy getter
- 关键路径: `main_controller.py`是入口,需最后处理

**执行顺序建议:**
1. 创建synapse/ + workers/ + task_management/ + capability/ (底层组件)
2. 创建planning/ + api_clients/ + security/ (中间层)
3. 迁移orchestration/ (依赖底层)
4. 迁移governance/ + intent/ + resource/ + storage/ + harness/
5. 合并stub文件到对应子目录
6. 更新main_controller.py的导入
7. 验证所有`from organs.D_Execution.organs.xxx`跨目录导入

---

## 目录3: D_Memory (评分 4/10)

**当前结构:** 70个根文件 + nks/(~15) + services/(4) + models/ + adapters/ + core/(2) + graph/(2) + utils/ + vector_backends/(3) + (9子目录)

### 文件分类方案

```
D_Memory/organs/
现有保留:
  - nks/ (知识系统)
  - services/ (存储/搜索/沙箱)
  - models/ (数据模型)
  - adapters/ (适配器)
  - core/ (CRDT核心)
  - graph/ (图索引)
  - utils/ (工具)
  - vector_backends/ (向量后端)

新子目录 memory/
  - memory_manager.py
  - memory_lifecycle.py
  - memory_gateway.py
  - memory_synapse_adapter.py
  - memory_quality_loop.py
  - memory_tiering_policy.py

新子目录 fact_graph/
  - fact_graph.py
  - fact_graph_health.py
  - fact_graph_health_monitor.py
  - fact_graph_index.py
  - fact_query_engine.py

新子目录 docs/docs/knowledge/
  - knowledge_graph_engine.py
  - knowledge_distiller.py
  - knowledge_linker.py
  - knowledge_sync.py
  - ontology_store.py

新子目录 session/
  - session_storage.py
  - session_adapter.py
  - enhanced_session.py
  - session_energy.py

新子目录 role/
  - role_manager.py
  - role_profile.py
  - role_memory_manager.py
  - role_memory_model.py
  - role_runtime_state.py + role_runtime_state_sqlite.py
  - role_storage.py
  - role_cache.py
  - role_profile.py

新子目录 learning/
  - habit_learner.py
  - preference_learner.py
  - pattern_miner.py
  - behavior_logger.py
  - emotional_memory.py

新子目录 quality/
  - checkpoint_manager.py
  - context_compressor.py
  - query_optimizer.py
  - retrieval_quality_metrics.py
  - output_reshaper.py

新子目录 harvest/
  - harvest_scheduler.py
  - harvest_success_tracker.py
  - crystallization_gate.py
  - dream_engine.py
  - forgetting_curve_engine.py
  - archiver.py
  - legacy_keeper.py

新子目录 indexing/
  - embedding_engine.py
  - numpy_vector_store.py
  - cross_domain_analyzer.py

新子目录 lifecycle/
  - lifecycle_engine.py
  - cell_coordinator.py
  - information_pipeline.py
  - sync_engine.py

根目录保留文件:
  - main_controller.py (入口)
  - config.py (配置)
  - archetype_loader.py (原型加载)
  - crdt_engine.py (CRDT引擎)
```

**风险评估:**
- 影响文件数: 70个文件中约40个需重新组织
- 涉及import变更: ~300处
- 循环依赖风险: 中等 — fact_graph被多个子模块依赖,是核心依赖节点
- 特殊风险: `crdt_engine.py`和`core/crdt.py`功能重叠,需评估合并

**执行顺序建议:**
1. 创建fact_graph/ (核心依赖)
2. 创建session/ + role/
3. 创建docs/docs/knowledge/ + learning/ + harvest/
4. 创建quality/ + indexing/
5. 创建memory/ + lifecycle/
6. 更新main_controller.py

---

## 目录4: D_Immunity (评分 4/10)

**当前结构:** 50个根文件 + policies/(10) + monitoring/(4) + l0_genome/(5) + services/ + core/ + static/(4) + adapters/ + utils/ + (10子目录)

### 文件分类方案

```
D_Immunity/organs/
现有保留:
  - policies/ (安全策略)
  - monitoring/ (监控报告)
  - l0_genome/ (L0基因组)
  - services/ (服务)
  - core/ (核心)
  - static/ (静态架构)
  - adapters/ (适配器)
  - utils/ (工具)

新子目录 security/
  - immunity_guard.py
  - immunity_guard_audit.py
  - immunity_guard_threat.py
  - immunity_guard_helpers.py
  - immunity_guard_constants.py
  - secret_shield.py

新子目录 rbac/
  - rbac.py
  - permission_guard.py
  - permission_checker.py
  - role_permissions.py

新子目录 auth/
  - crypto_integration.py
  - quantum_safe_crypto.py
  - privacy_vault.py

新子目录 audit/
  - audit_ledger.py
  - audit_result.py
  - bayesian_updater.py
  - intent_auditor.py
  - syntax_auditor.py
  - runtime_call_tracker.py
  - role_audit_logger.py
  - trace_analyzer.py

新子目录 healing/
  - healer.py
  - self_healer.py
  - federation_healer.py
  - metrics_healer.py

新子目录 runtime/
  - health_check.py
  - resource_lock.py
  - resource_telemetry.py
  - persistent_rate_limiter.py
  - metabolic_lock.py
  - runtime_hooks_init.py
  - llm_retry.py

新子目录 compliance/
  - devil_audit_gate.py
  - matrix_core.py
  - matrix_models.py
  - reflection_engine.py
  - behavioral_fingerprint.py

新子目录 isolation/
  - extension_sandbox.py
  - extension_security_validator.py
  - threat_response.py

根目录保留文件:
  - main_controller.py
  - uri_registrar.py
  - immunity_exceptions.py
  - codexbar_telemetry.py
  - causality_resonance_engine.py
  - redis_backends.py
  - _shield_mixin.py, _witness_mixin.py (mixin聚合)
```

**风险评估:**
- 影响文件数: 50个文件中约30个需重新组织
- 涉及import变更: ~250处
- 循环依赖风险: 中等 — security/和rbac/互相依赖
- 特殊风险: quantum_safe_crypto.py有950行,是超大文件,需优先考虑拆分

**执行顺序建议:**
1. 创建security/ + rbac/ + auth/ (核心安全组件)
2. 创建audit/ (无外部依赖)
3. 创建healing/ + runtime/ + compliance/
4. 创建isolation/
5. 合并mixin文件

---

## 目录5: D_Genesis (评分 4/10)

**当前结构:** 54个根文件 + memrl/(1) + instances/(2) + models/ + services/ + adapters/ + core/ + utils/ + (8子目录)

### 文件分类方案

```
D_Genesis/organs/
现有保留:
  - memrl/ (强化学习引擎)
  - instances/ (实例孵化器)
  - models/ (数据模型)
  - services/ (服务)
  - adapters/ (适配器)
  - core/ (核心)
  - utils/ (工具)

新子目录 evolution/
  - evolution_loop.py
  - evolution_forge.py
  - evolution_scheduler.py
  - evolution_feedback_bridge.py
  - evolution_results_archive.py
  - autonomous_evolver.py

新子目录 archetype/
  - archetype_extractor.py
  - archetype_store.py
  - archetype_writer.py
  - archetype_version_manager.py
  - archetype_submission_pipeline.py

新子目录 mutation/
  - mutation_proposal_engine.py
  - gene_stitcher.py
  - ast_merger.py
  - code_quality_checker.py
  - diff_analyzer.py

新子目录 healing/
  - auto_healer.py
  - predictive_healer.py
  - self_healing_engine.py
  - self_healing_loop.py
  - phagocyte.py

新子目录 learning/
  - learning_orchestrator.py
  - meta_learning_engine.py
  - reinforcement_learning_engine.py
  - fitness_function_versioning.py
  - task_reward_computer.py

新子目录 lifecycle/
  - crystallization_gate.py
  - life_compiler.py
  - organ_incubator.py
  - runtime_differentiator.py
  - experiment_sandbox.py

新子目录 genome/
  - genome_extension_gateway.py
  - community_dna_contribution.py
  - retro_dna_persister.py
  - retrotranscription_pipeline.py
  - spore_distiller.py

新子目录 cognitive/
  - ego_engine.py
  - phenotype_engine.py
  - exploration_engine.py
  - cognitive_feedback_bridge.py

新子目录 docs/docs/knowledge/
  - knowledge_archetype_bridge.py
  - learning_evolution_bridge.py
  - harvest_trigger.py

根目录保留文件:
  - main_controller.py
  - evolution_config.py
  - refactoring_engine.py
  - queen_system.py
  - doc_evolution_helper.py
  - primordial_toolkit.py
  - assembler.py
  - auto_deployer.py
  - uri_registrar.py
  - demo_cellularized_organ.py
```

**风险评估:**
- 影响文件数: 54个文件中约35个需重新组织
- 涉及import变更: ~200处
- 循环依赖风险: 中等 — evolution/和archetype/互相依赖
- 特殊风险: `genome_extension_gateway.py`有805行,需评估拆分

**执行顺序建议:**
1. 创建archetype/ (被evolution依赖)
2. 创建mutation/ + genome/ (核心生成)
3. 创建evolution/ (依赖archetype)
4. 创建learning/ + healing/ + lifecycle/
5. 创建cognitive/ + docs/docs/knowledge/
6. 更新main_controller.py

---

## 目录6: D_Logos (评分 4/10)

**当前结构:** 32个根文件 + core/ + models/ + services/ + utils/ + adapters/ + (6子目录)

### 文件分类方案

```
D_Logos/organs/
现有保留:
  - core/ (核心)
  - models/ (数据模型)
  - services/ (服务)
  - utils/ (工具)
  - adapters/ (适配器)

新子目录 pipeline/
  - pipeline.py
  - pipeline_models.py
  - pipeline_steps.py

新子目录 validation/
  - meta_validate.py
  - meta_validate_types.py
  - meta_validate_verify.py
  - meta_validate_benchmark.py
  - meta_validate_persist.py
  - doc_type_validator.py

新子目录 scanning/
  - quality_probe.py
  - impl_scanner.py
  - alignment_engine.py
  - diff_analyzer.py

新子目录 generation/
  - doc_generator.py
  - doc_extractor.py
  - document.py
  - authority_graph.py
  - tool_factory.py

新子目录 requirements/
  - req_manager.py
  - frontmatter_detector.py
  - frontmatter_merger.py

新子目录 evolution/
  - meta_evolve.py
  - auto_fix_engine.py

根目录保留文件:
  - cli.py (命令行入口)
  - config_manager.py (配置管理)
  - context_compiler.py (上下文编译)
  - plugin_system.py (插件系统)
  - fault_tolerance_policy.py (容错策略)
  - version_control.py (版本控制)
  - llm_intelligent_assistant.py (LLM助手)
  - uri_registrar.py
```

**风险评估:**
- 影响文件数: 32个文件中约20个需重新组织
- 涉及import变更: ~150处
- 循环依赖风险: 低 — 各子目录职责边界清晰
- 特殊风险: validation/目录内5个meta_validate文件互相导入,需小心处理

**执行顺序建议:**
1. 创建pipeline/ (核心依赖)
2. 创建generation/ + scanning/ (无交叉)
3. 创建validation/ (内部互依赖)
4. 创建requirements/ + evolution/
5. 保留根目录入口文件

---

## 目录7: D_Gateway (评分 4/10)

**当前结构:** 49个根文件 + discovery/(3) + interfaces/ + tools/ + models/ + services/ + utils/ + (7子目录)

### 文件分类方案

```
D_Gateway/organs/
现有保留:
  - discovery/ (DHT/对等发现)
  - interfaces/ (协议接口)
  - tools/ (工具)
  - models/ (数据模型)
  - services/ (服务)
  - utils/ (工具)

新子目录 api/
  - api_gateway.py
  - api_types.py
  - api_handlers_mixin.py
  - api_routing_mixin.py
  - api_docs_mixin.py
  - uri_router.py

新子目录 auth/
  - auth_models.py
  - mcp_auth.py
  - oauth2_server.py

新子目录 federation/
  - federation_router.py
  - cross_node_router.py
  - cross_node_synapse.py
  - cross_node_extension_discovery.py
  - dht_federation_router.py
  - dht_federation_metrics.py
  - federated_healing_bridge.py
  - gene_gossip.py
  - gene_receiver.py

新子目录 p2p/
  - peer_discovery.py
  - p2p_discovery.py
  - dht_routing_table.py
  - synapse_link.py
  - soul_handshake.py

新子目录 mcp/
  - mcp_server.py
  - mcp_protocol.py
  - mcp_protocol_handler.py
  - mcp_tools.py
  - mcp_transport.py
  - nks_mcp_bridge.py

新子目录 transport/
  - ws_server.py
  - a2a_transport.py
  - redis_message_queue.py
  - umbilical_protocol.py
  - unified_protocol_adapter.py

新子目录 security/
  - rate_limiter.py
  - extension_signature_verifier.py
  - possession_manager.py
  - reputation_ledger.py

新子目录 extensions/
  - extension_market_client.py
  - extension_git_integration.py
  - plugin_market_api.py

新子目录 docs/docs/knowledge/
  - knowledge_injector.py
  - holo_memory_injector.py
  - memory_sync.py

根目录保留文件:
  - node_identity.py (节点身份)
  - edge_computing.py (边缘计算)
  - integrations.py (第三方集成)
  - integrations.py (合并mail/slack等)
```

**风险评估:**
- 影响文件数: 49个文件中约35个需重新组织
- 涉及import变更: ~200处
- 循环依赖风险: 高 — federation/和p2p/互相依赖网络节点信息
- 特殊风险: mcp/目录与api/目录通过mcp_protocol.py耦合

**执行顺序建议:**
1. 创建p2p/ (最底层)
2. 创建federation/ (依赖p2p)
3. 创建mcp/ (依赖api)
4. 创建transport/ + api/ + auth/
5. 创建security/ + extensions/ + docs/docs/knowledge/
6. 保留根目录入口

---

## 目录8: D_Economy (评分 5/10)

**当前结构:** 28个根文件 + market/(2) + core/ + models/ + services/ + adapters/ + utils/ + (7子目录)

### 文件分类方案

```
D_Economy/organs/
现有保留:
  - market/ (市场机制)
  - core/ (核心)
  - models/ (数据模型)
  - services/ (服务)
  - adapters/ (适配器)
  - utils/ (工具)

新子目录 ledger/
  - energy_ledger.py
  - federation_ledger.py
  - reputation_ledger.py

新子目录 reward/
  - reward_engine.py
  - reward_bridge.py

新子目录 distribution/
  - energy_distributor.py
  - energy_optimizer.py
  - sync_usage_to_eu.py

新子目录 governance/
  - economic_governor.py
  - economy_controller.py
  - economy_synapse_adapter.py

新子目录 markets/
  - nectar_engine.py
  - nectar_market.py
  - market_analyzer.py
  - utility_scorer.py (合并market/下的同名文件)
  - amm_controller.py
  - federated_amm.py

新子目录 metabolism/
  - metabolism.py
  - metabolic_models.py
  - metabolic_watchdog.py
  - idempotency_manager.py

根目录保留文件:
  - main_controller.py
  - eu_monitor.py
  - eu_visualizer.py
  - quality_judge.py
  - worker_billing.py
  - uri_registrar.py
```

**风险评估:**
- 影响文件数: 28个文件中约18个需重新组织
- 涉及import变更: ~120处
- 循环依赖风险: 低 — ledger/和markets/单向依赖ledger
- 特殊风险: nectar_market.py和market/nectar_market.py重名,需合并

**执行顺序建议:**
1. 创建ledger/ (最核心)
2. 创建markets/ + reward/ + distribution/
3. 创建governance/ + metabolism/
4. 合并重复的nectar_market.py

---

## 目录9: D_Excretion (评分 5/10)

**当前结构:** 21个根文件 + core/ + models/ + services/ + adapters/ + utils/ + (5子目录)

### 文件分类方案

```
D_Excretion/organs/
现有保留:
  - core/ (核心)
  - models/ (数据模型)
  - services/ (服务)
  - adapters/ (适配器)
  - utils/ (工具)

新子目录 gc/
  - garbage_collector.py
  - gc_engine.py
  - incremental_gc.py
  - universal_gc_scanner.py
  - ai_predictive_cleanup.py

新子目录 distillation/
  - knowledge_distiller.py
  - knowledge_distillation_pipeline.py
  - distilled_knowledge_store.py
  - distiller_daemon.py

新子目录 archiving/
  - archive_manager.py
  - archive_policy.py
  - archive_index.py
  - tiered_storage.py
  - lesson_cache.py

新子目录 lifecycle/
  - lifecycle_engine.py
  - lysosome.py
  - lysosome_protocol.py

根目录保留文件:
  - cross_domain_dependency_analyzer.py (跨域分析)
  - knowledge_query_api.py (查询API)
  - memory_excretion_bridge.py (与D_Memory桥接)
```

**风险评估:**
- 影响文件数: 21个文件中约15个需重新组织
- 涉及import变更: ~80处
- 循环依赖风险: 低 — 各子目录职责边界非常清晰
- 特殊风险: gc/目录内部增量GC依赖GC引擎,需按依赖顺序迁移

**执行顺序建议:**
1. 创建archiving/ (底层存储)
2. 创建distillation/ (依赖archiving)
3. 创建gc/ (依赖distillation)
4. 创建lifecycle/
5. 保留根目录跨域组件

---

## 跨目录依赖分析

### 关键跨目录依赖节点

| 源目录 | 目标目录 | 关键依赖 | 迁移风险 |
|--------|---------|---------|---------|
| D_Execution | D_Memory | TaskContext, SessionStorage | 高 — 广泛使用 |
| D_Execution | D_Genesis | EvolutionLoop, CrystallizationGate | 中 — 通过可选lazy加载 |
| D_Execution | D_Gateway | SynapseLink, APIGateway | 高 — MCP协议依赖 |
| D_Execution | D_Economy | EnergyLedger, RewardEngine | 中 — 经济调度 |
| D_Gateway | D_Memory | MemoryGateway, MemorySync | 高 — 数据注入 |
| D_Genesis | D_Memory | ArchetypeLoader, FactGraph | 中 — 可选lazy加载 |
| D_Economy | D_Immunity | ImmunityGuard, QualityJudge | 中 — 通过lazy getter |
| D_Excretion | D_Memory | FactGraph via gc_engine | 中 — 跨域GC扫描 |
| D_Logos | D_Governance | AuthorityGraph, GovernanceRules | 低 — 仅配置引用 |

### 共享模式识别

1. **Membrane基类模式**: 所有目录大量使用BaseMembrane作为基类,迁移时需保持`from soul.mesh.base_membrane import BaseMembrane`导入不变
2. **Lazy getter模式**: 多个目录使用`_get_xxx()`lazy getter,迁移时需同步更新这些getter的目标路径
3. **__getattr__代理模式**: D_Execution大量使用`__getattr__`做懒加载跨模块代理,迁移时需同步更新__getattr__的映射表
4. **URI registrar模式**: 每个目录都有uri_registrar.py,注册到FastAPI router,迁移时路径不变
5. **Synapse适配器模式**: D_Memory和D_Economy都有Synapse适配器,跨目录通信协议

---

## 实施总策略

### 分阶段执行
- **Phase 1**: D_Monitoring + D_Excretion (最小、最清晰)
- **Phase 2**: D_Economy + D_Logos (中等规模,边界清晰)
- **Phase 3**: D_Immunity + D_Genesis (安全关键,需仔细验证)
- **Phase 4**: D_Memory + D_Gateway (规模大,依赖多)
- **Phase 5**: D_Execution (最大规模,最后处理)

### 每个目录的执行步骤
1. 创建新子目录结构(不移动文件)
2. 更新所有内部`from organs.D_X.organs.yyy`为`from organs.D_X.organs.new_subdir.yyy`
3. 移动文件到新子目录
4. 运行测试验证
5. 删除旧空目录

### 验证清单
- [ ] 所有`from organs.D_X.organs.`导入仍然有效
- [ ] 所有`from organs.D_X.organs.new_subdir.`导入工作正常
- [ ] URI路由注册正常
- [ ] Lazy getter目标路径正确
- [ ] 跨目录依赖(通过lazy加载的)仍然可用
- [ ] 单元测试通过
