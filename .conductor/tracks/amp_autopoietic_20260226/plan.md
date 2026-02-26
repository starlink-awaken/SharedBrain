# 实施计划: RFC-029 AMP 自适应减负

## Phase 1: 语义环 (Frontmatter 驱动忽略)
- [ ] Task: 升级 `synapse.py` 的 `scan_all_files` 逻辑，支持 Frontmatter 解析。
- [ ] Task: 实现 `CognitiveFilter` 模块，根据 `DEPRECATED/ARTIFACT/EPHEMERAL` 标记动态剪枝索引。
- [ ] Task: TDD: 编写单元测试验证“语义屏蔽”效果。
- [ ] Task: Conductor - User Manual Verification 'Semantic Ring' (Protocol in workflow.md)

## Phase 2: 物理环 (白名单优先的后缀契约)
- [ ] Task: 更新 `.layermap.yaml` 语法，支持 `contract_extensions` 定义。
- [ ] Task: 在 `resolve_layer` 逻辑中注入“白名单保护”检查（L0-L2 强制准入）。
- [ ] Task: 固化常用环境碎屑后缀的自动忽略规则。
- [ ] Task: Conductor - User Manual Verification 'Physical Ring' (Protocol in workflow.md)

## Phase 3: 进化环 (熵增雷达与治理报告)
- [ ] Task: 在 `HealthSubscriber` 中实现 `EntropyRadar` 分析器。
- [ ] Task: 连接 `l0_audit.db` 以实时统计目录 I/O 热点。
- [ ] Task: 开发 `./brain hygiene` 命令及其背后的报告聚合器。
- [ ] Task: 集成“治理建议”通知到 `./brain status` 输出流。
- [ ] Task: Conductor - User Manual Verification 'Evolutionary Ring' (Protocol in workflow.md)

## Phase 4: 全局联调与减负验证
- [ ] Task: 执行全量索引重建，对比 AMP 开启前后的节点规模。
- [ ] Task: 模拟“高熵噪音源”攻击，验证系统是否能自动感知并提出建议。
- [ ] Task: 完善所有自动忽略动作的审计日志记录。
- [ ] Task: Conductor - User Manual Verification 'Final Closure' (Protocol in workflow.md)
