# 🌌 SharedBrain B-OS: 全域 URI 资源索引

本文件由 `bin/docs_generator.py` 自动生成。它汇总了系统中所有器官暴露的 BOS-URI 接口。

## 🏗️ Domain: SharedBrain
*Source: [AGENTS.md](../AGENTS.md)*


## 🏗️ Domain: bin
*Source: [bin/AGENTS.md](../bin/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `bos` | **唯一入口**：自动处理自举、路径设置与命令分发 | 执行任何操作时的首选入口 |
| `bos dev` | 统一开发者入口：`lint` `test` `check` `audit` `validate` 等 | 执行开发、测试或治理任务时 |
| `bos monitor` | 实时 TUI 看板：展示 Trace 流、EU 余额与内稳态动机 | 观察系统实时运行状态时 |
| `bos_cli/` | CLI 核心实现：包含 `dev_cmd.py`, `pulse.py`, `status.py` 等模块 | 扩展 CLI 命令或修改交互逻辑时 |
| `bos-dev` | (DEPRECATED) 旧版开发入口，已重定向至 `bos dev` | 维护遗留脚本时 |
| `bos_daemon.py` | (DEPRECATED) 旧版启动脚本，已重定向至 `bos daemon` | — |
| `devtools/` | 底层治理工具实现 | 添加新原子工具时 → 见 `devtools/AGENTS.md` |
| `ops/` | 运维与部署脚本 | 生产环境管理与监控 |


## 🏗️ Domain: devtools
*Source: [bin/devtools/AGENTS.md](../bin/devtools/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `bin/devtools/architecture/` | 架构清理、整合、审查 | 清理废弃架构、整合模块、生成审查报告 |
| `bin/devtools/audit/` | 元数据审计、文件验证 | 定期检查元数据完整性、验证文件结构 |
| `bin/devtools/cleanup/` | 代码清理、临时文件、迁移 | 清理废弃文件、临时文件、数据库迁移 |
| `bin/devtools/governance/` | 架构合规、ADR、Git hooks | 检查合规性、管理 ADR、扫描硬编码 |
| `bin/devtools/monitoring/` | 健康监控、NKS 监控、影响追踪 | 查看系统健康、监控 NKS、追踪变更影响 |
| `bin/devtools/testing/` | 智能测试、Arena 对抗测试 | 智能测试选择、变更相关测试 |
| `bin/devtools/rules/` | 规则编译、验证、数据模型 | 编译 L2-Law 规则、验证一致性 |
| `bin/devtools/nks/` | NKS 性能测试、MCP Swarm | NKS 基准测试、Avatar Swarm 管理 |
| `bin/devtools/workspace/` | 工作空间映射、认知节点 | 扫描工作空间、注册认知节点 |
| `bin/devtools/docs_alignment/` | 文档对齐检查 | 验证文档与代码同步 |
| `bin/devtools/automation/` | 定时任务、自动化脚本 | 配置定时任务、自动化工作流 |


## 🏗️ Domain: governance
*Source: [bin/devtools/governance/AGENTS.md](../bin/devtools/governance/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `governance.py` | 主治理合规检查器（`bos-dev check` 的核心） | 运行整体治理检查时 |
| `architecture_compliance.py` | 架构结构验证（目录结构、层级合规） | 验证架构合规性时 |
| `adr_manager.py` | ADR（架构决策记录）管理器 | 创建、列出、查询 ADR 时 |
| `debt_prioritizer.py` | 技术债追踪与优先级排序 | 评估和管理技术债时 |
| `architecture_validator.py` | 架构规则验证器 | 深度架构规则验证时 |
| `compliance_dashboard.py` | 合规状态仪表板 | 可视化合规状态时 |
| `pre_commit_hook.py` | Pre-commit 治理钩子 | 修改提交前治理检查时 |
| `migration_assistant.py` | 架构迁移辅助工具 | 执行架构迁移时 |
| `scan_naming_conventions.py` | 命名规范扫描器 | 检查命名规范合规时 |
| `fix_hardcoded_paths.py` | 硬编码路径修复工具 | 修复硬编码路径违规时 |
| `fix_metadata_comprehensive.py` | 综合元数据修复工具 | 批量修复元数据问题时 |
| `orchestrator.py` | 治理工具编排器 | 协调多个治理检查时 |
| `auditors/authority_auditor.py` | Authority 字段审计（`bos-dev audit`） | 审计权威链完整性时 |
| `auditors/action_auditor.py` | 操作审计日志 | 审计系统操作记录时 |
| `auditors/policy_auditor.py` | 策略合规审计 | 验证策略执行时 |
| `scanners/metadata_scanner.py` | 元数据字段扫描器 | 扫描缺失/错误元数据时 |
| `scanners/organs_metadata_scanner.py` | Organ 元数据专项扫描 | 扫描 organ 元数据合规时 |
| `scanners/structure_scanner.py` | 目录结构扫描器 | 验证目录结构规范时 |
| `scanners/entropy_scanner.py` | 代码熵值扫描器 | 检测代码复杂度/混乱度时 |
| `scanners/impact_scanner.py` | 变更影响扫描器 | 评估变更波及范围时 |
| `scanners/path_scanner.py` | 路径合规扫描器 | 扫描路径规范违规时 |
| `scanners/code_quality_scanner.py` | 代码质量扫描器 | 代码质量检查时 |
| `fixers/metadata_fixer.py` | 元数据自动修复器 | 自动修复元数据问题时 |
| `fixers/format_fixer.py` | 格式自动修复器 | 自动格式化代码时 |
| `fixers/code_quality_fixer.py` | 代码质量自动修复器 | 自动修复质量问题时 |
| `dashboard/` | 治理仪表板 Web 服务（`server.py`） | 运行治理 Web 仪表板时 |
| `data/audit_log.json` | 审计日志持久化存储 | 查阅历史审计记录时 |
| `tests/` | 治理工具自身测试套件 | 运行或新增治理工具测试时 |


## 🏗️ Domain: conductor
*Source: [conductor/AGENTS.md](../conductor/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `index.md` | 编排索引——所有编排文档的入口导航 | 了解 conductor 整体结构时 |
| `product.md` | 产品指南核心——产品目标、原则和边界 | 需要产品决策依据时 |
| `product-guidelines.md` | 扩展产品指南——详细产品规范和用户需求 | 深入了解产品要求时 |
| `tech-stack.md` | 技术选型决策——语言、框架、工具链选择及理由 | 技术选型决策时的权威参考 |
| `workflow.md` | 工作流定义——开发、测试、部署的标准工作流程 | 了解标准工作流程时 |
| `tracks.md` | 工作轨道总览——所有活跃工作轨道的索引 | 了解当前工作方向和优先级时 |
| `tracks/` | 单独轨道定义目录——每个工作轨道的详细规范 | 查看或定义具体工作轨道时 |
| `arena/` | Arena 历史兼容入口——保留旧导入路径，真实实现已迁至 `organs/D_Execution/organs/arena_harness.py` | 维护历史导入兼容或定位迁移归属时 |
| `code_styleguides/` | 代码风格指南（`python.md` 等） | 查阅语言特定编码规范时 |
| `setup_state.json` | 系统设置状态持久化 | 读取或更新系统初始化状态时 |


## 🏗️ Domain: config
*Source: [config/AGENTS.md](../config/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `templates/` | 配置模板（版本受控）| 新增配置项 / 查阅配置结构 |
| `env/` | 环境特定配置（**不入库**）| 本地 / 部署环境配置 |
| `schemas/` | JSON/YAML 校验模式 | 验证配置合法性 / 新增配置项时同步更新 |
| `roles/` | 角色定义文件（Markdown/YAML）— 原 `roles/` 根目录 P9 迁入 | 新增角色 / 修改现有角色约束 |
| `plugins/` | 插件实现示例（`docs/archive/legacy_20260428/examples/calculator/`, `docs/archive/legacy_20260428/examples/file_reader/`）— 原 `plugins/` 根目录 P9 迁入 | 新增插件示例 / 调试插件加载 |
| `cluster/` | 集群/多实例配置（`multi-instance.yaml`, `instances/`）— 原 `conf/` 目录合并至此 | 多实例部署配置 |
| `README.md` | 目录说明 | 配置使用入门 |


## 🏗️ Domain: data
*Source: [data/AGENTS.md](../data/AGENTS.md)*

| 路径 | 职责 |
|---|---|
| `data/genome/` | 蒸馏/基因化产物快照（可追溯、可复核） |
| `data/personal_ingest/` | 个人摄取流水线运行数据与验证输出 |
| `data/scenario2/` | scenario2 管线输出与审议报告 |
| `data/planning_results/` | 规划任务运行结果（运行期产物） |


## 🏗️ Domain: demos
*Source: [demos/AGENTS.md](../demos/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `01-quickstart/` | 系统启动、基础 CLI、第一个任务 | 新用户入门 / 验证环境 |
| `02-core-scenarios/` | Agent 生命周期、核心场景集 | 核心功能演示 |
| `03-advanced/` | 高级功能集 | 复杂功能演示 |
| `04-integration/` | 集成场景集 | 跨系统集成演示 |
| `05-benchmark/` | 性能基准演示 | 性能特性展示 |
| `06-business-scenarios/` | 业务场景（真实实现）| 商业化场景演示 |
| `07-industry-solutions/` | 行业解决方案集 | 垂直行业演示 |
| `08-troubleshooting/` | 故障排查场景集 | 调试 / 问题诊断演示 |
| `09-integrations/` | 外部集成方案集 | 第三方集成演示 |
| `10-enterprise-solutions/` | 企业解决方案集 | 大型企业场景 |
| `11-startup-solutions/` | 初创企业解决方案集 | 轻量级场景 |
| `12-research-solutions/` | 研究解决方案集 | 学术 / 研究场景 |
| `13-government-solutions/` | 政府解决方案集 | 政务场景 |
| `14-education-solutions/` | 教育解决方案集 | 教育场景 |


## 🏗️ Domain: examples
*Source: [demos/examples/AGENTS.md](../demos/examples/AGENTS.md)*

| 文件 | 用途 | 说明 |
|------|------|------|
| `activation_demo.py` | 激活演示 | 系统激活流程 |
| `cli_mock_hello_world.py` | CLI 模拟演示 | Hello World 示例 |
| `committee_flow_demo.py` | 委员会流程演示 | 治理流程 |
| `feedback_loop_demo.py` | 反馈循环演示 | 反馈机制 |
| `governance_cockpit_manifest_consumer.py` | Governance Cockpit manifest consumer | 读取 cockpit demo bundle 的 `manifest.json` 并输出站点摘要 |


## 🏗️ Domain: experiments
*Source: [demos/experiments/AGENTS.md](../demos/experiments/AGENTS.md)*

| 文件 | 用途 | 说明 |
|------|------|------|
| `attack_recursion_bomb.py` | 递归炸弹攻击测试 | 安全测试 |
| `spontaneous_refactoring.py` | 自发重构实验 | 自动化重构 |
| `test_ego_engine.py` | Ego 引擎测试 | 引擎功能验证 |


## 🏗️ Domain: tools
*Source: [demos/tools/AGENTS.md](../demos/tools/AGENTS.md)*

| 文件 | 用途 | 何时使用 |
|------|------|---------|
| `run_all_demos.py` | 运行所有 demo | CI 验证或完整演示 |
| `run_phase4_demo.py` | Phase 4 演示 | 展示 Phase 4 功能 |
| `bootstrap.py` | 共享导入辅助 | 被其他 demo 导入 |
| `bos_demo.py` | B-OS 主演示 | 主要功能演示 |
| `governance_cockpit_demo_flow.py` | Governance cockpit flow runner | 把 bundle/manifest 串成一条可直接运行的 demo 流 |
| `governance_cockpit_demo_runner.py` | Governance cockpit demo runner | 一把产出 consumer overview + JSON + HTML summary |
| `run_all_demos.py` | 全量 demo runner | 现在包含 governance cockpit 内置验证 step |
| `DEMO_PACKAGE.md` | Demo 包说明 | 了解 demo 结构 |


## 🏗️ Domain: deployment
*Source: [deployment/AGENTS.md](../deployment/AGENTS.md)*


## 🏗️ Domain: 03-api
*Source: [docs/02-developers/03-api/AGENTS.md](../docs/02-developers/03-api/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `00-api-versioning-policy.md` | API 版本策略 | 版本管理 |
| `60-bos-capabilities-catalog.md` | 能力目录 | BOS 能力 |
| `60-openapi-guide.md` | OpenAPI 指南 | API 规范 |
| `61-nks-api-reference.md` | NKS API | NKS 接口 |
| `62-worker-pool-scaling-guide.md` | Worker 扩缩容 | 扩缩容指南 |
| `63-llm-provider-integration.md` | LLM 集成 | LLM 接口 |
| `64-tool-registry-and-tool-calling.md` | 工具注册 | 工具调用 |
| `65-monitoring-and-observability.md` | 监控可观测 | 监控 API |
| `66-mcp-resources-and-prompts.md` | MCP 资源 | MCP 接口 |
| `67-memory-api-reference.md` | Memory API | 内存接口 |
| `cognitive-functions.md` | 认知功能 | 功能接口 |
| `reputation-system.md` | 信誉系统 | 信誉接口 |
| `openapi.yaml` | OpenAPI 定义 | 规范文件 |


## 🏗️ Domain: 50-reference
*Source: [docs/50-reference/AGENTS.md](../docs/50-reference/AGENTS.md)*


## 🏗️ Domain: 90-internal
*Source: [docs/90-internal/AGENTS.md](../docs/90-internal/AGENTS.md)*


## 🏗️ Domain: 01-reports
*Source: [docs/99-internal/01-reports/AGENTS.md](../docs/99-internal/01-reports/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 综合分析总入口 | 首次进入 analysis 目录 |
| `executive-summary.md` | 执行摘要 | 快速了解 |
| `01-technical-architecture.md` | 技术架构 | 架构分析 |
| `02-business-value.md` | 业务价值 | 价值评估 |
| `03-operational-efficiency.md` | 运营效率 | 效率分析 |
| `04-future-evolution.md` | 未来演进 | 演进规划 |
| `05-risk-assessment.md` | 风险评估 | 风险分析 |
| `06-opportunity-identification.md` | 机会识别 | 机会分析 |


## 🏗️ Domain: 02-plans
*Source: [docs/99-internal/02-plans/AGENTS.md](../docs/99-internal/02-plans/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 计划目录入口 | 需要总览计划文件时 |
| `m1-m2-execution-plan.md` | M1/M2 执行计划快照 | 回看架构治理计划初稿时 |
| `product-strategy-v11.md` | 战略研讨与演进路线图 | 讨论中长期方向时 |
| `week2-completion-report.md` | Week 2 阶段完成报告 | 核对第二周交付物时 |
| `digital-twin-evolution-roadmap.md` | 已完成路线图记录 | 查验已落地里程碑时 |
| `2026-04-27-module-maturity-uplift-plan.md` | 当前模块成熟度提升路线图 | 规划文档迭代、风险修复和各 D-domain 成熟度提升时 |


## 🏗️ Domain: 04-archive
*Source: [docs/99-internal/04-archive/AGENTS.md](../docs/99-internal/04-archive/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 知识域入口 | 需要快速总览时 |
| `design.md` | 设计文档 | 知识设计 |
| `quickstart.md` | 快速开始 | 知识库入门 |


## 🏗️ Domain: docs
*Source: [docs/AGENTS.md](../docs/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `00-overview/` | 产品概览、入门、术语 | 新用户首次访问 |
| `01-users/` | 用户入门、教程、常见问题 | 用户学习与上手 |
| `02-developers/` | 开发者指南、API 与贡献说明 | 开发与扩展 |
| `03-operations/` | 当前运维入口、监控与操作路由 | Operator / SRE 当前路径 |
| `04-deploy/` | 部署指南、环境配置 | 生产部署 |
| `04-releases/` | 发布说明、变更记录 | 了解版本变化 |
| `05-agents/` | Agent 框架与操作文档 | Agent 开发与协作 |
| `10-strategy/` | 策略、规划、路线图 | 了解发展方向 |
| `20-architecture/` | 架构设计、RFC、蓝图 | 理解系统设计 |
| `25-implementation/` | 实施、开发、里程碑 | 开发参考 |
| `30-user-guides/` | 用户手册、指南 | 日常使用 |
| `40-operations/` | 历史兼容运维路径 | 旧 public path / compatibility redirect |
| `50-reference/` | 参考文档、标准 | 查阅规范 |
| `60-api/` | API 参考、OpenAPI | 接口对接 |
| `70-community/` | 社区资源、参与指南 | 社区协作 |
| `90-internal/` | 内部文档、审计、报告 | 内部参考 |
| `99-internal/` | 内部归档、报告和完成计划 | 历史上下文 |
| `adr/` | 架构决策记录 | 查找 ADR |
| `archive/` | 历史归档、迁移快照 | 追溯历史上下文 |
| `beta/` | Beta 阶段材料 | Beta 参考 |
| `CODEMAPS/` | 代码地图与导航 | 快速定位实现 |
| `knowledge/` | 知识资产与长期参考 | 查找知识沉淀 |
| `plans/` | 计划、路线图 | 未来规划 |
| `reports/` | 报告集合 | 查找报告 |
| `research/` | 研究、分析、评估 | 深入了解市场和技术 |
| `superpowers/` | Superpowers 工作流资料 | Agent 工作流参考 |


## 🏗️ Domain: monitoring
*Source: [monitoring/AGENTS.md](../monitoring/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `prometheus/` | Prometheus 告警规则配置（`*.yml`） | 调整告警阈值 / 新增告警 |
| `grafana/` | Grafana 仪表盘 JSON | 改/加面板 |


## 🏗️ Domain: nucleus
*Source: [nucleus/AGENTS.md](../nucleus/AGENTS.md)*

| 路径 | 层 | 职责 |
|------|----|------|
| `Z-Spore/` | L0 | 基础接口与协议（`Z-Spore/interfaces/`） |
| `Z-Microkernel/` | L1 | 微内核服务、facades、路由协议、daemon 基础设施 |
| `Z-Core/` | L0 | 核心工具（**RFC + @Prime 才能改**） |
| `Z-Genesis/` | L0 | 创世种子 / primordial seed |


## 🏗️ Domain: Z-Core
*Source: [nucleus/Z-Core/AGENTS.md](../nucleus/Z-Core/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `L0-Genome/` | 基因组公理层：20+ 不可变基础规则（微内核分形公理、膜协议、认知 CPU 等）| 查阅系统底层公理；**极少修改，需最高权限** |
| `L1-Intent/` | 意图层：战略意图、`HIVE_WISDOM.md`、`COMPUTE_FRAMEWORK.md`、`rules/` | 查阅系统演化方向与长期目标 |
| `L2-Law/` | 法律层：跨域宪法、治理协议、RFC 管道（`rfc_pipeline.py`）、`rules/` | 查阅/提交治理规则；RFC 修改走 `rfc_pipeline.py` 流程 |
| `L2_Law` → `L2-Law` | Python-importable 符号链接 | `from nucleus.Z_Core.L2_Law import ...` |
| `ACT-env.yaml` | 环境激活配置：层级定义、Chakra 映射、服务端口、资源配额 | 查阅系统环境常量；修改前须充分评估全局影响 |
| `README.md` | Z-Core 门户文档 | 了解 Z-Core 架构与访问控制 |


## 🏗️ Domain: L0-Genome
*Source: nucleus/Z-Core/L0-Genome/AGENTS.md*

| 分类前缀 | 含义 | 文件数 | 描述 |
|----------|------|--------|------|
| `AX01` | 公理（Axiom） | 13 | 核心系统公理（01-17，含缺号）|
| `GN01` | 创世（Genesis） | 3 | 分化协议、创世、噬菌体协议 |
| `LG01` | 逻辑（Logic） | 1 | 元规则 |
| `ON01` | 本体（Ontology） | 1 | 存在本体论 |
| `PH01` | 哲学（Philosophy） | 2 | 世界观、伦理 |
| `PT01` | 协议（Protocol） | 1 | 变异协议 |
| `ST01` | 标准（Standard） | 5 | 架构/膜/LLM接口/原型/命名规范 |


## 🏗️ Domain: L1-Intent
*Source: [nucleus/Z-Core/L1-Intent/AGENTS.md](../nucleus/Z-Core/L1-Intent/AGENTS.md)*

| 文件/目录 | 用途 | 何时读写 |
|----------|------|----------|
| `COMPUTE_FRAMEWORK.md` | 认知计算框架：意图 → 任务的推导模型 | 修改计算范式时 |
| `HIVE_WISDOM.md` | 蜂巢智慧：多智能体集体决策协议 | 修改多 Agent 协调规则时 |
| `rules/` | 意图推理规则集（Prolog-like 规则文件）| 新增/修改意图识别规则 |
| `README.md` | 层介绍和使用说明 | 层级变更时同步更新 |


## 🏗️ Domain: L2-Law
*Source: [nucleus/Z-Core/L2-Law/AGENTS.md](../nucleus/Z-Core/L2-Law/AGENTS.md)*

| 文件/目录 | 用途 | 何时操作 |
|----------|------|----------|
| `rfc_pipeline.py` | RFC 审批流程引擎 | 提交规则变更 RFC 时调用 |
| `rules/` | 治理规则集 | 查阅/新增规则时进入 |
| `rules/LAW_REDIRECTION_NOTICE.md` | 规则重定向记录 | 规则迁移时更新 |
| `README.md` | 层级介绍 | 文档更新时 |


## 🏗️ Domain: Z-Extension
*Source: [nucleus/Z-Extension/AGENTS.md](../nucleus/Z-Extension/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `interfaces/extension_interface.py` | Extension 通用接口 | 扩展机制契约 |
| `interfaces/plugin_base.py` | 插件运行时基类契约 | 插件协议 |


## 🏗️ Domain: Z-Gateway
*Source: [nucleus/Z-Gateway/AGENTS.md](../nucleus/Z-Gateway/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `interfaces/federation_protocol.py` | 联邦协议契约 | P2P / 节点间协议变更 |


## 🏗️ Domain: Z-Genesis
*Source: [nucleus/Z-Genesis/AGENTS.md](../nucleus/Z-Genesis/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `interfaces/evolution_engine.py` | 演化引擎契约 | 改 API 协议 |
| `engine/evolution_engine_impl.py` | 演化引擎实现 | 改主循环 |
| `engine/fitness_evaluator.py` | 适应度评估 | 改评分逻辑 |
| `engine/mutation_registry.py` | 变异注册表 | 注册新变异类型 |


## 🏗️ Domain: Z-Microkernel
*Source: [nucleus/Z-Microkernel/AGENTS.md](../nucleus/Z-Microkernel/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `engine/metrics_oracle.py` | 系统指标先知：对接 D-Immunity 审计账本提供真实健康分 | 修改指标统计逻辑 |
| `engine/health_trigger.py` | 健康阈值触发器：监控评分并在劣化时发起自愈信号 | 修改报警阈值 (默认 0.8) |
| `engine/self_healer.py` | 自愈协调器：联动 D-Genesis (策略) 与 D-Logos (执行) | 修改自动化修复链路 |
| `organs/uri_router.py` | URI 路由器核心：支持 action 级路由与 P2P 广播 | 添加新路由、修改分发策略 |
| `mesh/` | 分布式 Mesh：含 Kademlia DHT 实现 (`D-Gateway` 同步) | 修改 P2P 发现算法 |


## 🏗️ Domain: bos_daemon
*Source: [nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md](../nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `__init__.py` | 导出 `BosDaemon` 和 `metrics` 单例 | 需要导入守护进程顶层 API 时 |
| `main.py` | 健康/就绪/指标 HTTP 端点（stdlib only，无 FastAPI），`BosDaemon` 主循环，`metrics` 单例 | 添加健康端点、修改心跳逻辑、访问 metrics 计数器时 |
| `api.py` | FastAPI RPC 层，监听 `BOS_API_PORT=7420`，lifespan-based 启动，lazy-import nucleus | 添加新 RPC 端点、修改 CLI 可调用操作时 |
| `swarm.py` | Swarm 工作者引导，`SwarmLifecycleManager`，被动工作者池 | 修改 swarm 生命周期、worker 孵化策略时 |


## 🏗️ Domain: Z-Spore
*Source: [nucleus/Z-Spore/AGENTS.md](../nucleus/Z-Spore/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `dna/` | 公理层：20+ 核心基因，定义系统存在论与运行规则（`R0-ACT-SYS-*` 命名） | 查阅/修改 DNA 规则；修改需沙盒验证（`mutation_validator.py`） |
| `archetypes/` | 原型层：100+ 文明蓝图（Genes, Cells, Organs, Subsystems, Life, Consciousness）| 添加新 Archetype；由 `ArchetypeDistiller` 自动从运行时萃取 |
| `engine/` | 动力层：34 个核心 Python 模块（6 类：core, workers, adapters, telemetry, services, utils）| 修改 Agent 行为、LLM 适配、遥测指标、任务管理、工具函数 |
| `init/` | 底座层：`BaseMembrane`（物理沙盒）、`Bootloader`、`genesis.py`（系统创世）| 修改沙盒约束、系统初始化序列 |
| `membrane/` | 膜层：`MembraneValidator`, `TriggerEngine`, `AuditLogger` | 修改膜协议实现、触发器逻辑、审计记录 |
| `bootstrap.py` | 萌发点：系统创世的**唯一物理入口** | 修改系统启动序列（高风险，需沙盒验证）|
| `gene_stitcher.py` | 基因缝合器：MEMRL Q 策略 → RFC 自治进化管道桥接器 | 修改自动演化策略 |
| `README.md` | Z-Spore 完整门户文档 | 了解 Z-Spore 架构与各子系统 |


## 🏗️ Domain: contracts
*Source: [nucleus/Z-Spore/interfaces/contracts/AGENTS.md](../nucleus/Z-Spore/interfaces/contracts/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `storage.py` | `StorageContract` Protocol — 标准 `record / list / get` 接口，所有存储器官必须满足 | 定义新的存储接口、修改记录结构 |
| `governance.py` | `GovernanceContract` — ADR 状态枚举、转换映射、`SQLiteADRStorage`、`CognitiveLoop`、`CommitteeFactory` | 修改治理逻辑、ADR 工作流 |
| `monitoring.py` | `MonitoringContract` — `SLORecorder`、`AlertRouter`、`MetricStats`、`RLTrainingHistory` | 修改监控指标、SLO 跟踪 |
| `control_plane_events.py` | `ControlPlaneEventContract` — 统一事件信封、关联键、兼容别名 | 定义跨域事件/追踪契约 |
| `control_plane_messaging.py` | `ControlPlaneMessagingContract` — inbox/outbox/retry/dead-letter 最小耐久语义 | 定义耐久消息与失败处理契约 |
| `control_plane_work_items.py` | `ControlPlaneWorkItemContract` — WorkItem/Deliverable/Decision/Verification/Remediation 证据链 | 定义任务闭环与治理证据结构 |
| `control_plane_roles.py` | `ControlPlaneRoleContract` — RoleProfile/Capability/RuntimeState/Policy | 定义角色运行时与策略契约 |


## 🏗️ Domain: contracts
*Source: [nucleus/interfaces/contracts/AGENTS.md](../nucleus/interfaces/contracts/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `storage.py` | `StorageContract` Protocol — 标准 `record / list / get` 接口，所有存储器官必须满足 | 定义新的存储接口、修改记录结构 |
| `governance.py` | `GovernanceContract` — ADR 状态枚举、转换映射、`SQLiteADRStorage`、`CognitiveLoop`、`CommitteeFactory` | 修改治理逻辑、ADR 工作流 |
| `monitoring.py` | `MonitoringContract` — `SLORecorder`、`AlertRouter`、`MetricStats`、`RLTrainingHistory` | 修改监控指标、SLO 跟踪 |
| `control_plane_events.py` | `ControlPlaneEventContract` — 统一事件信封、关联键、兼容别名 | 定义跨域事件/追踪契约 |
| `control_plane_messaging.py` | `ControlPlaneMessagingContract` — inbox/outbox/retry/dead-letter 最小耐久语义 | 定义耐久消息与失败处理契约 |
| `control_plane_work_items.py` | `ControlPlaneWorkItemContract` — WorkItem/Deliverable/Decision/Verification/Remediation 证据链 | 定义任务闭环与治理证据结构 |
| `control_plane_roles.py` | `ControlPlaneRoleContract` — RoleProfile/Capability/RuntimeState/Policy | 定义角色运行时与策略契约 |


## 🏗️ Domain: organs
*Source: [organs/AGENTS.md](../organs/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `D-Gateway/` | API 网关、认证、联邦路由、WebSocket | 修改 HTTP 端点、OAuth2/JWT 逻辑、限流、跨节点路由 |
| `D-Memory/` | 知识图谱、NKS、向量存储、会话状态 | 修改知识存储、嵌入引擎、角色记忆、事实图 |
| `D-Logos/` | 文档治理、规则编译、内容生成 | 修改文档验证规则、管道步骤、DocType 枚举、对齐检查 |
| `D-Execution/` | 任务执行、Agent 编排、原子状态管理 | 修改 Agent 生命周期、任务调度、意图处理、工作流引擎 |
| `D-Immunity/` | 安全审计、RBAC、权限管理 | 修改安全策略、角色权限、审计日志 |
| `D-Genesis/` | 系统启动、初始化流程 | 修改启动序列、初始化逻辑 |
| `D-Economy/` | 资源管理、代谢调度 | 修改资源预算、能量分配、代谢锁 |
| `D-Excretion/` | 日志、清理、输出管理 | 修改日志管道、输出清洗、清理任务 |
| `D-Governance/` | 元治理能力域：委员会、执行策略、思考路径、协作协议、工作流 | 修改开发周期治理、委员会决策、阶段计划、协作机制 |
| `D-Continuity/` | **🆕 连续性域**（从 D-Execution 拆分）| 会话存储、同步、迁移、冲突解决 |
| `D-Harness/` | **🆕 测试框架域**（从 D-Execution 拆分）| Arena、验证、快照、结晶化 |
| `D-Extension/` | **🆕 扩展域**（从 D-Execution 拆分）| 扩展管理、插件系统、适配器 |
| `D-Test/` | 测试专用域 | 查看测试工具、测试夹具 |
| `cognitive_bus.py` | 跨域认知消息总线 | 修改域间消息路由 |
| `cognitive_gateway.py` | 认知网关协调器 | 修改域间协调逻辑 |
| `capability_registry.py` | 能力注册表 | 修改能力发现与注册 |
| `synapse_hub.py` | 突触连接枢纽 | 修改 LLM 连接适配 |
| `execution_coordinator.py` | 执行协调器（根层） | 修改高层执行协调 |
| `health_check.py` | 系统健康检查 | 修改健康探测逻辑 |


## 🏗️ Domain: D_Cloud
*Source: [organs/D_Cloud/AGENTS.md](../organs/D_Cloud/AGENTS.md)*


## 🏗️ Domain: D_Continuity
*Source: [organs/D_Continuity/AGENTS.md](../organs/D_Continuity/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `session/` | 会话管理 | 会话存储、同步、队列 |
| `continuity/` | 连续性逻辑 | 迁移、冲突、交接 |
| `state/` | 状态管理 | 原子状态、状态机 |


## 🏗️ Domain: D_Economy
*Source: [organs/D_Economy/AGENTS.md](../organs/D_Economy/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `metabolism.py` | 代谢核心，执行 EU 扣税和充值的主要逻辑 | 任何 EU 扣费或充值操作时 |
| `energy_ledger.py` | EU 账本，SQLite 持久化存储，原子事务 | 查询余额、记录交易流水时 |
| `energy_optimizer.py` | 能量优化器，最小化操作 EU 消耗 | 选择最节能的操作路径时 |
| `energy_distributor.py` | 能量分发器，向多个 Agents 分发 EU | 批量充值或奖励分发时 |
| `eu_monitor.py` | EU 使用监控，检测异常消耗模式 | 实时监控各 Agent 能量使用率时 |
| `nectar_engine.py` | Nectar 奖励引擎，计算和发放奖励 EU | Agent 完成高价值任务后发放奖励时 |
| `reward_engine.py` | 通用奖励引擎，管理信誉与奖励政策 | 更新 Agent 信誉分、发放奖励时 |
| `economic_governor.py` | 经济治理器，执行系统级经济政策 | 触发代谢降级、应急借贷等系统政策时 |
| `metabolic_watchdog.py` | 代谢看门狗，监控异常代谢状态 | 检测代谢健康，触发告警时 |
| `metabolic_models.py` | 代谢数据模型（事务记录、账单格式） | 序列化/反序列化 EU 交易记录时 |
| `quality_judge.py` | 质量评判器，评估操作结果质量（0.0–1.0） | `process_experience()` 计算效用值时 |
| `economy_synapse_adapter.py` | 经济突触适配器，连接 Economy 与外部系统 | 与外部计费系统或监控系统集成时 |
| `sync_usage_to_eu.py` | 将外部资源使用量同步为 EU 消耗 | 对接 LLM API 调用量等外部计量时 |
| `main_controller.py` | 域控制器，对外统一 RPC 入口 | 从外部域调用经济服务时 |
| `models/` | 域数据模型定义 | 序列化经济实体时 |
| `services/` | 服务层（高阶业务编排） | 对外提供经济服务 API 时 |
| `organs/adapters/` | 外部系统适配器（预留扩展） | 集成外部计费/结算系统时 |
| `organs/core/` | 核心逻辑（预留扩展） | 下沉核心经济算法时 |
| `data/` | 静态配置（`eu_cost_table.json` 操作成本表） | 加载各操作类型的 EU 成本规则时 |
| `rules/` | 域特定规则（代谢降级触发条件、借贷政策） | 应用经济边界规则时 |


## 🏗️ Domain: D_Excretion
*Source: [organs/D_Excretion/AGENTS.md](../organs/D_Excretion/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `archive_manager.py` | 归档管理器，将过期数据 gzip 压缩到冷存储 | 数据超过保留期（默认 7 天）时触发归档 |
| `garbage_collector.py` | 垃圾回收器，清理 tmp/、cache/、analysis/analysis/logs/、quarantine/ | 目录大小超过阈值时触发 GC |
| `lysosome.py` | 溶酶体，系统内核级资源消化和降解 | 系统需要主动降解无用资源时 |
| `lysosome_protocol.py` | 溶酶体协议，定义降解规则和接口规范 | 实现自定义资源降解策略时 |
| `knowledge_distiller.py` | 知识蒸馏器，从历史数据提炼有价值知识 | 定期从归档数据中提取优质知识时 |
| `distiller_daemon.py` | 蒸馏后台守护进程，持续运行知识蒸馏任务 | 启动/停止持续蒸馏服务时 |
| `models/` | 域数据模型（归档记录、GC 报告、蒸馏结果） | 序列化排泄域操作记录时 |
| `services/` | 服务层（高阶业务编排） | 对外提供清理/归档服务 API 时 |
| `organs/adapters/` | 外部系统适配器（预留扩展） | 集成外部存储或知识库时 |
| `organs/core/` | 核心逻辑（预留扩展） | 下沉核心清理算法时 |
| `data/` | 静态配置（保留策略、GC 阈值、蒸馏价值阈值） | 加载清理策略配置时 |
| `rules/` | 域特定规则（保留规则、知识筛选条件） | 自定义数据生命周期规则时 |


## 🏗️ Domain: D_Execution
*Source: [organs/D_Execution/AGENTS.md](../organs/D_Execution/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organs/agent_orchestrator.py` | Agent 编排器接口与入口 | 修改 Agent 调度逻辑 |
| `organs/agent_orchestrator_impl.py` | Agent 编排器实现 | 修改编排实现细节 |
| ~~`organs/atomic_state_manager.py`~~ | ~~已迁移至 D-Continuity~~ | 参见 `organs/D-Continuity/organs/state/` |
| `organs/intent_digestor.py` | 意图消化器（NLP → 结构化任务） | 修改意图解析逻辑 |
| `organs/intent_particle.py` | 意图粒子数据结构 | 修改意图数据模型 |
| `organs/task_manager.py` | 任务生命周期管理 | 修改任务创建/销毁 |
| `organs/task_context.py` | 任务上下文封装 | 修改任务上下文传递 |
| `organs/execution_coordinator.py` | 执行协调器 | 修改执行级协调逻辑 |
| `organs/execution_scheduler.py` | 执行调度器 | 修改任务调度策略 |
| `organs/workflow_engine_v4.py` | 工作流引擎 v4 | 修改工作流定义与执行 |
| `organs/arbitrator.py` | 仲裁器（冲突解决） | 修改 Agent 冲突仲裁 |
| `organs/base_synapse.py` | 基础突触（LLM 连接基类） | 修改 LLM 调用基础设施 |
| `organs/capability_matcher.py` | 能力匹配器 | 修改能力发现与匹配 |
| `organs/semantic_orchestrator.py` | 语义编排器 | 修改语义驱动的任务编排 |
| `organs/semantic_matcher.py` | 语义匹配器 | 修改语义相似度匹配 |
| `organs/semantic_index.py` | 语义索引 | 修改语义检索索引 |
| `organs/mapping_engine.py` | 映射引擎 | 修改能力↔任务映射 |
| `organs/llm_provider.py` | LLM 提供商适配 | 修改 LLM 后端切换逻辑 |
| ~~`organs/model_validator.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/validation/` |
| `organs/perception_manager.py` | 感知管理器 | 修改环境感知逻辑 |
| `organs/knowledge_extractor.py` | 知识提取器 | 修改执行过程知识抽取 |
| ~~`organs/crystallization_engine.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/validation/` |
| ~~`organs/transfer_orchestrator.py`~~ | ~~已迁移至 D-Continuity~~ | 参见 `organs/D-Continuity/organs/continuity/` |
| `organs/message_janitor.py` | 消息清洁器 | 修改消息队列清理 |
| `organs/distributed_message_janitor.py` | 分布式消息清洁器 | 修改分布式清理 |
| `organs/universal_worker.py` | 通用工作节点 | 修改工作节点实现 |
| `organs/worker_abstraction.py` | 工作节点抽象 | 修改工作节点基类 |
| `organs/worker_node.py` | 工作节点实现 | 修改具体工作节点 |
| `organs/worker_registry.py` | 工作节点注册表 | 修改节点注册/发现 |
| ~~`organs/voice_session_particle_queue.py`~~ | ~~已迁移至 D-Continuity~~ | 参见 `organs/D-Continuity/organs/session/` |
| `organs/worker_profile.py` | 工作节点画像 | 修改节点能力描述 |
| `organs/swarm_lifecycle_manager.py` | Swarm 生命周期管理器 | 修改多 Agent 群体管理 |
| ~~`organs/snapshot_manager.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/snapshot/` |
| `organs/structural_merger.py` | 结构合并器 | 修改结构化输出合并 |
| `organs/sub_agent_runner.py` | 子智能体运行器 | 修改子任务并行分发、最小权限上下文传递 |
| `organs/synthesis_engine.py` | 结果合成引擎 | 修改多 agent / sub-agent 结果合成逻辑 |
| `organs/output_reshaper.py` | 输出格式重塑器 | 修改执行结果格式化 |
| `organs/metabolic_monitor.py` | 代谢监控器，管理进程隔离盾 (Cgroups/Nice) | 修改资源消耗监控与物理隔离逻辑时 |
| `organs/nks_task_planner.py` | NKS 任务规划器 | 修改基于知识图的任务规划 |
| `organs/main_controller.py` | 域主控制器 | 修改域级生命周期 |
| `organs/workspace_manager.py` | 工作空间管理器 | 修改工作空间创建/隔离 |
| `organs/workspace_sandbox.py` | 工作空间沙箱 | 修改沙箱隔离策略 |
| `organs/uri_router.py` | URI 路由器 | 修改资源 URI 路由 |
| `organs/init_task_db.py` | 任务数据库初始化 | 修改任务 DB Schema |
| ~~`organs/harness_config.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/core/` |
| ~~`organs/harness_controller.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/core/` |
| ~~`organs/harness_logger.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/core/` |
| ~~`organs/harness_metrics.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/core/` |
| ~~`organs/arena_harness.py`~~ | ~~已迁移至 D-Harness~~ | 参见 `organs/D-Harness/organs/arena/` |
| `organs/synapse_anthropic.py` | Anthropic Claude 突触 | 修改 Claude API 集成 |
| `organs/synapse_github.py` | GitHub 突触 | 修改 GitHub API 集成 |
| `organs/synapse_ollama.py` | Ollama 突触 | 修改本地 LLM 集成 |
| `organs/github_api_client.py` | GitHub API 客户端 | 修改 GitHub REST 调用 |
| `organs/npm_api_client.py` | npm API 客户端 | 修改 npm 包查询 |
| `organs/pypi_api_client.py` | PyPI API 客户端 | 修改 PyPI 包查询 |
| `organs/ils_engine.py` | ILS 引擎（增量学习系统） | 修改增量学习逻辑 |
| `organs/ils_plugins.py` | ILS 插件 | 修改 ILS 插件 |
| `organs/ils_types.py` | ILS 类型定义 | 修改 ILS 数据结构 |
| `organs/ils_defaults.py` | ILS 默认配置 | 修改 ILS 默认参数 |
| `organs/skill_extractor.py` | 技能提取器 | 修改 Agent 技能识别 |
| `organs/communication/` | 通信模块（消息代理、角色消息） | 修改 Agent 间通信协议 |
| `organs/adapters/` | 外部适配器层 | 修改适配器实现 |
| `organs/engine/` | 引擎核心组件 | 修改引擎内部逻辑 |
| `organs/core/` | 核心抽象 | 修改基础协议 |
| `organs/symphony/` | Symphony 多 Agent 协作框架 | 修改 Agent 协作模式 |
| `organs/mapping/` | 映射配置 | 修改映射规则 |
| `organs/models/` | 数据模型 | 修改模型定义 |
| `organs/services/` | 服务层 | 修改服务封装 |
| `organs/utils/` | 工具函数 | 修改工具函数 |
| `data/` | 域数据文件 | 读取/修改域级数据 |
| `rules/` | 域规则文件 | 修改域级规则 |
| `migrations/` | 数据库迁移脚本 | 执行/修改 Schema 迁移 |


## 🏗️ Domain: interfaces
*Source: [organs/D_Execution/interfaces/AGENTS.md](../organs/D_Execution/interfaces/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `interfaces/` | CLI 适配器接口定义 | 定义新的外部 Agent 接口契约 |
| `organs/engine/` | 执行引擎核心 | 修改任务调度、Agent 生命周期 |
| `organs/adapters/` | 外部适配器实现 | 实现具体的 CLI 适配器 |


## 🏗️ Domain: organs
*Source: [organs/D_Execution/organs/AGENTS.md](../organs/D_Execution/organs/AGENTS.md)*

| 任务类型 | 目标文件/目录 | 说明 |
|----------|--------------|------|
| 工作流执行逻辑 | `engine/` | `workflow_engine_v4.py` 是主引擎 |
| 智能体编排 | `agent_orchestrator.py` / `agent_orchestrator_impl.py` | 编排器入口 + 实现分离 |
| 任务调度 | `execution_scheduler.py`, `execution_coordinator.py` | 调度 vs 协调 |
| 意图处理 | `intent_digestor.py`, `intent_particle.py` | 意图解析链 |
| LLM 调用 | `synapse_anthropic.py`, `synapse_ollama.py`, `core/` | Synapse 是 LLM 适配层 |
| 工作节点 | `worker_node.py`, `universal_worker.py`, `worker_abstraction.py` | 节点层级：abstraction > worker_node > universal |
| Voice 粒子 handoff | `voice_session_particle_queue.py`, `worker_dispatcher.py` | 修改 voice → execution 会话级 handoff 队列与派发 |
| 工作节点注册 | `worker_registry.py`, `worker_profile.py` | 注册表 + 档案 |
| 能力匹配 | `capability_matcher.py`, `capability_registry.py` | 匹配 vs 注册 |
| 状态管理 | `atomic_state_manager.py`, `snapshot_manager.py` | 原子状态 + 快照 |
| 任务数据库 | `init_task_db.py`, `task_manager.py`, `task_context.py` | DB 初始化 → 管理 → 上下文 |
| 语义处理 | `semantic_index.py`, `semantic_matcher.py`, `semantic_orchestrator.py` | 索引 → 匹配 → 编排 |
| 感知层 | `perception_manager.py` | 环境感知入口 |
| 代谢监控 | `metabolic_monitor.py` | 系统健康指标与物理进程隔离 (Cgroups) |
| 输出整形 | `output_reshaper.py` | 统一输出格式 |
| 消息清理 | `message_janitor.py`, `distributed_message_janitor.py` | 本地 + 分布式 |
| 蜂群生命周期 | `swarm_lifecycle_manager.py` | 多节点集群管理 |
| Harness 测试 | `harness_*.py` (4个文件) | 测试线束：config/controller/logger/metrics |
| ILS 集成 | `ils_engine.py`, `ils_plugins.py`, `ils_types.py`, `ils_defaults.py` | ILS = Integrated Logging System |
| GitHub API | `github_api_client.py` | GitHub 集成 |
| NPM/PyPI API | `npm_api_client.py`, `pypi_api_client.py` | 包管理器 API |
| URI 路由 | `uri_router.py` | BOS-URI 内部路由 |
| 技能提取 | `skill_extractor.py` | 从文档提取技能声明 |
| 知识提取 | `knowledge_extractor.py` | 知识图谱提取 |
| 结晶引擎 | `crystallization_engine.py` | 经验固化 |
| 工作区管理 | `workspace_manager.py`, `workspace_sandbox.py` | 工作区 + 沙盒隔离 |
| 传输编排 | `transfer_orchestrator.py` | 跨域数据传输 |


## 🏗️ Domain: D_Extension
*Source: [organs/D_Extension/AGENTS.md](../organs/D_Extension/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `core/` | 扩展核心 | 管理器、加载器、接口 |
| `plugin/` | 插件系统 | 注册表、基类、桥接 |
| `adapters/` | 适配器 | 外部工具适配 |


## 🏗️ Domain: D_Gateway
*Source: [organs/D_Gateway/AGENTS.md](../organs/D_Gateway/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organs/api_gateway.py` | RESTful 网关核心：路由、认证、限流 | 修改 HTTP 端点 |
| `organs/p2p_discovery.py` | P2P 门面：联动 UDP 广播与 DHT 核心 | 修改网络拓扑、节点握手 |
| `organs/discovery/dht_node.py` | Kademlia DHT 核心：Ping, Store, Find_Node, SYNC_FACTS | 修改 P2P 协议核心、数据中继 |
| `organs/discovery/dht_routing.py` | XOR 距离度量与路由表 (K-Buckets) | 修改路由选择算法 |
| `organs/federation_router.py` | 跨节点路由 + 熔断器 | 修改联邦分发逻辑 |
| `organs/nks_mcp_bridge.py` | NKS ↔ MCP 协议桥 | 修改 NKS-MCP 集成 |
| `organs/integrations.py` | 外部系统集成适配 | 修改第三方集成 |
| `organs/redis_message_queue.py` | Redis 消息队列 | 修改异步消息处理 |
| `organs/adapters/` | 外部适配器层 | 修改适配器实现 |
| `organs/core/` | 核心业务逻辑 | 修改核心逻辑 |
| `organs/services/` | 服务层 | 修改服务实现 |
| `organs/models/` | 数据模型 | 修改模型定义 |
| `organs/utils/` | 工具函数 | 修改工具函数 |
| `mcp_server/` | MCP 服务器实现 | 修改 MCP 协议服务 |
| `deploy/Dockerfile` | 容器镜像构建 | 修改容器化配置 |
| `deploy/k8s.yml` | Kubernetes 部署清单 | 修改 K8s 部署 |
| `deploy/docker-compose.yml` | 本地开发编排 | 修改本地部署 |
| `data/` | 域数据文件 | 读取/修改域级数据 |
| `rules/` | 域规则文件 | 修改域级规则 |
| `organs/extension_market_client.py` | 扩展市场客户端（Phase 1–2 已实现） | Browse/Install/Uninstall；Phase 3 待实现 |
| `organs/extension_market_publisher.py` | 扩展发布（Phase 3） | 🔴 TODO — 未创建 |
| `organs/extension_market_reviews.py` | 扩展评分与评论（Phase 3） | 🔴 TODO — 未创建 |
| `organs/extension_hot_reloader.py` | 扩展热更新（Phase 3） | 🔴 TODO — 未创建 |


## 🏗️ Domain: D_Genesis
*Source: [organs/D_Genesis/AGENTS.md](../organs/D_Genesis/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organ_incubator.py` | 器官生命周期核心管理器（注册/孵化/健康检查/销毁） | 注册新器官类、实例化器官、查询健康状态、销毁器官时 |
| `ego_engine.py` | **自我意识引擎**：提供生存动机、资源感知与自愈决策 | 评估系统内稳态、生成自主愿景、触发基于失败模式的自修复时 |
| `life_compiler.py` | 生命编译器，将器官描述编译为可执行实例 | 从声明式描述动态构建器官时 |
| `queen_system.py` | 蜂后模板控制面与孵化 façade | 需要从模板库批量孵化节点与蜂巢时 |
| `evolution_forge.py` | 进化熔炉，驱动器官版本演化 | 触发器官能力升级或结构重构时 |
| `gene_stitcher.py` | 基因拼接器，组合多个器官特征 | 创建混合型器官（多特征融合）时 |
| `assembler.py` | 装配器，将组件组装成完整器官 | 执行多步骤器官组装流程时 |
| `autonomous_evolver.py` | 自主进化器，无监督自动优化器官 | 系统后台自动演化任务时 |
| `learning_orchestrator.py` | 学习编排器，协调强化学习流程 | 启动多轮器官学习周期时 |
| `reinforcement_learning_engine.py` | 强化学习引擎，实现 RL 核心算法 | 执行 RL 训练循环时 |
| `meta_learning_engine.py` | 元学习引擎，学习如何学习 | 跨器官迁移学习、少样本适应时 |
| `exploration_engine.py` | 探索引擎，引导系统探索未知能力空间 | RL 策略需要探索新行为时 |
| `performance_scorer.py` | 性能评分器，量化器官运行质量 | 评估器官健康分数和进化适应度时 |
| `archetype_extractor.py` | 原型提取器，从现有器官提炼设计模式 | 识别器官通用架构模式时 |
| `archetype_writer.py` | 原型写入器，将提炼的模式持久化 | 保存器官原型模板时 |
| `crystallization_gate.py` | 结晶化门控，判断知识是否可以固化 | 决定是否将学习结果写入基因组时 |
| `phagocyte.py` | 吞噬细胞，消化并吸收外部能力 | 集成外部模块或第三方能力时 |
| `primordial_toolkit.py` | 原始工具集，最基础的创世工具 | 需要最底层创世原语时 |
| `code_quality_checker.py` | 代码质量检查器，基于 AST 提取类型标注/长函数/文档字符串/裸 `except` 候选项 | 进化循环需要规则化扫描目标模块并生成演化候选时 |
| `doc_evolution_helper.py` | 文档进化助手，自动更新模块文档 | 器官演化后同步更新文档时 |
| `refactoring_engine.py` | 重构引擎，执行代码结构重组 | 触发自动代码重构时 |
| `memrl/` | 记忆强化学习子模块 | 需要带长期记忆的 RL 时 |
| `models/` | D-Genesis 域数据模型 | 序列化创世/进化状态时 |
| `services/` | 服务层（高阶业务编排） | 对外提供创世服务 API 时 |
| `utils/` | 工具函数集 | 通用创世辅助操作时 |
| `organs/adapters/` | 外部系统适配器（预留扩展） | 集成外部创世服务时 |
| `organs/core/` | 核心逻辑（预留扩展） | 下沉核心创世算法时 |
| `data/` | 静态创世配置（器官模板、原型数据） | 加载预定义器官模板时 |
| `rules/` | 域特定规则（进化约束、结晶化规则） | 应用进化边界规则时 |
| `data/db/organs/genesis/learning_orchestrator.db` | 学习编排器状态数据库 | 持久化学习任务、策略与会话时 |


## 🏗️ Domain: D_Governance
*Source: [organs/D_Governance/AGENTS.md](../organs/D_Governance/AGENTS.md)*

| 模块 | 路径 | 职责 |
|------|------|------|
| 委员会体系 | `organs/committee.py` | 决策机构、角色选举 |
| 执行策略 | `organs/execution_strategy.py` | 任务分配、优先级 |
| 思考路径 | `organs/thinking_paths.py` | 推理链、思考模式 |
| 协作协议 | `organs/collab_protocol.py` | 跨域协作、消息格式 |
| 工作流引擎 | `organs/workflow_engine.py` | 流程编排、状态机 |
| 阶段管理器 | `organs/phase_manager.py` | 开发阶段、里程碑 |
| 周期运行器 | `organs/cycle_runner.py` | 循环调度、定时任务 |


## 🏗️ Domain: D_Harness
*Source: [organs/D_Harness/AGENTS.md](../organs/D_Harness/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `core/` | 测试核心 | 控制器、配置、日志、指标 |
| `arena/` | 竞技场 | benchmark、self-review、bug replay |
| `validation/` | 验证 | 模型验证、结晶化、输出重塑 |
| `snapshot/` | 快照 | 执行态快照管理 |


## 🏗️ Domain: D_Harvest
*Source: [organs/D_Harvest/AGENTS.md](../organs/D_Harvest/AGENTS.md)*

| 路径 | 职责 |
|------|------|
| `cli.py` | 命令行工具入口 |
| `sources/` | 数据源连接器（Web、API、文件） |
| `extractors/` | 内容提取器（HTML、JSON、文本） |


## 🏗️ Domain: D_Immunity
*Source: [organs/D_Immunity/AGENTS.md](../organs/D_Immunity/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `security_manager.py` | 安全编排主控制器，协调威胁检测与响应 | 执行任何需要安全审核的操作时 |
| `rbac.py` | RBAC 角色与权限管理，角色绑定与撤销 | 检查 Agent 角色、绑定权限、撤销访问时 |
| `permission_checker.py` | 逐操作权限验证 | 每次操作前验证 Agent 是否有权执行 |
| `permission_guard.py` | 权限守卫中间件，装饰器拦截 | 在函数/方法级别声明权限要求时 |
| `audit_ledger.py` | 安全事件审计账本，持久化记录 | 记录所有安全事件、授权决定、违规行为 |
| `audit_result.py` | 审计结果数据模型定义 | 序列化/反序列化审计记录时 |
| `syntax_auditor.py` | 代码语法审计，检测危险模式 | 提交新代码或执行动态代码时 |
| `health_check.py` | 免疫系统自检，验证安全组件存活 | 系统启动和定期健康探针时 |
| `metabolic_lock.py` | 代谢操作锁，防止并发安全竞争；psutil 真实 CPU/内存资源监控（`validate_internal_state()` + `monitor_agent_resources()`），`resource.setrlimit` 硬配额（Linux/macOS 自适应），eBPF 状态探测（Linux+bcc 可用时），macOS graceful degradation | 高风险操作需要独占锁，或排查资源超限/eBPF 集成状态时 |
| `runtime_call_tracker.py` | 运行时调用频率监控，每 Agent 滑动窗口计数，WARN/BLOCK 两级告警（WARN ≥100/min，BLOCK ≥500/min）；模块级单例 + `membrane_hook()` 回调 | 需要查询 Agent 调用频率或调试行为异常时 |
| `behavioral_fingerprint.py` | 行为基线建立（Welford 在线均值/标准差，`WARMUP_SAMPLES=10`）+ Z-score 偏差检测（`Z_SCORE_THRESHOLD=3.0`）+ 代谢冻结触发（连续 3 次异常 → ImmunityGuard 冻结） | 分析 Agent 异常行为模式，查询冻结状态时 |
| `runtime_hooks_init.py` | Daemon 启动钩子注册，将 RuntimeCallTracker 的 `membrane_hook` 注入 `BaseMembrane._MEMBRANE_RUNTIME_HOOK`，在 `_constraint_check()` 末尾非阻塞调用 | 排查 Membrane Hook 是否激活，或调试 Daemon 启动钩子序列时 |
| `secret_shield.py` | 密钥与敏感数据屏蔽 | 处理 API keys、tokens、credentials 时 |
| `self_healer.py` | 自动修复受损安全组件 | 检测到安全配置漂移时 |
| `redis_backends.py` | Redis 后端适配（速率限制、分布式锁） | 需要持久化速率限制状态时 |
| `persistent_rate_limiter.py` | 持久化速率限制器 | 防止 Agent 操作速率超限时 |
| `bayesian_updater.py` | 贝叶斯威胁模型更新 | 根据历史行为动态调整威胁评分时 |
| `causality_resonance_engine.py` | 因果共振分析，检测异常行为链 | 分析多步骤攻击模式时 |
| `role_audit_logger.py` | 角色变更专项审计日志 | 记录角色创建、修改、删除事件时 |
| `role_permissions.py` | 角色-权限映射表 | 查询或修改角色权限集时 |
| `resource_lock.py` | 资源级别锁管理 | 需要对特定资源加独占锁时 |
| `resource_telemetry.py` | 资源使用遥测，安全视角 | 监控异常资源消耗模式时 |
| `codexbar_telemetry.py` | CodexBar 专用遥测 | 追踪代码执行遥测数据时 |
| `devil_audit_gate.py` | 高风险操作恶魔审计门 | 执行 TL3+ 威胁级别操作前 |
| `matrix_core.py` | 安全矩阵核心逻辑 | 构建/查询安全决策矩阵时 |
| `matrix_models.py` | 安全矩阵数据模型 | 序列化矩阵状态时 |
| `main_controller.py` | 域控制器，对外统一入口 | 从外部域调用免疫服务时 |
| **`organs/l0_genome/`** | L0 基因组拦截层（最底层安全防线） | |
| `organs/l0_genome/interceptor.py` | 操作拦截器，捕获所有系统调用 | 实现 SACRED 路径保护时 |
| `organs/l0_genome/rule_engine.py` | 安全规则引擎，评估威胁等级 | 应用 TL0-TL5 响应规则时 |
| `organs/l0_genome/signature_validator.py` | 操作签名验证 | 验证操作来源合法性时 |
| `organs/l0_genome/violation_logger.py` | 违规行为专项日志 | 记录所有安全规则违反事件时 |
| `organs/l0_genome/models.py` | L0 层数据模型 | 序列化 L0 安全事件时 |
| **`organs/monitoring/`** | 实时安全监控子系统 | |
| `organs/monitoring/agent_monitor.py` | Agent 行为实时监控 | 追踪 Agent 操作序列时 |
| `organs/monitoring/alert_manager.py` | 安全告警管理，路由告警通知 | 安全事件需要推送告警时 |
| `organs/monitoring/metrics_collector.py` | 安全指标采集器 | 收集威胁统计、拦截率指标时 |
| `organs/monitoring/report_generator.py` | 安全报告生成器 | 生成定期安全审计报告时 |
| `data/` | 静态安全配置数据（规则集、白名单） | 加载威胁规则和权限配置时 |
| `rules/` | 域特定安全规则（DSL 规则文件） | 自定义威胁检测规则时 |


## 🏗️ Domain: D_Intelligence
*Source: [organs/D_Intelligence/AGENTS.md](../organs/D_Intelligence/AGENTS.md)*


## 🏗️ Domain: D_KnowledgeIntegration
*Source: [organs/D_KnowledgeIntegration/AGENTS.md](../organs/D_KnowledgeIntegration/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `core/` | 核心数据模型和接口 | 需要扩展知识模型 |
| `services/` | 知识查询、时效性管理、上下文注入 | 实现集成逻辑 |
| `api/` | RESTful API 端点 | 外部调用入口 |
| `tests/` | 测试套件 | 运行测试 |
| `docs/` | 详细文档（ARCHITECTURE.md, API.md） | 查阅架构详情 |
| `migrations/` | 数据库迁移 | 更新数据模型 |


## 🏗️ Domain: D_Logos
*Source: [organs/D_Logos/AGENTS.md](../organs/D_Logos/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organs/meta_validate.py` | DocType 枚举（Mechanism 1）、DocTypeValidator、ValidationIssue | 修改文档类型分类法、验证规则 |
| `organs/pipeline.py` | Pipeline 主类、`create_full_pipeline()`、`LAYER_AUTHORITY`（Mechanism 5） | 修改管道编排、层权威表 |
| `organs/pipeline_steps.py` | 所有管道步骤（ScanStep、AlignStep、ValidateStep、EvolveStep、批量变体） | 新增/修改管道步骤 |
| `organs/pipeline_models.py` | 管道数据模型（PipelineState、StepResult、ProgressInfo、BatchItem） | 修改管道数据结构 |
| `organs/alignment_engine.py` | AlignmentEngine（Mechanism 2）、IndexAuditor 和 DocFreshnessScanner 逻辑 | 修改对齐分析、新鲜度检查 |
| `organs/context_compiler.py` | **即将创建**: AGENTS.md 上下文编译器（Context DocType 编译流程） | 实现/修改 AGENTS.md 编译 |
| `organs/cli.py` | 命令行接口入口 | 修改 CLI 命令 |
| `organs/diff_analyzer.py` | 文档差异分析器 | 修改差异检测逻辑 |
| `organs/doc_extractor.py` | 文档内容提取器 | 修改文档解析 |
| `organs/doc_generator.py` | 文档生成器 | 修改文档自动生成 |
| `organs/meta_evolve.py` | 元数据演化引擎（Mechanism 4） | 修改元数据自动演化 |
| `organs/plugin_system.py` | 管道插件系统 | 修改插件扩展机制 |
| `organs/req_manager.py` | 需求管理器 | 修改需求追踪逻辑 |
| `organs/impl_scanner.py` | 实现扫描器 | 修改代码↔文档对齐扫描 |
| `organs/version_control.py` | 文档版本控制 | 修改文档版本管理 |
| `organs/core/` | 核心抽象 | 修改基础协议 |
| `organs/adapters/` | 外部适配器 | 修改适配器实现 |
| `organs/services/` | 服务层 | 修改服务封装 |
| `organs/models/` | 数据模型 | 修改模型定义 |
| `organs/utils/` | 工具函数（含 `bump_updated()`） | 修改工具函数 |
| `data/` | 域数据（规则库、基准集） | 读取/修改域级数据 |
| `rules/` | 域规则文件 | 修改域级规则 |
| `prototypes/` | 原型设计文件 | 查看/修改设计原型 |
| `design/` | 设计文档 | 查看架构设计 |


## 🏗️ Domain: D_Memory
*Source: [organs/D_Memory/AGENTS.md](../organs/D_Memory/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `organs/fact_graph.py` | 事实图：支持受激同步 (Stimulated Sync)，自动通过 P2P 广播 Fact | 修改事实存储、同步触发 |
| `organs/core/crdt_engine.py` | CRDT 核心：实装 OR-Set 算法，确保跨节点知识最终一致性 | 修改冲突合并逻辑 |
| `organs/core/crdt.py` | 基础 CRDT：提供 LWW-Element-Set 原始实现 | 使用简单 LWW 逻辑 |
| `organs/embedding_engine.py` | 向量嵌入生成与管理 | 修改嵌入模型、向量化策略 |


## 🏗️ Domain: organs
*Source: [organs/D_Memory/organs/AGENTS.md](../organs/D_Memory/organs/AGENTS.md)*

| 任务类型 | 目标文件 | 说明 |
|----------|---------|------|
| 统一记忆 API | `unified_memory_api.py` | **入口文件**，并行查询，Agentic 记忆管理 (forget, store) |
| URI 注册接缝 | `uri_registrar.py` | `bos://memory/*` 路由由 D-Memory 自己注册 |
| 记忆网关 | `memory_gateway.py` | 内部路由分发 |
| 记忆管理器 | `memory_manager.py` | 生命周期管理（创建/读/写/过期） |
| 向量记忆 | `vector_memory_gateway.py` | 向量相似度检索 |
| 全息记忆 | `holo_memory.py` | 跨维度记忆融合 |
| 知识图谱 | `knowledge_graph_engine.py`, `fact_graph.py` | 图谱引擎 + 事实图 |
| 知识蒸馏 | `knowledge_distiller.py` | 长期记忆压缩 |
| 嵌入引擎 | `embedding_engine.py` | 向量嵌入生成 |
| 信息流水线 | `information_pipeline.py` | 记忆写入流水线 |
| 跨域分析 | `cross_domain_analyzer.py` | 跨记忆域关联分析 |
| 角色管理 | `role_manager.py`, `role_profile.py` | 角色定义与档案 |
| 角色记忆 | `role_memory_manager.py`, `role_memory_model.py` | 角色专属记忆 |
| 角色缓存 | `role_cache.py` | 热角色缓存层 |
| 角色运行时 | `role_runtime_state.py` | 运行时状态快照 |
| 角色存储 | `role_storage.py` | 持久化后端 |
| 会话存储 | `session_storage.py`, `enhanced_session.py` | 会话 CRUD |
| 会话能量 | `session_energy.py` | EU 计量（与 D-Economy 联动） |
| 会话适配 | `session_adapter.py` | 会话→记忆适配层 |
| 记忆同步 | `sync_engine.py` | 多副本同步 |
| 智能缓存 | `smart_cache.py` | 自适应缓存策略 |
| 检查点 | `checkpoint_manager.py` | 记忆状态检查点 |
| 原型加载 | `archetype_loader.py` | 加载角色原型 |
| 配置 | `config.py` | 记忆层配置参数 |
| 输出整形 | `output_reshaper.py` | 统一输出格式 |
| 记忆适配器 | `memory_synapse_adapter.py` | Synapse↔Memory 桥接 |
| 认知管家 | `services/memory_sifter.py` | 执行 Think-and-Rank 过滤，提升上下文效用 |
| 上下文沙箱 | `services/context_sandbox.py` | 存放大型轨迹/日志，支持片段级召回 |
| NKS 子系统 | `nks/` | 神经知识存储（如 `tree_sitter_extractor.py`） |


## 🏗️ Domain: D-Memory
*Source: [organs/D_Memory/organs/services/AGENTS.md](../organs/D_Memory/organs/services/AGENTS.md)*

| 文件 | 职责 | 说明 |
|------|------|------|
| `memory_sifter.py` | 记忆筛选服务 | 智能筛选和整理记忆 |
| `context_sandbox.py` | 上下文沙箱 | 安全的上下文管理 |
| `prompts.py` | 提示词服务 | 提示词模板管理 |
| `search_service.py` | 搜索服务 | 混合检索（BM25 + 向量） |
| `storage_service.py` | 存储服务 | 知识文件存储和版本管理 |


## 🏗️ Domain: D_Monitoring
*Source: [organs/D_Monitoring/AGENTS.md](../organs/D_Monitoring/AGENTS.md)*


## 🏗️ Domain: D_Voice
*Source: [organs/D_Voice/AGENTS.md](../organs/D_Voice/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `interfaces/base_voice.py` | 基础语音抽象 | 修改 contract |
| `interfaces/voice_io.py` | 语音 I/O 接口 | I/O 边界改动 |
| `organs/voice_recognition.py` | 语音识别 organ | 识别逻辑 |
| `stt/stt_provider.py` | STT provider 接口 | 新 STT engine |
| `stt/whisper_adapter.py` | Whisper 适配器 | Whisper 集成 |
| `tts/tts_provider.py` | TTS provider 接口 | 新 TTS engine |
| `tts/tts_adapter.py` | TTS 适配器 | TTS 集成 |
| `voice_session_manager.py` | 语音会话生命周期 | session 流程 |
| `voice_intent_digestor.py` | 语音意图消化 | 意图分发 |


## 🏗️ Domain: D_Window
*Source: [organs/D_Window/AGENTS.md](../organs/D_Window/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `__init__.py` | package marker | 域被正式启用时改写 |


## 🏗️ Domain: plugins
*Source: [plugins/AGENTS.md](../plugins/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `official/` | 官方维护的 first-party 插件根目录 | 所有官方插件 |
| `official/bos-aws-plugin/` | AWS 服务集成（S3 / Lambda / 等） | AWS 相关数据/动作 |
| `official/bos-github-plugin/` | GitHub 集成（PR / Issue / Actions） | GitHub 工作流自动化 |
| `official/bos-metrics-plugin/` | Prometheus / 指标导出适配 | 监控集成 |
| `official/bos-notion-plugin/` | Notion 数据库读写适配 | 知识同步 / 文档 |


## 🏗️ Domain: scripts
*Source: [scripts/AGENTS.md](../scripts/AGENTS.md)*

| 路径 | 转发目标 | 治理测试 |
|------|----------|----------|
| `perception/` | `workflows.perception.*` | `test_script_workflow_compat_modules_delegate_to_workflows` |
| `reflection/` | `workflows.reflection.bridge` | `test_script_workflow_compat_modules_delegate_to_workflows` |
| `scenario2/` | `workflows.scenario2.*` | `test_script_scenario_modules_delegate_to_workflows` |
| `scenario3/` | `workflows.scenario3.*` | `test_script_scenario_modules_delegate_to_workflows` |
| `personal_ingest/` | `workflows.personal_ingest.*` | `test_script_personal_ingest_compat_modules_delegate_to_workflows` |
| `dgenesis/` | `workflows.dgenesis.*`（已甩开为 .gitignore，0 tracked）| `test_scripts_dgenesis_has_no_tracked_files` |


## 🏗️ Domain: sdk
*Source: [sdk/AGENTS.md](../sdk/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `bos-plugin-sdk/` | 官方插件 SDK 包（PyPI 发布单元） | 所有 SDK 修改 |
| `bos-plugin-sdk/bos_plugin_sdk/` | SDK 源码（plugin / context / cli） | 改 API 契约 |
| `bos-plugin-sdk/docs/` | QUICKSTART + api.md | 改用户文档 |
| `bos-plugin-sdk/examples/` | basic-plugin 等可运行示例 | 加新示例 |
| `bos-plugin-sdk/tests/` | SDK 单测（conftest + test_sdk） | 守 API 契约 |
| `bos-plugin-sdk/pyproject.toml` | 包元数据 / 依赖 / 版本 | 发版 / 升依赖 |
| `bos-plugin-sdk/README.md` | 包入口文档（PyPI 渲染） | 用户首屏 |


## 🏗️ Domain: tests
*Source: [tests/AGENTS.md](../tests/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `unit/` | 单元测试（镜像源码结构）| 新增模块 / 修复 bug / TDD 开发 |
| `integration/` | 集成测试（跨域交互）| 测试域间接口 / 服务集成 |
| `e2e/` | 端到端测试 | 完整用户流程验证 |
| `architecture/` | 架构约束测试 | 验证架构规则未被违反 |
| `contracts/` | 契约测试 | API 接口契约验证 |
| `system/` | 系统级测试 | 全链路场景测试 |
| `performance/` | 性能基准测试 | 性能回归检测 |
| `benchmark/` | 微基准测试 | 细粒度性能测量 |
| `chaos/` | 混沌工程测试 | 故障注入 / 韧性验证 |
| `harness/` | 测试框架 / 脚手架 | 复杂测试编排 |
| `fixtures/` | 共享测试夹具 | 跨测试文件复用 fixture |
| `fuzz/` | 模糊测试 | 随机输入边界检测 |
| `property/` | 属性测试 | 属性约束验证（Hypothesis）|
| `tools/` | 测试工具 | 测试辅助脚本 |
| `conftest.py` | 全局 pytest 配置 + fixtures | 全局 fixture 定义 / sys.path 设置 |
| `INDEX.md` | 测试索引 | 快速定位测试文件 |
| `README.md` | 套件说明 | 测试架构总览 |


## 🏗️ Domain: unit
*Source: [tests/unit/AGENTS.md](../tests/unit/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `nucleus/` | 微内核层单元测试 | 修改 `nucleus/` 相关代码 |
| `nucleus/Z-Microkernel/` | 微内核核心测试 | Z-Microkernel 变更 |
| `nucleus/Z-Spore/` | Z-Spore 层测试 | Z-Spore 变更（权威层）|
| `organs/` | 各域器官测试 | 修改 `organs/` 域代码 |
| `organs/D-Gateway/` | 网关域测试（517 tests）| D-Gateway 变更 |
| `organs/D-Memory/` | 记忆域测试 | D-Memory 变更 |
| `organs/D-Logos/` | Logos 域测试 | D-Logos 变更 |
| `organs/D-Execution/` | 执行域测试 | D-Execution 变更 |
| `organs/D-Economy/` | 经济域测试 | D-Economy 变更 |
| `organs/D-Immunity/` | 免疫域测试 | D-Immunity 变更 |
| `organs/D-Genesis/` | 创世域测试 | D-Genesis 变更 |
| `organs/D-Excretion/` | 排泄域测试 | D-Excretion 变更 |
| `bin/` | bin/ 工具单元测试 | 修改 `bin/` 脚本 |
| `config/` | 配置模块测试 | 修改 `config/` 逻辑 |
| `domain/` | 域层抽象测试 | 域抽象变更 |
| `execution/` | 执行层测试 | 执行层变更 |
| `interfaces/` | 接口层测试 | 接口定义变更 |
| `membrane/` | Membrane 层测试 | Membrane 变更 |
| `M4/` | M4 里程碑测试 | M4 功能 |
| `test_devtools_catalog.py` | **⚠️ 受保护** — 验证 `52-devtools-catalog.md` 章节 | 修改 devtools 目录后必跑 |
| `test_version_consistency.py` | 版本一致性检查 | 版本号变更后 |
| `test_bos_dev.py` | B-OS 开发工具测试 | bos_dev 工具变更 |
| `test_dashboard_enhancement.py` | 仪表板增强测试 | 仪表板功能变更 |
| `test_role_soul.py` | 角色灵魂测试 | docs/archive/root_cleanup_20260428/SOUL.md / 角色系统变更 |
| `test_session_manager.py` | 会话管理测试 | 会话管理器变更 |
| `test_fact_graph.py` | 事实图测试 | FactGraph 变更 |
| `test_holo_memory_graph.py` | Holo 记忆图测试 | Holo 记忆系统变更 |
| `test_holographic_routing.py` | 全息路由测试 | 路由系统变更 |
| `test_distributed_routing.py` | 分布式路由测试 | 分布式路由变更 |
| `test_uri_router_token.py` | URI 路由器令牌测试 | URI 路由变更 |
| `test_workspace_manager.py` | 工作空间管理测试 | 工作空间管理器变更 |
| `test_cognitive_guardrails.py` | 认知护栏测试 | 认知护栏系统变更 |
| `test_autonomous_evolver.py` | 自主进化测试 | 自主进化系统变更 |
| `test_immunity_performance.py` | 免疫性能测试 | 免疫系统性能 |
| `test_traceability.py` | 可追溯性测试 | 追踪 / 溯源系统变更 |
| `test_true_genesis_loop.py` | 真创世循环测试 | 创世循环变更 |


## 🏗️ Domain: tools
*Source: [tools/AGENTS.md](../tools/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `quality_dashboard.py` | 代码质量综合看板（覆盖率 / lint / 重复度） | 评估整体代码质量 |
| `architecture/check_imports.py` | 静态导入边界检查（layer arrow） | 校验跨层依赖违规 |
| `refactoring/auto_fix.py` | 自动重构辅助（小范围模式替换） | 批量改名 / 简单重构 |
| `security/scan_dangerous_patterns.py` | 危险代码模式扫描（eval、shell=True 等） | 安全审计 |


## 🏗️ Domain: ui
*Source: [ui/AGENTS.md](../ui/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `cli.py` | 轻量 CLI 入口（保留兼容） | 仅维护现有调用方 |


## 🏗️ Domain: workflows
*Source: [workflows/AGENTS.md](../workflows/AGENTS.md)*

| 路径 | 职责 | 何时进入 |
|------|------|----------|
| `__init__.py` | 顶层 docstring：列出所有 scenarios 与 steps | 想知道有哪些 recipe 可用时 |
| `SCENARIOS.py` | 命名 scenario → step 序列的 SSOT | 新增/调整命名 scenario 时 |
| `progress_tracker.py` | 跨 step 的运行时状态共享辅助 | 编排嵌套 pipeline 时 |
| `planner_state.py` | autonomous_planner 的恢复点持久化 | 修改自动规划器中断/恢复语义时 |
| `perception/` | 外部 web 搜索 + 抓取 + FactGraph 注入（fact_injector / scrape / search / run_perception） | 接入新的外部知识源时 |
| `reflection/` | 复盘记录 + lesson 提取桥接（bridge） | 修改反思流程时 |
| `dgenesis/` | 演化萌发桥（autonomous_planner 调用方） | 演化/自举工作流变更时 |
| `scenario2/` | 个人冲突注入 → 议会审议 → 加权合并 → 召回验证全链路 | 修改场景 2 端到端管线时 |
| `scenario3/` | 知识检索 → 洞察生成的端到端管线 | 修改场景 3 端到端管线时 |
| `personal_ingest/` | 笔记/微信/书签解析 + FactGraph 注入 + tracker | 接入新的个人数据源时 |
| `dashboard/` | FastAPI 监控仪表盘（`monitor:app`，标题 "SharedBrain Monitor"） | 修改实时观测 UI 时 |
| `first_principles/` | 第一性原理分析器 | 接入新的分析视角时 |
| `tools/` | 预留：跨 recipe 共享的小工具（当前为空） | 抽出第二个 recipe 复用的工具时再创建 |
| `experiments/` | 预留：未提升为 scenario 的探索性管线（当前为空） | 实验性 recipe 还未稳定时落地这里 |
