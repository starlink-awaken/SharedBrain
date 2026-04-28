---
Type: Markdown
Status: Active
Authority: conductor/AGENTS.md
---

# Tasks

- [x] 建立治理专项活跃项目与轨道
- [x] 修正 `bos status` 的测试指标真实性
- [x] 修复 `TraceProvider` 导入时初始化真实 SQLite
- [x] 恢复 `tests/unit/test_m10b_status_cli.py` 稳定通过
- [x] 同步 CLI Guide 的离线/daemon 命令契约
- [x] 建立核心 CLI 契约测试矩阵
- [ ] 拆解并追踪 `TD_003/004/021/022/023/024`
- [x] 清理 collect-only 阶段后台线程与磁盘配额副作用
- [ ] 收敛 `sys.path.insert` 和非法包名静态分析阻断
- [x] 统一 MCP 端口口径（CLI / deployment / k8s / operator docs）
- [ ] 收敛 `bin/` 与 `nucleus/` 核心入口导入黑魔法（router / daemon / A2A / registry）
- [ ] 打通 `python3 -m mypy organs nucleus bin --follow-imports=silent` 首层入口
- [ ] 建立 daemon-backed 黄金路径回归（start / health / call / swarm）
- [x] 完成首批 canonical package import 迁移样板（D_Economy / D_Memory / D_Execution）
- [x] 扩展 D_Memory 核心与 NKS 首层导入治理，并修复 sqlite 连接泄漏
- [x] 扩展 D_Memory 测试治理到 `fact_graph_contract / incremental_indexer / holo_memory_search / role_*`
- [x] 清零 `tests/unit/organs/D_Memory/` 全部 `sys.path.insert/append` 存量
- [x] 收敛 D_Memory 运行时首批入口模块的路径注入（`main_controller / information_pipeline / smart_cache / cross_domain_analyzer`）
- [x] 收敛 D_Memory 运行时第二批核心模块的路径注入（`sync_engine / version_control / knowledge_graph_engine / checkpoint_manager`）
- [x] 收敛 D_Memory 运行时第三批兼容热点（`enhanced_session / fact_graph / output_reshaper`）并补齐消费者 canonical import
- [x] 清零 D_Memory NKS 层剩余导入债与进程池环境兜底（`parallel_extractor / monitor / nks tests / demo`）
- [x] 收敛 D_Execution 首批入口模块与 ToolDispatcher 契约（`main_controller / perception_manager / npm_api_client / pypi_api_client / tool_dispatcher`）
- [x] 收敛 D_Execution 第二批轻量入口模块与治理测试（`github_api_client / role_matcher / metabolic_monitor`）
- [x] 修复 D_Execution 数据落盘初始化假设并收敛基础驱动导入（`transfer_orchestrator / knowledge_extractor / base_synapse`）
- [x] 收敛 D_Execution 两个高噪声测试到 canonical import（`test_dynamic_budgeting / test_knowledge_extractor_semantic`）
- [x] 收敛 D_Execution 意图消化链核心导入（`intent_digestor / mapping_engine / arbitrator`）
- [x] 收敛 D_Execution 意图粒子与愿景分解测试到 canonical import（`test_intent_particle / test_vision_particle / test_digestor_safety / test_dynamic_digestion / test_vision_*`）
- [x] 收敛 3 条相关集成链路到 canonical import（`test_symphony_gamma_full / test_leviathan_awakening / test_leviathan_evolution_full`）
- [x] 收敛 D_Execution 执行协调入口与相关测试（`execution_coordinator / test_execution_coordinator* / test_async_bridges`）
- [x] 修复 `test_dispatch_bridge.py` 的收集期模块污染，恢复组合测试 hermetic 性
- [x] 收敛 D_Execution 动脉编排器链路到 canonical import（`agent_orchestrator / agent_orchestrator_impl / test_parallel_orchestration / test_ondemand / test_symphony_protocol`）
- [x] 清理 D_Execution 桥接与占有链测试壳中的 `sys.path` / fallback 导入（`test_dispatch_bridge / test_possession_swarm_e2e / test_async_bridges`）
- [x] 批量清理 D_Execution 引擎层 5 份单测壳的路径注入（`test_hatcher / test_spore_registry / test_swarm_result_collector / test_result_aggregator / test_consensus_monitor`）
- [x] 修复 `ExecutionScheduler` sqlite 连接泄漏，并收敛调度器家族到 canonical import（`execution_scheduler / test_execution_scheduler / test_scheduler_*`）
- [x] 建立 D_Execution 导入卫生护栏测试与执行规范（`test_import_hygiene_guardrails.py` / `2026-03-11-dexecution-import-hygiene-policy.md`）
- [x] 收敛 D_Execution 语义编排与吞噬自动化链路的 canonical import（`semantic_orchestrator / crystallization_engine / nks_task_planner / phagocyte_core / semantic_orchestrator_* / test_execution_coverage_boost / test_phagocyte_automation`）
- [x] 批量收敛 D_Execution 12 个运行时基础模块的 `BaseMembrane` / `SemanticIndex` 导入（`atomic_state_manager / *message_janitor / model_validator / plugin_registry / result_* / semantic_* / snapshot_manager / structural_merger / worker_registry`）
- [x] 收敛 D_Execution 工作空间与任务执行基座导入（`task_manager / worker_node / workspace_manager / workspace_sandbox / vision_metabolizer`）并同步旧版工作空间测试到 canonical import
